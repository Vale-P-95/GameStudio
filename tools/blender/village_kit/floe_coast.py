# ---------- The Floe, la riva dei cacciatori: pontile, barche di pelle, rimesse, avamposto della Cancelleria e oggetti (concept 10-floe-costa). Zero crediti.
# Il pontile ha il piano a quota 0, come la banchisa di shelf_edge, e il mare a -1,2 m. Le barche poggiano a terra a quota 0; in acqua il pelo sta a +0,28 (umiak) e +0,16 (kayak).
OILSKIN, GREY = ('#C6A472', '#B8935F', '#D2B384', '#A9834F'), ('#8D959B', '#7F888F', '#99A0A4', '#757F87')
WAX = '#A63A2C'


def two_faced(mb, f, nu, nv, col, cs=1., t=.02, uvf=None, smooth=True, rg=None):
    """Pelle tesa a due facce: f(u, v) e il suo rovescio, spesso t verso il basso della normale."""
    e = .004
    def back(u, v):
        a = f(u, v); b, c = f(min(1, u+e), v), f(u, min(1, v+e)); b = b if u < 1-e else a+(a-f(u-e, v)); c = c if v < 1-e else a+(a-f(u, v-e)); w = (b-a).cross(c-a); return a-(w.normalized()*t if w.length > 1e-10 else Vector((0, 0, 0)))
    with tint(mb, col):
        sheet(mb, f, nu, nv, rg or PLASTER, cs, uvf, smooth=smooth)
        sheet(mb, back, nu, nv, rg or PLASTER, (lambda u, v: .74*(cs(u, v) if callable(cs) else cs)), uvf, flip=True, smooth=smooth)


def lashes(mb, R, P_, r, k=3, rr=.011, col='#D9C49A'):
    """Legature strette nei punti (p, asse): giri di budello attorno a un incrocio di legni."""
    if C.lod == 2: return
    for p, d in P_[::L3(1, 2, 1)]:
        p, d = Vector(p), Vector(d).normalized(); a_ = d.orthogonal().normalized(); b_ = d.cross(a_); m = L3(8, 5, 3)
        for q in range(L3(k, 1, 0)): cord(mb, [p+d*(q-(k-1)/2)*rr*2.3+(a_*math.cos(6.283*i/m)+b_*math.sin(6.283*i/m))*r for i in range(m+1)], rr, col)


def skin_hull(mb, R, L, B, k, g, S_, panels, ribs, cols=OILSKIN, inside=True, wl=.30):
    """Scafo di pelli cucite su ossatura, lungo X. S_ = sezione da bordo a chiglia in frazioni (larghezza, altezza). Restituisce f(u, v), v = 0..1 da un bordo all'altro."""
    m = len(S_)-1; sm = 2*m
    def f(u, v):
        t = 2*u-1; q = v*sm; i = min(int(q), sm-1); w = q-i; at = lambda j: (S_[j][0], S_[j][1], -1) if j <= m else (S_[sm-j][0], S_[sm-j][1], 1)
        a, b = at(i), at(i+1); y = lerp(a[0]*a[2], b[0]*b[2] if i+1 != m else 0, w) if i != m else lerp(0, b[0], w); z = lerp(a[1], b[1], w)
        r_ = u*ribs; dent = 1-.045*math.sin(math.pi*(r_ % 1))*math.sin(math.pi*min(1, abs(v-.5)*2.0))                                      # la pelle cede fra un'ordinata e l'altra
        return Vector((L*t, B(t)*y*dent, lerp(k(t), g(t), z)))
    nu, nv = ribs*L3(3, 1, 1) if ribs*3 < 60 else ribs, L3(16, 10, 6); sd = R.uniform(0, 60); T = [hx(R.choice(cols)) for _ in range(panels+1)]; seam = lambda u: abs((u*panels+.5) % 1-.5)
    def cs(u, v):
        p = f(u, v); c = T[min(panels, int(u*panels))]; q = (.90+.30*n3((u*9+sd, v*4, 2), 1.))*(.60 if seam(u) < .035 and L3(1, 1, 0) else 1)*(.66 if p.z-k(0) < wl*.55 else .86 if p.z-k(0) < wl else 1.06); return tuple(q*z for z in c)   # sotto il pelo dell'acqua la pelle e' scura e bagnata
    o = getattr(mb, 't', None); mb.t = None; us = lambda u, v: (tri_wave(u*5), .1+.8*v)
    sheet(mb, f, nu, nv, PLASTER, cs, us)
    if inside: sheet(mb, lambda u, v: (lambda p: Vector((p.x*.995, p.y*.975, p.z+.018)))(f(u, v)), nu, nv, PLASTER, lambda u, v: tuple(.62*z for z in cs(u, v)), us, flip=True)
    mb.t = o
    if C.lod == 0:                                                                                   # punti di cucitura sui giunti delle pelli
        for i in range(1, panels):
            for j in range(26): v = (j+.5)/26; a, b = f(i/panels-.0065, v), f(i/panels+.0065, v+.010); n_ = (a-Vector((a.x, 0, g(0)))).normalized()*.008; cord(mb, [a+n_, b+n_], .0055, '#E4D3AC')
    return f


def floe_oar(mb, R, a, b, blade_=.62, w=.085, col='#A98458'):
    """Remo o pagaia da a (impugnatura) a b (pala)."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .1 else Vector((1, 0, 0)); n = s_.cross(d)
    with tint(mb, col):
        log(mb, R, a, b-d*blade_*.7, .021, .019, wob=.05, seg=2); m = L3(6, 3, 1); W_ = [.25, .72, .98, 1.0, .92, .70, .30] if m == 6 else [.25, .98, 1., .4] if m == 3 else [.6, .8]
        P_ = [b-d*blade_*(1-i/m) for i in range(m+1)]; vs = [p+s_*w*q*x+n*(.016*y*(1-.55*abs(x))) for p, q in zip(P_, W_) for y in (1, -1) for x in (-1, 0, 1)]
        F = [f_ for i in range(m) for c in (0, 1) for f_ in ((i*6+c, i*6+c+1, i*6+c+7, i*6+c+6), (i*6+c+3, i*6+c+9, i*6+c+10, i*6+c+4))]+[g_ for i in range(m) for g_ in ((i*6, i*6+6, i*6+9, i*6+3), (i*6+2, i*6+5, i*6+11, i*6+8))]+[(m*6, m*6+1, m*6+4, m*6+3), (m*6+1, m*6+2, m*6+5, m*6+4)]
        mb.add(vs, F, [uv(W_PAINT[1], .1+.8*(i//6)/m, .2+.3*(i % 3)) for i in range(len(vs))], [1.+.12*(i % 3 == 1)-.35*(i//6 == m) for i in range(len(vs))], smooth=False)


def harpoon(mb, R, a, b, float_=False):
    """Arpione: asta di legno, avanasta d'osso, punta a barbe e correggia."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.orthogonal().normalized()
    with tint(mb, '#8A6844'): log(mb, R, a, a.lerp(b, .76), .021, .018, wob=.08, seg=3)
    bone(mb, R, [a.lerp(b, .72), a.lerp(b, .84), a.lerp(b, .93)], (.021, .016, .012), '#E2D6BA'); lashes(mb, R, [(a.lerp(b, .745), d), (a.lerp(b, .40), d)], .024, 5, .007)
    p = a.lerp(b, .92); L = (b-p).length; V_ = [p-s_*.012, p+d*L*.10-s_*.040, p+d*L*.42-s_*.020, p+d*L*.48-s_*.034, b, p+d*L*.72+s_*.024, p+d*L*.30+s_*.018, p+s_*.012]; n = d.cross(s_)*.008
    with tint(mb, '#C9D2D6'):
        k = len(V_); mb.add([v+n for v in V_]+[v-n for v in V_], [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], [uv(PLASTER, .5, .5)]*(2*k), [1.1]*k+[.8]*k, smooth=False)
        mb.add([v+n for v in V_]+[v-n for v in V_], [tuple(range(k)), tuple(range(k, 2*k))[::-1]], [uv(PLASTER, .5, .5)]*(2*k), [.95]*k+[.8]*k, smooth=False) if C.lod == 0 else None


def seal_float(mb, R, p, r=.17, L=.52, rz=0, col='#6E6A62'):
    """Galleggiante: pelle di foca gonfiata, macchiata, con le due estremita' legate."""
    with put(mb, *p, rz, 0, 90), tint(mb, col): lathe(mb, [(.02, -L/2-.05, .8), (.036, -L/2-.01, .6)]+[(r*max(.12, math.sin(math.pi*(.04+.92*q/8))**.62), -L/2+.015+(L-.03)*q/8, .82+.28*math.sin(math.pi*q/8)) for q in range(9)]+[(.034, L/2+.01, .55), (.05, L/2+.05, .9), (0, L/2+.05, .8)], PLASTER, n=L3(18, 9, 6))
    if C.lod == 0:
        with put(mb, *p, rz):
            for _ in range(9): a = R.uniform(-.4, 3.5); x = R.uniform(-L*.25, L*.25); s_ = R.uniform(.018, .04); rq = r*math.sin(math.pi*(.5+x/L*.92))**.62; c = Vector((x, math.cos(a)*rq, math.sin(a)*rq)); o = Vector((0, math.cos(a), math.sin(a))); t_ = Vector((0, -math.sin(a), math.cos(a))); lam_disc(mb, c+o*.007, Vector((1, 0, 0))*s_*1.5, t_*s_, '#3E3C3A')


def lam_disc(mb, c, a, b, col, n=7):
    """Macchia tonda appoggiata su una superficie."""
    o = getattr(mb, 't', None); mb.t = None; K = hx(col); mb.add([c]+[c+a*math.cos(6.283*i/n)+b*math.sin(6.283*i/n) for i in range(n)], [(0, 1+i, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]*(n+1), [tuple(z for z in K)]*(n+1), mat=2, smooth=False); mb.t = o


def slab_(mb, R, c, size, col, b=.018, k=None):
    """Concio di pietra squadrato a scalpello: scatola con spigoli smussati chiari e facce appena mosse."""
    h = [q/2 for q in size]; b = min(b, min(h)*.5) if C.lod < 2 else 0; rg = R.choice(S_PAINT); k = k or R.uniform(.88, 1.06); c = Vector(c); f0 = R.random()*.5; V_ = {}; vs, us, cs, F = [], [], [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for e in range(3): V_[sx, sy, sz, e] = c+Vector([s_*(h[i]-(0 if i == e else b)) for i, s_ in enumerate((sx, sy, sz))])
    def face(P_, n, t, ax):
        nn = (P_[1]-P_[0]).cross(P_[2]-P_[0]); P_ = P_ if nn.dot(n) > 0 else P_[::-1]; i0 = len(vs); vs.extend(P_); F.append(tuple(range(i0, i0+len(P_)))); a, d = [i for i in range(3) if i != ax]
        us.extend(uv(rg, f0+.5*min(1, (q[a]-c[a]+h[a])/max(size[a], .9)), .05+.9*min(1, (q[d]-c[d]+h[d])/max(size[d], .6))) for q in P_); cs.extend(t*k*(.92+.10*(q.z-c.z+h[2])/size[2]) for q in P_)
    sg = (-1, 1)
    for e in range(3):
        a, d = [i for i in range(3) if i != e]
        for s_ in sg:
            K = lambda p, q: tuple({e: s_, a: p, d: q}[i] for i in range(3)); n = Vector([s_ if i == e else 0 for i in range(3)]); face([V_[(*K(p, q), e)] for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, 1.0 if e != 2 else (1.08 if s_ > 0 else .55), e)
    if b:
        for e in range(3):                                                                           # smussi lungo l'asse e
            a, d = [i for i in range(3) if i != e]
            for p in sg:
                for q in sg: K = lambda t: tuple({e: t, a: p, d: q}[i] for i in range(3)); face([V_[(*K(-1), a)], V_[(*K(1), a)], V_[(*K(1), d)], V_[(*K(-1), d)]], Vector([{a: p, d: q}.get(i, 0) for i in range(3)]), 1.22, e if e == 2 else a)
        for x in sg:
            for y in sg:
                for z in sg: face([V_[x, y, z, e] for e in range(3)], Vector((x, y, z)), 1.2, 0)
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)


def dressed(mb, R, spans, z0, z1, cols, d=.10, row=.42, wd=.78):
    """Muro di conci tutti uguali a giunti sfalsati: rigido e regolare, il contrario dei muretti dei cacciatori."""
    n = round((z1-z0)/row); h = (z1-z0)/n
    for i in range(n):
        za, zb = z0+i*h, z0+(i+1)*h
        for a, b in spans(za, zb):
            m = max(1, round((b-a)/(wd*L3(1, 1.3, 2.2)))); w = (b-a)/m; cut = [a]+[a+w*(j+(.5 if i % 2 else 0)) for j in range(0 if i % 2 else 1, m)]+[b]
            for p, q in zip(cut, cut[1:]): slab_(mb, R, ((p+q)/2, -d/2+R.uniform(-.006, .006), (za+zb)/2), (q-p-.012, d, h-.012), R.choice(cols))


def snow_bank(mb, R, f, w, h, k, close=False):
    """Neve accumulata dal vento contro una parete: f(t) -> (punto a terra, direzione in fuori). Un solo manto continuo, onde larghe e bordo che muore a zero."""
    n, m = L3(k, k//2, k//4), L3(7, 4, 2); sd = R.uniform(0, 90); vs, cs, us = [], [], []; W_, S_ = hx('#EDF3FA'), hx('#9DBBE2')
    for i in range(n+1):
        t = i/n; p, o = f(t % 1 if close else t); e = 1 if close else min(1, math.sin(math.pi*t)*2.4)**.7; q = (math.cos(6.283*t)*1.8, math.sin(6.283*t)*1.8) if close else (t*k*.11, 0); a = 1+1.1*n3((q[0]+sd, q[1], 1), 1.); hh, ww = h*max(.25, a)*e+.02, w*(.75+.45*a)*max(.35, e)
        for j in range(m+1):
            v = j/m; z = hh*((1-v)**1.55*.80+.20*(1-v*v))*(1+.12*n3((q[0]*3+sd, q[1]*3+v*2, 4), 1.)); vs.append(p+o*(ww*v-.10*(j == 0))+Vector((0, 0, z-.045*v))); c = min(1, .30+.75*z/max(h, .05)+.25*v); cs.append(tuple(lerp(a_, b_, c)*(1+.10*n3((p.x*2, p.y*2, v*3), 1.)) for a_, b_ in zip(S_, W_))); us.append(uv(PLASTER, tri_wave(i*.09), .1+.8*v))
    F = [(i*(m+1)+j, i*(m+1)+j+1, (i+1)*(m+1)+j+1, (i+1)*(m+1)+j) for i in range(n) for j in range(m)]; g = F[len(F)//2//m*m]; up = (vs[g[1]]-vs[g[0]]).cross(vs[g[2]]-vs[g[0]]).z > 0
    o_ = getattr(mb, 't', None); mb.t = None; mb.add(vs, F if up else [q[::-1] for q in F], us, cs, smooth=True); mb.t = o_


def snow_drape(mb, R, zf, x, y, rx, ry, h, rz=0):
    """Chiazza di neve posata su un tetto: la base segue la quota zf(x, y), cosi' non buca da sotto."""
    n, m = L3(14, 9, 6), L3(4, 2, 1); sd = R.uniform(0, 90); a0 = math.radians(rz); vs, cs, us = [Vector((x, y, zf(x, y)+h))], [(1.0, 1.02, 1.05)], [uv(PLASTER, .5, .5)]
    for j in range(1, m+1):
        for i in range(n): a = 6.283*i/n; t = j/m; k = t*(1+.55*n3((math.cos(a)*1.4, math.sin(a)*1.4, sd), 1.)); u, v = math.cos(a)*rx*k, math.sin(a)*ry*k; X_, Y_ = x+u*math.cos(a0)-v*math.sin(a0), y+u*math.sin(a0)+v*math.cos(a0); vs.append(Vector((X_, Y_, zf(X_, Y_)+h*(1-t**2.4)+.004+.016*(sd % 1)))); cs.append((lerp(1.0, .74, t), lerp(1.02, .84, t), lerp(1.05, 1.0, t))); us.append(uv(PLASTER, .5+.4*t*math.cos(a), .5+.4*t*math.sin(a)))
    with tint(mb, FSNOW): mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs, smooth=True)


# ---- barche
def floe_umiak(R):
    """Barca di pelli da carico, 7 m lungo X, larga 1,7: fondo piatto, bordi svasati, ordinate legate, quattro banchi, remi e carico."""
    mb = MB(); L = 3.4; B = lambda t: .84*max(0, 1-abs(t)**3.4)**.75+.09; k = lambda t: .03+.50*abs(t)**4.6; g = lambda t: .84+.34*abs(t)**2.6; S_ = [(1., 1.), (.94, .62), (.78, .20), (.66, .02), (0, 0)]; N = 13
    f = skin_hull(mb, R, L, B, k, g, S_, 7, N); inn = lambda u, v, d=.035: (lambda p: Vector((p.x*.99, p.y*(1-d*1.3), p.z+d)))(f(u, v))
    W_, W2 = '#8A6844', '#A07C54'
    for i in range(1, N):                                                                            # ordinate: fondo, fianchi, tutto a vista
        u = i/N
        if C.lod == 2 and i % 3: continue
        limb(mb, R, [inn(u, v, .045) for v in (.02, .12, .25, .36, .5, .64, .75, .88, .98)], lambda t: .021, W_, 7, .25, .10, .2, i, W_PAINT[1])
        lashes(mb, R, [(inn(u, v, .05), (1, 0, 0)) for v in (.05, .25, .75, .95)], .038, 3, .008)
    for v in (.13, .27, .39, .61, .73, .87)[::L3(1, 1, 2)]: limb(mb, R, [inn(.03+.94*j/8, v, .02) for j in range(9)], lambda t: .017, W2, 6, .45, .1, .2, v*9, W_PAINT[1])
    for v in (0, 1):                                                                                 # bordo: corrente grosso, la pelle ci gira sopra ed e' stretta con una corda a zigzag
        limb(mb, R, [f(.004+.992*j/12, v)+Vector((0, 0, .015)) for j in range(13)], lambda t: .036, W_, 9, .35, .1, .3, v, W_PAINT[1])
        if C.lod < 2:
            Z = L3(64, 30, 0); cord(mb, [(lambda p, q: p+Vector((0, (1 if v else -1)*.030, .04 if j % 2 else -.10)))(f(.02+.96*j/Z, v), 0) for j in range(Z+1)], .008, '#E0CDA0')
    for sg in (-1, 1):                                                                               # testate: tavola, dritto e due corna di presa
        e = f(.5+sg*.4985, .5); limb(mb, R, [(sg*L*.80, 0, k(.80)+.01), (sg*L*.93, 0, k(.93)), (sg*(L+.015), 0, k(1)+.02), (sg*(L+.05), 0, g(1)*.80), (sg*(L+.09), 0, g(1)+.10)], lambda t: .042, W_, 8, .2, .08, .2, sg, W_PAINT[1])
        for s2 in (-1, 1): limb(mb, R, [(sg*(L-.30), s2*B((L-.30)/L)*.98, g(.91)+.02), (sg*L, s2*.115, g(1)+.05), (sg*(L+.24), s2*.15, g(1)+.15)], lambda t: .034-.010*t, W_, 8, .16, .1, .2, s2, W_PAINT[1])
        with tint(mb, W2): plank(mb, R, (sg*(L-.02), 0, g(1)+.035), (.12, .34, .05), long=1)
        wrap(mb, sg*(L+.05), 0, g(1)-.02, .055, 3)
    for x in (-2.05, -.85, .45, 1.75):                                                               # banchi
        t = x/L; y = B(t)*.90; z = lerp(k(t), g(t), .60)
        with tint(mb, R.choice(('#9A7650', '#8A6A48', '#AC8A60'))): plank(mb, R, (x, 0, z), (.24, y*2, .035), long=1)
        lashes(mb, R, [((x, s_*y*.97, z), (1, 0, 0)) for s_ in (-1, 1)], .040, 4, .009)
    n = L3(4, 4, 2)                                                                                  # pagliolo
    for i in range(n):
        for a, b in ((-2.3, -.15), (-.10, 2.2)):
            with tint(mb, R.choice(('#8A6A48', '#9A7A54', '#7E6040'))): plank(mb, R, ((a+b)/2, lerp(-.38, .38, (i+.5)/n), .115), (b-a, .76/n-.03, .024), long=0)
    for s_, a, b in ((-1, (-2.3, -.52, .92), (1.1, -.98, .96)), (1, (-1.2, .50, .93), (2.2, .98, .97)), (1, (-2.4, .30, .72), (.9, .34, .71))): floe_oar(mb, R, a, b)
    hide_roll(mb, R, (-1.45, .10, .13), .80, .20, HIDES[0], 84); hide_roll(mb, R, (-1.18, -.10, .13), .70, .17, '#9A7A58', 95); goods(mb, R, .13, (('basket', 1.15, .12), ('rope', 1.15, -.34)))
    seal_float(mb, R, (2.35, .02, .44), .17, .50, 80); harpoon(mb, R, (-.2, -.30, .72), (2.55, -.22, .80)); cord(mb, sag((L+.05, 0, g(1)), (L+.95, -.62, .03), .10)+[Vector((L+1.2, -.50, .03)), Vector((L+1.15, -.25, .03)), Vector((L+.95, -.33, .04))], .018)
    if C.lod < 2: [snow_heap(mb, R, x, y, .16, .09, .035, 0, z) for x, y, z in ((-.85, .30, .60), (1.75, -.25, .63))]
    return mb, [((-3.3, -.30, 0), (3.3, .30, .62), 'rot', 0), ((-2.6, -.88, .35), (2.6, -.62, .92), 'rot', 0), ((-2.6, .62, .35), (2.6, .88, .92), 'rot', 0), ((-3.45, -.35, .4), (-2.6, .35, 1.15), 'rot', 0), ((2.6, -.35, .4), (3.45, .35, 1.15), 'rot', 0)]


def kayak_body(mb, R, L=2.4, col=OILSKIN, gear=True):
    """Kayak di pelle lungo X: scafo a spigolo, coperta tesa sulle bagli, pozzetto con cerchio, elastici con arpione e galleggiante."""
    B = lambda t: .275*max(0, 1-abs(t)**2.3)**.9+.012; k = lambda t: .02+.20*abs(t)**3.2; g = lambda t: .235+.14*abs(t)**2.4+(.05*t if t > 0 else 0); N = 14
    f = skin_hull(mb, R, L, B, k, g, [(1., 1.), (.90, .45), (.58, .08), (0, 0)], 5, N, col, False, .14); cx, rx, ry = -.25, .40, .225
    def deck(u, v): t = 2*u-1; y = (2*v-1); r_ = u*N; return Vector((L*t, B(t)*y, g(t)+(.055*max(0, 1-abs(t)**2)+(.05*max(0, 1-((L*t-cx-.35)/.5)**2)))*(1-abs(y)**1.6)-.010*math.sin(math.pi*(r_ % 1))*(1-abs(y))))
    nu, nv = L3(56, 28, 14), L3(10, 6, 3); vs, cs, us, idx = [], [], [], {}; T = [hx(R.choice(col)) for _ in range(6)]
    ins = lambda p: ((p.x-cx)/rx)**2+(p.y/ry)**2 < 1
    for i in range(nu+1):
        for j in range(nv+1):
            p = deck(i/nu, j/nv); hole = ins(p)
            if hole: a = math.atan2(p.y/ry, (p.x-cx)/rx); q = Vector((cx+rx*math.cos(a), ry*math.sin(a), 0)); w = deck((q.x/L+1)/2, min(1, max(0, (q.y/B(q.x/L)+1)/2))); p = w
            idx[i, j] = len(vs); vs.append(p); us.append(uv(PLASTER, tri_wave(i/nu*4), .1+.8*j/nv)); c = T[int(i/nu*4.99)]; q = (1.02+.3*n3((i*.3, j*.5, 3), 1.))*(.72 if j in (0, nv) else 1); cs.append(tuple(z*q for z in c))
    F = [(idx[i, j], idx[i+1, j], idx[i+1, j+1], idx[i, j+1]) for i in range(nu) for j in range(nv) if not all(ins(deck((i+a)/nu, (j+b)/nv)) for a in (0, 1) for b in (0, 1))]; F = [q for q in F if ((vs[q[1]]-vs[q[0]]).cross(vs[q[2]]-vs[q[0]])).length+((vs[q[2]]-vs[q[0]]).cross(vs[q[3]]-vs[q[0]])).length > 1e-6]
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, us, cs, smooth=True); mb.t = o
    m = L3(22, 12, 7); ring = [Vector((cx+rx*1.0*math.cos(6.283*i/m), ry*1.0*math.sin(6.283*i/m), 0)) for i in range(m+1)]
    for p in ring: p.z = deck((p.x/L+1)/2, min(1, max(0, (p.y/B(p.x/L)+1)/2))).z+.03
    with tint(mb, '#3A2C22'): mb.add([p-Vector((0, 0, .03)) for p in ring[:-1]]+[Vector((cx+(p.x-cx)*.85, p.y*.85, .05)) for p in ring[:-1]], [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[tuple(range(m, 2*m))], [uv(PLASTER, .5, .5)]*(2*m), [.5]*m+[.28]*m, smooth=False)
    limb(mb, R, ring, lambda t: .024, '#7E5E3E', 8, .16, .06, .2, 1, W_PAINT[1], tip=False)
    if C.lod < 2: cord(mb, [p+((p-Vector((cx, 0, p.z))).normalized()*.02*(1 if i % 2 else -.3))-Vector((0, 0, .02)) for i, p in enumerate(ring)], .008, '#E4D3AC')
    for sg in (-1, 1): bone(mb, R, [(sg*(L-.10), 0, g(.96)-.02), (sg*(L+.03), 0, g(1)+.0), (sg*(L+.13), 0, g(1)+.035)], (.018, .026, .014))
    for x in (.45, .85, 1.35, -.95, -1.45)[:L3(5, 5, 0)]:                                            # elastici di coperta con bottoni d'osso
        P_ = [deck((x/L+1)/2, v)+Vector((0, 0, .010)) for v in (0, .2, .4, .6, .8, 1)]; cord(mb, P_, .007, '#4A3628')
        if C.lod == 0: [bone(mb, R, [p+Vector((-.012, 0, .006)), p+Vector((.012, 0, .006))], (.011, .011), seg=1) for p in (P_[1], P_[4])]
    if gear: harpoon(mb, R, (-.05+cx+.45, .13, .345), (1.95, .06, .375)); seal_float(mb, R, (-1.15, 0, .43), .125, .42, 4); floe_oar(mb, R, (-.35, -.18, .335), (1.40, -.20, .37), .50, .062); floe_oar(mb, R, (.35, -.19, .36), (-1.40, -.17, .365), .50, .062)


def floe_kayak(R):
    """Kayak di pelle, 5 m, appoggiato su due mucchi di neve: arpione, galleggiante e pagaia legati in coperta."""
    mb = MB(); kayak_body(mb, R); snow_strip(mb, R, lambda t: Vector((lerp(-1.7, 1.7, t), .20*(1 if int(t*8) % 2 else -1), -.045)), 8, (.12, .20), .10)
    return mb, [((-1.7, -.26, 0), (1.7, .26, .36), 'rot', 0), ((-2.4, -.10, .08), (2.4, .10, .42), 'rot', 0)]


# ---- pontile
def jetty(kind):
    def go(R):
        """Pontile di tronchi e osso, passo 3 m lungo Y, largo 2,2. Piano a quota 0, mare a -1,2. end = testata con scala e pianale basso per le barche."""
        mb = MB(); X, Y = 1.1, 1.5; e = kind == 'end'; planks_y(mb, R, -X, X, -Y, Y, 0, () if e else (.62,), .08, .25)
        with tint(mb, FWOOD):
            for x in (-.86, 0, .86): log(mb, R, (x, -Y-(.12 if e else 0), -.19), (x, Y, -.19), .105, .10, wob=.12, ends=(1 if e else 0, 0))
        ys = (-1.12, 1.12) if e else (-.75, .75)
        for i, y in enumerate(ys):
            with tint(mb, FWOOD): log(mb, R, (-1.42, y+.13, -.37), (1.42, y+.13, -.37), .10, wob=.14); (log(mb, R, (-1.10, y+.03, -1.75), (1.05, y+.03, -.50), .055, wob=.14), log(mb, R, (1.10, y-.10, -1.75), (-1.05, y-.10, -.50), .055, wob=.14)) if C.lod < 2 else None
            for sg in (-1, 1):
                with tint(mb, ('#6E5038', '#7A5A40', '#62483A')[(i+sg) % 3]): log(mb, R, (sg*1.30, y, -2.7), (sg*1.22, y, R.uniform(.92, 1.08)), .135, .115, wob=.18)
                wrap(mb, sg*1.23, y, -.30, .145, 4); wrap(mb, sg*1.22, y, .82, .132, 3); snow_heap(mb, R, sg*1.22, y, .125, .12, .10, 0, .98) if C.lod < 2 else None
                if C.lod < 2:                                                                        # colletto di ghiaccio al pelo dell'acqua
                    ice_slab(mb, R, sg*1.29, y, .30, .27, -1.10, .28, R.uniform(0, 90), 0, False); [ice_spike(mb, R, (sg*1.29+.16*math.cos(a), y+.16*math.sin(a), -1.12), R.uniform(.12, .34), .055, (-.15*math.cos(a), -.15*math.sin(a)), 4) for a in (R.uniform(0, 6.28) for _ in range(L3(5, 2, 0)))]
            [icicles(mb, R, a, b, y+.13, -.45, 5) for a, b in ((-1.0, -.2), (.2, 1.0))]
        icicles(mb, R, -.95, .95, -Y if e else .1, -.26, 7)
        for sg in (-1, 1):                                                                           # corda ai due lati: nel mezzo del modulo prosegue nel vicino
            for h, s_ in ((.86, .12), (.46, .09)):
                if e: cord(mb, sag((sg*1.22, ys[0], h), (sg*1.22, ys[1], h), s_*1.5), .024); cord(mb, sag((sg*1.22, 1.12, h), (sg*1.22, 1.88, h), s_*.5, 0, .5), .024)
                else: cord(mb, sag((sg*1.22, -.75, h), (sg*1.22, .75, h), s_), .024); [cord(mb, sag((sg*1.22, q*.75, h), (sg*1.22, q*(2.25), h), s_, 0, .5), .024) for q in (-1, 1)] 
        if not e:
            bone(mb, R, [(-1.36, -.75, -.50), (-1.60, -.72, .25), (-1.50, -.70, 1.05), (-1.12, -.70, 1.62), (-.80, -.70, 1.80)], (.085, .085, .075, .055, .025)); wrap(mb, -1.40, -.75, .86, .16, 3); lantern(mb, R, -.86, -.70, 1.56)
            goods(mb, R, 0, (('rope', .82, 1.12),))
            boxes = [((-X, -Y, -.30), (X, Y, 0), 'rot', 0)]+[((sg*1.22-.13, y-.13, -2.5), (sg*1.22+.13, y+.13, 1.0), 'rot', 0) for sg in (-1, 1) for y in ys]+[((sg*1.22-.05, -Y, 0), (sg*1.22+.05, Y, .9), 'rot', 0) for sg in (-1, 1)]
        else:
            for sg in (-1, 1): bone(mb, R, [(sg*.98, -1.50, -.70), (sg*1.16, -1.62, .10), (sg*1.10, -1.60, 1.10), (sg*.66, -1.56, 1.95), (sg*.08, -1.54, 2.32)], (.11, .115, .10, .075, .045)); wrap(mb, sg*1.13, -1.60, -.15, .14, 4)
            wrap(mb, 0, -1.54, 2.30, .075, 5); lantern(mb, R, 0, -1.54, 2.08); [(cord(mb, [Vector((x, -1.555, 2.30-.62*abs(x))), Vector((x, -1.555, 1.90-.03*i))], .007), bone(mb, R, [(x, -1.555, 1.91-.03*i), (x+.012, -1.555, 1.83-.03*i), (x, -1.555, 1.74-.03*i)], (.010, .021, .006), seg=2)) for i, x in enumerate((-.50, -.36, -.22, .24, .38, .52))] if C.lod == 0 else None
            Zp = -.80                                                                                # pianale basso, 0,40 sull'acqua
            with put(mb, 0, -3.15, 0): planks_y(mb, R, -1.0, 1.0, -.55, .55, Zp, (), .07, .22)
            with tint(mb, FWOOD): [log(mb, R, (sg*.80, -3.76, Zp-.17), (sg*.80, -1.35, Zp-.17), .095, wob=.12) for sg in (-1, 1)]; [log(mb, R, (sg*.98, -3.6, -2.6), (sg*.96, -3.6, Zp+.52), .115, .10, wob=.16) for sg in (-1, 1)]
            [wrap(mb, sg*.97, -3.6, Zp-.12, .125, 4) or wrap(mb, sg*.96, -3.6, Zp+.36, .112, 4, '#B9A27C') for sg in (-1, 1)]; [snow_heap(mb, R, sg*.96, -3.6, .11, .11, .08, 0, Zp+.50) for sg in (-1, 1)] if C.lod < 2 else None
            for q in range(3):                                                                       # tre gradini larghi fra i due piani
                with tint(mb, R.choice(('#8A6A4C', '#9A7A58', '#7C5E44'))): plank(mb, R, (0, -1.70-.30*q, -.20-.20*q-.035), (1.55, .32, .07), long=0)
            with tint(mb, FWOOD): [plank(mb, R, (sg*.755, -2.02, -.47), (.07, 1.36, .18), Matrix.Rotation(math.radians(35), 4, 'X'), long=1) for sg in (-1, 1)]
            [ice_slab(mb, R, sg*.98, -3.6, .26, .24, -1.10, .28, 30, 0, False) for sg in (-1, 1)] if C.lod < 2 else None; icicles(mb, R, -.8, .8, -3.7, Zp-.10, 7)
            cord(mb, sag((.96, -3.6, Zp+.36), (1.75, -3.95, -1.16), .10), .020); goods(mb, R, 0, (('crate', -.72, .35), ('basket', -.70, .95), ('rope', .70, .75)))
            boxes = [((-X, -Y, -.30), (X, Y, 0), 'rot', 0), ((-1.0, -3.72, Zp-.25), (1.0, -2.5, Zp), 'rot', 0), ((-.80, -2.66, Zp-.1), (.80, -1.5, 0), 'rot', 0, Zp, 0.)]+[((sg*1.22-.13, y-.13, -2.5), (sg*1.22+.13, y+.13, 1.0), 'rot', 0) for sg in (-1, 1) for y in ys]+[((sg*1.17-.10, -1.72, -.7), (sg*1.17+.10, Y, 1.0), 'rot', 0) for sg in (-1, 1)]+[((sg*.96-.11, -3.72, -2.5), (sg*.96+.11, -3.48, Zp+.5), 'rot', 0) for sg in (-1, 1)]
        snow_strip(mb, R, lambda t: Vector(((-1 if int(t*20) % 2 else 1)*R.uniform(.80, .98), lerp(-Y+.12, Y-.12, t), -.012)), 10, (.09, .17), .05); snow_strip(mb, R, lambda t: Vector((R.uniform(-.6, .6), lerp(-Y+.2, Y-.2, t), -.02)), 5, (.10, .22), .028)
        return mb, boxes
    return go


def jetty_ramp(R):
    """Rampa del pontile, 3 m lungo Y e larga 2,2: dal piano (quota 0, lato +Y) scende di 0,5 m verso -Y. Listelli contro lo scivolo, nessun gradino."""
    mb = MB(); Y = 1.5; a = math.atan2(.5, 3.0); rot = Matrix.Rotation(a, 4, 'X'); zz = lambda y: (y-Y)/3.0*.5
    n = L3(12, 9, 5)
    for i in range(n):
        y = lerp(-Y, Y, (i+.5)/n)
        with tint(mb, R.choice((BOAT, '#A08A6E', '#86755F', '#9C9484'))): plank(mb, R, (R.uniform(-.03, .03), y, zz(y)-.04), (2.2+R.uniform(-.06, .08), 3.0/n-.02, .08), rot)
        if i % 2 and C.lod < 2:
            with tint(mb, FWOOD): plank(mb, R, (0, y, zz(y)+.012), (1.9, .06, .035), rot)
    with tint(mb, FWOOD):
        for x in (-.86, 0, .86): log(mb, R, (x, -Y-.05, zz(-Y)-.17), (x, Y, -.19), .10, wob=.12, ends=(1, 0))
        for sg in (-1, 1): [log(mb, R, (sg*1.26, y, zz(y)-.9), (sg*1.20, y, zz(y)+.98), .105, .09, wob=.17) for y in (-1.2, .6)]
    for sg in (-1, 1):
        [wrap(mb, sg*1.21, y, zz(y)+z, .115, 3) for y in (-1.2, .6) for z in (-.16, .80)]
        for h, s_ in ((.86, .10), (.46, .08)): cord(mb, sag((sg*1.22, -1.2, zz(-1.2)+h), (sg*1.22, .6, zz(.6)+h), s_), .024); cord(mb, [Vector((sg*1.22, .6, zz(.6)+h)), Vector((sg*1.22, 1.05, (zz(.6))/2+h-.05)), Vector((sg*1.22, 1.5, h-s_*(.9 if h > .5 else 1.)))], .024)
    icicles(mb, R, -.9, .9, .2, -.42, 5)
    snow_strip(mb, R, lambda t: (lambda y: Vector(((-1 if int(t*20) % 2 else 1)*R.uniform(.82, .98), y, zz(y)-.012)))(lerp(-Y+.1, Y-.1, t)), 9, (.09, .17), .05)
    return mb, [((-1.1, -Y, -.85), (1.1, Y, 0), 'rot', 0, -.5, 0.)]+[((sg*1.22-.06, -Y+.1, -.6), (sg*1.22+.06, Y, .4), 'rot', 0, .42, .9) for sg in (-1, 1)]


# ---- rimesse e botteghe
def floe_hull_shed(R):
    """Rimessa sotto uno scafo rovesciato, 4 x 8 m, alta 3,3: muretti di sassi e zolle, pali, portale di mandibole di balena, dentro un kayak in riparazione. Si entra dal fronte."""
    mb = MB(); L = 4.6; B = lambda t: 2.05*max(0, 1-abs(t)**2.8)**.62+.05; k = lambda t: .05+.95*abs(t)**3.6; g = lambda t: 1.95+.50*abs(t)**2.4; cut = -3.55; WH = 1.12; H = WH+1.95
    cols = ('#6E5E50', '#7C6A58', '#5E5248', '#86725C', '#665648', '#8A7A66'); sh = .45                                         # lo scafo e' arretrato: la prua sta dietro
    fa = len(mb.f)
    with put(mb, 0, sh-.05, H, 90, 180):
        f = tar_hull(mb, R, L, B, k, g, 9, lambda x, y, z: x < cut, FWOOD, False, cols, .8); inn = lambda u, v, d=.10: (lambda p, q: p+(q-p).normalized()*d)(f(u, v), Vector((L*(2*u-1), 0, g(2*u-1)+.3))); uc = (cut/L+1)/2
        ok = [i for i in range(fa, len(mb.f)) if min(mb.v[q].y for q in mb.f[i]) > cut+sh-.22]; [L_.__setitem__(slice(fa, None), [L_[i] for i in ok]) for L_ in (mb.f, mb.uv, mb.m, mb.sm)]   # bordo e chiglia finiscono dove lo scafo e' segato
        used = sorted({q for f_ in mb.f for q in f_}); mp = {q: i for i, q in enumerate(used)}; mb.f[:] = [[mp[q] for q in f_] for f_ in mb.f]; [L_.__setitem__(slice(None), [L_[q] for q in used]) for L_ in (mb.v, mb.c)]
        n, nv = L3(24, 12, 7), L3(12, 8, 6)                                                          # il rovescio del fasciame, visto da sotto
        for i in range(n):
            for j in range(nv):
                a, b = lerp(uc, .985, i/n), lerp(uc, .985, (i+1)/n); P_ = [inn(a, j/nv, .125), inn(b, j/nv, .125), inn(b, (j+1)/nv, .125), inn(a, (j+1)/nv, .125)]; c = .72+.10*(j % 2)+.12*n3((i*.4, j*2.1, 1), 1.); mb.add(P_, [(0, 1, 2, 3)], [uv(W_PAINT[2], tri_wave(i*.25), .1), uv(W_PAINT[2], tri_wave(i*.25+.25), .1), uv(W_PAINT[2], tri_wave(i*.25+.25), .9), uv(W_PAINT[2], tri_wave(i*.25), .9)], [tuple(c*z for z in hx('#8A7258'))]*4, smooth=False)
        for i in range(L3(10, 7, 4)):
            u = lerp(uc+.02, .95, i/(L3(10, 7, 4)-1)); limb(mb, R, [inn(u, v, .17) for v in (.0, .12, .28, .5, .72, .88, 1.)], lambda t: .070, '#8E7354', 8, .28, .08, .2, i, W_PAINT[1])
        with tint(mb, '#7E654A'): plank(mb, R, (.45, 0, .26), (L*1.55, .20, .13), long=0)
        [log(mb, R, inn(u, .5, .02)-Vector((0, 0, .17)), inn(u2, .5, .02)-Vector((0, 0, .17)), .10, wob=.1, seg=1, ends=(1, 1)) for u, u2 in ((uc-.01, .35), (.35, .62), (.62, .9))]
    hullw = lambda y: B((y-sh+.05)/L)                                                                # mezza larghezza dello scafo alla quota y del mondo
    y0 = cut+sh; y1 = L+sh-.7
    for sg in (-1, 1):                                                                               # muretti che seguono il bordo
        for r_ in range(L3(3, 3, 2)):
            q = L3(15, 12, 7)
            for i in range(q):
                y = lerp(y0+.1, y1, (i+.5*(r_ % 2)+R.uniform(-.12, .12))/q); w = hullw(y)-.02-.03*r_; s_ = R.uniform(.44, .55)
                with tint(mb, R.choice(FROCK+('#8A7E70',))), put(mb, sg*w, y, r_*.35, 90): boulder(mb, R, (0, 0, .06), (s_*1.35, s_*.95, s_*.86), rough=.11)
        with tint(mb, FWOOD):
            Y_ = [lerp(y0+.05, y1, i/6) for i in range(7)]; [log(mb, R, (sg*(hullw(a)-.12), a, WH+.0), (sg*(hullw(b)-.12), b, WH+.0), .10, .10, wob=.12, seg=1) for a, b in zip(Y_, Y_[1:])]
            [log(mb, R, (sg*(hullw(y)-.34), y, -.1), (sg*(hullw(y)-.24), y, WH-.05), .085, wob=.14) for y in Y_[1:6:L3(1, 1, 2)]]
        with tint(mb, '#4E453E'): sheet(mb, lambda u, v: (lambda y: Vector((sg*(hullw(y)-.10), y, lerp(-.1, WH+.12, v))))(lerp(y0+.1, y1, u)), L3(16, 9, 5), 1, PLASTER, .5, None, flip=sg > 0); sheet(mb, lambda u, v: (lambda y: Vector((sg*(hullw(y)+.02), y, lerp(-.1, WH+.12, v))))(lerp(y0+.1, y1, u)), L3(16, 9, 5), 1, PLASTER, .4, None, flip=sg < 0)
        for _ in range(L3(30, 12, 3)):                                                               # zolle secche infilate fra sassi e scafo
            y = R.uniform(y0+.2, y1); cushion(mb, R, Vector((sg*(hullw(y)+R.uniform(.0, .10)), y, R.uniform(.94, 1.0))), R.uniform(.09, .15)*L3(1, 1.4, 2.2), R.choice(('#5C6238', '#6A6A40', '#77683E', '#4E5632')))
        snow_bank(mb, R, lambda t: (lambda y: (Vector((sg*(hullw(y)+.12), y, 0)), Vector((sg, 0, 0))))(lerp(y0+.1, y1+.2, t)), .85, .46, 40)
    for i in range(L3(11, 8, 4)): a = math.pi*(.12+.76*i/(L3(11, 8, 4)-1)); p = (hullw(y1)*1.02*math.cos(a), y1-.05+.65*math.sin(a)); f_rocks(mb, R, [p], (.40, .52), .3)   # fondo chiuso
    tb = (y1-sh+.05)/L; bz = lambda x: H-g(tb)+(g(tb)-k(tb))*(1-min(.98, abs(x)/B(tb))**(2/.75))**.425-.02
    with tint(mb, '#6A5848'): [plank(mb, R, (x, y1-.10, bz(x)/2-.05), (2*hullw(y1)/L3(12, 8, 4), .06, bz(x)+.05), long=2) for x in [lerp(-hullw(y1)+.05, hullw(y1)-.05, (i+.5)/L3(12, 8, 4)) for i in range(L3(12, 8, 4))]]
    for sg in (-1, 1):                                                                               # portale: due mandibole di balena
        bone(mb, R, [(sg*2.22, y0-.12, -.25), (sg*2.34, y0-.16, .75), (sg*2.12, y0-.16, 1.85), (sg*1.36, y0-.14, 2.78), (sg*.16, y0-.12, 3.26)], (.20, .19, .165, .135, .085)); wrap(mb, sg*2.26, y0-.15, 1.12, .20, 5); f_rocks(mb, R, [(sg*(2.24+dx), y0-.15+dy) for dx, dy in ((-.30, -.05), (.02, -.32), (.32, -.05), (.1, .25))], (.22, .32), .6)
    wrap(mb, 0, y0-.12, 3.24, .13, 6)
    cord(mb, [Vector((x, y0-.16, 3.03-.40*abs(x)-.04*math.sin(abs(x)*2.4))) for x in (-1.52, -1.2, -.9, -.6, -.3, 0, .3, .6, .9, 1.2, 1.52)], .017)
    for i in range(L3(7, 5, 2)): a = i-3; x = a*.30; z = 3.02-.13*abs(a); cord(mb, [Vector((x, y0-.16, z)), Vector((x, y0-.17, z-.22-.03*(i % 3)))], .010); bone(mb, R, [(x, y0-.17, z-.22-.03*(i % 3)), (x+.02, y0-.17, z-.34-.03*(i % 3)), (x, y0-.17, z-.46-.03*(i % 3))], (.018, .028, .008), seg=2)
    two_faced(mb, lambda u, v: Vector((-2.05+.95*u*(1-.35*math.sin(math.pi*v*.9)), y0+.06+.07*math.sin(u*15)*(.4+.6*v), lerp(2.52+.20*u, .10+.10*math.sin(u*8), v))), L3(16, 8, 3), L3(8, 4, 2), HIDES[2], lambda u, v: (1.0+.22*math.sin(u*15+1.2))*(1-.25*v))   # pelle scostata: di notte chiude il fronte
    cord(mb, [Vector((-2.10, y0+.02, 1.24)), Vector((-1.75, y0-.06, 1.18)), Vector((-1.50, y0+.0, 1.20)), Vector((-1.75, y0+.15, 1.22))], .022)
    # dentro
    with put(mb, -.30, .75, .80, 82): kayak_body(mb, R, 2.4, ('#D2B384', '#C6A472', '#E0C79C'), False)
    for y in (-.45, 2.05):
        with put(mb, -.25, y, 0), tint(mb, '#8A6A4A'): [log(mb, R, (sg*.42, q*.24, 0), (sg*.05, q*.02, .84), .045, wob=.1, seg=1) for sg in (-1, 1) for q in (-1, 1)]; log(mb, R, (-.34, 0, .78), (.34, 0, .78), .04, wob=.1, seg=1)
    with tint(mb, '#8A6A4A'): [log(mb, R, (1.46, y, .0), (1.46, y, 1.32), .05, wob=.1, seg=1) for y in (-1.6, .0, 1.6)]; [plank(mb, R, (1.36, 0, z), (.34, 3.5, .05), long=1) for z in (.52, 1.02)]
    goods(mb, R, .55, (('basket', 1.36, -1.2), ('pot', 1.36, -.55), ('rope', 1.36, .35))); goods(mb, R, 1.05, (('rope', 1.36, -.9), ('pot', 1.36, 1.0))); hide_roll(mb, R, (1.36, .95, .55), .75, .15, '#9A7A58', 90); seal_float(mb, R, (1.36, .1, 1.21), .14, .46, 88); goods(mb, R, 0, (('barrel', -1.45, 2.4), ('barrel', -1.32, -2.35), ('crate', -.75, 3.1), ('trap', .95, 2.7)))
    for i in range(L3(4, 3, 2)): harpoon(mb, R, (-1.62, -1.3+.28*i, .05), (-1.25, -1.24+.28*i, 2.30-.10*i))
    lantern(mb, R, .35, -1.9, 2.35); lantern(mb, R, .25, 1.9, 2.30); mound(mb, R, -.2, .7, 1.1, 2.0, .035, '#C8A876')
    for _ in range(L3(34, 10, 0)): lam(mb, Vector((R.uniform(-1.2, .8), R.uniform(-1.6, 2.6), .045)), Vector((R.gauss(0, 1), R.gauss(0, 1), .3)), R.uniform(.05, .11), .014, hx(R.choice(('#D9BE8C', '#C6A46E'))), 1.)   # trucioli
    def zf(x, y): t = max(-.99, min(.99, (y-sh+.05)/L)); q = min(.97, abs(x)/(B(t)+.10)); return H-g(t)+(g(t)-k(t)+.12)*(1-q**(2/.75))**.425+.005   # neve sullo scafo, a lingue dove regge
    for i in range(L3(30, 18, 8)): y = lerp(y0+.35, y1-.1, (i+R.random())/L3(30, 18, 8)); x = R.gauss(0, .38)*hullw(y)*.9; x = max(-.72*hullw(y), min(.72*hullw(y), x)); snow_drape(mb, R, zf, x, y, R.uniform(.26, .52)*L3(1, 1.2, 1.5), R.uniform(.30, .62)*L3(1, 1.2, 1.5), .10, R.uniform(-25, 25))
    a_ = [((-2.55, y0, -.1), (-1.80, 2.6, 2.2)), ((1.80, y0, -.1), (2.55, 2.6, 2.2)), ((-1.95, 2.5, -.1), (-1.20, y1, 2.0)), ((1.20, 2.5, -.1), (1.95, y1, 2.0)), ((-1.5, y1-.25, -.1), (1.5, y1+.55, 1.9)), ((1.18, -1.75, 0), (1.80, 1.75, 1.3)), ((-.62, -1.45, 0), (.12, 2.95, 1.1)), ((-1.9, y0, 2.5), (1.9, y1, 3.05))]
    return mb, [(*q, 'rot', 0) for q in a_]


def sled_frame(mb, R, done=True):
    """Telaio di slitta in costruzione: pattini curvi e traverse, senza carico."""
    for sg in (-1, 1):
        y = sg*.40; limb(mb, R, [(-1.35, y, .30), (-1.12, y, .06), (-.5, y, .035), (.6, y, .035), (1.15, y, .08), (1.42, y, .34), (1.34, y*.96, .60)], lambda t: .042, '#C09A6C', 9, .14, .08, .2, sg, W_PAINT[1])
        with tint(mb, '#B08A5C'): log(mb, R, (-1.25, y*.92, .40), (1.32, y*.92, .44), .036, wob=.1); [log(mb, R, (x, y, .04), (x, y*.92, .42), .028, wob=.1, seg=1) for x in (-.95, -.3, .3, .9)]
    for x in ((-.95, -.62, -.3, .0, .3, .6) if done else (-.95, .3, .9)):
        with tint(mb, R.choice(('#C09A6C', '#CFAE80', '#A9835A'))): plank(mb, R, (x, 0, .47), (.13, .90, .03), long=1)
    lashes(mb, R, [((x, s_*.37, .43), (1, 0, 0)) for x in (-.95, -.3, .3, .9) for s_ in (-1, 1)], .052, 4, .010)


def floe_sled_shop(R):
    """Bottega delle slitte, 5 x 4 m: tettoia di pelli su pali storti, fondo di tavole recuperate, slitta sui cavalletti, pattini appesi, banco e pezzi d'osso. Aperta su tre lati."""
    mb = MB(); X, Y = 2.3, 1.75; zf, zb = 2.55, 1.95
    P_ = [(-X, -Y, zf+.10), (0, -Y-.06, zf+.22), (X, -Y, zf+.02), (-X, Y, zb+.05), (0, Y+.04, zb+.12), (X, Y, zb)]
    with tint(mb, FWOOD):
        for x, y, z in P_: log(mb, R, (x*1.03, y*1.03, -.3), (x, y, z+.16), .100, .085, wob=.18)
        log(mb, R, (-X-.42, -Y-.02, zf+.10), (X+.42, -Y+.02, zf+.10), .085, wob=.14); log(mb, R, (-X-.35, Y, zb+.06), (X+.35, Y, zb+.02), .08, wob=.14); [log(mb, R, (x, -Y-.45, zf+.28-.02*abs(x)), (x*.98, Y+.36, zb+.10), .058, wob=.14) for x in (-1.75, -.85, .1, .95, 1.80)]
        log(mb, R, (-X, -Y*.98, 1.0), (-X, Y*.98, 1.02), .055, wob=.14)
    [wrap(mb, x, y, z+.02, .115, 4) for x, y, z in P_]
    zr = lambda v: lerp(zf+.36, zb+.17, v); K = 5                                                    # tetto: teli di pelle che cedono fra un palo e l'altro
    roof = lambda u, v: Vector((lerp(-X-.42, X+.40, u)+.05*n3((u*3, v*9, 2), 1.), lerp(-Y-.50, Y+.40, v)+.06*n3((u*9, v*3, 5), 1.), zr(v)-.085*abs(math.sin(math.pi*u*K))*(.5+.5*math.sin(math.pi*v))+.03*n3((u*6, v*5, 1), 1.)))
    pc = [hx(R.choice(HIDES+('#9A7A58',))) for _ in range(12)]; o = getattr(mb, 't', None); mb.t = None
    for fl, q in ((False, 1.), (True, .62)): sheet(mb, lambda u, v: roof(u, v)-Vector((0, 0, .02*fl)), L3(30, 15, 6), L3(16, 8, 3), PLASTER, lambda u, v: tuple(z*q*(1.02+.25*n3((u*12, v*9, 3), 1.))*(.62 if abs((v*2+.5) % 1-.5) < .03 or abs((u*6+.5) % 1-.5) < .03 else 1) for z in pc[min(11, int(u*6))+0 if v < .5 else min(11, 6+int(u*5.99))]), lambda u, v: (tri_wave(u*4), tri_wave(v*2)), flip=fl)
    mb.t = o
    if C.lod == 0:                                                                                   # cuciture dei teli
        for i in range(1, 6):
            for j in range(20): a, b = roof(i/6-.006, (j+.3)/20), roof(i/6+.006, (j+.7)/20); cord(mb, [a+Vector((0, 0, .012)), b+Vector((0, 0, .012))], .007, '#D9C49A')
    fringe(mb, R, lambda t: (roof(t, .0), Vector((0, -1, 0))), 22, .30, .26); fringe(mb, R, lambda t: (roof(0, t), Vector((-1, 0, 0))), 14, .30, .30); fringe(mb, R, lambda t: (roof(1, t), Vector((1, 0, 0))), 14, .30, .30)
    rz_ = lambda x, y: roof(max(0, min(1, (x+X+.42)/(2*X+.82))), max(0, min(1, (y+Y+.50)/(2*Y+.90)))).z+.012
    for _ in range(L3(22, 13, 6)): u, v = R.uniform(.10, .90), R.uniform(.08, .92); p = roof(u, v); snow_drape(mb, R, rz_, p.x, p.y, R.uniform(.34, .62)*L3(1, 1.2, 1.5), R.uniform(.24, .44)*L3(1, 1.2, 1.5), .12, R.uniform(-30, 30))
    icicles(mb, R, -X, X, -Y-.44, zf+.20, 9)
    n = L3(17, 11, 6)                                                                                # fondo di tavole di scafo dipinte e consumate
    for i in range(n):
        x = lerp(-X, X, (i+.5)/n); h = R.uniform(1.62, 1.95); c = ('#6E5E50', '#4F6E7C', '#86725C', '#7A5A40', '#8C5A42', '#5E5248')[(i*5+i//3) % 6]
        with tint(mb, c): plank(mb, R, (x, Y-.10, h/2-.06), (2*X/n-R.uniform(.01, .04), .045, h), Matrix.Rotation(R.gauss(0, .014), 4, 'Y'), long=2)
    with tint(mb, FWOOD): [log(mb, R, (-X, Y-.17, z), (X, Y-.17, z+.03), .045, wob=.12) for z in (.42, 1.45)]
    two_faced(mb, lambda u, v: Vector((X+.02+.05*math.sin(v*5+u*3), lerp(-.25, Y-.02, u), lerp(1.98-.10*math.sin(math.pi*u), .22+.10*math.sin(u*9), v))), L3(10, 5, 2), L3(8, 4, 2), HIDES[1], lambda u, v: 1.-.22*v+.18*n3((u*5, v*5, 7), 1.))   # telo sul fianco del vento
    [cord(mb, [Vector((X+.02, y, z)), Vector((X+.10, y+s_*.12, z+.03)), Vector((X-.02, y+s_*.20, z))], .012) for y, z, s_ in ((-.25, 1.8, -1), (-.25, .4, -1), (Y-.05, 1.8, 1))]
    # slitta in lavorazione su due cavalletti
    with put(mb, -.45, -.35, .56, 8): sled_frame(mb, R)
    for x in (-1.15, .30):
        with put(mb, x, -.42+.10*(x > 0), 0, 8), tint(mb, '#8A6A4A'): log(mb, R, (0, -.62, .56), (0, .62, .56), .055, wob=.1, seg=1); [log(mb, R, (sx*.22, sg*.50, 0), (sx*.02, sg*.40, .54), .038, wob=.1, seg=1) for sg in (-1, 1) for sx in (-1, 1)]
    with put(mb, 0, 1.18, 0):                                                                        # banco con gli attrezzi
        with tint(mb, '#9A7650'): plank(mb, R, (.10, .06, .80), (2.9, .30, .07), long=0); plank(mb, R, (.10, -.22, .80), (2.9, .24, .07), long=0)
        with tint(mb, FWOOD): [log(mb, R, (x, y, 0), (x, y*.9, .78), .055, wob=.12, seg=1) for x in (-1.2, 1.4) for y in (-.24, .20)]; log(mb, R, (-1.2, 0, .25), (1.4, 0, .27), .04, wob=.12)
        with tint(mb, '#9A7650'), put(mb, -.70, -.08, .84, 24): log(mb, R, (0, 0, .015), (.26, 0, .015), .017, wob=.05, seg=1); plank(mb, R, (.32, 0, .03), (.09, .055, .055), long=0)
        with put(mb, .15, -.05, .84, -14): rod(mb, R, (.16, 0, .012), (.44, 0, .012), .010); 
        with tint(mb, '#7A5236'), put(mb, .15, -.05, .84, -14): log(mb, R, (0, 0, .018), (.17, 0, .018), .018, wob=.05, seg=1)
        for i in range(L3(5, 4, 2)): x = .62+.13*i; bone(mb, R, [(x, -.20, .855), (x+.03, .02, .862), (x+.01, .22, .855)], (.022, .015, .024), seg=2)
        goods(mb, R, .84, (('rope', -1.10, .04), ('pot', 1.40, .02))); [cushion(mb, R, Vector((x, y, .84)), .05, '#D9BE8C') for x, y in ((-.35, .1), (-.22, -.15), (.5, .12))]
    for i, x in enumerate((-1.95, -1.55, -1.15)[:L3(3, 3, 2)]):                                        # pattini finiti appesi al fondo
        limb(mb, R, [(x, Y-.24, .62), (x+.02, Y-.25, 1.0), (x, Y-.25, 1.45), (x+.06, Y-.27, 1.78), (x+.24, Y-.28, 1.90)], lambda t: .038, ('#C09A6C', '#B0885A', '#CFAE80')[i], 8, .14, .08, .2, i, W_PAINT[1])
    antler(mb, R, (1.55, Y-.22, 1.32), 1, .62); antler(mb, R, (1.45, Y-.22, 1.32), -1, .62)
    with tint(mb, FWOOD):
        for x, z in ((0, 0), (.15, 0), (.30, 0), (.45, 0), (.08, .13), (.23, .13), (.38, .13), (.15, .26), (.30, .26)): log(mb, R, (1.55+x, -1.35+R.uniform(-.1, .1), z+.08), (1.55+x, .15+R.uniform(-.12, .12), z+.08), .068, .060, wob=.14)
    lantern(mb, R, .55, -1.55, 2.22); lantern(mb, R, -1.75, 1.20, 1.80); mound(mb, R, -.4, -.3, 1.35, .85, .045, '#CDAE7C'); goods(mb, R, 0, (('barrel', -1.98, -1.05), ('basket', -1.95, .55)))
    for _ in range(L3(44, 12, 0)): lam(mb, Vector((R.gauss(-.4, .8), R.gauss(-.35, .55), .055)), Vector((R.gauss(0, 1), R.gauss(0, 1), .3)), R.uniform(.05, .12), .014, hx(R.choice(('#DDC394', '#C9A872'))), 1.)
    f_rocks(mb, R, [(x*1.03+dx, y*1.03+dy) for x, y, _ in P_ for dx, dy in ((-.20, .02), (.17, -.10))], (.18, .28), .5); snow_bank(mb, R, lambda t: (Vector((lerp(-X-.35, X+.35, t), Y+.0, 0)), Vector((0, 1, 0))), .95, .62, 34); snow_bank(mb, R, lambda t: (Vector((X+.12, lerp(-.5, Y+.2, t), 0)), Vector((1, 0, 0))), .70, .42, 20); [dead_grass(mb, R, x, y) for x, y in ((-2.6, -1.9), (2.65, -1.5))]
    b_ = [((-X, Y-.22, -.1), (X, Y+.05, 1.95)), ((X-.06, -.25, -.1), (X+.10, Y, 1.95)), ((-1.30, .90, 0), (1.55, 1.55, .85)), ((-1.75, -.85, 0), (.95, .15, 1.05)), ((1.48, -1.45, 0), (2.08, .25, .42)), ((-X-.4, -Y-.4, 2.45), (X+.4, 0, 2.95)), ((-X-.4, 0, 2.1), (X+.4, Y+.4, 2.65))]+[((x-.12, y-.12, -.1), (x+.12, y+.12, z)) for x, y, z in P_]
    return mb, [(*q, 'rot', 0) for q in b_]


def ice_block(mb, R, c, ax, ay, az, w, d, h, k=1.):
    """Blocco di neve ghiacciata tagliato a mano: faccia fuori smussata, lato in ombra azzurro. ax = larghezza, ay = verso l'esterno, az = in su."""
    b = L3(.045, .03, 0); q = lambda x, y, z: c+ax*x*w/2+ay*y*d/2+az*z*h/2+(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))*.009 if C.lod < 2 else Vector((0, 0, 0)))
    B_ = [q(x, -1, z) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M_ = [q(x*(1-.0), .45, z) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bx, bz = 1-2.4*b/w, 1-2.4*b/h; F_ = [q(x*bx, 1, z*bz) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    T = hx('#E6F0FA'); S_ = hx('#7FB2D6'); I = hx(R.choice(('#D2E6F6', '#DCEAF6', '#C2DDF2', '#EAF2FA'))); o = getattr(mb, 't', None); mb.t = None; vs = B_+M_+F_; r = uv
    out = (F_[1]-F_[0]).cross(F_[2]-F_[0]).dot(ay) > 0; fx = lambda g: g if out else g[::-1]; U = [uv(PLASTER, *p) for p in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))]
    mb.add(F_, [fx((0, 1, 2, 3))], U, [tuple(z*k*e for z in I) for e in (.90, .90, 1.06, 1.06)], smooth=False)
    for i in range(4):
        j = (i+1) % 4; c1 = T if i == 2 else S_ if i == 0 else tuple((a+b_)/2 for a, b_ in zip(T, S_)); mb.add([M_[i], M_[j], F_[j], F_[i]], [fx((0, 1, 2, 3))], U, [tuple(z*k*e for z in c1) for e in (.62, .62, .95, .95)], smooth=False); mb.add([B_[i], B_[j], M_[j], M_[i]], [fx((0, 1, 2, 3))], U, [tuple(z*k*e for z in S_) for e in (.35, .35, .55, .55)], smooth=False)
    mb.t = o


def floe_ice_house(R):
    """Ghiacciaia semiinterrata, diametro 3,5 m, alta 2,1: cupola di blocchi di neve a spirale, zoccolo di sassi, cunicolo con telaio di tronchi e portello."""
    mb = MB(); r, H = 1.62, 2.05; K = L3(6, 6, 4); gap = lambda x, y, z: abs(x) < .62 and y < 0 and z < 1.12
    prof = lambda t: (r*max(.0, math.cos(t*math.pi/2))**.80, .02+(H-.10)*math.sin(t*math.pi/2)**.95)
    with tint(mb, '#5E8CB4'): sheet(mb, lambda u, v: (lambda p: Vector((math.cos(6.2832*u)*p[0]*.93, math.sin(6.2832*u)*p[0]*.93, p[1]*.955)))(prof(v*.98)), L3(22, 14, 9), L3(9, 5, 3), PLASTER, .52)
    for i in range(K):
        a0, a1 = i/K*.90, (i+1)/K*.90; (r0, z0), (r1, z1) = prof(a0), prof(a1); rm = (r0+r1)/2; n = max(4, round(2*math.pi*rm/L3(.56, .66, 1.1))); h = math.hypot(r1-r0, z1-z0)
        for j in range(n):
            a = 2*math.pi*(j+.5*(i % 2)+R.uniform(-.06, .06))/n; u = Vector((math.cos(a), math.sin(a), 0)); t_ = Vector((-math.sin(a), math.cos(a), 0)); az = (Vector((0, 0, z1-z0))+u*(r1-r0)).normalized(); ay = t_.cross(az); ay = ay if ay.dot(u) > 0 else -ay; c = u*rm+Vector((0, 0, (z0+z1)/2))
            if gap(c.x, c.y, c.z): continue
            ice_block(mb, R, c+ay*R.uniform(-.012, .025), t_, ay, az, 2*math.pi*rm/n-.018, .26, h-.012, R.uniform(.90, 1.06))
    ice_block(mb, R, Vector((0, 0, H-.10)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), .62, .24, .56)   # chiave
    f0, f1 = -r-.72, -r*.80
    for q in range(L3(3, 3, 2)):                                                                    # cunicolo a volta
        y = lerp(f0, f1, (q+.5)/L3(3, 3, 2)); m = L3(7, 7, 5)
        for j in range(m): a = math.pi*(j+.5)/m; u = Vector((math.cos(a), 0, math.sin(a)*1.18)).normalized(); t_ = Vector((-u.z, 0, u.x)); ice_block(mb, R, Vector((math.cos(a)*.74, y, math.sin(a)*1.22+.02)), Vector((0, 1, 0)), u, t_, (f1-f0)/L3(3, 3, 2)-.015, .24, .74*math.pi/m*1.28, R.uniform(.90, 1.04))
    with put(mb, 0, f0+.10, 0):
        with tint(mb, '#2E4A66'): mb.add([Vector((x, .10, z)) for x, z in ((-.62, 0), (.62, 0), (.62, 1.0), (.3, 1.25), (-.3, 1.25), (-.62, 1.0))], [(0, 1, 2, 3, 4, 5)], [uv(PLASTER, .5, .5)]*6, [.4]*6, smooth=False)
        hide_door(mb, R, .84, 1.0, '#5A6E80')
    lantern_side = (.98, f0+.05, 0)
    with put(mb, *lantern_side): lantern_stick(mb, R, 1.35)
    W_ = [(1.86*math.cos(t), 1.86*math.sin(t)) for t in (2*math.pi*(i+R.uniform(-.2, .2))/L3(24, 16, 8) for i in range(L3(24, 16, 8))) if not math.sin(t) < -.88]; f_rocks(mb, R, W_, (.24, .36), .5); f_rocks(mb, R, [(sg*x, f0+dy) for sg in (-1, 1) for x, dy in ((1.0, .22), (.98, .55))], (.22, .30), .6)
    snow_bank(mb, R, lambda t: (lambda u: (u*1.62, u))(polar(1, -52+284*t, 0)), 1.05, .60, 64)
    for x, y, rz in ((-1.55, f0+.15, 20), (-1.38, f0+.45, -12), (-1.52, f0+.28, 8)): z = .16 if rz != 8 else .46; ice_block(mb, R, Vector((x, y, z)), polar(1, rz, 0), Vector((0, 0, 1)), polar(1, rz+90, 0), .55, .30, .36)   # blocchi pronti accanto all'ingresso
    with put(mb, -1.0, f0-.02, 0), tint(mb, FWOOD): log(mb, R, (0, 0, 0), (.10, .10, 1.25), .024, wob=.08); plank(mb, R, (.0, .0, .16), (.20, .03, .34), long=2)     # pala
    for k_ in range(L3(3, 3, 0)): hang_fish(mb, R, -.42+.42*k_, f0-.16, 1.30-.03*(k_ == 1), .36, R.choice(('#9FB2B8', '#C0553A', '#B8C4C8')))
    with tint(mb, FWOOD): log(mb, R, (-.98, f0-.12, 1.36), (.98, f0-.12, 1.40), .055, wob=.12)
    return mb, [(*q, 'rot', 0) for q in (((-1.35, -1.35, -.1), (1.35, 1.35, 1.75)), ((-1.75, -.9, -.1), (1.75, .9, 1.1)), ((-.9, -1.75, -.1), (.9, 1.75, 1.1)), ((-.88, f0, -.1), (.88, -1.2, 1.4)), ((-1.85, f0, 0), (-1.15, f0+.65, .62)))]


# ---- avamposto della Cancelleria
def seal_plate(mb, R, r=.34):
    """Sigillo della Cancelleria: disco di ferro con ceralacca e una penna in croce con una lama, senza scritte. Piano y = 0, verso -Y."""
    with put(mb, 0, 0, 0, 0, 90):
        lathe(mb, [(r, -.02, .5), (r, .035, .95), (r*.90, .055, 1.05), (r*.86, .035, .6)], IRON, n=L3(24, 14, 8))
        with tint(mb, WAX): lathe(mb, [(r*.86, .035, .7), (r*.80, .062, 1.0), (r*.62, .050, .85), (0, .052, 1.)], PLASTER, n=L3(24, 14, 8))
    if C.lod == 2: return
    for sg in (-1, 1): bone(mb, R, [(sg*r*.46, -.062, -r*.48), (0, -.074, 0), (-sg*r*.44, -.062, r*.50)], (.012, .020, .034 if sg > 0 else .008), '#E8DFC8', seg=3, flat=.5)


def grey_window(mb, R, x, z, w=.62, h=.80):
    """Finestra quadrata con cornice di pietra liscia, inferriata e vetro caldo."""
    with put(mb, x, 0, z): opening(mb, w+.2, h+.2)
    with tint(mb, '#B4BABD'): [slab_(mb, R, c, s_, '#B4BABD') for c, s_ in (((x, -.17, z-.07), (w+.40, .22, .13)), ((x, -.15, z+h+.08), (w+.34, .17, .16)), ((x-w/2-.07, -.14, z+h/2), (.13, .15, h)), ((x+w/2+.07, -.14, z+h/2), (.13, .15, h)))]
    with tint(mb, '#F0B45A'): quad(mb, [(x-w/2, -.075, z), (x+w/2, -.075, z), (x+w/2, -.075, z+h), (x-w/2, -.075, z+h)], LITC, .85)
    for i in range(1, 4): rod(mb, R, (x-w/2+w*i/4, -.13, z-.01), (x-w/2+w*i/4, -.13, z+h+.01), .012)
    for i in (1, 2): rod(mb, R, (x-w/2, -.125, z+h*i/3), (x+w/2, -.125, z+h*i/3), .011)
    snow_strip(mb, R, lambda t: Vector((lerp(x-w/2, x+w/2, t), -.21, z-.012)), 3, (.08, .13), .05)


def floe_outpost(R):
    """Avamposto della Cancelleria, 6 x 5 m, alto 4,4 col camino: cubo di pietra grigia squadrata, spigoli in lastre, tetto piatto di piombo con parapetto, finestre in riga e sigillo di ceralacca. Nulla qui imita il ghiaccio."""
    mb = MB(); X, Y, H, z0 = 2.8, 2.3, 2.95, .42; dw, dh = 1.05, 2.05
    for i, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            wins = ((-1.75, .87), (1.75, .87)) if i == 0 else ((-1.0, .87), (1.0, .87)) if i in (1, 3) else ((-1.5, .87), (0, .87), (1.5, .87)); xs = w/2; dz = .007*(i % 2)                                        # i filari di due lati vicini non stanno mai sullo stesso piano
            with put(mb, xs, 0, 0):
                def spans(za, zb, q=i, xs=xs, wins=wins):
                    S = [(-xs+.06, xs-.06)]; H_ = [(a-.31, a+.31, z0+b, z0+b+.80) for a, b in wins]+([(-dw/2, dw/2, z0, z0+dh)] if q == 0 else [])
                    for a, b, c, d in H_:
                        if zb > c+.02 and za < d-.02: S = [s2 for s_, e_ in S for s2 in ((s_, min(e_, a)), (max(s_, b), e_)) if s2[1]-s2[0] > .06]
                    return S
                with tint(mb, '#5E666C'): [quad(mb, [(a, -.03, za), (b, -.03, za), (b, -.03, zb), (a, -.03, zb)], PLASTER, .5) for za, zb in ((-.2, z0+.87), (z0+.87, z0+1.67), (z0+1.67, z0+dh), (z0+dh, z0+H)) for a, b in spans(za, zb)]
                dressed(mb, R, spans, z0, z0+H, ('#98A3AC', '#8A959E', '#A3ADB4', '#7F8B95'))
                dressed(mb, R, lambda a, b: [(-xs-.10, xs+.10)] if i else [(-xs-.10, -.95), (.95, xs+.10)], -.25, z0, ('#6E7A84', '#76828B', '#65717B'), .22, .335, 1.0)
                [grey_window(mb, R, a, z0+b, .62, .80) for a, b in wins]
                [slab_(mb, R, (lerp(-xs-.2, xs+.2, (j+.5)/4), -.16, z+dz), ((2*xs+.4)/4-.008, .26, h), '#AEB8BF') for z, h in ((z0+.02, .12), (z0+H+.02, .18)) for j in range(4) if i or z > 1 or abs((j+.5)/4-.5) > .2]
                n = max(3, round(2*xs/1.0)); [slab_(mb, R, (lerp(-xs, xs, (j+.5)/n), .02, z0+H+.29+dz), (2*xs/n-.012, .22, .40), '#8C979F') for j in range(n)]                                           # parapetto a lastre
                [slab_(mb, R, (lerp(-xs-.13, xs+.13, (j+.5)/5), .02, z0+H+.525+dz), ((2*xs+.26)/5-.008, .34, .09), '#B4BEC4') for j in range(5)]
                snow_strip(mb, R, lambda t: Vector((lerp(-xs+.1, xs-.1, t), .02, z0+H+.555)), 11, (.14, .24), .10); snow_strip(mb, R, lambda t: Vector((lerp(-xs+.2, xs-.2, t), -.24, z0+H+.09)), 7, (.10, .16), .05)
                icicles(mb, R, -xs+.2, xs-.2, -.25, z0+H-.06, 8) if i else None
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                                               # cantonali: lastre alterne perfettamente a piombo
        n = L3(7, 7, 3)
        for q in range(n):
            slab_(mb, R, (sx*(X-(.16 if q % 2 else .05)+.09), sy*(Y-(.05 if q % 2 else .16)+.09), z0+H*(q+.5)/n), (.66 if q % 2 else .44, .44 if q % 2 else .66, H/n-.024), '#B0BAC0' if q % 2 else '#A2ADB4', .024)
    with tint(mb, '#6E7A84'):                                                                         # tetto di piombo a teli aggraffati
        n = 7; [plank(mb, R, (lerp(-X, X, (i+.5)/n), 0, z0+H+.16), (2*X/n-.03, 2*Y-.1, .05), long=1) for i in range(n)]; [log(mb, R, (lerp(-X, X, i/n), -Y+.1, z0+H+.20), (lerp(-X, X, i/n), Y-.1, z0+H+.20), .030, .030, wob=.02, seg=1) for i in range(1, n)]
    for _ in range(L3(10, 6, 3)): snow_heap(mb, R, R.uniform(-X+.6, X-.6), R.uniform(-Y+.5, Y-.5), R.uniform(.5, .87), R.uniform(.4, .8), .16, R.uniform(0, 90), z0+H+.17)
    with put(mb, 1.65, 1.0, z0+H+.1):                                                                 # canna di ferro con cappello
        slab_(mb, R, (0, 0, .22), (.62, .62, .42), '#A2ADB4')
        lathe(mb, [(.13, .40, .7), (.13, 1.05, .9), (.15, 1.06, 1.1), (.15, 1.12, 1.0), (.12, 1.13, .3), (0, 1.0, .15)], IRON, n=L3(14, 9, 6)); lathe(mb, [(.26, 1.24, .7), (.22, 1.30, 1.), (0, 1.42, 1.1)], IRON, n=L3(14, 9, 6)); lathe(mb, [(.0, 1.25, .3), (.26, 1.24, .3)], IRON, n=L3(14, 9, 6)); [rod(mb, R, (.12*math.cos(a), .12*math.sin(a), 1.08), (.17*math.cos(a), .17*math.sin(a), 1.27), .010) for a in (.5, 2.6, 4.7)]
    with put(mb, 0, -Y, z0):                                                                          # ingresso
        [slab_(mb, R, (sg*(dw/2+.12), -.16, dh*(q+.5)/3), (.24, .22, dh/3-.008), '#B4BEC4') for sg in (-1, 1) for q in range(3)]; slab_(mb, R, (0, -.17, dh+.15), (dw+.72, .25, .30), '#B4BEC4'); slab_(mb, R, (0, -.24, dh+.35), (dw+.92, .42, .09), '#BCC6CC')
        snow_strip(mb, R, lambda t: Vector((lerp(-.65, .65, t), -.26, dh+.385)), 4, (.12, .18), .07)
        with put(mb, 0, -.02, 0): door(mb, R, dw, dh, False, '#4A545C', False, False)
        with put(mb, 0, -.15, dh+.72): opening(mb, .8, .8, -.4); seal_plate(mb, R, .33)
        [slab_(mb, R, (x, -.45-.32*q, -.07-.14*q), (.94, .36, .14), '#A2ADB4') for q in range(3) for x in (-.475, .475)]
        for sg in (-1, 1):
            slab_(mb, R, (sg*1.08, -.66, -.10), (.26, .98, .66), '#98A3AC'); slab_(mb, R, (sg*1.08, -.66, .26), (.34, 1.06, .07), '#B4BEC4')
            snow_heap(mb, R, sg*1.08, -.66, .15, .46, .09, 0, .285) if C.lod < 2 else None
        [lantern(mb, R, sg*.98, -.36, 1.72) for sg in (-1, 1)]; [rod(mb, R, (sg*.98, -.10, 1.90), (sg*.98, -.38, 1.90), .014) for sg in (-1, 1)]
        for sg in (-1, 1):                                                                            # stendardi stretti, rosso ceralacca
            x = sg*1.75; rod(mb, R, (x-.32, -.30, dh+.62), (x+.32, -.30, dh+.62), .015); [rod(mb, R, (x+q*.22, -.08, dh+.62), (x+q*.22, -.30, dh+.62), .012) for q in (-1, 1)]
    for sg in (-1, 1):
        x = sg*1.75; z = z0+dh+.60; cl = lambda u, v, x=x, z=z: Vector((x-.25+.50*u, -Y-.31-.03*math.sin(v*5+x)*v, z-.52*v-(.09*(1-abs(2*u-1)) if v > .99 else 0)))
        two_faced(mb, cl, 4, L3(8, 4, 2), '#7E2E28', lambda u, v: .95+.18*math.sin(v*5+x)+(.35 if abs(v-.86) < .06 else 0), .008)
    goods(mb, R, 0, (('crate', -2.35, -Y-.62), ('crate', -1.72, -Y-.70), ('barrel', 2.45, -Y-.60)))
    with put(mb, -2.28, -Y-.62, .40, 12): crate(mb, R, .44, .30)
    with put(mb, X+.55, .35, 0):                                                                      # legna spaccata in catasta squadrata, telaio di ferro
        [rod(mb, R, (sx*.24, y, 0), (sx*.24, y, .87), .018) for sx in (-1, 1) for y in (-.75, .75)]
        for r_ in range(L3(6, 5, 3)):
            for q in range(L3(10, 7, 4)): y = lerp(-.66, .66, q/(L3(10, 7, 4)-1)); z = .08+.145*r_*L3(1, 1.2, 2); limb(mb, R, [(-.26+R.uniform(-.03, .03), y, z), (.26+R.uniform(-.03, .03), y, z)], lambda t: .068*L3(1, 1.2, 1.9), R.choice(('#A9825A', '#8E6A48', '#C09A6C', '#7A5A40')), 6, .3, .12, 0, q+r_*9, W_PAINT[1], True)
        snow_strip(mb, R, lambda t: Vector((R.uniform(-.1, .1), lerp(-.62, .62, t), .90)), 6, (.12, .2), .08)
    snow_bank(mb, R, lambda t: (Vector((lerp(-X-.25, X+.25, t), Y+.18, 0)), Vector((0, 1, 0))), 1.05, .85, 44); [snow_bank(mb, R, lambda t: (Vector((sg*(X+.18), lerp(-Y-.1 if sg < 0 else 1.3, Y+.3, t), 0)), Vector((sg, 0, 0))), .80, .55, 30) for sg in (-1, 1)]; [snow_bank(mb, R, lambda t: (Vector((sg*lerp(1.2, X+.25, t), -Y-.18, 0)), Vector((0, -1, 0))), .50, .26, 16) for sg in (-1, 1)]
    return mb, [(*q, 'rot', 0) for q in (((-X-.1, -Y-.1, -.2), (X+.1, Y+.1, z0+H+.55)), ((-1.2, -Y-1.18, -.2), (-.95, -Y, .75)), ((.95, -Y-1.18, -.2), (1.2, -Y, .75)), ((X+.2, -.45, 0), (X+.85, 1.15, .87)), ((-2.65, -Y-.95, 0), (-1.45, -Y-.35, .42)), ((2.2, -Y-.85, 0), (2.7, -Y-.35, .7)))]+[((-.95, -Y-1.18, -.2), (.95, -Y, 0), 'rot', 0, 0., z0)]


# ---- oggetti
def floe_hide_rack(R):
    """Telaio alto per tendere le pelli, 2,9 x 2,4 m: due pelli allacciate, una chiara raschiata e una scura col pelo, raschiatoi e grasso raccolto."""
    mb = MB()
    with tint(mb, FWOOD):
        for x in (-1.42, .0, 1.42): log(mb, R, (x, 0, -.3), (x+R.uniform(-.05, .05), 0, R.uniform(2.40, 2.56)), .078, .062, wob=.16)
        for z in (.34, 2.16): log(mb, R, (-1.62, -.05, z), (1.62, -.05, z+.03), .055, wob=.14)
        [log(mb, R, (x, .95, -.2), (x*.98, .05, 1.75), .050, wob=.14) for x in (-1.40, 1.40)]
    [wrap(mb, x, 0, z, .10, 4) for x in (-1.42, 0, 1.42) for z in (.35, 2.17)]
    for cx, col, sd, fur in ((-.71, '#D8BE92', 1., False), (.71, '#5C4436', 7., True)):
        n = L3(28, 16, 9); O = []                                                                     # contorno di una pelle vera: collo in alto, quattro zampe tirate
        for i in range(n): a = 2*math.pi*i/n; q = 1+.16*math.cos(4*a-math.pi)-.05*math.cos(2*a)+.05*n3((math.cos(a)*2, math.sin(a)*2, sd), 1.); O.append((cx+.50*q*math.cos(a), 1.26+.70*q*math.sin(a)))
        c = Vector((cx, -.03, 1.26)); P0 = [Vector((x, -.05, z)) for x, z in O]; rg = [[c.lerp(p, k)+Vector((0, -.030*math.sin(math.pi*k), 0)) for p in P0] for k in (.36, .70, 1.)]
        for fl, s_ in ((1, -.008), (-1, .008)):
            vs = [c+Vector((0, s_, 0))]+[p+Vector((0, s_, 0)) for l in rg for p in l]; F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(2) for i in range(n)]; cs = [1.08]+[(1.04-.10*j)*(1+.20*n3((p.x*4, p.z*4, sd), 1.)) for j, l in enumerate(rg) for p in l]
            with tint(mb, col if fl > 0 or not fur else '#BFA078'): mb.add(vs, F if fl > 0 else [g_[::-1] for g_ in F], [uv(PLASTER, min(1, max(0, .5+(v.x-cx)*.8)), min(1, max(0, .5+(v.z-1.26)*.6))) for v in vs], cs, smooth=True)
        for i in range(0, n, L3(1, 2, 3)):                                                            # laccio dal bordo al telaio
            p = P0[i]; dx, dz = p.x-cx, p.z-1.26; k = min((.70/abs(dx)) if abs(dx) > .01 else 99, (.90/abs(dz)) if abs(dz) > .01 else 99); q = Vector((cx+dx*k, -.06, 1.26+dz*k)); cord(mb, [p, q], .0085, '#DCCBA2')
        if fur and C.lod < 2:                                                                          # pelo: ciuffi corti sul davanti
            for _ in range(L3(420, 70, 0)): i = R.randrange(n); k = math.sqrt(R.random())*.97; p = c.lerp(P0[i].lerp(P0[(i+1) % n], R.random()), k)+Vector((0, -.022, 0)); lam(mb, p, Vector((R.gauss(0, .25), -.35, -1)), R.uniform(.07, .13), .013, hx(R.choice(('#4E382C', '#5C4436', '#664A38', '#46342A', '#745642'))), .72)
    with put(mb, -.10, -.42, 0): barrel(mb, R, .22, .34, col='#7A5A40')
    with tint(mb, '#E8DCC2'): lathe(mb, [(.19, .27, .9), (.12, .33, 1.), (0, .34, 1.05)], PLASTER, (-.10, -.42, 0), n=L3(10, 7, 5))
    cord(mb, sag((-1.42, -.10, 1.72), (-1.42, -.12, 1.30), 0), .010); bone(mb, R, [(-1.42, -.14, 1.32), (-1.38, -.15, 1.20), (-1.34, -.15, 1.10)], (.016, .020, .036), flat=.4)
    f_rocks(mb, R, [(x+dx, dy) for x in (-1.42, 0, 1.42) for dx, dy in ((-.16, .05), (.15, -.08))], (.18, .28), .5); snow_strip(mb, R, lambda t: Vector((lerp(-1.6, 1.6, t), .12, -.05)), 10, (.20, .34), .14); snow_strip(mb, R, lambda t: Vector((lerp(-1.5, 1.5, t), -.05, 2.23)), 7, (.05, .09), .04); [dead_grass(mb, R, x, .3) for x in (-1.6, 1.55)]
    return mb, [((-1.5, -.12, 0), (1.5, .12, 2.4), 'rot', 0)]


def floe_harpoon_stand(R):
    """Rastrelliera degli arpioni, 1,8 m: cinque arpioni, due pagaie, corde e galleggianti di foca."""
    mb = MB()
    with tint(mb, FWOOD):
        for sg in (-1, 1): log(mb, R, (sg*.88, -.32, -.2), (sg*.82, .04, 1.52), .060, .05, wob=.15); log(mb, R, (sg*.88, .40, -.2), (sg*.82, -.02, 1.50), .056, .048, wob=.15); log(mb, R, (sg*.87, -.28, .30), (sg*.87, .34, .32), .038, wob=.12)
        log(mb, R, (-1.02, 0, 1.42), (1.02, 0, 1.45), .052, wob=.13); log(mb, R, (-.95, .30, .34), (.95, .30, .34), .045, wob=.13)
    [wrap(mb, sg*.83, 0, 1.42, .10, 4) for sg in (-1, 1)]
    for i, x in enumerate((-.62, -.34, -.06, .22, .50)): harpoon(mb, R, (x+.03, .36, .04), (x-.02, -.09, R.uniform(2.10, 2.36))); 
    if C.lod < 2:                                                                                     # pioli d'osso che tengono le aste
        for x in (-.76, -.48, -.20, .08, .36, .64): bone(mb, R, [(x, .0, 1.44), (x, -.10, 1.47), (x, -.17, 1.55)], (.020, .017, .010), seg=2)
    floe_oar(mb, R, (.80, .34, .05), (.70, -.10, 1.86), .50, .075); seal_float(mb, R, (-.38, -.42, .17), .17, .50, 14); seal_float(mb, R, (.28, -.46, .15), .15, .44, -22, '#7E7768')
    for x, z in ((-.95, 1.42), (.97, 1.43)):
        for q in range(L3(3, 2, 0)): cord(mb, [Vector((x+.03*q, -.055-.02*q+.05*math.sin(a), z-.22+.24*math.cos(a)*(1+.05*q))) for a in (6.283*i/L3(14, 8, 4) for i in range(L3(14, 8, 4)+1))], .014, '#C9AE7C')
    cord(mb, [Vector((-.10, -.44, .16)), Vector((.02, -.55, .03)), Vector((.10, -.42, .03)), Vector((-.02, -.30, .03)), Vector((-.33, .02, .8))], .012, '#C9AE7C')
    f_rocks(mb, R, [(sg*.9+dx, dy) for sg in (-1, 1) for dx, dy in ((.05, -.40), (-.04, .45))], (.15, .22), .6); snow_strip(mb, R, lambda t: Vector((lerp(-1.0, 1.0, t), .30, -.05)), 7, (.18, .30), .11); return mb, [((-.95, -.35, 0), (.95, .40, 1.5), 'rot', 0)]


def floe_log_pile(R):
    """Catasta di legni portati dal mare, 2,6 x 1,1 m: tronchi sbiancati, costole, telo di pelle e neve."""
    mb = MB(); k = 0
    for r_, m in enumerate((6, 5, 4, 2)):
        for q in range(m):
            y = (q-(m-1)/2)*.185; r = R.uniform(.078, .098); a, b = R.uniform(-.12, .12), R.uniform(-.12, .12); k += 1; c = ('#A89884', '#8E7C68', '#B8AA96', '#7A5E48', '#9C8A74')[k*3 % 5]
            limb(mb, R, [(-1.22+a, y+R.uniform(-.015, .015), .09+.158*r_), (0, y, .10+.158*r_), (1.20+b, y+R.uniform(-.015, .015), .09+.158*r_)], lambda t, r=r: r*(1-.10*t), c, 9, .30, .12, .3, k, W_PAINT[1]); 
            with tint(mb, '#D2BE9C'), put(mb, 1.20+b+.01, y, .09+.158*r_, 0, 0, 90): lathe(mb, [(r*.90, .0, .7), (r*.55, .016, 1.0), (r*.2, .018, .8), (0, .02, 1.)], PLASTER, n=L3(9, 6, 4))
            with tint(mb, '#D2BE9C'), put(mb, -1.22+a-.0, y, .09+.158*r_, 0, 0, -90): lathe(mb, [(r*1.0, .0, .7), (r*.55, .016, 1.0), (r*.2, .018, .8), (0, .02, 1.)], PLASTER, n=L3(9, 6, 4))
    bone(mb, R, [(-1.0, -.56, .05), (-.5, -.66, .30), (.3, -.62, .52), (1.05, -.48, .56)], (.05, .055, .045, .02)); bone(mb, R, [(-1.3, .52, .05), (-.4, .62, .34), (.6, .56, .50)], (.05, .05, .018))
    with tint(mb, FWOOD): [log(mb, R, (x, y, -.25), (x, y*.97, .62), .045, wob=.14) for x in (-.85, .85) for y in (-.64, .64)]
    pf = lambda y: .20+.50*max(0, 1-(abs(y)/.62)**2.2); two_faced(mb, lambda u, v: (lambda y: Vector((-.35+1.35*u+.05*n3((v*5, u*3, 2), 1.), y, max(.12, pf(y))+.045+.02*math.sin(u*9+v*4))))(lerp(-.70, .58, v)), L3(12, 6, 3), L3(12, 7, 4), HIDES[1], lambda u, v: .98+.25*n3((u*6, v*6, 1), 1.), .014)   # telo
    cord(mb, [Vector((.30, y, pf(y)+.08)) for y in (-.66, -.4, -.15, .1, .35, .56)], .014); f_rocks(mb, R, [(.05, -.80), (.75, -.78)], (.18, .24), .4)
    for _ in range(L3(12, 7, 3)): x, y = R.uniform(-1.1, .95), R.uniform(-.38, .38); snow_heap(mb, R, x, y, R.uniform(.12, .24), R.uniform(.09, .16), .06, 0, pf(y)+.05)
    snow_strip(mb, R, lambda t: Vector((lerp(-1.35, 1.35, t), .68, -.05)), 7, (.22, .36), .22); snow_strip(mb, R, lambda t: Vector((lerp(-1.3, 1.3, t), -.72, -.05)), 6, (.14, .26), .10); return mb, [((-1.25, -.6, 0), (1.25, .6, .68), 'rot', 0)]


def floe_drum(R):
    """Tamburo del campo, diametro 1 m: cerchio di legno, pelle tesa con un'orca e un lupo dipinti, appeso a un telaio di costole, con mazza."""
    mb = MB(); r, z = .50, 1.02; ny = L3(30, 18, 10)
    with tint(mb, FWOOD): [log(mb, R, (sg*.72, y, -.2), (sg*.66, 0, 1.0), .050, wob=.14) for sg in (-1, 1) for y in (-.40, .40)]
    for sg in (-1, 1): bone(mb, R, [(sg*.66, 0, .80), (sg*.74, 0, 1.25), (sg*.52, 0, 1.68), (sg*.05, 0, 1.84)], (.050, .050, .042, .022)); wrap(mb, sg*.67, 0, .95, .085, 4)
    wrap(mb, 0, 0, 1.83, .055, 4)
    with put(mb, 0, .09, z, 0, 90):                                                                   # asse lungo -Y
        with tint(mb, '#8A6442'): lathe(mb, [(r*.93, 0, .4), (r, 0, .8), (r*1.03, .03, 1.), (r*1.03, .16, 1.), (r, .19, .9)], PLASTER, n=ny, rep=3)
        with tint(mb, '#E2CFA4'): lathe(mb, [(r*1.045, .145, .7), (r*1.03, .185, .85), (r*.97, .196, 1.02), (r*.5, .188, 1.08), (0, .184, 1.1)], PLASTER, n=ny); lathe(mb, [(0, .02, .55), (r*.95, .02, .45)], PLASTER, n=ny)
    if C.lod < 2:
        m = L3(24, 12, 0); cord(mb, [Vector((math.cos(6.283*i/m)*r*1.045, .09-(.145 if i % 2 else .02), z+math.sin(6.283*i/m)*r*1.045)) for i in range(m+1)], .009, '#B08A58')
        yf = -.112
        def paint(P_, col, dy=0.): o = getattr(mb, 't', None); mb.t = None; c = Vector((sum(p[0] for p in P_)/len(P_), yf-dy, z+sum(p[1] for p in P_)/len(P_))); vs = [c]+[Vector((x, yf-dy, z+h)) for x, h in P_]; mb.add(vs, [(0, 1+i, 1+(i+1) % len(P_)) for i in range(len(P_))], [uv(PLASTER, .5, .5)]*len(vs), [hx(col)]*len(vs), mat=2, smooth=False); mb.t = o
        for a0, col in ((.0, '#3E342E'), (.0, WAX)):                                                   # due giri di segni sul bordo
            k = .44 if col != WAX else .405; [paint([(k*math.cos(a)-.018*math.cos(a), k*math.sin(a)-.018*math.sin(a)), (k*math.cos(a+.05), k*math.sin(a+.05)), (k*math.cos(a-.05), k*math.sin(a-.05))], col) for a in (6.283*(i+(.5 if col == WAX else 0))/26 for i in range(26))]
        orca = [(-.30, .02), (-.20, .10), (-.06, .145), (-.02, .25), (.035, .145), (.16, .11), (.245, .06), (.33, .115), (.315, .03), (.34, -.03), (.235, .02), (.10, .0), (-.02, -.02), (-.05, -.075), (-.10, -.025), (-.22, -.02)]
        o = getattr(mb, 't', None)
        paint([(x, h+.06) for x, h in orca], '#2E3A48'); paint([(-.21, .118), (-.15, .142), (-.13, .122), (-.18, .10)], '#EFE6CC', .003); paint([(-.24, .045), (-.05, .048), (.06, .065), (-.02, .078), (-.16, .066)], '#EFE6CC', .003)
        wolf = [[(-.235, -.150), (-.17, -.128), (-.06, -.132), (.04, -.118), (.12, -.105), (.150, -.150), (.135, -.205), (.09, -.222), (.0, -.196), (-.10, -.188), (-.17, -.205), (-.225, -.200)], [(.07, -.115), (.115, -.070), (.150, -.045), (.195, -.060), (.200, -.105), (.150, -.160), (.10, -.170)], [(.145, -.050), (.150, -.005), (.172, -.040)], [(.170, -.045), (.185, -.002), (.202, -.050)], [(.185, -.052), (.225, -.070), (.285, -.092), (.288, -.106), (.235, -.114), (.190, -.110)],
                [(-.225, -.150), (-.275, -.150), (-.345, -.205), (-.375, -.262), (-.325, -.245), (-.265, -.205), (-.222, -.178)]]+[[(x, -.185), (x+w, -.185), (x+w*.55+d, -.262), (x+w*.75+e, -.335), (x+w*.75+e+.030, -.348), (x+e+.005, -.348), (x+d-.004, -.262)] for x, w, d, e in ((-.225, .062, -.022, -.004), (-.180, .055, .022, .050), (.070, .042, .010, .004), (.105, .040, .030, .052))]
        [paint(p, '#A8492F') for p in wolf]
    [cord(mb, [Vector((sg*r*.72, .02, z+r*.74)), Vector((sg*.40, .0, 1.72))], .013) for sg in (-1, 1)]; [cord(mb, [Vector((sg*r*1.02, .02, z-.05)), Vector((sg*.67, .0, .92))], .013) for sg in (-1, 1)]
    limb(mb, R, [(.70, -.12, .86), (.62, -.20, .55), (.55, -.27, .22)], lambda t: .015, '#9A7650', 7, .12, .05, .2, 1, W_PAINT[1])
    with tint(mb, HIDES[0]): boulder(mb, R, (.54, -.28, .10), (.15, .15, .15), .05, False)
    wrap(mb, .55, -.27, .20, .030, 2); f_rocks(mb, R, [(sg*.72+dx, dy) for sg in (-1, 1) for dx, dy in ((.03, -.50), (.0, .48))], (.15, .22), .6); snow_strip(mb, R, lambda t: Vector((lerp(-.8, .8, t), .25, -.05)), 5, (.18, .28), .09); return mb, [((-.72, -.28, 0), (.72, .28, 1.75), 'rot', 0)]


def floe_breathing_hole(R):
    """Buco nel ghiaccio dove riemerge l'akhlut, 3,4 m: acqua nera, bordo spezzato, lastre spinte in fuori e crepe a raggiera. Si puo' posare sul ghiaccio senza forarlo: l'acqua sta a +8 cm, sopra le gobbe di snow_ground."""
    mb = MB(); n = L3(22, 14, 9); sd = R.uniform(0, 50); rr = [1.02*(1+.20*n3((math.cos(6.283*i/n)*1.7, math.sin(6.283*i/n)*1.7, sd), 1.)+R.uniform(-.05, .05)) for i in range(n)]; pt = lambda i, k, z: Vector((math.cos(6.283*i/n)*rr[i % n]*k, math.sin(6.283*i/n)*rr[i % n]*k, z))
    o = getattr(mb, 't', None); mb.t = None; D = hx('#0C1C30'); E = hx('#1D3E5C'); vs = [Vector((0, 0, .08))]+[pt(i, .62, .08) for i in range(n)]+[pt(i, 1.0, .08) for i in range(n)]; mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [D]*(1+n)+[E]*n, smooth=True); mb.t = o
    rings = [[pt(i, .96, .05) for i in range(n)], [pt(i, 1.0+R.uniform(-.02, .02), .15+R.uniform(-.02, .03)) for i in range(n)], [pt(i, 1.14, .22+R.uniform(-.03, .04)) for i in range(n)], [pt(i, 1.42+R.uniform(-.06, .06), .07) for i in range(n)], [pt(i, 1.80+R.uniform(-.12, .12), -.03) for i in range(n)]]; V_ = [v for l in rings for v in l]; ice_add(mb, V_, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(4) for i in range(n)], None, (-.12, .22))
    m = L3(15, 10, 6)
    for i in range(m):                                                                               # lastre sollevate dall'urto, appoggiate verso l'esterno
        a = 360*(i+R.uniform(-.25, .25))/m; q = polar(R.uniform(1.22, 1.52), a, 0); s_ = R.uniform(.24, .48)
        with put(mb, q.x, q.y, .14, a-90, R.uniform(14, 46)): ice_slab(mb, R, 0, 0, s_, s_*R.uniform(.6, .9), .10, R.uniform(.14, .22), 0, 0, i % 3 == 0)
    for _ in range(L3(18, 8, 0)): q = polar(R.uniform(1.15, 2.0), R.uniform(0, 360), -.02); ice_spike(mb, R, q, R.uniform(.08, .24), R.uniform(.05, .11), (R.uniform(-.6, .6), R.uniform(-.6, .6)), 4)
    for _ in range(L3(7, 5, 2)): q = polar(R.uniform(.15, .78), R.uniform(0, 360), 0); ice_slab(mb, R, q.x, q.y, R.uniform(.09, .20), R.uniform(.07, .15), .115, .05, R.uniform(0, 180), 0, False)   # ghiaccio minuto che galleggia
    if C.lod < 2:                                                                                     # crepe
        mb.t = None; K = hx('#2C5F88')
        for i in range(L3(11, 7, 0)):
            a = 360*(i+R.uniform(-.3, .3))/L3(11, 7, 1); P_ = [polar(1.60, a, .05)]; [P_.append(P_[-1]+polar(R.uniform(.22, .38), a+R.uniform(-38, 38), 0)) for _ in range(3)]
            for q, (p, s_) in enumerate(zip(P_, P_[1:])): d = (s_-p).normalized(); t_ = Vector((-d.y, d.x, 0)); w0, w1 = .030*(1-q/3), .030*(1-(q+1)/3); mb.add([p-t_*w0, p+t_*w0, s_+t_*w1, s_-t_*w1], [(3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [K]*4, mat=2, smooth=False)
        mb.t = o
    snow_strip(mb, R, lambda t: (lambda q: Vector((q.x, q.y, -.04)))(polar(R.uniform(1.65, 1.95), 360*t, 0)), 11, (.16, .32), .08)
    return mb, [((-.75, -.75, -.4), (.75, .75, .08), 'rot', 0)]


def floe_wolf_tracks(R):
    """Tracce dell'akhlut in forma di lupo, 4 m lungo Y verso il mare (-Y): otto orme larghe 30 cm, incavo azzurro con l'orlo rialzato. Si ripete ogni 4 m."""
    mb = MB(); o = getattr(mb, 't', None); mb.t = None; IN, MID, RIM = hx('#6F93C4'), hx('#9DBBDD'), hx('#EEF5FC')
    def pad(cx, cy, rx, ry, rz, n):
        c, s_ = math.cos(rz), math.sin(rz); P = lambda k, z, a: Vector((cx+(math.cos(a)*rx*k)*c-(math.sin(a)*ry*k)*s_, cy+(math.cos(a)*rx*k)*s_+(math.sin(a)*ry*k)*c, z)); A = [6.283*i/n for i in range(n)]
        vs = [P(0, .006, 0)]+[P(k, z, a) for k, z in ((.76, .005), (1.0, .008), (1.16, .015), (1.62, .001)) for a in A]; mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(3) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [IN]*(1+n)+[MID]*n+[RIM]*n+[hx(FSNOW)]*n, mat=2, smooth=True)
    for i in range(8):
        y = 1.75-.5*i; sg = 1 if i % 2 else -1; x = sg*.17+R.uniform(-.02, .02); a = math.radians(R.uniform(-7, 7)); T = lambda px, py: (x+px*math.cos(a)-py*math.sin(a), y+px*math.sin(a)+py*math.cos(a)); n = L3(11, 7, 4)
        pad(*T(0, .055), .082, .066, a, n); [pad(*T(px, py), .030, .046, a+r_, L3(9, 6, 4)) for px, py, r_ in ((-.108, -.035, .35), (-.042, -.100, .10), (.042, -.100, -.10), (.108, -.035, -.35))]
        if C.lod == 0: [mb.add([Vector((*T(px+q*math.cos(r_)-w*math.sin(r_), py+q*math.sin(r_)+w*math.cos(r_)), .0085)) for q, w in ((-.007, .018), (.007, .018), (.001, -.026))], [(0, 2, 1)], [uv(PLASTER, .5, .5)]*3, [tuple(z*.86 for z in IN)]*3, mat=2, smooth=False) for px, py, r_ in ((-.142, -.106, -.35), (-.056, -.182, -.10), (.056, -.182, .10), (.142, -.106, .35))]
    mb.t = o; return mb, []


def floe_snowbank_den(R):
    """Riparo scavato in un cumulo di neve, 6 x 5,4 m fuori, stanza 3 x 2,5 alta 1,9: cunicolo, volta liscia di ghiaccio, giaciglio di pelli, nicchia e lampada di pietra. Si entra dal fronte."""
    mb = MB(); cy = .35; AX, AY, AH = 3.15, 2.80, 2.62; ax, ay, ah = 1.55, 1.32, 1.95; dw, dh = .62, 1.50; sd = R.uniform(0, 40)
    ins = lambda x, z: abs(x) < dw and z < dh*math.sqrt(max(0, 1-(abs(x)/dw)**2.6))
    def outer(a, t):                                                                                  # a = angolo, t = 0 a terra .. 1 in cima
        k = 1+.20*n3((math.cos(a)*1.2, math.sin(a)*1.2, sd+t*.6), 1.)+.16*max(0, math.cos(a-.6))*(1-t)**2; c = math.cos(t*math.pi/2)**.86; z = AH*math.sin(t*math.pi/2)**1.10*(1+.16*n3((math.cos(a)*c*1.7, math.sin(a)*c*1.7, sd), 1.)); w = .05*n3((math.cos(a)*c*7, math.sin(a)*c*7, z*2.4), 1.)+.022*math.sin(z*11+math.cos(a)*5+2.5*n3((math.cos(a)*2, math.sin(a)*2, z), 1.)); return Vector((math.cos(a)*(AX*k*c+w*2), cy+math.sin(a)*(AY*k*c+w*2)+(.35*t*t), z+w-.04))
    def inner(a, t): c = math.cos(t*math.pi/2)**.70; j = 1+.05*n3((math.cos(a)*3, math.sin(a)*3, t*3+sd), 1.); return Vector((math.cos(a)*ax*c*j, cy+math.sin(a)*ay*c*j, ah*math.sin(t*math.pi/2)**.92-.02))
    def dome(fn, nu, nv, flip, cs, lab, draw=True):
        vs, cc, us = [], [], []; hit = {}
        for i in range(nu+1):
            for j in range(nv+1):
                a = 2*math.pi*(i % nu)/nu+math.pi/2; p = fn(a, j/nv); h = p.y < cy and ins(p.x, p.z)
                if h:                                                                                 # il vertice cade nel vano: va sul bordo dell'arco
                    b = math.atan2(max(p.z, 0)/dh, p.x/dw); q = Vector((dw*math.copysign(abs(math.cos(b))**.77, math.cos(b)), 0, dh*max(0, math.sin(b)))); q.y = front(fn, q.x, q.z); p = q
                hit[i, j] = h; vs.append(p); cc.append(cs(a, j/nv, p)); us.append(uv(PLASTER, tri_wave(i/nu*(6 if lab == 'o' else 4)), tri_wave(j/nv*(2.2 if lab == 'o' else 1.5)+.04*math.sin(a*3))))
        F = [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv) if not (hit[i, j] and hit[i+1, j] and hit[i, j+1] and hit[i+1, j+1])]; F = [f for f in F if (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]).length > 1e-6 and (vs[f[2]]-vs[f[0]]).cross(vs[f[3]]-vs[f[0]]).length > 1e-6 or j_ok(vs, f)]
        
        if not draw: col_.append((vs, F)); return
        o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [f[::-1] for f in F] if flip else F, us, cc, smooth=True); mb.t = o
    def j_ok(vs, f): return ((vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]])).length+((vs[f[2]]-vs[f[0]]).cross(vs[f[3]]-vs[f[0]])).length > 1e-5
    def front(fn, x, z):                                                                              # y del guscio davanti, alla x e alla quota date
        lo, hi = 0., 1.
        for _ in range(26):
            t = (lo+hi)/2; a = -math.pi/2; r_ = 1.
            for _ in range(8): p = fn(a, t); a += max(-.3, min(.3, (x-p.x)/max(.3, abs(p.y-cy))))
            if fn(a, t).z < z: lo = t
            else: hi = t
        return fn(a, t).y
    col_ = []; W, SH, BL = hx('#F2F7FC'), hx('#A9C6EA'), hx('#7FC4EA')
    def c_out(a, t, p): q = (.62+.42*t**.6)*(1+.10*n3((p.x*1.6, p.y*1.6, p.z*2), 1.)); k = min(1, .25+t*1.3); return tuple(lerp(s_, w, k)*q*1.05 for s_, w in zip(SH, W))
    def c_in(a, t, p): q = .80+.26*n3((p.x*2.4, p.y*2.4, p.z*2.4+3), 1.)-.12*(t < .12); return tuple(lerp(b, w, .30+.35*t)*q for b, w in zip(BL, W))
    dome(outer, L3(84, 34, 16), L3(30, 13, 7), False, c_out, 'o'); dome(inner, L3(40, 24, 14), L3(14, 8, 5), True, c_in, 'i')
    dome(outer, 48, 14, False, c_out, 'o', False); dome(inner, 36, 12, True, c_in, 'i', False)       # collisione: sempre alla stessa finezza, non dipende dal livello di dettaglio
    def tunnel(m, q_):
        T = []
        for i in range(m+1): b = math.pi*i/m; x, z = dw*math.copysign(abs(math.cos(b))**.77, math.cos(b)), dh*max(0, math.sin(b)); yo, yi = front(outer, x, z)-.05, front(inner, x, z)+.13; T.append([Vector((x*(1+.03*math.sin(7*j+i)*(0 < j < q_)), lerp(yo, yi, j/q_), z*(1+.02*math.sin(5*j+i)*(0 < j < q_)))) for j in range(q_+1)])
        return [p for l in T for p in l], [(i*(q_+1)+j, i*(q_+1)+j+1, (i+1)*(q_+1)+j+1, (i+1)*(q_+1)+j) for i in range(m) for j in range(q_)]
    m, q_ = L3(18, 10, 6), L3(6, 3, 2); vs, F = tunnel(m, q_); col_.append(tunnel(12, 2))
    o = getattr(mb, 't', None); mb.t = None; mb.add(vs, [f[::-1] for f in F], [uv(PLASTER, tri_wave(k_//(q_+1)*.16), .1+.5*(k_ % (q_+1))/q_) for k_ in range(len(vs))], [tuple(lerp(b, w, .75-.45*(k_ % (q_+1))/q_)*.92 for b, w in zip(BL, W)) for k_ in range(len(vs))], smooth=True); mb.t = o
    yo0 = front(outer, dw, .1); yi0 = front(inner, dw*.9, .1); fl = [Vector((math.cos(a)*ax*1.04, cy+math.sin(a)*ay*1.04, .012)) for a in (6.283*i/20 for i in range(20))]
    with tint(mb, '#CBDDF0'): mb.add([Vector((0, cy, .012))]+fl, [(0, 1+i, 1+(i+1) % 20) for i in range(20)], [uv(PLASTER, .5+.4*math.cos(i), .5+.4*math.sin(i)) for i in range(21)], [1.]+[.80]*20, smooth=False); mb.add([Vector((-dw, yo0-.5, .010)), Vector((dw, yo0-.5, .010)), Vector((dw, yi0+.35, .010)), Vector((-dw, yi0+.35, .010))], [(0, 1, 2, 3)], [uv(PLASTER, *p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))], [1.02, 1.02, .85, .85], smooth=False)
    # bordo dell'ingresso: blocchi tagliati e neve smossa
    lip = [(lambda x, z: Vector((x*1.10, front(outer, x, z)-.02, z*1.05)))(dw*math.copysign(abs(math.cos(b))**.77, math.cos(b)), dh*max(0, math.sin(b))) for b in (math.pi*i/10 for i in range(11))]; lip[0].z = lip[-1].z = -.1
    limb(mb, R, lip, lambda t: .135-.045*math.sin(math.pi*t)+.020*math.sin(t*23)+.014*math.sin(t*51), '#E4EEF8', 13, .09, .50, .3, 4, PLASTER)                         # labbro di neve battuta dalle mani
    for x, y, rz in ((-1.25, yo0-.55, 24), (-.98, yo0-.95, -30), (-1.62, yo0-.85, 60)): ice_block(mb, R, Vector((x, y, .13)), polar(1, rz, 0), Vector((0, 0, 1)), polar(1, rz+90, 0), .42, .26, .30)   # blocchi tolti scavando
    snow_bank(mb, R, lambda t: (lambda u: (Vector((u.x*AX*.98, cy+u.y*AY*.98, 0)), u))(polar(1, -68+316*t, 0)), 1.0, .34, 72)
    for sg in (-1, 1): [snow_drape(mb, R, lambda x, y: 0., sg*(1.02+.42*q+R.uniform(-.05, .05)), yo0-.18+.12*q, R.uniform(.34, .50), R.uniform(.26, .36), .30-.06*q, R.uniform(-20, 20)) for q in range(3)]
    with put(mb, 1.10, yo0-.12, 0, 0, -8), tint(mb, FWOOD): log(mb, R, (0, 0, -.1), (.06, 0, 1.30), .024, wob=.08); plank(mb, R, (0, -.02, .16), (.24, .03, .40), long=2)     # pala lasciata fuori
    icicles(mb, R, -.42, .42, front(outer, 0, dh*.9)+.10, dh-.03, 7)
    li = [(lambda x, z: Vector((x*1.02, front(inner, x, z)+.06, z*1.01)))(dw*math.copysign(abs(math.cos(b))**.77, math.cos(b)), dh*max(0, math.sin(b))) for b in (math.pi*i/14 for i in range(15))]; li[0].z = li[-1].z = -.08
    limb(mb, R, li, lambda t: .085+.010*math.sin(t*31), '#9FC4E6', 9, .09, .22, .3, 9, PLASTER)                          # spigolo smussato fra stanza e cunicolo
    # dentro
    with put(mb, -.78, cy+.36, 0, 82):                                                                # giaciglio di neve con pelli
        with tint(mb, '#D6E4F2'): plank(mb, R, (0, 0, .13), (1.75, .86, .26), long=0, bev=.05)
        two_faced(mb, lambda u, v: Vector((lerp(-.90, .90, u), lerp(-.50, .47, v), .285+.03*n3((u*5, v*4, 2), 1.)-.20*max(0, (abs(v-.5)-.40)/.10)*(v < .5))), L3(16, 8, 3), L3(12, 6, 3), HIDES[0], lambda u, v: 1.+.3*n3((u*7, v*7, 4), 1.), .014)
        hide_roll(mb, R, (.66, .0, .28), .66, .13, '#D8C4A0', 90); two_faced(mb, lambda u, v: Vector((lerp(-.86, .10, u), lerp(-.42, .46, v), .335+.05*math.sin(u*6+v*3)*.6+.02)), L3(10, 5, 2), L3(8, 4, 2), '#4A6478', lambda u, v: 1.+.2*math.sin(u*9), .012)
    if C.lod < 2: [lam(mb, Vector((-.78+R.uniform(-.40, .40), cy+.36+R.uniform(-.80, .55), .325)), Vector((R.gauss(0, 1), R.gauss(0, 1), .5)), R.uniform(.05, .10), .014, hx(R.choice(('#8E6A4A', '#B08C66', '#6B4C38'))), 1.) for _ in range(L3(70, 16, 0))]
    with put(mb, .92, cy+.42, 0):                                                                     # lampada di pietra su un ceppo di ghiaccio
        ice_block(mb, R, Vector((0, 0, .19)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), .52, .38, .42)
        with put(mb, 0, 0, .38), tint(mb, '#5A5856'): lathe(mb, [(.13, 0, .6), (.20, .035, .9), (.21, .075, 1.05), (.17, .07, .7), (0, .035, .4)], PLASTER, n=L3(16, 10, 6))
        embers(mb, R, 0, 0, .425, .16, .16, 9, .20)
    goods(mb, R, 0, (('basket', .95, cy-.30),)); hide_roll(mb, R, (.45, cy+.98, .0), .62, .15, '#9A7A58', 8)
    with put(mb, .30, cy+.15, .02, 25):                                                                # la cassetta da scrivano
        with tint(mb, '#5A3E2C'): plank(mb, R, (0, 0, .055), (.40, .28, .11), long=0, bev=.01)
        with tint(mb, '#E8DFC8'): plank(mb, R, (-.04, .0, .118), (.24, .18, .012), Matrix.Rotation(.2, 4, 'Z'), long=0)
        rod(mb, R, (.12, -.08, .118), (.17, .08, .118), .006)
    V_, F_ = [], []; k0 = 0
    for vs, F in col_: V_ += [tuple(p) for p in vs]; F_ += [tuple(k0+i for i in f) for f in F]; k0 += len(vs)
    return mb, [('mesh', V_, F_), ((-1.25, cy-.55, 0), (-.32, cy+1.15, .30), 'rot', 0), ((.62, cy+.15, 0), (1.25, cy+.68, .45), 'rot', 0)]


FLOE_COAST = {"floe_umiak": floe_umiak, "floe_kayak": floe_kayak, "floe_jetty_300": jetty('mid'), "floe_jetty_end": jetty('end'), "floe_jetty_ramp": jetty_ramp, "floe_hull_shed": floe_hull_shed, "floe_sled_shop": floe_sled_shop, "floe_ice_house": floe_ice_house, "floe_outpost": floe_outpost,
              "floe_hide_rack": floe_hide_rack, "floe_harpoon_stand": floe_harpoon_stand, "floe_log_pile": floe_log_pile, "floe_drum": floe_drum, "floe_breathing_hole": floe_breathing_hole, "floe_wolf_tracks": floe_wolf_tracks, "floe_snowbank_den": floe_snowbank_den}
FLOE_COAST = {n_: no_skirt(f_) for n_, f_ in FLOE_COAST.items()}
