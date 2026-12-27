# ---------- The Floe: la grotta della nave congelata (vedute concept 187 e 186): nave nel ghiaccio, grande volta di ghiaccio, guglia, gabbia di costole di balena
HULL_W, HULL_D, CASTLE, SAIL = ('#4A4256', '#3C3A52', '#564A5A'), '#2C2A40', ('#7A5640', '#6A4A3A'), ('#C8C0B0', '#B4ACA0')
def ice_drip(mb, R, p, h, r=.05):
    """Ghiacciolo appeso in p, lungo h."""
    ice_spike(mb, R, p, -h, r, n=4, zr=(p[2]-h*1.6, p[2]+.05))
def floe_frozen_ship(R):
    """Nave di legno prigioniera del ghiaccio, lunga 17 m col bompresso: prua a -X, castello di poppa, albero alto 10 m con pennone, coffa e vele stracciate, ghiaccioli dalle murate."""
    mb = MB(); X0, X1, BH = -5.4, 6.2, 2.5
    half = lambda u: BH*max(.035, math.sin(min(1, u/.52)*math.pi/2)**.75)*(1-.30*max(0, (u-.6)/.4)**2)
    sheer = lambda u: 2.75+2.0*max(0, 1-u/.40)**2+.75*max(0, (u-.62)/.38)
    keel = lambda u: .05+2.4*max(0, 1-u/.22)**2+.5*max(0, (u-.85)/.15)**2
    def hp(u, v, sg, o=0.):
        u, v = min(1, max(0, u)), min(1, max(0, v))
        return Vector((lerp(X0, X1, u)-1.0*v*max(0, 1-u/.2), sg*(half(u)*math.sin(v*math.pi/2)**.55+o), lerp(keel(u), sheer(u), v**1.25)))
    nu, ns = L3(30, 16, 8), L3(11, 8, 4)
    for sg in (-1, 1):
        for k in range(ns):                                                                         # fasciame a corsi sovrapposti, qualche tavola sfondata
            v0, v1 = k/ns, (k+1)/ns; col = R.choice(HULL_W); q = R.uniform(0, 30)
            f = lambda u, v, v0=v0, v1=v1, sg=sg: hp(u, lerp(v0, v1+.012, v), sg, .075*(1-v))
            with tint(mb, col): painted(mb, M_WOOD, lambda: sheet(mb, f, nu, 1, PLASTER, lambda u, v, q=q: (.74+.36*v)*(1+.20*n3((u*14+q, v, 2), 1.)), lambda u, v: (tri_wave(u*6), .1+.8*v), flip=sg > 0, smooth=False))
        for v, r_ in ((1.0, .16), (.72, .11), (.45, .09)):                                          # capo di banda e cinte
            woody(mb, R, [hp(u/8, v, sg, .10) for u in range(9)], r_, r_*.9, HULL_D if v < 1 else '#6E5A52', n=8, groove=.15, tip=False, frost=.0)
        for i in range(L3(15, 9, 0)):                                                               # scalmi e candelieri sopra la murata
            u = .06+.90*i/L3(15, 9, 1); p = hp(u, 1, sg, .02); woody(mb, R, [p-Vector((0, 0, .1)), p+Vector((0, 0, R.uniform(.35, .62)))], .08, .06, HULL_D, n=6, tip=False)
        woody(mb, R, [hp(u, 1, sg, .03)+Vector((0, 0, .50)) for u in (.62, .72, .82, .91, 1.0)], .085, .08, '#6E5A52', n=7, tip=False, frost=.35)
        for i in range(L3(34, 18, 6)):                                                              # ghiaccioli dalla murata e dalle cinte
            u = R.uniform(.04, .98); v = R.choice((1.0, 1.0, .72, .45)); p = hp(u, v, sg, .15); ice_drip(mb, R, p-Vector((0, 0, .05)), R.uniform(.25, 1.1)*(1 if v > .5 else .6), R.uniform(.04, .09))
        for i in range(L3(4, 4, 2)):                                                                # portelli scuri
            u = .34+.14*i; p = hp(u, .60, sg, .10)
            with tint(mb, '#17162A'): plank(mb, R, tuple(p), (.42, .09, .36))
    n = L3(8, 6, 3)                                                                                 # specchio di poppa con due finestre calde
    for k in range(n):
        v0, v1 = k/n, (k+1)/n; f = lambda u, v, v0=v0, v1=v1: hp(1, lerp(v0, v1, v), 1).lerp(hp(1, lerp(v0, v1, v), -1), u)+Vector((.12*math.sin(math.pi*u), 0, 0))
        with tint(mb, CASTLE[k % 2]): painted(mb, M_WOOD, lambda: sheet(mb, f, L3(8, 4, 2), 1, PLASTER, .95, smooth=False))
    for y in (-.8, .8):
        with tint(mb, '#E8A050'): plank(mb, R, (X1+.16, y, sheer(1)-.85), (.06, .55, .6))
        for dz in (-.33, .33): woody(mb, R, [(X1+.2, y-.36, sheer(1)-.85+dz), (X1+.2, y+.36, sheer(1)-.85+dz)], .06, .06, HULL_D, n=6, tip=False)
    for sg in (-1, 1): woody(mb, R, [hp(1, 1, sg, .06)-Vector((0, 0, .2)), hp(1, 1, sg, .06)+Vector((.12, 0, 1.0))], .14, .11, CASTLE[1], n=8, tip=False)
    woody(mb, R, [hp(1, 1, -1, .06)+Vector((.1, 0, .9)), Vector((X1+.3, 0, sheer(1)+1.15)), hp(1, 1, 1, .06)+Vector((.1, 0, .9))], .11, .11, '#6E5A52', n=8, tip=False, frost=.8)
    deck = lambda u, v: Vector((lerp(X0, X1, lerp(.02, 1, u)), lerp(-1, 1, v)*half(lerp(.02, 1, u))*.98, sheer(lerp(.02, 1, u))-.32))
    with tint(mb, '#5A4A50'): painted(mb, M_WOOD, lambda: sheet(mb, deck, nu, L3(6, 3, 2), PLASTER, lambda u, v: .8+.3*((int(v*6)) % 2), smooth=False))
    face = lambda u, v: Vector((lerp(X0, X1, .66), lerp(-1, 1, u)*half(.66)*.96, lerp(sheer(.66)-.4, sheer(.66)+1.0, v)))    # fronte del castello con la porta
    with tint(mb, CASTLE[0]): painted(mb, M_WOOD, lambda: sheet(mb, face, L3(10, 5, 2), 2, PLASTER, lambda u, v: .72+.4*(int(u*10) % 2), flip=True, smooth=False))
    with tint(mb, '#17162A'): plank(mb, R, (lerp(X0, X1, .66)-.04, 0, sheer(.66)+.3), (.08, .8, 1.1))
    woody(mb, R, [face(0, 1), face(.5, 1.06), face(1, 1)], .13, .13, '#6E5A52', n=8, tip=False, frost=.7)
    woody(mb, R, [(X0+.2, 0, 3.9), (X0-1.8, 0, 5.2), (X0-4.2, 0, 7.0)], .24, .08, HULL_D, n=10, frost=.5)                  # bompresso
    woody(mb, R, [(X0+.3, 0, .9), (X0-.45, 0, 2.6), (X0-.85, 0, 4.2), (X0-1.05, 0, 5.0)], .24, .14, HULL_D, n=10, tip=False)   # ruota di prua
    for i in range(L3(10, 6, 3)): t = (i+.5)/L3(10, 6, 3); ice_drip(mb, R, Vector((X0+.2, 0, 3.9)).lerp(Vector((X0-4.2, 0, 7.0)), t)-Vector((0, 0, .1)), R.uniform(.35, 1.0), .06)
    mx = .3; top = Vector((mx+.15, 0, 10.4))
    woody(mb, R, [(mx, 0, 1.5), (mx+.05, 0, 5.5), top], .34, .14, '#4A3A40', n=12, groove=.15, tip=False)
    yd = Vector((.86, .50, 0)).normalized()
    def yard(z, L, r):
        c = Vector((mx+.1, 0, z))+Vector((-.3, .22, 0)); a, b = c-yd*L, c+yd*L
        woody(mb, R, [a, c, b], r, r*.8, '#4A3A40', n=8, tip=False, frost=.7); fl_lash(mb, c, (0, 0, 1), r*1.7, 4, .045)
        for i in range(L3(12, 7, 3)): t = (i+R.random())/L3(12, 7, 3); ice_drip(mb, R, a.lerp(b, t)-Vector((0, 0, r*.6)), R.uniform(.2, .7), .045)
        return a, b
    def sail(a, b, drop, holes, sd):
        ns_ = L3(12, 8, 4); nrm = Vector((-yd.y, yd.x, 0)); K = [R.uniform(.45, 1.0) if i % 5 != holes else R.uniform(.25, .45) for i in range(ns_+1)]
        for i in range(ns_):
            def f(u, v, i=i):
                s = (i+u)/ns_; d = drop*lerp(K[i], K[i+1], u)*(1 if .08 < u < .92 else .84)
                return a.lerp(b, .04+.92*s)-Vector((0, 0, .1+d*v))+nrm*(.55*math.sin(math.pi*s)*math.sin(math.pi*min(1, v*.8))+.10*math.sin(s*23+v*4+sd))
            for fl, off, k in ((False, .012, 1.), (True, -.012, .86)):
                with tint(mb, SAIL[i % 2]): sheet(mb, lambda u, v: f(u, v)+nrm*off, 2, L3(6, 4, 2), PLASTER, lambda u, v: k*(1.12-.34*v+.14*n3((u*3+i, v*4, sd), 1.)), flip=fl, smooth=False)
    a1, b1 = yard(8.7, 3.6, .15); sail(a1, b1, 2.6, 1, 3)
    a2, b2 = yard(5.7, 3.0, .13); sail(a2, b2, 1.1, 2, 9)
    with tint(mb, HULL_D): lathe(mb, [(0, 0, .6), (.55, .04, .8), (.78, .55, 1.1), (.70, .57, .8), (.52, .14, .5), (0, .14, .5)], PLASTER, (mx+.13, 0, 9.3), n=L3(14, 10, 7))
    snow_heap(mb, R, mx+.13, 0, .5, .5, .14, 0, 9.5)
    woody(mb, R, [top, top+Vector((.05, 0, .9))], .09, .04, '#4A3A40', n=7)
    for k in range(L3(6, 3, 0)): ice_drip(mb, R, Vector((mx+.13+.7*math.cos(k), .7*math.sin(k), 9.75)), R.uniform(.3, .6), .05)
    for sg in (-1, 1):                                                                              # sartie con le griselle
        ends = [hp(u, 1, sg, .12) for u in (.50, .57, .64)]
        for e in ends: cord(mb, [top-Vector((0, 0, 1.2)), e], .030, '#2A2430')
        for i in range(L3(9, 5, 0)):
            t = .28+.68*i/L3(9, 5, 1); cord(mb, [(top-Vector((0, 0, 1.2))).lerp(ends[0], t), (top-Vector((0, 0, 1.2))).lerp(ends[2], t)], .018, '#2A2430')
    for a, b in ((top, Vector((X0-4.1, 0, 6.95))), (top, Vector((X1+.3, 0, sheer(1)+1.15))), (a1, hp(.12, 1, -1)), (b1, hp(.9, 1, 1))):
        cord(mb, [a, a.lerp(b, .5)-Vector((0, 0, .35)), b], .026, '#2A2430')
        for i in range(L3(6, 3, 0)): t = (i+R.random())/L3(6, 3, 1); ice_drip(mb, R, a.lerp(b, t)-Vector((0, 0, 1.4*t*(1-t))), R.uniform(.12, .4), .03)
    for i in range(L3(16, 10, 5)):                                                                  # neve in coperta e lungo le murate
        u = R.uniform(.08, .95); p = deck(u, R.uniform(.08, .92)); snow_heap(mb, R, p.x, p.y, R.uniform(.35, .8), R.uniform(.25, .55), R.uniform(.12, .3), R.uniform(0, 90), p.z)
    for sg in (-1, 1):
        snow_strip(mb, R, lambda t: hp(lerp(.04, .98, t), 1, sg, .02)+Vector((0, 0, .08)), 22, (.14, .28), .14)
        for i in range(L3(15, 9, 4)):                                                               # il ghiaccio che sale attorno allo scafo
            u = (i+R.random())/L3(15, 9, 4); h = R.uniform(.6, 2.0); p = hp(u, .2, sg, .35)
            ice_spike(mb, R, (p.x, p.y+sg*R.uniform(0, .25), -.05), h, h*R.uniform(.24, .40), (R.uniform(-.25, .25), sg*R.uniform(.05, .4)), zr=(-.4, h*1.15))
        for i in range(L3(7, 5, 2)): x = lerp(X0, X1, (i+R.random())/L3(7, 5, 2)); ice_slab(mb, R, x, sg*R.uniform(2.6, 3.0), R.uniform(.55, 1.0), R.uniform(.4, .65), R.uniform(.05, .22), .35, R.uniform(0, 180), R.uniform(-14, 14))
        snow_strip(mb, R, lambda t: Vector((lerp(X0, X1+.5, t), sg*R.uniform(2.3, 2.9), -.04)), 12, (.35, .7), .22)
    for x, y, h in ((X1+.7, .9, 1.7), (X1+.6, -1.1, 1.2), (X0+.2, .5, 2.3), (X0+.6, -.8, 1.6), (X0-.5, -.1, 1.2)): ice_spike(mb, R, (x, y, -.05), h, h*.3, (R.uniform(-.2, .2), R.uniform(-.2, .2)))
    return mb, [((-5.0, -1.3, -.1), (-2.5, 1.3, 4.0)), ((-2.5, -2.6, -.1), (4.0, 2.6, 3.2)), ((4.0, -2.3, -.1), (6.6, 2.3, 4.2))]
def floe_glacier_vault(R):
    """Grande volta del ghiacciaio: bocca larga 20 m e alta 12,5, profonda 12 m, creste di ghiaccio innevate fino a 17 m e ghiaccioli. Fronte a y = 0, la cavita' va verso +Y."""
    mb = MB(); aw, ah, D = 10.0, 12.5, 12.0; nU, nD = L3(48, 26, 14), L3(12, 7, 4)
    def arch(u, d):
        a = math.pi*u; u_ = u in (0, 1); k = 1-.22*d**1.5; j = .8*n3((math.cos(a)*2.4, math.sin(a)*2.4, d*3+2), 1.)+round(n3((u*9, d*4, 3), 1.)*4)/4*.6*(1-.5*(d == 0))
        return Vector((-math.copysign(abs(math.cos(a))**.82, math.cos(a))*(aw+j)*k, d*D, 0 if u_ else math.sin(a)**.70*(ah+j)*k))
    def grid(P_, tone, col, inside, snow_=2., mat=M_ICE):
        a, b = len(P_)//2, len(P_[0])//2; n = (P_[a+1][b]-P_[a][b]).cross(P_[a][b+1]-P_[a][b]); rock_grid(mb, R, P_, tone, snow_, col, n.dot(inside-P_[a][b]) < 0 if inside else False, -2, mat=mat)
    V_ = [[arch(i/nU, j/nD) for j in range(nD+1)] for i in range(nU+1)]                             # volta interna: piu' scura verso il fondo
    grid(V_, [[(1.15-.65*p.y/D+.25*n3((p.x*.5, p.y*.5, p.z*.5), 1.), .4) for p in c] for c in V_], '#2F86BC', Vector((0, D/2, 3)))
    nx, nz = L3(24, 14, 8), L3(10, 6, 4); cb = crag(R, -10, 10, 0, 12, (2.0, 2.6), amp=.7)
    def bw(i, j):                                                                                   # parete di fondo
        e = arch(i/nx, 1); x, z = e.x, e.z*j/nz; return Vector((x, D-(cb(x, z)[0]*.9+1.0)*min(1, j/2)*0+(.2-cb(x, z)[0])*(0 < j < nz)*(0 < i < nx), z))
    B_ = [[bw(i, j) for j in range(nz+1)] for i in range(nx+1)]
    grid(B_, [[(.50+.45*cb(p.x, p.z)[1]*max(0, 1-p.z/9), cb(p.x, p.z)[2]) for p in c] for c in B_], '#24699E', Vector((0, 0, 4)))
    for sg in (-1, 1):                                                                             # due gallerie buie sul fondo
        with tint(mb, '#0C2A48'): sheet(mb, lambda u, v, sg=sg: Vector((sg*4.6+(1.7*v)*math.cos(math.pi*u), D-.95, (3.6*v)*math.sin(math.pi*u))), L3(10, 7, 5), 1, PLASTER, lambda u, v: 1.2-.4*v, flip=False)
        for k in range(L3(9, 6, 3)):
            a = math.pi*(k+.5)/L3(9, 6, 3); ice_spike(mb, R, (sg*4.6+1.9*math.cos(a), D-.9, 3.9*math.sin(a)-.2), 1.0, .42, (math.cos(a)*.5, -.2))
    nR = L3(10, 6, 3); cr = crag(R, -15, 15, -.4, 18, (2.4, 3.2), amp=.95)
    def rocky(u, v):
        u = min(1, max(0, u)); i = arch(u, 0); a = math.pi*u; q = 1+.20*n3((math.cos(a)*2.3, math.sin(a)*2.3, 6), 1.)+.08*n3((math.cos(a)*6, math.sin(a)*6, 2), 1.)
        X = -math.copysign(abs(math.cos(a))**.66, math.cos(a))*13.6*q; Z = 0 if u in (0, 1) else 15.6*math.sin(a)**.56*q
        x, z = lerp(i.x, X, v), lerp(i.z, Z, v); return Vector((x, -1.2*math.sin(math.pi*v)*(v > 0)+1.6*v**2-cr(x, z)[0]*min(1, v*3)*.9, z))
    W = [[rocky(i/nU, j/nR) for j in range(nR+1)] for i in range(nU+1)]; front = (W[nU//2+1][nR//2]-W[nU//2][nR//2]).cross(W[nU//2][nR//2+1]-W[nU//2][nR//2]).y > 0
    rock_grid(mb, R, W, [[cr(p.x, p.z)[1:] for p in c] for c in W], .60, '#63B6E2', front, -2, mat=M_ICE)
    nB = L3(9, 6, 3); Bk, TB = [], []                                                              # dorso innevato che scende dietro
    for i in range(nU+1):
        a = W[i][nR]; c = []
        for j in range(nB+1):
            t = j/nB; g = min(1, t*4); y = a.y+(D+3.5-a.y)*t; z = max(0, a.z*(1-.30*t*t)+g*(a.z > .5)*(1.6*n3((a.x*.22, y*.3, 7), 1.)+.5*n3((a.x*.8, y*.8, 1), 1.)))
            c.append(Vector((a.x*(1-.06*t), y, z)))
        Bk.append(c); TB.append([(.95+.3*n3((p.x*.4, p.y*.4, p.z*.4), 1.), .4) for p in c])
    up = (Bk[nU//2+1][1]-Bk[nU//2][1]).cross(Bk[nU//2][2]-Bk[nU//2][1]).z < 0
    rock_grid(mb, R, Bk, TB, .46, '#63B6E2', up, -2, mat=M_ICE)
    ends = [c[nB] for c in Bk]; T = [[Vector((p.x, p.y+1.2*math.sin(math.pi*t), p.z*(1-t))) for t in (0, .25, .5, .75, 1)] for p in ends]     # parete di tergo
    rock_grid(mb, R, T, [[(.85, .4)]*5 for _ in T], .7, '#4E9CCB', (T[nU//2+1][1]-T[nU//2][1]).cross(T[nU//2][2]-T[nU//2][1]).y < 0, -2, mat=M_ICE)
    for i in range(L3(15, 11, 6)):                                                                  # creste aguzze in cima e ai fianchi
        u = .05+.90*(i+R.uniform(.2, .8))/L3(15, 11, 6); p = rocky(u, .96); h = R.uniform(1.8, 3.8); lean = -math.cos(math.pi*u)*.42
        ice_spike(mb, R, (p.x, p.y+R.uniform(.4, 2.2), p.z-1.0), h, R.uniform(.9, 1.7), (lean, R.uniform(-.08, .15)), zr=(p.z-3, p.z+h))
    for sg in (-1, 1):                                                                             # blocchi appoggiati ai piedi della bocca, fuori dal passo
        for x, y, h, r in ((11.6, -1.2, 6.5, 1.5), (13.4, -.4, 4.2, 1.5), (12.4, -2.4, 2.6, 1.1), (10.9, -2.2, 1.4, .7), (14.4, 1.4, 5.0, 1.3)):
            ice_spike(mb, R, (sg*x, y, -.1), h*R.uniform(.85, 1.15), r, (sg*R.uniform(.05, .22), R.uniform(-.1, .1)), zr=(-1, h*1.1))
        for i in range(L3(9, 6, 3)): y = R.uniform(.5, D-1); h = R.uniform(.5, 1.6); ice_spike(mb, R, (sg*aw*(1-.22*(y/D)**1.5)*.95, y, -.05), h, h*.34, (-sg*.15, 0), zr=(-.4, h*1.2))
        snow_strip(mb, R, lambda t: Vector((sg*R.uniform(9.8, 14), lerp(-3, -.6, t), -.05)), 10, (.6, 1.3), .45)
    for i in range(L3(96, 48, 16)):                                                                 # frangia di ghiaccioli all'orlo, a gruppi
        u = R.uniform(.12, .88); p = arch(u, 0); h = R.uniform(.3, 1.2)+2.4*max(0, n3((u*14, 1, 2), 1.)); h = min(h, max(.4, p.z-5.0))
        if p.z > 4.5: ice_drip(mb, R, (p.x*.995, R.uniform(-.35, .25), p.z+.15), h, .07+h*.075)
    for i in range(L3(60, 26, 6)):
        u = R.uniform(.22, .78); d = R.uniform(.1, .85); p = arch(u, d); h = R.uniform(.4, 1.6)*(1-.4*d)
        ice_drip(mb, R, (p.x*.985, p.y, p.z-.05), h, R.uniform(.09, .2))
    for i in range(L3(24, 14, 0)): x = R.uniform(-8.5, 8.5); y = R.uniform(-1.5, D-1); ice_slab(mb, R, x, y, R.uniform(.8, 1.7), R.uniform(.6, 1.2), R.uniform(-.01, .02), .1, R.uniform(0, 180), R.uniform(-.8, .8), False)
    blade(mb, R, (0, D, 0), .03, .01, 0, 0, 1, 1.)
    k = L3(16, 16, 16); C_ = [tuple(arch(i/k, d)) for d in (0, .5, 1) for i in range(k+1)]; m = k+1
    F = [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(2) for i in range(k)]; n0 = len(C_)
    C_ += [tuple(rocky(i/k, 1)) for i in range(m)]; F += [(i, n0+i, n0+i+1, i+1) for i in range(k)]; n1 = len(C_)
    C_ += [(C_[2*m+i][0], D, 0) for i in range(m)]; F += [(2*m+i, 2*m+i+1, n1+i+1, n1+i) for i in range(k)]
    return mb, [('mesh', C_, F)]+[((sg*11.6-1.0, -2.0, -.1), (sg*11.6+1.0, -.3, 4.0)) for sg in (-1, 1)]
def floe_ice_spire(R):
    """Guglia di ghiaccio alta 12 m: lame aguzze serrate attorno alla maggiore, lastre spezzate e neve al piede."""
    mb = MB()
    for x, y, h, r, l in ((0, 0, 11.5, 1.75, (.04, .02)), (-1.5, .3, 7.4, 1.15, (-.09, 0)), (1.6, -.1, 6.0, 1.2, (.12, -.02)), (.7, 1.3, 8.2, 1.1, (.05, .08)), (-.6, -1.3, 4.2, .9, (-.06, -.14)), (2.9, .6, 3.4, .8, (.2, .05)), (-3.0, -.4, 3.8, .85, (-.2, -.04)), (1.3, -1.5, 2.3, .65, (.14, -.2))):
        ice_spike(mb, R, (x, y, 0), h, r, l, n=5, zr=(-2., h*1.05))
        if C.lod < 2 and h > 5: ice_spike(mb, R, (x+r*.55, y-r*.45, 0), h*.55, r*.55, (l[0]+.05, l[1]-.05), n=4, zr=(-1., h*.8))
    for i in range(L3(14, 9, 4)): a = 6.28*(i+R.random()*.6)/L3(14, 9, 4); h = R.uniform(.6, 1.8); ice_spike(mb, R, (math.cos(a)*R.uniform(2.8, 3.8), math.sin(a)*R.uniform(1.9, 2.6), -.05), h, h*.32, (math.cos(a)*.3, math.sin(a)*.3))
    for i in range(L3(10, 7, 3)): a = 6.28*(i+R.random()*.6)/L3(10, 7, 3); ice_slab(mb, R, math.cos(a)*4.1, math.sin(a)*2.9, R.uniform(.7, 1.3), R.uniform(.5, .9), R.uniform(.08, .3), .45, R.uniform(0, 180), R.uniform(-14, 14))
    snow_strip(mb, R, lambda t: Vector((3.2*math.cos(6.28*t), 2.2*math.sin(6.28*t), -.05)), 18, (.5, 1.0), .35)
    blade(mb, R, (0, -2, 0), .03, .01, 0, 0, 1, 1.)
    return mb, [((-2.4, -1.4, -.1), (2.4, 1.6, 3.5)), ((-1.2, -.9, 3.5), (1.2, 1.2, 8.0)), ((-3.6, -1.0, -.1), (-2.4, .4, 2.5)), ((2.4, -.2, -.1), (3.5, 1.2, 2.5))]
def floe_rib_vault(R):
    """Gabbia di balena in piedi sopra l'accampamento: sette paia di costole che si chiudono sulla spina a 8 m, vertebre in cima, due mascelle erette e pelli appese. Luce di 12 m: si passa lungo Y."""
    mb = MB(); n = 7; bx = []; ys = [lerp(-6.0, 6.0, i/(n-1)) for i in range(n)]
    wide = lambda y: 6.7*(1-.20*(abs(y)/6.6)**2); high = lambda y: 8.0*(1-.22*((y-.8)/7.2)**2)
    for i, y in enumerate(ys):
        w, H = wide(y), high(y)
        for sg in (-1, 1):
            j = R.uniform(-.12, .12)
            P_ = [(sg*(w-.35), y+j, -.4), (sg*w, y+j, H*.22), (sg*w*.95, y+j*.6, H*.52), (sg*w*.74, y, H*.77), (sg*w*.42, y, H*.95), (sg*.25, y, H)]
            painted(mb, M_BONE, lambda: bone(mb, R, P_, (.27, .34, .31, .27, .23, .20), TUSK if i % 2 else BONE, seg=L3(6, 3, 2), flat=.75))
            for z, r in ((H*.22, .36),):
                if i % 2 == 0: fl_lash(mb, (sg*w, y+j, z), (0, 0, 1), r, 4, .05)
            snow_heap(mb, R, sg*(w-.1), y, R.uniform(.7, 1.1), R.uniform(.5, .8), R.uniform(.3, .5), R.uniform(0, 90))
            bx.append(((sg*(w-.1)-.45, y-.35, -.3), (sg*(w-.1)+.45, y+.35, 3.0)))
    spine = lambda y: Vector((0, y, high(y)))
    painted(mb, M_BONE, lambda: bone(mb, R, [spine(y) for y in (-6.6, -4, -2, 0, 2, 4, 6.6)], (.20, .30, .34, .34, .34, .30, .20), BONE, seg=L3(5, 3, 2)))
    m = L3(17, 13, 9)
    for i in range(m):
        y = lerp(-6.5, 6.5, i/(m-1)); p = spine(y); s = 1-.25*(abs(y)/6.6)**2
        with tint(mb, BONE):
            painted(mb, M_BONE, lambda: lathe(mb, [(0, -.1, .8), (.36*s, -.05, .9), (.30*s, .18, .8), (.40*s, .40, 1.0), (0, .44, .95)], PLASTER, tuple(p), n=L3(10, 7, 5)))
        painted(mb, M_BONE, lambda: bone(mb, R, [p+Vector((0, 0, .25)), p+Vector((0, .08, .85*s)), p+Vector((0, .22, 1.30*s))], (.17*s, .13*s, .11*s), TUSK, seg=L3(3, 2, 1), flat=.5))
        if C.lod < 2: painted(mb, M_BONE, lambda: [bone(mb, R, [p+Vector((0, 0, .1)), p+Vector((sg*.55*s, .06, .35)), p+Vector((sg*.95*s, .1, .30))], (.13, .10, .07), BONE, seg=2, flat=.6) for sg in (-1, 1)])
    for y in (-6.0, -2.0, 2.0): fl_lash(mb, spine(y)+Vector((0, .05, 0)), (0, 1, 0), .46, 6, .06)
    for y, sd in ((-6.2, 1.), (.0, 4.)):                                                            # legni incrociati legati al colmo
        for sg in (-1, 1): woody(mb, R, [spine(y)+Vector((-sg*1.2, -.35, -.55)), spine(y)+Vector((0, -.45, .0)), spine(y)+Vector((sg*1.3, -.35, .55))], .10, .06, DEAD_D, n=8, frost=.4)
    y0 = -6.25; H0 = high(y0)
    pelt(mb, R, lambda u, v: Vector((lerp(-1.5, 1.5, u)*(1-.25*v), y0-.35-.1*math.sin(math.pi*u), H0-.25-.9*(2*u-1)**2*.5-v*(1.4+.4*math.sin(u*7)))), '#B8AC98', k=12, h=.45)
    for x, z in ((-3.2, .86), (3.0, .88), (-4.6, .72)):
        p = Vector((x, -6.0, H0*z)); q = p-Vector((0, .1, R.uniform(1.0, 1.7))); cord(mb, [p, q], .025, '#4A3424'); fur_charm(mb, R, q, 1.1)
    for sg, x, h, lean in ((-1, -9.0, 8.6, 1.9), (-1, -6.2, 8.0, -.9)):                             # mascelle erette davanti al fianco sinistro
        P_ = [(x, -6.8, -.5), (x-lean*.18, -6.8, h*.35), (x-lean*.02, -6.8, h*.7), (x+lean*.75, -6.8, h)]
        tusk(mb, R, P_, (.42, .38, .26, .05))
        for z in (1.2, 1.5): fl_lash(mb, (x-lean*.1, -6.8, z), (0, 0, 1), .44, 4, .05)
        icy_foot(mb, R, .7, 5, .9, 5, x, -6.8); bx.append(((x-.5, -7.3, -.3), (x+.5, -6.3, 3.0)))
    woody(mb, R, [(-9.6, -6.85, 4.9), (-7.6, -6.95, 4.6), (-5.7, -6.85, 4.8)], .12, .10, DEAD, n=8, frost=.6, tip=False)
    pelt(mb, R, lambda u, v: Vector((lerp(-8.5, -6.9, u)*1.0, -7.0-.12*math.sin(math.pi*u), 4.55-v*(1.6+.3*math.sin(u*9)))), '#8C7860', k=8, h=.35)
    for x in (-8.4, -7.0): fl_lash(mb, (x, -6.97, 4.65), (1, 0, 0), .13, 3, .035)
    for sg in (-1, 1): snow_strip(mb, R, lambda t: Vector((sg*(wide(lerp(-6, 6, t))+R.uniform(.1, .6)), lerp(-6.5, 6.5, t), -.05)), 14, (.4, .8), .28)
    cord(mb, [spine(-6.0), spine(-6.0)-Vector((0, .1, .6))], .03, '#4A3424'); blade(mb, R, (0, 0, -.1), .03, .01, 0, 0, 1, 1.)
    return mb, bx
FLOE_SHIPCAVE = {n_: no_skirt(f_) for n_, f_ in (("floe_frozen_ship", floe_frozen_ship), ("floe_glacier_vault", floe_glacier_vault), ("floe_ice_spire", floe_ice_spire), ("floe_rib_vault", floe_rib_vault))}
