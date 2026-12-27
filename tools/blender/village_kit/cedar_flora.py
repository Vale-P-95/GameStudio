# ---------- Cedar Deep: ceppi e tronchi speciali, piante posate a mano, acqua e guadi (tavole concept 101, 102 e 103 del cedar del 23/12).
# Niente alberi ne' erbe sparse (li fa la vegetazione). Niente acqua nel modello: la mette lo shader in Godot, le quote sono nelle docstring.
# Fronte -Y, origine a terra, metri. Riusa rocce, muschio e radici di cedar_stones.py e i tronchi di cedar_rites.py.
FL_STONE = ('#59607A', '#4F5670', '#646A80', '#545A6E', '#6A6E7C')
FL_BARK, FL_WOOD, FL_PALE, FL_DARK, FL_INSIDE = '#A04E2C', '#8A4A30', '#E0A868', '#4A2A1E', '#4A3A5E'
FL_NEEDLE = ('#1F3822', '#2A4A28', '#35582C', '#446A30')
FL_LEAF = ('#2F5A22', '#3F6E28', '#54862E', '#6E9A34')
def fl_col(h, k=1.): return tuple(q*k for q in hx(h))
def fl_tri(mb, pts, col, mat=2, shades=None):
    """Faccia sottile a tinta unita nella superficie delle foglie (doppia faccia, senza contorno)."""
    o = getattr(mb, 't', None); mb.t = None; c = hx(col) if isinstance(col, str) else col
    mb.add(pts, [tuple(range(len(pts)))], [uv(PLASTER, .5, .5)]*len(pts), [tuple(q*(shades[i] if shades else 1.) for q in c) for i in range(len(pts))], mat=mat, smooth=False); mb.t = o
# ----- fogliame
def fl_pad(mb, R, p, az, L, droop=.28, col=None):
    """Ramo di cedro a ventaglio: nervatura che scende e aghi a pettine in lamine."""
    p = Vector(p); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); n = L3(9, 5, 2); col = col or R.choice(FL_NEEDLE)
    P_ = [p+d*L*t+Vector((0, 0, L*(.22*math.sin(t*2.4)-droop*t*t))) for t in (i/n for i in range(n+1))]
    if C.lod == 0:
        with tint(mb, FL_DARK): [st_rope_wood(mb, a, b, .018*L*(1-.6*i/n)) for i, (a, b) in enumerate(zip(P_, P_[1:])) if i % 2 == 0]
    for i in range(n):
        a, b = P_[i], P_[i+1]; t = i/n; ln = L*.30*(1-.7*t)+.06
        for s in (-1, 1):
            tip = a.lerp(b, .9)+w*s*ln+d*ln*.55+Vector((0, 0, -ln*R.uniform(.12, .4)))
            if C.lod == 0:                                                                         # due punte per lato: l'orlo resta frastagliato
                m = a.lerp(tip, .55); fl_tri(mb, [a, m-d*ln*.16, tip, m+d*ln*.05, a.lerp(b, .55)], col, shades=(.6, .9, 1.25, 1.0, .75))
                fl_tri(mb, [a.lerp(b, .5), a.lerp(tip, .6)+d*ln*.3+Vector((0, 0, -.02)), b], col, shades=(.7, 1.15, .8))
            else: fl_tri(mb, [a, tip, b+d*L*.04], col, shades=(.65, 1.2, .85))
    fl_tri(mb, [P_[-2]-w*L*.05, P_[-1]+d*L*.12, P_[-2]+w*L*.05], col, shades=(.8, 1.3, .8))
def fl_leaf(mb, R, p, d, L, col, w=.34):
    """Foglia a punta con la costa."""
    leaf(mb, Vector(p), Vector(d), L, L*w, hx(col), R.uniform(.9, 1.15), .22, R.uniform(.2, .55))
def fl_bead(mb, p, r, col):
    """Bacca: ottaedro lucido, chiaro in cima."""
    o = getattr(mb, 't', None); mb.t = None; c = hx(col, sat=.95)
    V = [p+Vector((0, 0, r)), p+Vector((r, 0, 0)), p+Vector((0, r, 0)), p+Vector((-r, 0, 0)), p+Vector((0, -r, 0)), p+Vector((0, 0, -r))]
    mb.add(V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], [uv(PLASTER, .5, .5)]*6, [tuple(min(1, q*k) for q in c) for k in (1.5, 1.05, .8, .65, 1.1, .45)], smooth=False); mb.t = o
def fl_lathe(mb, c, prof, n, col, tilt=None, r_=PLASTER, wob=0., sd=0.):
    """Solido di rivoluzione [(raggio, quota, ombra)] attorno a c, con l'asse eventualmente inclinato."""
    M = tilt or Matrix(); c = Vector(c); o = getattr(mb, 't', None); mb.t = None; b = hx(col) if isinstance(col, str) else col
    vs, cs, us = [], [], []
    for j, (r, z, k) in enumerate(prof):
        for i in range(n):
            a = 6.2832*i/n; q = r*(1+wob*n3((math.cos(a)*2, math.sin(a)*2, sd+j), 1.)); vs.append(c+M @ Vector((math.cos(a)*q, math.sin(a)*q, z))); cs.append(tuple(z_*k for z_ in b)); us.append(uv(r_, .2+.6*i/n, .2+.6*j/len(prof)))
    mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)], us, cs); mb.t = o
# ----- pietre, muschio, legno
def fl_rock(mb, R, pos, size, rz=0, moss=.8, cuts=5, col=None, **k):
    return st_rock(mb, R, pos, size, rz, cuts=cuts, col=col or R.choice(FL_STONE), moss=moss, rough=k.pop('rough', 0), **k)
def fl_cob(mb, R, p, s, moss=.0, col=None, rz=None):
    """Ciottolo piatto e consumato."""
    moss_stone(mb, random.Random(R.randrange(1 << 30)), p, s, R.uniform(0, 180) if rz is None else rz, (R.uniform(-6, 6), R.uniform(-6, 6)), moss, col or R.choice(FL_STONE))
def fl_mossball(mb, R, p, r, h, fuzz=1.):
    """Cuscino di muschio gonfio, coperto di zolle piccole."""
    p = Vector(p); n, m = L3(14, 9, 6), L3(5, 3, 2); sd = R.uniform(0, 90); V, cs, us = [p+Vector((0, 0, h))], [fl_col(ST_MOSS[2])], [uv(S_PAINT[0], .5, .5)]
    def at(a, t):
        k = 1+.22*n3((math.cos(a)*1.7, math.sin(a)*1.7, sd+t), 1.); z = h*math.cos(t*1.45)*(1+.3*n3((math.cos(a)*2.5*t, math.sin(a)*2.5*t, sd+4), 1.)) if t < 1 else -.03
        return p+Vector((math.cos(a)*r*t*k, math.sin(a)*r*t*k, z))
    for j in range(1, m+1):
        for i in range(n):
            t = j/m; a = 6.2832*i/n; q = at(a, t); V.append(q); g = min(1, max(0, 1-t*.8+.5*n3((q.x*4, q.y*4, q.z*4), 1., sd)))
            cs.append(fl_col(ST_MOSS[0], .9+.3*g) if g < .35 else fl_col(ST_MOSS[1], .8+.4*g) if g < .75 else fl_col(ST_MOSS[2], .85)); us.append(uv(S_PAINT[0], tri_wave(q.x*.9), tri_wave(q.y*.9)))
    o = getattr(mb, 't', None); mb.t = None
    mb.add(V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], us, cs); mb.t = o
    for _ in range(int(L3(95, 14, 0)*r*r*fuzz*1.6)):
        a, t = R.uniform(0, 6.28), math.sqrt(R.random())*.95; q = at(a, t); nn = Vector((q.x-p.x, q.y-p.y, h*.8*(1-t*t)+.15)).normalized()
        st_clump(mb, R, q-nn*.01, nn, R.uniform(.035, .075)*min(1.3, .6+r), R.choice(ST_MOSS[1:]+ST_MOSS[1:2]), h=.55)
def fl_cedar_tuft(mb, R, pts, s=1.): st_grass(mb, R, pts, s)
def fl_wood(mb, R, a, b, r, r1=None, col=FL_WOOD, ends=(1, 1), wob=.1, seg=None):
    with tint(mb, col): log(mb, st_sub(R), a, b, r, r1 or r*.92, wob=wob, ends=ends, seg=seg)
def fl_post(mb, R, x, y, z0, z1, r=.1, rope=True):
    fl_wood(mb, R, (x, y, z0), (x+R.gauss(0, .015), y+R.gauss(0, .015), z1), r*1.05, r*.95, ends=(0, 1))
    with tint(mb, FL_PALE): log(mb, st_sub(R), (x, y, z1), (x, y, z1+.05), r*.82, r*.55, wob=.08, seg=1)
    if rope: st_lash(mb, x, y, z1-r*2.0, r*1.12, 3)
def fl_bark(mb, R, p0, p1, r0, r1=None, caps=(1, 1), col=FL_BARK, top=None, seg=None, stubs=0):
    bark_log(mb, st_sub(R), p0, p1, r0, r1, top=top, caps=caps, col=col, seg=seg, stubs=stubs)
def fl_saw_face(mb, R, c, r, z, n, col='#E8B878'):
    """Taglio di sega: anelli chiari e scuri e spacchi a raggiera. Restituisce il contorno."""
    sd = R.uniform(0, 90); rad = lambda a, t: r*t*(1+.07*n3((math.cos(a)*1.5, math.sin(a)*1.5, sd), 1.)); c = Vector(c)
    K = L3(9, 5, 2); o = getattr(mb, 't', None); mb.t = None; V, cs = [c+Vector((0, 0, z))], [fl_col('#8A5030')]
    for j in range(1, K+1):
        t = j/K
        for i in range(n):
            a = -6.2832*i/n; V.append(c+Vector((math.cos(a)*rad(a, t), math.sin(a)*rad(a, t), z+.006*n3((i, j, sd), 1.))))
            cs.append(fl_col(col, (1.08 if j % 2 else .70)*(1+.06*n3((math.cos(a)*3, math.sin(a)*3, j), 1.))*(1. if j < K else .62)))
    F = [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(1+(j-1)*n+i, 1+(j-1)*n+(i+1) % n, 1+j*n+(i+1) % n, 1+j*n+i) for j in range(1, K) for i in range(n)]
    V_ = [Vector(v) for v in V]
    if (V_[F[0][1]]-V_[F[0][0]]).cross(V_[F[0][2]]-V_[F[0][0]]).z < 0: F = [f[::-1] for f in F]
    mb.add(V, F, [uv(PLASTER, .5+.4*(v.x-c.x)/r*.5, .5+.4*(v.y-c.y)/r*.5) for v in V_], cs, smooth=False)
    for _ in range(L3(7, 3, 0)):
        a = R.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0))*r*.022; q = c+Vector((0, 0, z+.012)); l = r*R.uniform(.4, .95)
        mb.add([q+d*r*.05-s_*.3, q+d*l*.5-s_*.6, q+d*l, q+d*l*.5+s_*.6], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [fl_col('#4A2616')]*4, smooth=False)
    mb.t = o
def fl_roots(mb, R, c, r0, k, L, rr, a0=0., z=None, skip=None, moss=True):
    """Radici a contrafforte attorno a un piede di tronco di raggio r0. skip = funzione dell'angolo (gradi) che salta."""
    c = Vector(c); z = z or r0*1.1
    for i in range(k):
        a = 6.2832*i/k+a0+R.uniform(-.2, .2)
        if skip and skip(math.degrees(a) % 360): continue
        d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0)); l = L*R.uniform(.7, 1.15); b = R.uniform(-.3, .3)*l; h = z*R.uniform(.8, 1.25)
        P_ = [c+d*r0*.55+Vector((0, 0, h*1.6)), c+d*r0*.98+Vector((0, 0, h*.62)), c+d*(r0+l*.3)+s_*b*.3+Vector((0, 0, rr*.7)), c+d*(r0+l*.62)+s_*b+Vector((0, 0, rr*.35)), c+d*(r0+l)+s_*b*.6+Vector((0, 0, -rr*.5))]
        G = great_root(mb, P_, lambda t, k_=rr*R.uniform(.8, 1.2): k_*(lerp(.55, 1.05, step01(0, .25, t)) if t < .25 else lerp(1.05, .16, (t-.25)/.75)), L3(12, 9, 5), L3(12, 6, 4), R.uniform(0, 80), .35)
        if moss and C.lod < 2 and i % 2 == 0:
            q = P_[2]; fl_mossball(mb, R, q+Vector((0, 0, rr*.55)), rr*.85, rr*.35, .6)
# ----- guscio di tronco
def fl_shell(mb, R, c, rz_, z0, z1, n, m, sd, col=FL_BARK, groove=.13, inner=None):
    """Corteccia di un tronco in piedi: rz_(z, a) = raggio, z0(a) e z1(a) = quota di piede e di cima per ogni colonna (in giro, angoli decrescenti)."""
    c = Vector(c); n = len(z0) if isinstance(z0, list) else n; G, C_ = [], []
    A = inner or [-6.2832*k/n for k in range(n)]
    for i in range(m+1):
        g_, c_ = [], []
        for k, a in enumerate(A):
            lo, hi = z0(a), z1(a); z = lerp(lo, hi, i/m); tw = a+z*.05; g = abs(math.sin(tw*11+2.2*n3((z*.35, math.cos(a)*2, math.sin(a)*2+sd), 1.)))
            g = min(1, g*1.5) if C.lod < 2 else .8; r = rz_(z, a)*(1+groove*(g-.75)+.05*n3((math.cos(a)*3, math.sin(a)*3, z*.8+sd), 1.))
            v = c+Vector((math.cos(a)*r, math.sin(a)*r, z)); g_.append(v); cc = bark_tone(v, .12+.88*g, sd, (col, RITE_LIGHT, FL_DARK))
            mo = .8*step01(.15, .6, n3((v.x*1.1, v.y*1.1, v.z*.8), 1., sd+9)+.55*step01(1.8, 0, z)-.2); c_.append(mix3(cc, MOSS_[1], mo))
        G.append(g_); C_.append(c_)
    bark_grid(mb, G, C_, max(2, round(rz_(1., 0)*2)), (z1(0)-z0(0))/m, caps=False)
    return G
def fl_ivy(mb, R, pts, k, s=.09):
    """Tralcio di edera che scende lungo una curva: stelo e foglie."""
    Q = st_path([Vector(p) for p in pts], L3(20, 10, 4))
    with tint(mb, '#4A3A22'): [st_rope_wood(mb, a, b, .022) for a, b in zip(Q, Q[1:])]
    for i in range(L3(k, k//3, k//10)):
        j = R.randrange(len(Q)-1); p = Q[j].lerp(Q[j+1], R.random())+Vector((R.gauss(0, .07), R.gauss(0, .07), R.gauss(0, .05)))
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(-.8, .2))).normalized(); w = d.orthogonal().normalized()*s*R.uniform(.5, .8); l = s*R.uniform(1.0, 1.7)
        fl_tri(mb, [p, p+d*l*.45+w, p+d*l, p+d*l*.45-w], R.choice(FL_LEAF), shades=(.7, 1.0, 1.3, .9))
# ====================== tavola 101: ceppi e tronchi speciali
def forest_hollow_cedar(R):
    """Ceppo gigante di cedro scavato a galleria, con la chioma sopra: diametro 6 m al busto, passaggio lungo Y largo 3 m e alto 3,7."""
    mb = MB(); rg = st_sub(R); W, H = 1.62, 3.75; sd = 17.
    rad = lambda z, a: 2.85+1.35*math.exp(-z/1.1)-.09*z+.22*math.sin(a*7+1.3)*math.exp(-z/2.2)
    top = lambda a: 7.0+.45*n3((math.cos(a)*2, math.sin(a)*2, 3), 1.)
    arch = lambda x, s=1.: H*s*max(0., 1-(abs(x)/(W*s))**2.6)**.55 if abs(x) < W*s else 0.
    def foot(a):
        x = math.cos(a)*rad(1.5, a)
        if abs(x) >= W: return -.25
        z = 2.
        for _ in range(4): z = arch(math.cos(a)*rad(z, a))
        return max(-.25, z)
    n = L3(84, 44, 20); xs = []
    base = [-6.2832*k/n for k in range(n)]
    # colonne in piu' sugli stipiti: il bordo del varco resta netto
    for k in range(len(base)):
        a = base[k]; x = math.cos(a)*rad(1.5, a)
        if abs(abs(x)-W) < .2: base[k] = -math.acos(math.copysign(min(1, (W+(.015 if k % 2 else -.015))/rad(1.5, a)), x)) % (-6.2832) if math.sin(a) > 0 else math.acos(math.copysign(min(1, (W+(.015 if k % 2 else -.015))/rad(1.5, a)), x))-6.2832
    A = sorted(base, reverse=True)
    fl_shell(mb, R, (0, 0, 0), rad, foot, top, len(A), L3(22, 11, 5), sd, groove=.17, inner=A)
    # galleria: superficie interna violacea fra le due bocche
    nt, ny = L3(22, 12, 7), L3(10, 4, 2); o = getattr(mb, 't', None); mb.t = None; V, cs, us = [], [], []
    for j in range(ny+1):
        u = j/ny; s = 1.+.10*math.sin(u*math.pi)
        for i in range(nt+1):
            t = math.pi*i/nt; x = -W*math.copysign(abs(math.cos(t))**.8, math.cos(t)); z = arch(x) if 0 < i < nt else -.25
            ys = []
            for sg in (-1, 1):
                a = math.acos(max(-1, min(1, x/rad(max(0, z), sg*1.57)))); ys.append(sg*math.sin(a)*rad(max(0, z), sg*a)*.985)
            wob = 1+(.10*n3((x*1.7, z*1.7, u*4), 1.) if 0 < j < ny else 0); mid = math.sin(u*math.pi)
            V.append(Vector((x*wob*(1+.10*mid), lerp(ys[0], ys[1], u), z*wob*(1+.06*mid) if z > 0 else z)))
            rib = .75+.35*abs(math.sin(i*1.9+2*n3((u*3, i*.4, 1), 1.))); edge = max(0, 1-min(u, 1-u)*4)
            cs.append(tuple(q*rib for q in mix3(fl_col(FL_INSIDE), fl_col('#8A4228'), edge))); us.append(uv(CLEAN, tri_wave(u*2.4), tri_wave(i*.4)))
    w = nt+1; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(ny) for i in range(nt)]
    mb.add(V, F, us, cs); mb.t = o
    # labbri di radice attorno alle due bocche
    for sg in (-1, 1):
        lip = []
        for x, z, k in ((-W-.62, -.3, 1.), (-W-.22, .9, 1.), (-W-.02, 2.4, 1.), (-W*.62, H*.94, 1.), (-.05, H+.42, 1.), (W*.66, H*.93, 1.), (W+.05, 2.3, 1.), (W+.24, .9, 1.), (W+.7, -.3, 1.)):
            r_ = rad(max(0, z), sg*1.57); a = math.acos(max(-1, min(1, x/r_))); lip.append((x, sg*math.sin(a)*rad(max(0, z), sg*a)*1.005, z))
        great_root(mb, lip, lambda t: .17+.20*abs(t-.5)*1.6+.05*math.sin(t*23), L3(11, 7, 5), L3(46, 20, 10), 5.+sg)
        for k in (2, 6):
            p = Vector(lip[k]); fl_ivy(mb, R, [p+Vector((0, sg*.45, 2.0)), p+Vector((.1, sg*.3, .7)), p+Vector((-.1, sg*.42, -.5)), p+Vector((0, sg*.5, -1.4))], 90)
        with tint(mb, FL_PALE): log(mb, st_sub(R), (lip[4][0], lip[4][1]-sg*.1, lip[4][2]+.45), (lip[4][0], lip[4][1]+sg*.5, lip[4][2]+.55), .09, .08, seg=1)
        st_lash(mb, lip[4][0], lip[4][1]+sg*.2, lip[4][2]+.45, .13, 2)
    fl_roots(mb, R, (0, 0, 0), 3.55, 14, 2.3, .42, a0=.22, z=1.3, skip=lambda d: abs(d-90) < 34 or abs(d-270) < 34)
    # cima: calotta scura, rami a ventaglio a due ordini
    fl_lathe(mb, (0, 0, 6.5), [(2.3, 0, .7), (1.6, .6, .9), (.7, .95, 1.), (.05, 1.05, 1.1)], L3(18, 10, 6), FL_NEEDLE[0], wob=.25)
    for k, (z, r0, l, num) in enumerate(((5.9, 2.3, 2.1, 14), (6.7, 1.9, 1.9, 12), (7.4, 1.0, 1.7, 9), (8.0, .2, 1.3, 6))):
        for i in range(L3(num, num*2//3, num//2)):
            a = 6.2832*(i+.4*k)/L3(num, num*2//3, num//2)+rg.uniform(-.2, .2); p = Vector((math.cos(a)*r0, math.sin(a)*r0, z+rg.uniform(-.2, .25)))
            fl_pad(mb, rg, p, a, l*rg.uniform(.9, 1.25)*L3(1, 1.15, 1.35), .34)
            if C.lod == 0: fl_pad(mb, rg, p+Vector((0, 0, .18)), a+rg.choice((-.5, .5)), l*.65, .2)
    for a in (.4, 2.2, 3.9, 5.3):                                                                 # barbe di muschio dall'orlo
        p = Vector((math.cos(a)*3.0, math.sin(a)*3.0, 5.6)); fl_strands(mb, rg, p+Vector((-.4*math.sin(a), .4*math.cos(a), 0)), p-Vector((-.4*math.sin(a), .4*math.cos(a), .2)), 1.1, 10)
    for i in range(12):                                                                           # sentiero nel passaggio
        y = -3.6+i*.65
        for x in (-.75, 0, .75): fl_cob(mb, R, (x+rg.uniform(-.2, .2), y+rg.uniform(-.2, .2), -.02), (rg.uniform(.5, .75), rg.uniform(.45, .65), .12), col='#7A6458')
    for sg in (-1, 1):
        for x, y, s in ((2.9, 3.3, .9), (4.2, 1.9, .65), (2.4, 4.4, .5)): fl_rock(mb, R, (sg*x, sg*y if y > 4 else -y, -.1), (s*1.2, s, s*.8), rz=rg.uniform(0, 90))
    st_ferns(mb, R, [(-2.7, -3.9, 0, .8), (2.6, -3.8, 0, .9), (-4.4, -1.2, 0, .7), (4.3, .8, 0, .8), (-2.6, 3.9, 0, .7), (2.9, 3.7, 0, .7), (-1.9, -3.1, 2.3, .5), (2.3, -2.7, 1.6, .55)])
    fl_cedar_tuft(mb, R, [(x, y) for x, y in ((-2.2, -4.2), (2.0, -4.3), (-4.0, -2.2), (4.1, -2.1), (-4.5, .6), (4.4, -.6), (-2.0, 4.3), (2.1, 4.2))], 1.4)
    B = [low_side(sg, rad, W) for sg in (-1, 1)]
    return mb, B
def low_side(sg, rad, W):
    """Collisione di un fianco del ceppo cavo (meta' anello, dal varco al varco)."""
    V = []; q = 8
    for z, k in ((-.3, 1.0), (1.2, 1.0), (4.0, 1.0), (7.0, 1.0)):
        a0 = math.acos((W+.05)/rad(max(0, z), 1.57))
        out = [(sg*math.cos(lerp(-a0, a0, i/q))*rad(max(0, z), 0), math.sin(lerp(-a0, a0, i/q))*rad(max(0, z), 0), z) for i in range(q+1)]
        V += out
    n = q+1; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(3*n, 4*n))]
    return ('mesh', V, F)
def forest_split_cedar(R):
    """Cedro schiantato dal fulmine: due monconi alti 9 e 7,5 m aperti in cima, legno vivo a lame, cuore annerito."""
    mb = MB(); rg = st_sub(R)
    base = lambda z, a: 1.05+1.0*math.exp(-z/.8)+.15*math.sin(a*6)*math.exp(-z/1.5)
    fl_shell(mb, R, (0, 0, 0), base, lambda a: -.25, lambda a: 2.3+.5*n3((math.cos(a)*3, math.sin(a)*3, 1), 1.), L3(40, 22, 12), L3(9, 5, 3), 4.)
    with tint(mb, FL_DARK): log(mb, st_sub(R), (0, 0, 1.8), (-.1, 0, 2.7), 1.0, .6, seg=1)
    def shard(c0, top, r0, r1, face, hgt, sd):
        """Moncone: mezzo tronco di corteccia, faccia interna di legno chiaro rivolta verso face, orlo di lame."""
        c0, top = Vector(c0), Vector(top); n, m = L3(18, 10, 6), L3(16, 8, 4); fa = math.atan2(face[1], face[0])
        def P(k, i, inner):
            t = i/m; a = fa+math.pi*.42+math.pi*1.16*k/n if not inner else fa-math.pi*.42+math.pi*.84*k/n
            jag = n3((k*1.9, sd, 2), 1.); tt = t*(1+.20*jag*step01(.55, 1, t)-.10*abs(k/n-.5)*step01(.6, 1, t))
            r = lerp(r0, r1, t)*(1+.10*n3((k*2.1, t*5, sd), 1.))
            ax = c0.lerp(top, tt)
            if not inner: return ax+Vector((math.cos(a)*r, math.sin(a)*r, 0))
            e0 = Vector((math.cos(fa+math.pi*.42), math.sin(fa+math.pi*.42), 0))*r; e1 = Vector((math.cos(fa-math.pi*.42), math.sin(fa-math.pi*.42), 0))*r
            return ax+e1.lerp(e0, k/n)-Vector((math.cos(fa), math.sin(fa), 0))*r*(.14*math.sin(math.pi*k/n)+.09*n3((k*2.7, t*2, sd+3), 1.))*(0 < k < n)
        o = getattr(mb, 't', None); mb.t = None
        for inner in (False, True):
            V, cs, us = [], [], []
            for i in range(m+1):
                for k in range(n+1):
                    p = P(k, i, inner); V.append(p)
                    if inner:
                        g = .75+.4*abs(math.sin(k*1.7+2*n3((i*.3, k*.5, sd), 1.))); burn = step01(.05, .45, n3((k*.35, i*.22, sd+8), 1.)+(.35 if abs(k/n-.5) < .15 and i < m*.6 else -.15))
                        cs.append(tuple(q*g for q in mix3(mix3(fl_col('#B4643A'), fl_col('#F0C078'), step01(.15, .75, i/m)), fl_col('#2A1A16'), burn)))
                    else:
                        g = abs(math.sin(k*2.6+1.5*n3((i*.3, k*.3, sd), 1.))); cs.append(bark_tone(p, .15+.85*g, sd, (FL_BARK, RITE_LIGHT, FL_DARK)))
                        V[-1] = p+Vector((p.x-c0.lerp(top, i/m).x, p.y-c0.lerp(top, i/m).y, 0)).normalized()*.10*(g-.6)
                    us.append(uv(CLEAN, tri_wave(i*.3), tri_wave(k*.23)))
            w = n+1; F = [(i*w+k, i*w+k+1, (i+1)*w+k+1, (i+1)*w+k) for i in range(m) for k in range(n)]
            mb.add(V, F, us, cs, smooth=not inner)
        mb.t = o
        for k in range(L3(n, n//2+1, 3)):                                                         # lame in cima
            kk = round(k*n/max(1, L3(n, n//2+1, 3)-1)) if C.lod else k
            p = P(min(n, kk), m, False); q = P(min(n, kk), m-1, False); d = (p-q).normalized()+Vector((rg.gauss(0, .12), rg.gauss(0, .12), .4))
            splinter(mb, rg, p-d.normalized()*.35, d, rg.uniform(.6, 1.7), rg.uniform(.07, .15), .8)
        for _ in range(L3(14, 6, 2)):                                                             # lame strappate lungo la faccia
            k, i = rg.randint(0, n), rg.randint(1, int(m*.8)); p = P(k, i, True); splinter(mb, rg, p, (face[0]*.25+rg.gauss(0, .12), face[1]*.25+rg.gauss(0, .12), 1), rg.uniform(.8, 2.2), rg.uniform(.05, .12), .75)
    shard((-.45, .1, 2.0), (-1.55, .35, 9.0), .95, .52, (.75, -.65), 7, 3.)
    shard((.55, -.05, 2.0), (1.05, -.1, 7.6), .78, .40, (-.7, -.7), 6, 11.)
    for x, l, a in ((.5, 3.0, -.5), (.9, 2.4, -1.3), (-.2, 2.2, -2.0)):                            # schegge lunghe ripiegate fino a terra
        splinter(mb, rg, Vector((x, -.8, 3.1)), (math.cos(a)*.6, math.sin(a)*.5, -.75), l, .18, .8); splinter(mb, rg, Vector((x*.6, -.9, 2.4)), (x*.3, -.3, 1), l*.9, .14, .75)
    fl_roots(mb, R, (0, 0, 0), 1.7, 9, 2.0, .34, a0=.4, z=.9)
    for p, a, l in (((-1.45, .3, 7.6), 3.1, 1.6), ((-1.3, .3, 6.2), 3.6, 1.9), ((-1.1, .2, 4.9), 2.7, 1.5), ((1.3, -.1, 6.0), .2, 1.3), ((1.05, -.1, 5.0), -.3, 1.0)):
        d = Vector((math.cos(a), math.sin(a)*.5, .12)).normalized(); q = Vector(p)+d*l*.7; fl_wood(mb, R, p, q, .09, .035, col=FL_DARK, ends=(0, 0), seg=2)
        for j, s in enumerate((-.7, .6, 0)): fl_pad(mb, rg, q.lerp(Vector(p), .35*(2-j)/2), a+s, l*(.7+.12*j), .4)
    for x, y, s in ((-1.6, -1.3, .8), (.3, -1.9, .65), (1.7, -.9, .9), (-.6, -2.2, .5)): fl_rock(mb, R, (x, y, -.15), (s*1.2, s, s*.8), rz=rg.uniform(0, 90))
    st_ferns(mb, R, [(-2.4, -1.5, 0, .7), (2.5, -1.4, 0, .75), (1.0, -2.3, 0, .5), (-2.2, 1.6, 0, .6)])
    fl_cedar_tuft(mb, R, [(-2.8, -.4), (2.9, -.2), (-1.2, -2.6), (1.4, -2.4), (.0, 2.4), (-2.0, 1.0)], 1.2)
    return mb, [((-1.45, -1.3, -.3), (1.45, 1.3, 3.0)), ((-1.9, -.4, 3.0), (1.5, .9, 7.0))]
def forest_sawn_stump(R):
    """Grande ceppo segato con gli anelli in vista, radici larghe e ributti: piano a 1,7 m, diametro del taglio 2,7."""
    mb = MB(); rg = st_sub(R); H = 1.7
    rad = lambda z, a: 1.32+.85*math.exp(-z/.42)+.10*math.sin(a*8)*math.exp(-z/.9)
    n = L3(48, 26, 14)
    G = fl_shell(mb, R, (0, 0, 0), rad, lambda a: -.2, lambda a: H+.06*n3((math.cos(a)*4, math.sin(a)*4, 2), 1.), n, L3(10, 5, 3), 9.)
    fl_saw_face(mb, R, (0, 0, 0), 1.33, H-.01, n)
    fl_roots(mb, R, (0, 0, 0), 1.75, 11, 1.5, .28, a0=.15, z=.55, moss=True)
    for k in range(L3(11, 6, 0)):                                                                 # muschio sul ciglio, piu' folto dietro
        a = 6.28*k/L3(11, 6, 1)+rg.uniform(-.2, .2); rr = 1.33 if math.sin(a) > -.3 else 1.4; p = (math.cos(a)*rr, math.sin(a)*rr, H-.07)
        fl_mossball(mb, R, p, rg.uniform(.13, .28), .09, .9)
    for x, y, h in ((-1.0, .45, .42), (.75, .9, .62), (.2, 1.15, .22), (-.3, -1.1, .14)): fl_sapling(mb, R, (x, y, H-.02), h, 3, .12)
    for k in range(5):
        a = -1.57+(k-2)*.75; p = Vector((math.cos(a)*1.45, math.sin(a)*1.45, H-.12)); fl_ivy(mb, R, [p, p+Vector((math.cos(a)*.14, math.sin(a)*.14, -.3)), p+Vector((math.cos(a)*.22, math.sin(a)*.22, -.75))], 22, .07)
    fl_rock(mb, R, (1.5, -2.5, -.12), (.6, .45, .34), rz=20, moss=1.)
    st_ferns(mb, R, [(-2.2, -1.4, 0, .65), (2.3, -1.1, 0, .7), (-1.0, -2.0, 0, .45), (1.0, 2.2, 0, .6), (-2.3, .9, 0, .5)])
    fl_cedar_tuft(mb, R, [(-1.7, -2.1), (.3, -2.4), (2.6, -.1), (-2.7, -.2), (1.9, 1.6), (-1.5, 2.0)], 1.1)
    st_leaves(mb, R, -2.6, 2.6, -2.7, -1.9, 24)
    a = [(math.cos(6.283*i/12), math.sin(6.283*i/12)) for i in range(12)]
    V = [(x*r, y*r, z) for r, z in ((2.1, -.2), (1.45, .6), (1.36, H)) for x, y in a]
    return mb, [('mesh', V, [(j*12+i, j*12+(i+1) % 12, (j+1)*12+(i+1) % 12, (j+1)*12+i) for j in range(2) for i in range(12)]+[tuple(range(24, 36))])]
def fl_sapling(mb, R, p, h, tiers, s):
    """Piantina a foglie larghe: fusto sottile rossiccio e palchi di foglie."""
    p = Vector(p); top = p+Vector((R.gauss(0, h*.12), R.gauss(0, h*.12), h))
    with tint(mb, '#7A3A26'): st_rope_wood(mb, p, p.lerp(top, .5)+Vector((R.gauss(0, .03), 0, 0)), .012+h*.012); st_rope_wood(mb, p.lerp(top, .5), top, .008+h*.008)
    for t in range(tiers):
        q = p.lerp(top, (t+1)/tiers); a0 = R.uniform(0, 6.3); k = L3(5, 3, 2)
        for i in range(k):
            a = a0+6.283*i/k; d = Vector((math.cos(a), math.sin(a), R.uniform(-.05, .35))); l = s*R.uniform(.8, 1.3)*(1.15-.2*t/tiers)*L3(1, 1.2, 1.5)
            with tint(mb, '#5A4A28'): st_rope_wood(mb, q, q+d.normalized()*l*.4, .006) if C.lod == 0 else None
            for sg in ((-.5, .5) if C.lod == 0 else (0,)):
                dd = Vector((math.cos(a+sg), math.sin(a+sg), d.z)); fl_leaf(mb, R, q+d.normalized()*l*.4, dd, l*R.uniform(.75, 1.0), R.choice(FL_LEAF[1:]), .38)
def forest_log_stair(R):
    """Tronco di cedro caduto con la scala intagliata: lungo 11 m in X, sale da 0,9 m (testa segata a -X) a 3,1 m sul masso a +X."""
    mb = MB(); rg = st_sub(R); A, Bp = Vector((-5.2, 0, .55)), Vector((4.6, .1, 2.35)); r = .78
    fl_bark(mb, R, A, Bp, r*.95, r*1.05, caps=(1, 0), stubs=2)
    d = (Bp-A).normalized()
    for i in range(L3(26, 12, 5)):                                                                # testa spaccata verso +X
        a, q = rg.uniform(0, 6.28), math.sqrt(rg.random()); p = Bp+Vector((0, math.cos(a)*q*r, math.sin(a)*q*r))-d*.4
        splinter(mb, rg, p, d+Vector((0, math.cos(a)*.22, math.sin(a)*.22+.06)), rg.uniform(.8, 2.0)*(1.2-.5*q), rg.uniform(.08, .17), .75)
    for z_ in (-.75,):
        for sg in (-1, 1): splinter(mb, rg, Bp+Vector((-1.6, sg*r*.85, z_*.4)), (1, sg*.12, .2), 2.4, .16, .7)
    n = 13; x0, x1 = -2.9, 2.3; ramp = lambda x: lerp(A.z, Bp.z, (x-A.x)/(Bp.x-A.x))+lerp(r*.95, r*1.05, (x-A.x)/(Bp.x-A.x))*.93
    run = (x1-x0)/n
    for i in range(n):
        x = x0+run*(i+.5); z = ramp(x+run*.45)
        with tint(mb, rg.choice(('#D89456', '#C8844C', '#E0A262'))): plank(mb, st_sub(R), (x+run*.02, rg.uniform(-.03, .03), z-.14), (run*1.04, rg.uniform(.98, 1.08), .30), Matrix.Rotation(rg.uniform(-.03, .03), 4, 'Z'), long=1, bev=.025)
        with tint(mb, '#7A4028'): plank(mb, st_sub(R), (x+run*.44, 0, z-.21), (.07, 1.12, .12), long=1)
    for x, y in ((-4.0, .1), (-3.4, -.2), (2.9, .05), (3.5, -.15)):                                # zoccoli di corteccia e muschio oltre i gradini
        fl_mossball(mb, R, (x, y, ramp(x)-.08), .36, .11)
    for x in (-4.6, -3.1, -1.4, .3, 1.9, 3.3, 4.1):
        for sg in (-1, 1):
            if rg.random() < .72: fl_mossball(mb, R, (x+rg.uniform(-.4, .4), sg*r*.78, ramp(x)-r*.55), rg.uniform(.24, .42), .12, .8)
    for x in (-4.2, -.6, 3.0):
        p = A.lerp(Bp, (x-A.x)/(Bp.x-A.x))
        fl_wood(mb, R, (x, -r*.8, p.z+.1), (x, -r-.3, p.z+.18), .09, col=FL_PALE, seg=1); st_rope(mb, [(x, -r-.08, p.z+.45), (x+.02, -r-.14, p.z+.14), (x, -r-.04, p.z-.3)], .035)
    fl_post(mb, R, -4.55, .25, ramp(-4.55)-.2, ramp(-4.55)+.35, .09, rope=False)
    for pos, size in (((3.5, .2, -.15), (2.4, 1.9, 1.7)), ((4.7, -.3, -.15), (1.5, 1.4, 1.25)), ((2.3, .5, -.15), (1.4, 1.3, 1.0)), ((5.0, .7, -.15), (1.2, 1.2, 1.7)), ((-.5, .2, -.15), (1.2, 1.1, .6)), ((-3.6, .3, -.15), (.8, .9, .35))):
        fl_rock(mb, R, pos, size, rz=rg.uniform(-20, 20), moss=.55)
    for x, sg in ((-1.0, -1), (.6, -1), (-.2, 1), (-4.4, -1), (-4.2, 1)):
        p = A.lerp(Bp, (x-A.x)/(Bp.x-A.x))
        great_root(mb, [(x, sg*.3, p.z-r*.55), (x+.25, sg*.85, p.z*.45), (x+.5, sg*1.25, .12), (x+1.1, sg*1.6, -.12)], lambda t: .2*(1-.8*t), L3(9, 7, 5), L3(11, 6, 4), x*3+9)
    st_ferns(mb, R, [(-5.4, -.9, 0, .6), (-2.2, -.9, 0, .7), (1.5, -1.0, 0, .55), (4.1, -1.3, 0, .6), (-3.0, .9, 0, .6)])
    fl_cedar_tuft(mb, R, [(-5.6, -.4), (-3.9, -.95), (-1.4, -.85), (.6, -.9), (5.4, -.9), (2.2, -1.0), (0, 1.0), (-4.6, .9)], 1.2)
    st_leaves(mb, R, -5.6, 5.4, -1.8, -.9, 30)
    return mb, [((-2.9, -.55, ramp(-2.9)-.6), (2.3, .55, 0), ramp(-2.9), ramp(2.3), 'x'), ((-5.2, -.7, -.1), (-2.9, .7, 0), ramp(-5.2)-.1, ramp(-2.9), 'x'), ((2.3, -.8, -.1), (5.0, .9, ramp(2.3)))]
def forest_nurse_log(R):
    """Tronco nutrice: cedro marcio coperto di muschio con arbusti, felci e funghetti che ci crescono sopra; lungo 4,6 m."""
    mb = MB(); rg = random.Random(R.randrange(1 << 30)); L, r = 4.4, .56
    G = fallen(mb, R, rg, L, r, L3(24, 14, 8), L3(18, 9, 5), .34, 0, 18, .7, .12, .86, .9)
    for x, s in ((-1.55, .5), (-.85, .58), (-.1, .52), (.65, .44), (1.35, .36), (-1.2, .34), (.25, .38)):
        fl_mossball(mb, R, (x, rg.uniform(-.12, .12), r*1.67), s, .2, .9)
    for x, sg in ((-1.6, -1), (-.3, -1), (1.0, -1), (-.9, 1), (.8, 1)): fl_mossball(mb, R, (x, sg*r*.82, r*1.05), .3, .12, .7)
    for x, y, h, t, s in ((-1.25, .05, 1.35, 4, .27), (-.75, -.12, .95, 3, .24), (-.45, .2, 1.6, 4, .25), (.05, .0, .7, 2, .22), (1.15, .05, .55, 2, .2), (-1.7, .15, .5, 2, .18)):
        fl_sapling(mb, R, (x, y, r*1.85), h, t, s)
    rite_ferns(mb, R, [(x, y, r*1.82, s) for x, y, s in ((-1.0, -.22, .5), (.45, .1, .45), (-1.75, -.1, .35), (.8, -.2, .3))])
    for i, (x, y) in enumerate(((.1, -.3), (.22, -.36), (.34, -.27), (-.55, -.38), (-.62, -.3), (1.5, -.22), (.9, .2))):
        fl_cap(mb, R, (x, y, r*1.8), .05+.02*(i % 3), .1+.03*(i % 2), '#E8C890', glow=False, lean=.2)
    for k in range(L3(9, 4, 2)):
        x = rg.uniform(-1.9, 1.6); fl_bark_strip(mb, rg, (x, -r*rg.uniform(.75, .98), rg.uniform(.3, .8)), rg.uniform(.5, 1.0))
    for x, y, s in ((-2.3, -.45, .42), (-.2, -.78, .34), (1.9, -.6, .38), (2.5, .2, .3), (.9, .7, .4)): fl_cob(mb, R, (x, y, s*.2), (s*1.3, s, s*.6), moss=.5)
    st_ferns(mb, R, [(-2.0, -.8, 0, .4), (1.4, -.85, 0, .45), (2.6, -.3, 0, .35)])
    fl_cedar_tuft(mb, R, [(-2.4, -.1), (-1.0, -.8), (.6, -.82), (2.3, -.55), (-1.5, .8), (1.7, .75), (2.7, .3, .0)], 1.0)
    return mb, [low_mesh(G, L3(4, 3, 2), 8)]
def fl_bark_strip(mb, R, p, L):
    """Lembo di corteccia rossa staccato, chiaro di sotto."""
    st_board(mb, R, p, (p[0]+L*.8, p[1]-R.uniform(.02, .12), p[2]+R.uniform(-.1, .1)), R.uniform(.09, .16), .03, col=R.choice(('#9A4428', '#A85030', '#C07040')), side=(0, -.3, 1))
# ====================== tavola 102: piante, funghi, muschi
def fl_cap(mb, R, p, r, h, col='#F4E4C0', glow=True, lean=.12, ring=False):
    """Fungo: gambo curvo, cappello a campana, lamelle (accese se glow)."""
    p = Vector(p); tx, ty = R.gauss(0, lean), R.gauss(0, lean); top = p+Vector((tx*h, ty*h, h)); n = L3(18, 10, 6); M = Matrix.Rotation(-ty*.7, 3, 'X') @ Matrix.Rotation(tx*.7, 3, 'Y')
    pts = st_path([p, p.lerp(top, .35)+Vector((tx*h*.3, ty*h*.3, 0)), p.lerp(top, .72), top], L3(7, 4, 2)); sr = r*.17; ns = L3(8, 6, 4)
    o = getattr(mb, 't', None); mb.t = None; V, cs = [], []
    for j, q in enumerate(pts):
        t = j/(len(pts)-1); rr = sr*(1.55-.75*t if t < .85 else .95)
        for i in range(ns): a = 6.2832*i/ns; V.append(q+Vector((math.cos(a)*rr, math.sin(a)*rr, 0))); cs.append(fl_col(col, (.62+.5*t)*(1+.12*(i % 2))))
    mb.add(V, [(j*ns+i, j*ns+(i+1) % ns, (j+1)*ns+(i+1) % ns, (j+1)*ns+i) for j in range(len(pts)-1) for i in range(ns)], [uv(PLASTER, .5, .5)]*len(V), cs); mb.t = o
    fl_lathe(mb, top, [(r, -.02*r, .72), (r*1.02, .08*r, 1.0), (r*.88, .30*r, 1.08), (r*.58, .52*r, 1.15), (r*.28, .62*r, .95), (r*.01, .66*r, .82)] if C.lod == 0 else [(r, 0, .8), (r*.8, .4*r, 1.1), (r*.01, .66*r, .85)], n, col, M, wob=.07, sd=p.x*7)
    o = getattr(mb, 't', None); mb.t = None; k = n*2 if C.lod == 0 else n; V, cs, us = [], [], []
    for j, (rr, zz) in enumerate(((r*.99, -.02*r), (r*.55, .10*r), (sr*.9, -.02*r))):
        for i in range(k):
            a = 6.2832*i/k; g = i % 2; V.append(top+M @ Vector((math.cos(a)*rr, math.sin(a)*rr, zz-(.05*r*g if j == 1 else 0))))
            cs.append((1., .93, .68) if g else (.86, .62, .34) if glow else fl_col(col, .6)); us.append(uv(LITC, .55+.25*j/2+.15*g, .5) if glow else uv(PLASTER, .5, .5))
    mb.add(V, [(j*k+i, (j+1)*k+i, (j+1)*k+(i+1) % k, j*k+(i+1) % k) for j in range(2) for i in range(k)], us, cs, smooth=False); mb.t = o
    if ring and C.lod < 2: q = pts[int((len(pts)-1)*.7)]; fl_lathe(mb, q, [(sr*.85, .06*r, 1.0), (sr*1.9, -.03*r, 1.12), (sr*1.2, -.04*r, .7)], ns, col)
def forest_glow_caps(R):
    """Ciuffo di funghi chiari che fanno luce (il piu' alto 0,85 m), su un letto di muschio e sassi."""
    mb = MB(); rg = st_sub(R)
    for x, y, r, h in ((0, .05, .27, .82), (-.27, -.05, .18, .50), (.25, -.02, .21, .60), (.55, -.2, .09, .22), (.68, -.15, .06, .13), (-.5, .1, .10, .26), (.05, -.28, .07, .16)):
        fl_cap(mb, R, (x, y, .02), r, h, ring=r > .15, lean=.14)
    for x, y, s in ((-.45, .2, .5), (.35, .28, .45), (.6, -.05, .32)): fl_cob(mb, R, (x, y, .02), (s, s*.8, .16), moss=.8)
    for x, y, r in ((0, 0, .34), (-.4, -.08, .2), (.45, -.18, .22)): fl_mossball(mb, R, (x, y, -.02), r, .09, 1.2)
    fl_cedar_tuft(mb, R, [(-.55, -.2), (-.1, .35), (.75, -.25), (.2, -.33)], .6)
    return mb, []
def fl_bracket(mb, R, p, az, r, col=None):
    """Fungo a mensola a fasce chiare e brune, orlo crema ondulato, sotto chiaro."""
    p = Vector(p); o_ = Vector((math.cos(az), math.sin(az), 0)); x = Vector((-o_.y, o_.x, 0)); n = L3(16, 9, 5); sd = R.uniform(0, 90); dr = R.uniform(-.08, .14)
    S = ((0, .20, '#6A4022'), (.28, .22, '#9A6432'), (.46, .19, '#C89456'), (.64, .18, '#8A5A2E'), (.82, .14, '#D8AC70'), (1., .075, '#F4DCA8'), (.95, .0, '#F0D49C'), (.5, -.07, '#C8A470'), (0, -.16, '#8A6440')) if C.lod == 0 else ((0, .2, '#7A4A28'), (.6, .18, '#B8844A'), (1., .06, '#F4DCA8'), (.6, -.06, '#B89464'), (0, -.14, '#8A6440'))
    o = getattr(mb, 't', None); mb.t = None; V, cs, us = [], [], []; w = len(S)
    for i in range(n+1):
        a = math.pi*i/n; k = 1+.16*n3((math.cos(a)*2, math.sin(a)*2, sd), 1.)+.05*math.sin(a*9+sd)
        for u, h, c in S:
            V.append(p-o_*r*.14+x*(math.cos(a)*r*max(u, .25)*1.18*k)+o_*(math.sin(a)*r*u*k)+Vector((0, 0, r*(h+dr*u*math.sin(a)+.035*math.sin(a*6+sd)*u)))); cs.append(fl_col(c, 1+.1*n3((i*.7, u*5, sd), 1.))); us.append(uv(PLASTER, .2+.6*u, .1+.8*i/n))
    mb.add(V, [(i*w+j, (i+1)*w+j, (i+1)*w+j+1, i*w+j+1) for i in range(n) for j in range(w-1)], us, cs); mb.t = o
def forest_bracket_chunk(R):
    """Pezzo di ceppo marcio (1,5 m) con le mensole a fasce sovrapposte e il muschio in cima."""
    mb = MB(); rg = st_sub(R)
    fl_bark(mb, R, (-.72, .18, .22), (.62, .12, .58), .42, .36, col='#7A4026', seg=L3(4, 2, 1))
    for i in range(L3(12, 6, 3)): splinter(mb, rg, Vector((-.68, .18+rg.uniform(-.25, .25), .22+rg.uniform(-.2, .25))), (-1, rg.gauss(0, .25), rg.gauss(.15, .25)), rg.uniform(.2, .5), rg.uniform(.03, .07), .7)
    for x, z, r in ((-.42, .44, .33), (-.3, .27, .41), (-.38, .12, .30), (.2, .6, .24), (.27, .46, .31), (.48, .3, .19)):
        fl_bracket(mb, R, (x, -.16-.05*(r > .3), z), -1.57+x*.3, r)
    for x, s in ((-.3, .3), (.12, .36), (.45, .22)): fl_mossball(mb, R, (x, .15, .60+.25*x), s, .12)
    for x, y, s in ((-.6, -.15, .4), (.5, -.1, .5), (.1, .5, .4)): fl_cob(mb, R, (x, y, .04), (s, s*.8, .18), moss=.7)
    for k, (x, y, r) in enumerate(((.75, -.38, .15), (.93, -.3, .11))): fl_bracket(mb, R, (x, y, .08), -1.57, r)
    fl_cedar_tuft(mb, R, [(-.8, -.2), (-.1, -.45), (.7, .0), (-.4, .5)], .7)
    return mb, [((-.75, -.25, -.1), (.7, .5, .8))]
def forest_berry_bush(R):
    """Arbusto di bacche rosse a grappoli pendenti: largo 1,7 m, alto 1,6."""
    mb = MB(); rg = st_sub(R); c = Vector((0, 0, 1.0))
    for i in range(L3(7, 5, 3)):
        a = 6.283*i/7+rg.uniform(-.3, .3); tip = c+Vector((math.cos(a)*.55, math.sin(a)*.5, rg.uniform(-.1, .4)))
        great_root(mb, [(math.cos(a)*.08, math.sin(a)*.08, -.1), (math.cos(a)*.12, math.sin(a)*.12, .4), c.lerp(tip, .35), tip], lambda t: .07*(1-.75*t), L3(6, 5, 4), L3(6, 4, 3), i*7., .0)
    N = L3(250, 110, 36)
    for i in range(N):
        z = 1-1.45*(i+.5)/N; t = 2.39996*i; q = math.sqrt(max(0, 1-z*z)); d = Vector((math.cos(t)*q, math.sin(t)*q, z)); k = rg.uniform(.68, 1.0)
        p = c+Vector((d.x*.78*k, d.y*.68*k, d.z*.55*k)); out = Vector((d.x+rg.gauss(0, .35), d.y+rg.gauss(0, .35), d.z*.4-.15))
        fl_leaf(mb, rg, p, out, rg.uniform(.17, .27)*L3(1, 1.35, 2.1), rg.choice(FL_LEAF[:2]+(FL_LEAF[z > .3 and 2 or 0],)), .40)
    for i in range(L3(20, 14, 8)):                                                                # grappoli pendenti, soprattutto davanti
        a = -1.57+rg.uniform(-2.1, 2.1) if i < 15 else rg.uniform(0, 6.28); h = rg.uniform(.72, 1.35); rr = .82*math.sqrt(max(.25, 1-((h-1.0)/.62)**2))
        p = Vector((math.cos(a)*rr, math.sin(a)*rr*.9, h)); l = rg.randint(7, 11)
        for j in range(L3(l, l//2, 3)):
            t = j/L3(l, l//2, 3); s = .12*(1-.55*t)
            for _ in range(L3(2, 2, 1)): fl_bead(mb, p+Vector((rg.gauss(0, s*.3), rg.gauss(0, s*.3), -t*rg.uniform(.34, .46))), .036*L3(1, 1.4, 2.2), rg.choice(('#C81E1C', '#E03428', '#9A1418')))
    st_ferns(mb, R, [(-.55, -.3, 0, .35), (.6, -.1, 0, .3)])
    for i in range(L3(40, 14, 0)):
        a = rg.uniform(0, 6.28); d = rg.uniform(.2, .75); fl_leaf(mb, rg, (math.cos(a)*d, math.sin(a)*d, .05), (math.cos(a), math.sin(a), .5), rg.uniform(.08, .14), FL_LEAF[1])
    fl_cedar_tuft(mb, R, [(-.3, -.35), (.35, -.3), (-.5, .3), (.45, .35)], .7)
    return mb, []
def fl_frond(mb, R, base, az, L, lean, col, w=.16, curl=0.):
    """Fronda di felce: costa ad arco e pinne appuntite ai due lati; curl arrotola la punta a pastorale."""
    d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0)); n = L3(22, 11, 5); P_ = [Vector(base)]; el = math.radians(90-lean*.35); ds = L/n
    for i in range(1, n+1):
        t = i/n; el2 = el-lean*math.pi/180*1.25*t*t-(curl*6.5*max(0, t-.68)/.32*((t-.68)/.32) if curl else 0)
        P_.append(P_[-1]+(d*math.cos(el2)+Vector((0, 0, math.sin(el2))))*ds*(1-.55*max(0, t-.68)/.32*(curl > 0)))
    with tint(mb, '#3A4A1E'): [st_rope_wood(mb, a, b, .020*L*.6*(1-.8*i/n)+.003) for i, (a, b) in enumerate(zip(P_, P_[1:]))]
    for i in range(2, n):
        t = i/n; a, b = P_[i], P_[i+1]; fw = (b-a).normalized(); q = L*w*math.sin(math.pi*min(.97, t*.82+.12))**.8*(1-.6*(curl > 0 and t > .65))
        nn = side.cross(fw).normalized()
        for s in (-1, 1):
            tip = a+side*s*q+fw*q*.45-Vector((0, 0, q*.22)); base_w = fw*ds*.62
            pts = [a-base_w*.3, a+side*s*q*.45+fw*q*.05+base_w*.5+nn*q*.05, tip, a+side*s*q*.45+fw*q*.35-base_w*.45+nn*q*.05] if C.lod == 0 else [a-base_w, tip, a+base_w]
            fl_tri(mb, pts, col, shades=(.7, 1.05, 1.35, .9)[:len(pts)])
    fl_tri(mb, [P_[-2]+side*.02*L, P_[-1]+(P_[-1]-P_[-2])*1.2, P_[-2]-side*.02*L], col, shades=(.9, 1.3, .9))
def fl_sword(mb, K, base, az, L, lean, col, w=.16, stem=True):
    """Fronda di felce a spada: la costa e' quella di fl_frond, le pinne sono lame larghe quanto il loro passo, con la nervatura (due toni),
    piu' lunghe a un terzo e corte in punta, che ricadono. Da lontano le stesse pinne a gruppi, un triangolo l'una."""
    d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0)); n = 22; P_ = [Vector(base)]; el = math.radians(90-lean*.35); ds = L/n
    for i in range(1, n+1): el2 = el-lean*math.pi/180*1.25*(i/n)**2; P_.append(P_[-1]+(d*math.cos(el2)+Vector((0, 0, math.sin(el2))))*ds)
    if stem:
        S_ = P_[::L3(1, 2, 5)]; S_ = S_ if S_[-1] == P_[-1] else S_+[P_[-1]]; m_ = len(S_)-1
        with tint(mb, '#3A4A1E'): [st_rope_wood(mb, a, b, .020*L*.6*(1-.8*i/m_)+.003) for i, (a, b) in enumerate(zip(S_, S_[1:]))]
    m = 32; at = lambda t: P_[min(n-1, int(t*n))].lerp(P_[min(n-1, int(t*n))+1], t*n-min(n-1, int(t*n))); step = L3(1, 3, 8)
    for i in range(m):
        t = .10+.88*(i+.5)/m; g = [K.uniform(-1, 1) for _ in range(4)]
        if i % step != step//2: continue
        p = at(t); fw = (at(min(1, t+.02))-at(t-.02)).normalized(); nn = side.cross(fw).normalized(); nn = nn if nn.z > 0 or nn.dot(d) < 0 else -nn; q = L*w*1.12*max(.10, math.sin(math.pi*min(1., t*.78+.24)))**.9; hw = L*.88/m*L3(.66, 1.80, 5.3)
        for s in (-1, 1):
            z = g[(s+1)//2]; tip = p+side*s*q+fw*q*(.34+.12*z)-Vector((0, 0, q*(.30+.12*g[2]))); mid = p+side*s*q*.45+fw*q*.14+nn*q*.07; k = 1+.10*z
            if C.lod: fl_tri(mb, [p-fw*hw, tip, p+fw*hw], col, shades=[.97*k*x for x in (.72, 1.42, .72)]); continue
            for e, y in ((1, 1.12), (-1, .82)): fl_tri(mb, [p, mid+fw*e*hw, tip], col, shades=[y*k*x for x in (.62, 1.05, 1.42)])
    if C.lod < 2: fl_tri(mb, [P_[-2]+side*.02*L, P_[-1]+(P_[-1]-P_[-2])*1.2, P_[-2]-side*.02*L], col, shades=(.9, 1.3, .9))
def forest_sword_fern_giant(R):
    """Felce a spada gigante, da posare a mano: fronde alte 1,9 m."""
    mb = MB(); rg = st_sub(R); K = random.Random(7484)
    for i in range(17):
        a = 2.39996*i; inner = i < 6
        fl_sword(mb, K, (math.cos(a)*.14, math.sin(a)*.14, 0), a, rg.uniform(1.7, 2.15) if inner else rg.uniform(1.1, 1.65), rg.uniform(8, 28) if inner else rg.uniform(42, 72), rg.choice(('#2E501E', '#3C6224', '#4E7428')), rg.uniform(.11, .14))
    fl_mossball(mb, R, (0, 0, -.04), .34, .16); fl_cedar_tuft(mb, R, [(-.35, -.2), (.3, -.25), (.1, .35)], .8)
    return mb, []
def forest_fiddlehead_clump(R):
    """Felci a pastorale: fronde giovani con la punta arrotolata, alte 1,3 m."""
    mb = MB(); rg = st_sub(R)
    for i in range(11):
        a = 2.39996*i+.3
        fl_frond(mb, rg, (math.cos(a)*.08, math.sin(a)*.08, 0), a, rg.uniform(.95, 1.75), rg.uniform(6, 30), rg.choice(('#3E5E1E', '#557A24', '#6A8A2C')), .075, curl=1.)
    fl_mossball(mb, R, (0, 0, -.03), .24, .14)
    for i in range(L3(16, 6, 0)):
        a = rg.uniform(0, 6.28); fl_leaf(mb, rg, (math.cos(a)*.15, math.sin(a)*.15, .05), (math.cos(a), math.sin(a), .5), rg.uniform(.12, .22), '#5A4A1E', .2)
    fl_cedar_tuft(mb, R, [(-.25, -.2), (.25, -.15), (0, .28)], .6)
    return mb, []
def fl_strands(mb, R, a, b, drop, k):
    """Barbe di muschio appese fra a e b: filamenti a nastro stretto con ciuffetti."""
    a, b = Vector(a), Vector(b); k = L3(k*3, k*3//2, k//2+2)
    for i in range(k):
        t = (i+R.random())/k; p = a.lerp(b, t)+Vector((R.gauss(0, .04), R.gauss(0, .07), -.02)); L = drop*R.uniform(.35, 1.0)*(.55+.45*math.sin(math.pi*min(.95, t*.8+.1)))
        m = L3(8, 4, 3); w = R.uniform(.016, .034)*L3(1, 1.7, 3); col = R.choice(('#8FA04A', '#A8B45C', '#76903C', '#B8BC6A')); ph = R.uniform(0, 6.3); side = Vector((math.cos(ph), math.sin(ph), 0))
        P_ = [p+Vector((.05*math.sin(ph+j*1.1)*j/m, .05*math.cos(ph*2+j*.8)*j/m, -L*j/m)) for j in range(m+1)]
        for j in range(m):
            q0, q1 = w*(1-.75*j/m), w*(1-.75*(j+1)/m); sh = .72+.6*(j/m)
            fl_tri(mb, [P_[j]-side*q0, P_[j]+side*q0, P_[j+1]+side*q1, P_[j+1]-side*q1], col, shades=(sh, sh*1.1, sh*1.2, sh*1.1))
            if C.lod == 0 and j % 2 == i % 2:
                s = R.choice((-1, 1)); fl_tri(mb, [P_[j], P_[j]+side*s*w*3+Vector((0, 0, -L/m*.9)), P_[j+1]], col, shades=(sh, sh*1.35, sh))
def forest_beard_moss(R):
    """Ramo con lunghe barbe di muschio, da appendere sotto un ramo o una trave: ramo lungo 2,6 m a quota 3,4, barbe fino a 1,1 da terra."""
    mb = MB(); rg = st_sub(R); H = 3.4
    pts = [(-1.35, 0, H+.02), (-.5, .03, H+.11), (.4, -.03, H+.02), (1.35, 0, H+.14)]
    great_root(mb, pts, lambda t: .10-.04*t+.02*math.sin(t*17), L3(9, 6, 5), L3(14, 7, 4), 6.)
    for x, s in ((-1.0, 1), (.2, -1), (.95, 1)):
        fl_wood(mb, R, (x, 0, H+.06), (x+.3, s*.25, H+.34), .035, .012, col=FL_DARK, ends=(0, 0), seg=1); fl_pad(mb, rg, (x+.3, s*.25, H+.34), s*1.2, .55, .5)
    for x0, x1, drop, k in ((-1.25, -.55, 1.9, 14), (-.55, .15, 2.3, 16), (.15, .55, 1.0, 6), (.55, 1.25, 1.75, 14)):
        fl_strands(mb, rg, (x0, 0, H+.02), (x1, 0, H+.02), drop, k)
    for x in (-1.2, -.3, .6, 1.2): fl_mossball(mb, R, (x, 0, H+.08), .17, .1, .6)
    for x in (-.95, .9): st_rope(mb, [(x, -.11, H+.02), (x, 0, H+.17), (x, .11, H+.02), (x, 0, H-.07), (x, -.11, H+.02)], .022)
    fl_cedar_tuft(mb, R, [(-.2, .0), (.3, .05)], .25)
    return mb, []
def forest_moss_mound(R):
    """Cuscini gonfi di muschio su lastre di scisto scuro, 2,4 m."""
    mb = MB(); rg = st_sub(R); B = []
    for i in range(14):
        a = 6.283*i/14+rg.uniform(-.2, .2); r = rg.uniform(.75, 1.0); fl_rock(mb, R, (math.cos(a)*r*1.15, math.sin(a)*r*.72, -.08), (rg.uniform(.38, .55), rg.uniform(.32, .45), rg.uniform(.22, .34)), rz=math.degrees(a)+90, moss=.15, cuts=3)
    B.append(fl_rock(mb, R, (0, 0, -.1), (1.7, 1.1, .45), rz=4, moss=0, cuts=4))
    for x, y, z, r, h in ((-.45, .05, .22, .62, .50), (.3, .12, .22, .66, .62), (.72, -.1, .14, .45, .32), (-.05, -.28, .2, .48, .36), (-.95, -.08, .08, .36, .24)):
        fl_mossball(mb, R, (x, y, z), r, h, .85)
    fl_cedar_tuft(mb, R, [(-1.3, .1), (1.3, -.2), (0, -.8), (.6, .75)], .6)
    return mb, B
def fl_flower(mb, R, p, h):
    """Fiorellino bianco a cinque petali sul suo gambo, con due foglie."""
    p = Vector(p); top = p+Vector((R.gauss(0, h*.2), R.gauss(0, h*.2), h))
    with tint(mb, '#4A6422'): st_rope_wood(mb, p, top, .008)
    n = Vector((R.gauss(0, .4), R.gauss(-.5, .3), 1)).normalized(); x = n.orthogonal().normalized(); y = n.cross(x); r = R.uniform(.055, .08)*L3(1, 1.2, 1.6)
    for i in range(5):
        a = 6.283*i/5; d = x*math.cos(a)+y*math.sin(a); s = n.cross(d)
        fl_tri(mb, [top, top+d*r*.6+s*r*.45+n*r*.2, top+d*r+n*r*.35, top+d*r*.6-s*r*.45+n*r*.2], '#F6EED0', shades=(.8, 1.1, 1.25, 1.05))
    fl_bead(mb, top+n*r*.15, r*.22, '#F0C030')
    for s in (-1, 1): fl_leaf(mb, R, p.lerp(top, R.uniform(.2, .6)), (s, R.gauss(0, .5), .4), R.uniform(.08, .13), FL_LEAF[2])
def forest_flora_outcrop(R):
    """Sperone di scisto della tavola 102: radice di cedro, arbusto di bacche, mensole, funghi chiari, fiori bianchi, felci e barbe. 3,6 x 2,6 m, alto 3."""
    mb = MB(); rg = st_sub(R); B = []
    ST_CFG.update(dens=5., cap=9, drapes=1)
    for pos, size, rz in (((-.45, .35, -.1), (2.1, 1.5, 1.5), 8), ((-.6, .55, 1.15), (1.5, 1.2, .95), -10), ((.75, .15, -.1), (1.25, 1.3, 1.05), 18), ((-1.45, -.15, -.1), (.8, .9, .8), -25), ((.2, -.6, -.1), (1.5, .8, .5), 6), ((1.45, -.35, -.1), (.75, .8, .55), -15)):
        B.append(fl_rock(mb, R, pos, size, rz=rz, moss=.45, cuts=5))
    fl_bark(mb, R, (-.55, .85, 1.2), (-.75, .95, 3.7), .48, .36, caps=(0, 0), seg=L3(5, 3, 2)); st_splinters(mb, R, (-.75, .95, 3.6), .34, .7, k=9)
    for P_, r0 in (([(-.5, .6, 2.9), (-.05, .1, 2.3), (.35, -.3, 1.6), (.65, -.55, 1.0), (.9, -1.0, .45), (1.6, -1.2, -.1)], .23), ([(-.9, .7, 2.6), (-1.35, .2, 1.9), (-1.7, -.3, .9), (-2.0, -.8, -.1)], .2), ([(-.2, 1.0, 2.5), (.6, .9, 1.7), (1.4, .8, .7), (2.0, .9, -.1)], .18)):
        great_root(mb, P_, lambda t, r0=r0: r0*(1.1-.8*t), L3(9, 7, 5), L3(14, 8, 5), r0*90)
    for x, y, z, r in ((-1.0, -.45, 1.15, .36), (-.88, -.5, .95, .42), (-1.05, -.42, .78, .30), (-.62, -.5, 1.0, .24)): fl_bracket(mb, R, (x, y, z), -1.75, r)
    for i in range(L3(110, 50, 18)):                                                              # cespuglio di bacche in alto
        z = 1-1.4*(i+.5)/L3(110, 50, 18); t = 2.39996*i; q = math.sqrt(max(0, 1-z*z)); d = Vector((math.cos(t)*q, math.sin(t)*q, z)); p = Vector((-.95, -.15, 2.05))+Vector((d.x*.58, d.y*.45, d.z*.42))*rg.uniform(.7, 1)
        fl_leaf(mb, rg, p, (d.x, d.y, d.z*.3-.15), rg.uniform(.15, .24)*L3(1, 1.3, 1.9), rg.choice(FL_LEAF[:3]), .42)
    for cx, cy, cz in ((-1.3, -.6, 2.1), (-.75, -.65, 2.0), (-.45, -.55, 1.7), (-1.15, -.6, 1.65)):
        for j in range(L3(11, 5, 3)): fl_bead(mb, Vector((cx+rg.gauss(0, .07), cy+rg.gauss(0, .03), cz+rg.gauss(0, .06))), .046*L3(1, 1.3, 1.8), rg.choice(('#C81E1C', '#E03428')))
    for x, y, z, r, h in ((.3, -.72, .38, .17, .55), (.1, -.82, .38, .10, .3), (.52, -.78, .38, .12, .36), (.14, -.9, .36, .07, .18)): fl_cap(mb, R, (x, y, z), r, h, ring=r > .15)
    for cx, cy, cz, k in ((-.35, -.62, 1.35, 4), (-.3, -.85, .42, 5), (1.5, -.75, .45, 3)):
        for i in range(L3(k, k, 2)): fl_flower(mb, R, (cx+rg.gauss(0, .12), cy+rg.gauss(0, .08), cz), rg.uniform(.14, .34))
    for p, r in (((-.2, -.2, 1.45), .45), ((.75, -.05, .98), .45), ((-.6, .45, 2.12), .4), ((.55, -.65, .36), .35), ((-1.45, -.35, .7), .34), ((.05, .45, 1.45), .4)): fl_mossball(mb, R, p, r, .18, .55)
    for i in range(L3(9, 6, 4)): a = 6.28*i/9; fl_frond(mb, rg, (-1.05, .35, 2.15), a if a < 4 else a*.4+2, rg.uniform(1.0, 1.45), rg.uniform(30, 68), rg.choice(('#2E501E', '#4E7428')), .13)
    for x, y, z in ((.95, -.1, 1.0), (-1.75, -.55, 0), (1.75, -.3, 0), (.2, .1, 1.5)):
        for i in range(L3(22, 10, 3)): blade(mb, rg, (x+rg.gauss(0, .06), y+rg.gauss(0, .06), z), rg.uniform(.3, .7), L3(.028, .05, .1), rg.uniform(.45, 1.1), rg.uniform(0, 6.28), rg.choice((0, 1, 2)), .6)
    fl_wood(mb, R, (-.55, .85, 3.0), (.95, .35, 3.05), .11, .05, ends=(0, 0), seg=3)
    for x, y, s in ((.3, .2, 1), (.9, -.1, -1)): fl_pad(mb, rg, (x+.1, .55-x*.2, 3.08), -.6*s, .85, .35)
    fl_strands(mb, rg, (-.05, .7, 3.0), (.95, .36, 3.0), 1.45, 12)
    st_leaves(mb, R, -1.8, 1.8, -1.5, -.9, 20); fl_cedar_tuft(mb, R, [(-1.0, -.9), (.8, -1.15), (1.9, .2), (-2.0, .2), (0, 1.2)], 1.0)
    return mb, B[:4]
# ====================== tavola 103: acqua, rive, guadi (senza acqua)
def fl_wall(mb, R, x0, x1, y0, y1, z, moss=.7, row=.42, wd=.75):
    """Muretto a secco di conci scuri dal terreno alla quota z, fra (x0,y0) e (x1,y1)."""
    a, b = Vector((x0, y0, 0)), Vector((x1, y1, 0)); L = (b-a).length; d = (b-a)/L; ang = math.degrees(math.atan2(d.y, d.x)); h = -.12; lv = 0
    while h < z-.08:
        hh = min(row, z-h); s = (lv % 2)*wd*.4
        u = -s
        while u < L-.1:
            w = wd*R.uniform(.75, 1.25); a0, a1 = max(0, u), min(L, u+w)
            if a1-a0 > .15:
                p = a+d*((a0+a1)/2); fl_rock(mb, R, (p.x+R.uniform(-.05, .05), p.y+R.uniform(-.05, .05), h), (a1-a0+.04, R.uniform(.55, .72), hh+.04), rz=ang+R.uniform(-4, 4), moss=moss if h+hh >= z-.05 else 0, cuts=2, depth=(.03, .1))
            u += w
        h += hh; lv += 1
def fl_pebbles(mb, R, x0, x1, y0, y1, z, k, s=(.12, .3)):
    for _ in range(L3(k, k//2, k//5)):
        q = R.uniform(*s); fl_cob(mb, R, (R.uniform(x0, x1), R.uniform(y0, y1), z), (q*1.3, q, q*.45), col=R.choice(('#5A6070', '#74706A', '#8A7A62', '#4E5668')))
def forest_stream_steps(R):
    """Letto di ruscello a quattro gradoni di scisto (scende verso -Y): canale largo 3 m, lungo 9,6. Piani d'acqua a z = 0,10 0,50 0,90 1,30, ciascuno lungo 2,4 m da y = -4,8."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=2.5, cap=5, drapes=0, leaf=.3)
    for i in range(4):
        y = -4.8+i*2.4; z = .4*i; off = (.0, .2, -.15, .1)[i]
        x = -1.6+off
        while x < 1.55+off:                                                                       # soglia del salto
            w = rg.uniform(.6, .95); w = min(w, 1.65+off-x); fl_rock(mb, R, (x+w/2, y+2.4-.2, z-.3 if i < 3 else z-.3), (w+.03, .62, .66 if i < 3 else .34), rz=rg.uniform(-6, 6), moss=.45 if rg.random() < .6 else 0, cuts=2, depth=(.03, .1)); x += w
        for _ in range(L3(17, 9, 4)):
            q = rg.uniform(.3, .6); fl_cob(mb, R, (rg.uniform(-1.3, 1.3)+off, y+rg.uniform(.15, 1.9), z-.04), (q*1.25, q, q*.32), col=rg.choice(('#4A5266', '#5A6070', '#6A665E')))
        for sg in (-1, 1):
            fl_wall(mb, R, sg*1.95+off, sg*1.95+off+rg.uniform(-.15, .15), y+.05, y+2.35, z+.42, moss=.65, row=.45, wd=.9)
            for _ in range(2): fl_mossball(mb, R, (sg*(1.85+rg.uniform(0, .3))+off, y+rg.uniform(.3, 2.1), z+.4), rg.uniform(.26, .42), .15, .5)
        B.append(((-1.65+off, y, -.2), (1.65+off, y+2.4, max(.02, z))))
        for sg in (-1, 1): B.append(((min(sg*1.65, sg*2.3)+off, y, -.2), (max(sg*1.65, sg*2.3)+off, y+2.4, z+.42)))
    for sg, ys in ((1, (-2.6, 1.9)), (-1, (-.2, 3.5))):
        for k, y in enumerate(ys):
            z = .4*int((y+4.8)/2.4)+.45; cx, cy = sg*2.9, y+.75; deck = sg > 0 and k == 1; top = 1.66 if deck else z+1.15+.4*k
            # ceppo da cui escono le radici: segato sotto il pianerottolo, spezzato altrove
            fl_bark(mb, R, (cx, cy, -.2), (cx+sg*.05, cy+.05, top), .62, .46, caps=(0, 0), seg=L3(4, 2, 1))
            fl_saw_face(mb, R, (cx+sg*.05, cy+.05, 0), .47, top-.01, L3(18, 12, 8))
            if not deck: st_splinters(mb, R, (cx+sg*.22, cy+.18, top-.1), .24, .34, k=4); fl_mossball(mb, R, (cx-sg*.08, cy-.08, top-.06), .42, .18, .8); fl_mossball(mb, R, (cx-sg*.42, cy-.2, top-.75), .24, .12, .7)
            B.append(((cx-.5, cy-.5, -.2), (cx+.5, cy+.5, top)))
            great_root(mb, [(cx, cy, z+.75), (sg*2.35, y+.3, z+.25), (sg*1.95, y-.1, z-.05), (sg*1.55, y-.45, z-.42), (sg*1.3, y-.9, z-.6)], lambda t: .27*(1-.75*t), L3(9, 7, 5), L3(14, 8, 5), y*9+sg)
            great_root(mb, [(cx, cy-.2, z+.5), (sg*2.55, y-.3, z+.05), (sg*2.45, y-.9, .25), (sg*2.8, y-1.3, -.15)], lambda t: .22*(1-.75*t), L3(9, 7, 5), L3(10, 6, 4), y*7)
            great_root(mb, [(cx, cy, .9), (cx+sg*.55, cy+.2, .35), (cx+sg*1.05, cy+.45, -.15)], lambda t: .2*(1-.7*t), L3(8, 6, 5), L3(9, 6, 4), y*5)
    # pianerottolo di tronchi e assi sulla sponda destra (tavola 103)
    for x in (2.2, 3.15):
        with tint(mb, FL_WOOD): log(mb, st_sub(R), (x, 1.5, 1.74), (x, 4.6, 1.74), .13, .12)
        st_lash(mb, x, 1.75, 1.74, .16, 3)
    for i in range(8):
        with tint(mb, rg.choice(('#B06A3C', '#9A5832', '#C07A48'))): plank(mb, st_sub(R), (2.68+rg.uniform(-.05, .05), 1.85+i*.36, 1.91), (1.5+rg.uniform(-.08, .1), .34, .08), long=1, bev=.02)
    B.append(((1.95, 1.65, 1.65), (3.4, 4.55, 1.95)))
    for x, y, z_ in ((-3.05, -4.35, .14), (-3.0, -4.0, .14), (-3.02, -4.18, .4)):                 # fascio di tronchi legati ai piedi
        fl_wood(mb, R, (x, y, z_), (x+1.6, y+.62, z_+.04), .16, .14)
    st_lash(mb, -2.35, -3.9, .2, .34, 3)
    st_ferns(mb, R, [(x, y, .4*int((y+4.8)/2.4)+.4, s) for x, y, s in ((-2.3, -3.6, .7), (2.35, -.8, .65), (-2.3, 1.2, .7), (2.3, 3.2, .7), (2.4, -4.3, .6))])
    fl_cedar_tuft(mb, R, [(sg*2.0, -4.6+1.3*i, .4*int(1.3*i/2.4+.08)+.42) for i in range(7) for sg in (-1, 1)], .9)
    fl_pebbles(mb, R, -1.5, 1.5, -5.6, -4.8, -.03, 12, (.15, .4))
    st_leaves(mb, R, -2.0, 2.0, -5.5, -4.9, 16)
    return mb, B
def forest_fall_cleft(R):
    """Spaccatura della cascata: due speroni con un cedro ciascuno e vasca ai piedi; larga 7 m, i due cedri arrivano a 9,5. Labbro della cascata a (0, 0.55, 5.0), pelo della vasca a z = 0,22."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=1.6, cap=4, drapes=0, leaf=.25)
    for sg in (-1, 1):
        for pos, size in (((1.45, .9, -.2), (1.7, 1.9, 2.3)), ((1.25, 1.15, 1.95), (1.35, 1.5, 1.9)), ((1.15, 1.35, 3.7), (1.1, 1.2, 1.6)), ((2.6, .55, -.2), (1.3, 1.5, 1.4)), ((2.35, .2, -.2), (1.0, 1.0, .75))):
            B.append(fl_rock(mb, R, (sg*pos[0], pos[1], pos[2]), size, rz=sg*rg.uniform(-9, 9), moss=.45, cuts=6))
        for x, y, z, r in ((1.0, .1, 1.95, .5), (.85, .4, 3.75, .42), (2.6, -.15, 1.18, .48), (1.5, .55, 3.8, .45)): fl_mossball(mb, R, (sg*x, y, z), r, .2, .4)
        cx = sg*2.3
        fl_bark(mb, R, (cx, 1.0, 1.3), (cx+sg*.15, 1.15, 6.6), .72, .46, caps=(0, 0), seg=L3(5, 3, 2))
        fl_bark(mb, R, (cx+sg*.15, 1.15, 6.55), (cx+sg*.22, 1.2, 9.4), .46, .04, caps=(0, 0), seg=L3(3, 2, 1))
        for k, (P_, r0) in enumerate((([(cx-sg*.3, .5, 3.0), (cx-sg*.8, .0, 2.2), (sg*1.3, -.3, 1.3), (sg*1.0, -.75, .4), (sg*.75, -1.1, -.1)], .25),
                       ([(cx, .4, 2.9), (cx+sg*.3, -.2, 1.8), (cx+sg*.1, -.6, .9), (cx+sg*.5, -1.15, -.15)], .29),
                       ([(cx+sg*.4, .8, 2.7), (cx+sg*1.0, .4, 1.5), (cx+sg*1.25, -.1, .6), (cx+sg*1.8, -.5, -.15)], .22),
                       ([(cx-sg*.5, .8, 5.6), (sg*1.0, .6, 5.1), (sg*.62, .55, 4.2), (sg*.75, .4, 3.0)], .17))):
            great_root(mb, P_, lambda t, r0=r0: r0*(1.15-.8*t), L3(9, 7, 5), L3(14, 8, 5), r0*90+k*3+sg)
        for i in range(14):                                                                       # palchi a spirale, sempre piu' corti
            a = 2.39996*i+sg; z_ = 5.3+i*.29; l = 1.9*(1-i/19); p = (cx+sg*.17+math.cos(a)*.22, 1.15+math.sin(a)*.22, z_)
            fl_pad(mb, rg, p, a, l*rg.uniform(.9, 1.15), .36)
        for i in range(3): fl_pad(mb, rg, (cx+sg*.22, 1.2, 9.25), i*2.1, .6, .3)
    fl_rock(mb, R, (0, 1.55, -.2), (1.7, .9, 5.15), moss=0, cuts=4, col='#2E3448')                 # parete bagnata dietro il getto
    B.append(fl_rock(mb, R, (0, 1.0, 4.45), (1.1, .9, .55), moss=.2, cuts=3, col='#3E465C'))      # labbro
    for i in range(13):                                                                           # orlo della vasca
        a = math.pi*(1.04+.92*i/12); fl_rock(mb, R, (math.cos(a)*2.1, .25+math.sin(a)*1.75, -.14), (rg.uniform(.5, .75), rg.uniform(.38, .5), rg.uniform(.3, .46)), rz=math.degrees(a)+90, moss=.5, cuts=4)
    fl_pebbles(mb, R, -1.4, 1.4, -1.0, .7, -.02, 26)
    with tint(mb, FL_WOOD): log(mb, st_sub(R), (-2.5, -1.35, .2), (-.5, -1.85, .14), .17, .15)
    st_ferns(mb, R, [(x, y, z, s) for x, y, z, s in ((-2.9, -.9, 0, .8), (2.8, -1.0, 0, .75), (-1.3, -.15, 1.95, .5), (1.35, -.1, 1.95, .55), (-2.5, -.25, 1.2, .6), (2.6, -.2, 1.2, .5))])
    fl_cedar_tuft(mb, R, [(-2.2, -1.3), (-1.1, -1.75), (1.2, -1.7), (2.3, -1.2), (-3.2, -.2), (3.2, -.2)], 1.1)
    return mb, [((-3.3, .1, -.2), (-.6, 1.9, 3.8)), ((.6, .1, -.2), (3.3, 1.9, 3.8)), ((-.6, 1.1, -.2), (.6, 2.0, 4.9))]
def forest_root_pool(R):
    """Polla cinta da grandi radici: diametro interno 4 m, scarico a destra davanti. Pelo dell'acqua a z = 0,30; fondo di ciottoli a z = 0."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=2.5, cap=5, drapes=1, leaf=.3)
    P = lambda r, a, z: (math.cos(math.radians(a))*r, math.sin(math.radians(a))*r*.86, z)
    fl_bark(mb, R, (0, 3.0, -.2), (0, 3.15, 3.6), 1.05, .72, caps=(0, 0), seg=L3(4, 2, 1))
    fl_bark(mb, R, (0, 3.15, 3.55), (0, 3.25, 7.2), .72, .05, caps=(0, 0), seg=L3(3, 2, 1))
    for i, (path, r0) in enumerate((
            ([P(3.0, 90, 1.5), P(2.55, 122, .75), P(2.3, 158, .5), P(2.25, 195, .62), P(2.3, 228, .35), P(2.7, 250, -.1)], .40),
            ([P(3.0, 90, 1.5), P(2.5, 60, .75), P(2.35, 25, .55), P(2.3, -12, .6), P(2.45, -35, .2), P(3.0, -48, -.15)], .38),
            ([P(3.0, 95, 1.4), P(2.6, 130, .7), P(2.9, 165, .25), P(3.5, 185, -.15)], .28),
            ([P(3.0, 85, 1.4), P(2.6, 48, .6), P(3.0, 15, .2), P(3.6, 2, -.15)], .26),
            ([P(2.35, 165, .75), P(2.05, 200, .45), P(2.05, 236, .55), P(2.2, 265, .25), P(2.3, 285, -.1)], .24),
            ([P(3.2, 110, 1.5), P(2.3, 115, .5), P(1.6, 128, .05)], .2), ([P(3.2, 70, 1.5), P(2.3, 66, .45), P(1.7, 50, .0)], .18))):
        great_root(mb, path, lambda t, r0=r0: r0*(1.15-.55*t), L3(11, 8, 5), L3(22, 12, 7), i*13+1)
    for i in range(20):                                                                           # corona di pietre, aperta allo scarico
        a = -10+i*18
        if 285 <= a % 360 <= 325: continue
        x, y, _ = P(2.55, a, 0); B.append(fl_rock(mb, R, (x, y, -.15), (rg.uniform(.6, .85), rg.uniform(.45, .6), rg.uniform(.45, .62)), rz=a+90, moss=.5, cuts=3))
    for a, z in ((292, .24), (308, .2), (322, .24)):                                               # soglia dello scarico e gradino sotto
        x, y, _ = P(2.45, a, 0); fl_rock(mb, R, (x, y, -.12), (.62, .55, z+.12), rz=a+90, moss=.3, cuts=2)
        x, y, _ = P(3.1, a, 0); fl_cob(mb, R, (x, y, .03), (.6, .45, .18), moss=.3, rz=a+90)
    for a, r in ((140, .5), (175, .42), (215, .45), (255, .5), (20, .45), (-25, .4), (75, .5), (105, .55)): fl_mossball(mb, R, P(2.62, a, .36), r, .2, .45)
    for _ in range(L3(60, 26, 8)):
        r, a = 1.9*math.sqrt(rg.random()), rg.uniform(0, 360); q = rg.uniform(.16, .4); x, y, _ = P(r, a, 0); fl_cob(mb, R, (x, y, -.03), (q*1.3, q, q*.35), col=rg.choice(('#5A6070', '#6A665E', '#8A7A62', '#3E4A5E')))
    for i in range(16):                                                                           # palchi attaccati al fusto
        a = 2.39996*i; z_ = 2.9+i*.27; fl_pad(mb, rg, (math.cos(a)*.3, 3.18+math.sin(a)*.3, z_), a, 2.2*(1-i/21)*rg.uniform(.9, 1.15), .4)
    for i in range(3): fl_pad(mb, rg, (0, 3.25, 7.05), i*2.1, .65, .3)
    st_ferns(mb, R, [(*P(3.0, a, 0)[:2], 0, s) for a, s in ((150, .65), (215, .55), (10, .6), (335, .5), (80, .6), (265, .4))])
    fl_cedar_tuft(mb, R, [P(3.0, a, 0) for a in (130, 190, 240, 275, 350, 30, 60)], 1.1)
    st_leaves(mb, R, -2.6, 2.0, -3.0, -2.4, 18)
    return mb, B+[((-1.0, 2.0, -.2), (1.0, 3.9, 2.0))]
def forest_arch_footbridge(R):
    """Passerella ad arco di mezzi tronchi, lungo X: luce 5,6 m, larga 1,7, colmo a 1,0; pali e corde."""
    mb = MB(); rg = st_sub(R); E, H = 2.8, 1.0; ST_CFG.update(dens=3., cap=6, drapes=1, leaf=.4)
    z = lambda x: .12+(H-.12)*max(0, 1-(x/(E+.35))**2)*1.02
    for sg in (-1, 1):                                                                            # travi curve
        great_root(mb, [(x, sg*.68, z(x)-.30) for x in (-3.1, -2.0, -.7, .7, 2.0, 3.1)], lambda t: .17+.015*math.sin(t*14), L3(12, 8, 5), L3(20, 10, 6), 4+sg)
    n = 18; run = 2*E/n
    for i in range(n):                                                                            # traversi di mezzi tronchi
        x = -E+run*(i+.5); s = math.atan2(z(x+.1)-z(x-.1), .2)
        with put(mb, x, rg.uniform(-.03, .03), z(x)-.09, 0, 0, -math.degrees(s)):
            with tint(mb, rg.choice(('#B06A3C', '#9A5832', '#C07A48'))): log(mb, st_sub(R), (0, -.92+rg.uniform(-.06, .03), 0), (0, .92+rg.uniform(-.03, .06), 0), run*.53, run*.5, wob=.07, seg=L3(3, 2, 1), flat=1.)
    xs = (-2.65, -.95, .95, 2.65)
    for sg in (-1, 1):
        tops = []
        for x in xs: fl_post(mb, R, x, sg*.88, z(x)-.55, z(x)+.95, .095); tops.append(Vector((x, sg*.88, z(x)+.78)))
        for a, b in zip(tops, tops[1:]):
            st_rope(mb, sag(a, b, .10), .032); st_rope(mb, sag(a-Vector((0, 0, .42)), b-Vector((0, 0, .42)), .07), .024)
        for x in xs: st_lash(mb, x, sg*.88, z(x)-.14, .11, 3)
        for k, (x, w) in enumerate(((-3.05, .9), (-2.55, .7), (2.55, .75), (3.1, .95))):
            fl_rock(mb, R, (x, sg*(.8+.12*(k % 2)), -.15), (w, w*.9, w*.62), rz=rg.uniform(-30, 30), moss=.7)
        fl_mossball(mb, R, (sg*3.2, .95, .28), .34, .18, .6); fl_mossball(mb, R, (sg*3.2, -.9, .3), .3, .16, .6)
    for sg in (-1, 1):
        with tint(mb, '#8A5030'): plank(mb, st_sub(R), (sg*3.1, 0, .06), (.5, 1.9, .16), long=1, bev=.03)
    fl_pebbles(mb, R, -1.5, 1.5, -1.2, 1.2, -.04, 10, (.2, .45))
    st_ferns(mb, R, [(-3.4, -1.1, 0, .55), (3.4, 1.0, 0, .55), (2.9, -1.3, 0, .45)])
    fl_cedar_tuft(mb, R, [(x, y) for x in (-3.4, 3.4) for y in (-1.0, .4, 1.3)], .9)
    q = 10; V = [(x, y, zz) for x in (lerp(-3.35, 3.35, i/q) for i in range(q+1)) for y, zz in ((-.82, z(x)), (.82, z(x)), (-.82, z(x)-.25), (.82, z(x)-.25))]
    F = [f for i in range(q) for k in (i*4,) for f in ((k, k+1, k+5, k+4), (k+2, k+6, k+7, k+3), (k, k+4, k+6, k+2), (k+1, k+3, k+7, k+5))]
    B = [('mesh', V, F)]+[((-2.75, sg*.88-.06, .2), (2.75, sg*.88+.06, 0), 1.5, 1.5, 'x') for sg in (-1, 1) if False]
    return mb, B
def forest_log_weir(R):
    """Chiusa di tronchi legati: lunga 7,3 m in X con il bacino cinto di pietre, alta 1,05, stramazzo largo 1,4 al centro (soglia a z = 0,68). Monte = +Y (pelo a z = 0,8), valle = -Y."""
    mb = MB(); rg = st_sub(R); ST_CFG.update(dens=3., cap=6, drapes=1, leaf=.4); r = .175
    for i in range(3):
        z = r*(1.9*i+.85)
        spans = ((-2.75, 2.75),) if i < 2 else ((-2.75, -.68), (.68, 2.75))
        for x0, x1 in spans: fl_bark(mb, R, (x0+rg.uniform(-.08, .08), rg.uniform(-.02, .02), z), (x1+rg.uniform(-.08, .08), rg.uniform(-.02, .02), z), r*rg.uniform(.98, 1.08), r, col=rg.choice(('#8A4A2C', '#9A5632')), seg=L3(6, 3, 1))
    fl_bark(mb, R, (-2.7, .28, r), (2.7, .28, r), r, r, col='#7A4228', seg=L3(4, 2, 1))               # secondo corso a monte
    for x in (-1.95, -.88, .88, 1.95):                                                            # pali a valle e a monte, con le fasce di canapo
        h = 1.3 if abs(x) > 1.5 else 1.12
        fl_post(mb, R, x, -.27, -.3, h, .095, rope=False); fl_post(mb, R, x, .29, -.3, h-.06, .095, rope=False)
        for k in (-.05, .05): st_rope(mb, [(x+k, -.4, .1), (x+k, -.38, .6), (x+k, -.36, 1.02), (x+k, 0, 1.06), (x+k, .36, 1.0)], .024)
        st_rope(mb, [(x-.13, -.41, .42), (x+.13, -.41, .68)], .026); st_rope(mb, [(x+.13, -.41, .42), (x-.13, -.41, .68)], .026)
        st_lash(mb, x, -.27, h-.22, .12, 3)
    for x in (-.62, .62): fl_wood(mb, R, (x, -.24, .66), (x, .34, .72), .07, seg=1)
    for sg in (-1, 1):                                                                            # spalle di pietra e orlo del bacino a monte
        fl_wall(mb, R, sg*2.7, sg*3.6, -.42, -.42, .8, moss=.8, row=.4, wd=.55); fl_wall(mb, R, sg*2.7, sg*3.65, .25, .35, 1.1, moss=.8, row=.45, wd=.55)
        fl_wall(mb, R, sg*3.3, sg*3.05, .65, 2.4, .95, moss=.85, row=.42, wd=.65)
        for x, y, z in ((3.05, -.4, .78), (3.3, .32, 1.08), (3.2, 1.3, .93), (3.05, 2.2, .9)): fl_mossball(mb, R, (sg*x, y, z), .36, .16, .6)
        fl_rock(mb, R, (sg*3.65, -.95, -.12), (.7, .65, .45), rz=sg*20, moss=.6)
        fl_rock(mb, R, (sg*2.7, -.85, -.12), (.6, .5, .35), rz=sg*55, moss=.6)
    fl_pebbles(mb, R, -2.0, 2.0, -1.4, -.6, -.03, 16)
    for x in (-2.45, -1.4, 1.4, 2.45): fl_mossball(mb, R, (x, .02, r*5.45), .24, .08, .8)
    st_ferns(mb, R, [(-3.2, -1.1, 0, .55), (3.1, -1.0, 0, .5), (-3.9, .9, 0, .6), (3.85, 1.6, 0, .55)])
    fl_cedar_tuft(mb, R, [(-3.9, -.6), (-2.6, -1.15), (2.7, -1.2), (3.9, -.3), (3.75, .9), (-3.7, 1.9)], 1.0)
    return mb, [((-2.7, -.4, -.3), (-.68, .45, 1.1)), ((.68, -.4, -.3), (2.7, .45, 1.1)), ((-.68, -.3, -.3), (.68, .35, .68)), ((-3.7, -.75, -.3), (-2.7, .65, 1.1)), ((2.7, -.75, -.3), (3.7, .65, 1.1)),
                ((-3.6, .65, -.3), (-2.75, 2.45, .95)), ((2.75, .65, -.3), (3.6, 2.45, .95))]
def forest_ford_stones(R):
    """Guado a passi di pietra lungo Y: sette massi piatti (piano a 0,32 m) su 6,5 m, ghiaia fra l'uno e l'altro. Pelo dell'acqua consigliato a z = 0,16."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=4., cap=8, drapes=1, leaf=.4)
    for i in range(7):
        y = -3.0+i*1.0; x = .28*math.sin(i*1.9)
        B.append(fl_rock(mb, R, (x, y, -.14), (rg.uniform(.85, 1.1), rg.uniform(.66, .78), .46), rz=rg.uniform(-18, 18), moss=.0, cuts=4, depth=(.03, .12), col=rg.choice(('#6E7488', '#787E8E', '#666C80'))))
        for _ in range(L3(3, 2, 1)):
            a = rg.uniform(0, 6.28); fl_mossball(mb, R, (x+math.cos(a)*.42, y+math.sin(a)*.3, .14), rg.uniform(.09, .16), .08, 1.)
    for sg in (-1, 1):
        for i in range(5):
            s = rg.uniform(.3, .7); fl_rock(mb, R, (sg*rg.uniform(.95, 1.7), -2.8+i*1.4+rg.uniform(-.3, .3), -.12), (s*1.2, s, s*.6), rz=rg.uniform(0, 180), moss=.35, cuts=4)
    fl_pebbles(mb, R, -1.5, 1.5, -3.6, 3.6, -.03, 70, (.1, .26))
    for y in (-3.55, 3.55): fl_cedar_tuft(mb, R, [(-1.0, y), (.9, y), (-1.6, y*.8), (1.6, y*.85)], 1.0)
    st_leaves(mb, R, -1.2, 1.2, -3.6, -3.0, 10)
    return mb, B
def forest_bank_edge(R):
    """Sponda modulare di 4 m lungo X: scarpata di scisto e muschio con radice, acqua verso -Y (ciglio a 0,55 m, battigia a y = -0,9)."""
    mb = MB(); rg = st_sub(R); B = []; ST_CFG.update(dens=3., cap=6, drapes=2, leaf=.4)
    x = -2.0
    while x < 1.95:
        w = min(rg.uniform(.6, 1.0), 2.0-x); w = 2.0-x if 2.0-x-w < .35 else w
        fl_rock(mb, R, (x+w/2, .12+rg.uniform(-.1, .1), -.15), (w+.05, rg.uniform(.7, .9), rg.uniform(.55, .72)), rz=rg.uniform(-7, 7), moss=.6, cuts=4)
        x += w
    for i in range(5): x = -1.6+i*.8; fl_mossball(mb, R, (x+rg.uniform(-.15, .15), .42, .42), rg.uniform(.42, .55), .22, .45)
    for i in range(6): s = rg.uniform(.22, .48); fl_rock(mb, R, (-1.7+i*.68, -.52+rg.uniform(-.18, .18), -.1), (s*1.3, s, s*.6), rz=rg.uniform(0, 180), moss=.25, cuts=4)
    great_root(mb, [(.3, 1.05, .0), (.45, .55, .6), (.7, -.05, .55), (1.1, -.45, .2), (1.3, -.95, -.15)], lambda t: .19*(1-.7*t), L3(9, 7, 5), L3(14, 8, 5), 3.)
    great_root(mb, [(.55, .45, .55), (-.2, .05, .52), (-.9, -.2, .4), (-1.4, -.5, -.12)], lambda t: .12*(1-.7*t), L3(8, 6, 5), L3(11, 6, 4), 8.)
    fl_pebbles(mb, R, -2.0, 2.0, -1.15, -.65, -.03, 30)
    st_ferns(mb, R, [(-1.35, .35, .55, .6), (1.6, .3, .55, .5)])
    fl_cedar_tuft(mb, R, [(-1.9, .4, .55), (-.6, .45, .6), (.0, .3, .62), (.9, .5, .55), (1.85, .35, .5), (-1.1, -.75), (.5, -.8)], 1.0)
    st_leaves(mb, R, -1.8, 1.8, -.2, .5, 14, z=.66)
    return mb, [((-2.0, -.25, -.2), (2.0, .7, .55))]
def fl_piece(fn, seed):
    """Seme fisso, muschio leggero, facce sepolte tolte e niente ciuffi automatici."""
    def go(R):
        ST_CFG.clear(); ST_CFG.update(crag=False, hi=False, dens=4., cap=9, lean=True, drapes=2, leaf=.5, step=.34, sides=8, angle=17.)
        mb, b = fn(random.Random(seed)); st_cull(mb); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
FLORA = {f_.__name__: fl_piece(f_, 7300+i*23) for i, f_ in enumerate((forest_hollow_cedar, forest_split_cedar, forest_sawn_stump, forest_log_stair, forest_nurse_log,
    forest_glow_caps, forest_bracket_chunk, forest_berry_bush, forest_sword_fern_giant, forest_fiddlehead_clump, forest_beard_moss, forest_moss_mound, forest_flora_outcrop,
    forest_stream_steps, forest_fall_cleft, forest_root_pool, forest_arch_footbridge, forest_log_weir, forest_ford_stones, forest_bank_edge))}
