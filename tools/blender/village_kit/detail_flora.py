# ---------- dettagli dei Narrows, flora di paese (tavola narrows-dettagli-4-flora): armeria, rosmarino, bouganville sul muretto,
# limone in vaso, orto rialzato, edera dalla trave. Fronte verso -Y, quota 0 = terra, metri. Nomi interni col prefisso df_.
# Foglie e petali nella superficie delle foglie (mat=2, doppia faccia). I tre LOD usano gli stessi semi: si emette un elemento ogni `df_step()`, ingrandito.
DF_WOOD, DF_WOOD_D, DF_DARK = '#9A6B42', '#7A5034', '#6E5E55'


def df_step(a=3, b=9): return L3(1, a, b)


def df_col(mb, h, vs, fs, ks, sat=1.):
    """Lamina a colore pieno nella superficie delle foglie."""
    o = getattr(mb, 't', None); mb.t = None; c = hx(h, sat=sat)
    mb.add(vs, fs, [uv(PLASTER, .5, .5)]*len(vs), [tuple(min(1., q*k) for q in c) for k in ks], mat=2, smooth=False); mb.t = o


def df_leaf(mb, p, d, n, L, w, col, k=1., fold=.22):
    """Foglia a due triangoli piegata sulla nervatura: p attacco, d direzione, n lato in vista."""
    p = Vector(p); d = Vector(d).normalized(); n = Vector(n); s = d.cross(n); s = s.normalized() if s.length > 1e-3 else d.orthogonal().normalized(); n = s.cross(d)
    m = p+d*L*.45; up = n*w*fold
    df_col(mb, col, [p, m+s*w*.5+up, p+d*L, m-s*w*.5+up], [(0, 1, 2), (0, 2, 3)], (.74*k, 1.14*k, 1.08*k, .92*k))


def df_dir(R, z0=-1., z1=1.):
    z = R.uniform(z0, z1); a = R.uniform(0, 6.2832); q = math.sqrt(max(0, 1-z*z)); return Vector((math.cos(a)*q, math.sin(a)*q, z))


def df_stick(mb, pts, r0, r1, col, n=None):
    """Fusto sottile continuo (prisma lungo una spezzata), colore pieno."""
    n = n or L3(4, 3, 3); P_ = [Vector(p) for p in pts]; m = len(P_)-1; vs = []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, m)]-P_[max(i-1, 0)]).normalized(); s = d.orthogonal().normalized(); t = d.cross(s); r = lerp(r0, r1, i/m)
        vs += [p+(s*math.cos(6.2832*j/n)+t*math.sin(6.2832*j/n))*r for j in range(n)]
    o = getattr(mb, 't', None); mb.t = None; c = hx(col)
    mb.add(vs, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m) for j in range(n)], [uv(PLASTER, .5, .5)]*len(vs), [tuple(q*(.8 if j % n == 0 else 1.05) for q in c) for j in range(len(vs))], mat=2, smooth=False); mb.t = o


def df_ground(mb, R, rx, ry, pebbles=12, tufts_=5, x=0., y=0., moss=True):
    """Chiazza di terra chiara dal bordo irregolare, sassi grigi, muschio e ciuffi secchi, come ai piedi di ogni pezzo della tavola."""
    n = L3(22, 14, 8); sd = R.uniform(0, 50)
    ring = lambda k, z: [(x+math.cos(a)*rx*k*(1+.22*n3((math.cos(a)*2+sd, math.sin(a)*2, 0), 1.3)), y+math.sin(a)*ry*k*(1+.22*n3((math.cos(a)*2, math.sin(a)*2+sd, 0), 1.3)), z) for a in (6.2832*i/n for i in range(n))]
    vs = ring(1., .004)+ring(.62, .022)+[(x, y, .03)]
    with tint(mb, '#C69C6A'):
        mb.add(vs, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)], [uv(PLASTER, .5+v[0]*.2, .5+v[1]*.2) for v in vs], [.86]*n+[1.04]*n+[.92])
    for i in range(pebbles):
        a = 6.2832*i/pebbles+R.uniform(-.3, .3); d = R.uniform(.62, .95); s = R.uniform(.035, .085)*min(1.3, .6+rx)
        p = (x+math.cos(a)*rx*d, y+math.sin(a)*ry*d); col = R.choice(('#8E8A86', '#A29A90', '#7C7C82', '#B0A28E')); rz = R.uniform(0, 180); hz = R.uniform(.45, .75)
        if C.lod == 2 and i % 2: continue
        with put(mb, p[0], p[1], 0, rz), tint(mb, col): lathe(mb, [(s*1.15, 0, .6), (s, s*hz*.7, 1.), (s*.55, s*hz*1.15, 1.18), (0, s*hz*1.2, 1.1)], PLASTER, n=L3(7, 5, 4), wob=.3)
    for i in range(12 if moss else 0):                                                            # erbette basse a ciuffetti
        a = R.uniform(0, 6.2832); d = R.uniform(.35, .9); c = Vector((x+math.cos(a)*rx*d, y+math.sin(a)*ry*d, .025)); col = R.choice(('#7E9A3C', '#96A840', '#6C8A34'))
        for j in range(8):
            t = j*2.39996; q = R.uniform(.035, .065)
            if i % df_step(2, 4) == 0: df_leaf(mb, c, (math.cos(t), math.sin(t), R.uniform(.25, .9)), (0, 0, 1), q, q*.55, col)
    for i in range(tufts_):
        a = 6.2832*(i+.4)/tufts_+R.uniform(-.3, .3); c = (x+math.cos(a)*rx*.82, y+math.sin(a)*ry*.82)
        for j in range(10):
            h = R.uniform(.09, .24); az = R.uniform(0, 6.2832); lean = R.uniform(.25, .75); dx, dy = R.gauss(0, .025), R.gauss(0, .025); col = R.choice(('#C9A848', '#B89A42', '#8C9A3C'))
            if j % df_step(2, 4): continue
            b = Vector((c[0]+dx, c[1]+dy, .01)); d_ = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-d_.y, d_.x, 0))*L3(.007, .011, .02)
            m = b+d_*h*lean*.35+Vector((0, 0, h*.7)); t = b+d_*h*lean+Vector((0, 0, h*(1-.3*lean)))
            df_col(mb, col, [b-s, b+s, m+s*.7, t, m-s*.7], [(0, 1, 2, 4), (4, 2, 3)], (.7, .7, 1., 1.15, 1.))
    for _ in range(L3(3, 2, 1)): blade(mb, R, (x+R.uniform(-rx, rx)*.4, y+R.uniform(-ry, ry)*.4, 0), .1, L3(.02, .03, .05), .5, R.uniform(0, 6.28), 0, .7)


# ---------------- armeria rosa
def coast_plant_thrift(R):
    """Cuscino d'armeria: cupola fitta di foglie ad ago con i capolini rosa tondi sui gambi."""
    mb = MB(); A, B, H = .46, .40, .40
    df_ground(mb, R, .62, .52, 13, 6)
    n = L3(18, 12, 8); prof = [(1., .0, .55), (.95, .12, .75), (.76, .24, .9), (.45, .31, 1.), (.0, .33, 1.05)]
    with tint(mb, '#7A9E38'):
        with put(mb, 0, 0, 0): lathe(mb, [(r*.34, z*.78, k) for r, z, k in prof], PLASTER, n=n)
    S = random.Random(11); st = df_step(4, 11)
    for i in range(1600):                                                                         # aghi: coprono la cupola e sporgono
        d = df_dir(S, .02, 1.); base = Vector((d.x*A*.72, d.y*B*.72, d.z*H*.7+.01)); out = Vector((d.x/A, d.y/B, d.z/H)).normalized()
        e = (out+Vector((S.uniform(-.55, .55), S.uniform(-.55, .55), S.uniform(-.05, .6)))).normalized(); L = S.uniform(.11, .19); col = S.choice(('#6C9434', '#7EA83A', '#587E2C', '#98B846', '#668C30'))
        if i % st: continue
        s = e.cross(out); s = s.normalized() if s.length > 1e-3 else e.orthogonal().normalized(); w = L3(.0075, .017, .03)
        df_col(mb, col, [base-s*w, base+s*w, base+e*L*L3(1, 1.05, 1.15)], [(0, 1, 2)], (.62, .7, 1.22))
    for i in range(70):                                                                           # capolini: a spirale sulla cupola, piu' alti in cima
        f = (i+.5)/70; z = 1-f*.9; q = math.sqrt(1-z*z); a = i*2.39996+S.uniform(-.2, .2)
        d = Vector((math.cos(a)*q, math.sin(a)*q, z)); out = Vector((d.x/A, d.y/B, d.z/H)).normalized(); k = S.uniform(1.04, 1.26)
        base = Vector((d.x*A*.7, d.y*B*.7, d.z*H*.7)); top = Vector((d.x*A*k, d.y*B*k, d.z*H*k+S.uniform(.04, .1)))
        col = S.choice(('#EC93BC', '#E885B0', '#F2A8C8', '#DE7CA8', '#F0A0C0')); r = S.uniform(.031, .038)
        if C.lod and i % 3: continue
        r *= L3(1, 1.3, 1.7)
        if C.lod == 0: df_stick(mb, [base, top], .0045, .0035, '#8C8A3A', 3)
        o = getattr(mb, 't', None); mb.t = None
        with tint(mb, col): lathe(mb, [(0, -r*.6, .68), (r*.96, -r*.22, .9), (r*.82, r*.42, 1.12), (0, r*.66, 1.22)] if C.lod < 2 else [(0, -r, .7), (r, 0, 1.), (0, r, 1.2)], PLASTER, c=(top.x, top.y, top.z), n=L3(7, 5, 4), wob=.02, seed=i)
        if C.lod == 0:
            for j in range(3):                                                                    # puntine dei fiorellini
                e = df_dir(S, .3, 1.); c = top+e*r*.92; u = e.orthogonal().normalized()*r*.34; v = e.cross(u)
                df_col(mb, '#FAD0E2', [c+u, c+v, c-u-v*.5], [(0, 1, 2)], (1., 1.1, 1.))
    return mb, [((-.38, -.33, 0), (.38, .33, .34), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


# ---------------- rosmarino
def coast_plant_rosemary(R):
    """Cespuglio di rosmarino: fusti legnosi contorti e rami dritti fitti di aghi verde argento."""
    mb = MB()
    df_ground(mb, R, .70, .58, 13, 5)
    S = random.Random(23); st = df_step(4, 10)
    for i in range(30):
        a = i*2.39996; f = ((i+.5)/30)**.5                                                        # dal centro (alti) all'orlo (aperti a ventaglio)
        root = Vector((math.cos(a)*f*.07, math.sin(a)*f*.07, .02))
        h = lerp(1.12, .56, f**1.6)*S.uniform(.9, 1.08); rad = f*.62*S.uniform(.85, 1.15)
        end = Vector((math.cos(a)*rad, math.sin(a)*rad*.82, h))
        fork = Vector((math.cos(a)*rad*.34+S.uniform(-.04, .04), math.sin(a)*rad*.3+S.uniform(-.04, .04), h*.3))
        mid = fork.lerp(end, .5)+Vector((math.cos(a)*rad*.1, math.sin(a)*rad*.08, -.02))
        if C.lod < 2 or i % 2 == 0:
            with tint(mb, '#6E4A32'): log(mb, R, root, fork, .024-.008*f, .012, wob=.25, seg=L3(2, 1, 1), ends=(0, 0))
            df_stick(mb, [fork, mid, end], .009, .003, '#77704A', 3)
        path = lambda t: fork.lerp(mid, t*2) if t < .5 else mid.lerp(end, t*2-1)
        pale = S.random()
        for j in range(44):
            t = (j+.5)/44; az = j*2.39996; p = path(t); d = (path(min(1, t+.08))-path(max(0, t-.08))).normalized()
            u = d.orthogonal().normalized(); v = d.cross(u); side = u*math.cos(az)+v*math.sin(az)
            e = (side*S.uniform(.65, 1.)+d*S.uniform(.55, 1.05)).normalized(); L = S.uniform(.065, .105)*(1-.35*max(0, t-.82)/.18)
            col = S.choice(('#4E8070', '#5E9282', '#3E6C5E', '#76A898', '#4A7A62') if pale < .7 else ('#6E9E90', '#86B4A4', '#4E8070'))
            if j % st or (C.lod == 2 and i % 2): continue
            df_leaf(mb, p, e, d, L*L3(1.14, 1.35, 1.8), L*L3(.26, .42, .64), col, .78+.42*t, .3)
        if C.lod < 2:
            for j in range(4): df_leaf(mb, end, (end-mid).normalized()+df_dir(S)*.45, df_dir(S), .06, .012, '#8CBCAA', 1.1)
    for i in range(16):                                                                           # rametti bassi: chiudono la base
        a = i*2.39996+.7; root = Vector((math.cos(a)*.06, math.sin(a)*.06, .1)); end = Vector((math.cos(a)*S.uniform(.3, .46), math.sin(a)*S.uniform(.25, .38), S.uniform(.24, .46)))
        if C.lod == 0: df_stick(mb, [root, end], .008, .003, '#6E5A3C', 3)
        for j in range(18):
            t = .22+.78*(j+.5)/18; az = j*2.39996; d = (end-root).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
            e = (u*math.cos(az)+v*math.sin(az))*.8+d*.8; col = S.choice(('#48786A', '#568A78', '#38645A', '#6C9C8A'))
            if j % st == 0 and not (C.lod == 2 and i % 2): df_leaf(mb, root.lerp(end, t), e, d, .092*L3(1, 1.3, 1.8), .092*L3(.26, .42, .64), col, .72+.3*t, .3)
    return mb, [((-.45, -.38, 0), (.45, .38, .8), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


# ---------------- bouganville sul muretto
def df_bract(mb, c, n, r, col, a0, k=1.):
    """Fiore di bouganville: tre brattee a punta intorno al centro chiaro."""
    n = Vector(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); d = lambda t: u*math.cos(t)+v*math.sin(t)
    if C.lod == 2: df_leaf(mb, c-d(a0)*r, d(a0), n, r*2.2, r*1.7, col, k); return
    for i in range(3):
        t = a0+i*2.0944
        df_col(mb, col, [c, c+d(t-.75)*r*.72+n*r*.38, c+d(t)*r*1.12+n*r*.5, c+d(t+.75)*r*.72+n*r*.38], [(0, 1, 2, 3)], (.66*k, .98*k, 1.14*k, .94*k))
    if C.lod == 0 and a0 < 3.1: df_col(mb, '#F6E6C0', [c+n*r*.42+d(a0+i*2.0944+1.)*r*.16 for i in range(3)], [(0, 1, 2)], (1., 1., 1.))


def coast_plant_bougainvillea(R):
    """Muretto d'intonaco corallo col telaio di legno su basamento di pietra, e la bouganville che sale e ricade."""
    mb = MB(); X, T, z0, z1 = .88, .17, .42, 2.02
    df_ground(mb, R, 1.22, .66, 12, 5, .06, -.05)
    for row, (za, zb) in enumerate(((0, .22), (.22, .42))):                                       # basamento a conci
        x = -X-.06
        while x < X+.05:
            w = R.uniform(.26, .44); w = X+.06-x if X+.06-x-w < .18 else w
            with tint(mb, R.choice(('#A8A29A', '#948E8A', '#B8AE9E'))): hewn_block(mb, R, (x+w/2, 0, (za+zb)/2), (w-.014, T*2+.14-row*.03, zb-za-.012))
            x += w
    # intonaco corallo: due facce mosse e i fianchi, con lo spigolo consumato
    nx, nz = L3(9, 5, 2), L3(9, 5, 2)
    for sg in (-1, 1):
        vs = []; cs = []
        for j in range(nz+1):
            for i in range(nx+1):
                x = lerp(-X, X, i/nx); z = lerp(z0, z1, j/nz); inner = 0 < i < nx and 0 < j < nz
                vs.append((x, sg*(T+(.022*n3((x*2.5, sg*3, z*2.5), 1.3) if inner else 0)), z)); cs.append(1.0+.16*n3((x*1.7, sg, z*1.7), 1.6)-(.16 if j == 0 else 0))
        F = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]
        with tint(mb, '#F28E74'): mb.add(vs, F if sg < 0 else [f[::-1] for f in F], [uv(PLASTER, .5+v[0]*.4, v[2]/2.4) for v in vs], cs)
    with tint(mb, '#E27C66'):
        for sg in (-1, 1): quad(mb, [(sg*X, -sg*T, z0), (sg*X, sg*T, z0), (sg*X, sg*T, z1), (sg*X, -sg*T, z1)], PLASTER, .92, [(0, 0), (.2, 0), (.2, .8), (0, .8)])
    if C.lod < 2:
        for k in range(14):                                                                       # crepe e mattoni dove l'intonaco e' caduto, sul canto sinistro
            z = R.uniform(z0+.08, z1-.3) if k > 5 else z0+.1+k*.06
            with tint(mb, R.choice(('#C47A5E', '#B06A52', '#D99478'))): plank(mb, R, (-X+.045+R.uniform(0, .07)*(k < 6), -T-.006, z), (R.uniform(.05, .13), .018, .04), bev=.004)
    with tint(mb, DF_WOOD):
        plank(mb, R, (.02, 0, z1+.07), (2*X+.34, T*2+.16, .15), bev=.022)                         # trave in cima
        plank(mb, R, (0, 0, z0+.05), (2*X+.08, T*2+.08, .12), bev=.018)                           # traversa bassa
        for x, w in ((-X+.02, .11), (X-.02, .14)): plank(mb, R, (x, 0, (z0+z1)/2+.02), (w, T*2+.06, z1-z0-.04), long=2, bev=.018)
    with tint(mb, DF_WOOD_D):                                                                     # mensola e saetta a sinistra
        plank(mb, R, (-X+.11, -T-.035, z1-.17), (.17, .07, .36), long=2)
        plank(mb, R, (-X+.34, -T-.025, z1-.19), (.52, .045, .085), Matrix.Rotation(-math.radians(42), 4, 'Y'))
    # tronco intrecciato dal piede destro fino alla trave
    main = [(.62, -.62, .02), (.42, -.42, .2), (.25, -.29, .55), (.34, -.25, .95), (.22, -.26, 1.4), (.30, -.24, 1.85), (.18, -.20, 2.18), (-.05, -.08, 2.24)]
    for k, (ph, r) in enumerate(((0, .045), (2.1, .032), (4.2, .024))):
        pts = [Vector(p)+Vector((math.cos(i*1.9+ph)*.05, math.sin(i*1.9+ph)*.03, 0)) for i, p in enumerate(main)]
        with tint(mb, '#8A5E40'):
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                if C.lod < 2 or k == 0: log(mb, R, a, b, r*(1-i*.085), r*(1-(i+1)*.085), wob=.2, seg=1, ends=(i == 0, 0))
    for k in range(4):
        with tint(mb, '#8A5E40'): log(mb, R, (.6, -.6, .05), (.6+R.uniform(-.35, .3), -.6+R.uniform(-.2, .12), .01), .025, .006, wob=.3, seg=1, ends=(0, 0))
    # tralci: (punti, quantita' di ciuffi)
    sprays = [([(.18, -.2, 2.2), (-.3, -.18, 2.27), (-.78, -.2, 2.24), (-1.12, -.24, 2.02), (-1.22, -.26, 1.68)], 13),
              ([(.1, -.12, 2.24), (.55, -.15, 2.32), (.98, -.18, 2.22), (1.22, -.22, 1.98), (1.36, -.24, 1.8)], 13),
              ([(-.6, -.1, 2.22), (-.35, .06, 2.3), (.1, .18, 2.24)], 5),
              ([(.2, -.26, 2.1), (.48, -.33, 1.75), (.78, -.32, 1.42), (1.02, -.3, 1.3)], 10),
              ([(.24, -.27, 1.75), (-.06, -.31, 1.45), (-.2, -.31, 1.1), (-.34, -.3, .86)], 9),
              ([(.3, -.28, 1.0), (.55, -.4, .8), (.62, -.47, .52), (.82, -.52, .3)], 7),
              ([(.28, -.29, 2.0), (.3, -.34, 1.5), (.14, -.31, 1.05)], 7),
              ([(.0, -.2, 2.22), (.12, -.3, 1.95), (-.2, -.28, 1.72)], 5)]
    S = random.Random(37); n_ = 0; st = df_step(3, 6)
    clumps = []
    for pts, k in sprays:
        P_ = [Vector(p) for p in pts]; m = len(P_)-1
        if C.lod < 2: df_stick(mb, P_, .012, .004, '#6E5A34')
        for i in range(k):
            t = (i+S.random())/k*m; j = min(m-1, int(t)); c = P_[j].lerp(P_[j+1], t-j); clumps.append((c, S.uniform(.085, .15)*(1-.3*i/k)))
    clumps += [(Vector((S.uniform(-.05, .55), -.25+S.uniform(-.04, .03), S.uniform(1.75, 2.3))), S.uniform(.12, .17)) for _ in range(10)]
    for c, r in clumps:
        for i in range(5):
            d = df_dir(S, -.8, .9); p = c+Vector((d.x*r, d.y*r*.6+.01, d.z*r*.8)); col = S.choice(('#5C9030', '#74A83A', '#447426', '#8CB844'))
            e = d+Vector((0, -.3, -.2)); L = S.uniform(.115, .155)
            if (i+n_) % st == 0: df_leaf(mb, p, e, (d.x*.4, -1, .6+d.z*.3), L*L3(1, 1.3, 1.8), L*L3(.66, .9, 1.3), col, S.uniform(.85, 1.15), .2)
        for i in range(4):
            d = df_dir(S, -.7, 1.); d.y = -abs(d.y) if S.random() < .85 else abs(d.y)
            p = c+Vector((d.x*r*1.05, d.y*r*.85-.015, d.z*r*.95)); col = S.choice(('#D81E6E', '#C4145E', '#E8347E', '#D0207A', '#EC4C90')); rr = S.uniform(.052, .07); a0 = S.uniform(0, 6.28)
            nrm = d+Vector((0, -.8, .35))
            if (i+n_) % st == 0: df_bract(mb, p, nrm, rr*L3(1, 1.35, 1.9), col, a0, S.uniform(.9, 1.1))
        n_ += 1
    for _ in range(26):                                                                           # petali caduti
        c = Vector((S.gauss(.6, .25), S.gauss(-.6, .1), .035)); col = S.choice(('#D81E6E', '#E8347E'))
        a = S.uniform(0, 6.28)
        if C.lod == 0: df_leaf(mb, c, (math.cos(a), math.sin(a), 0), (0, 0, 1), .06, .042, col, 1., .15)
    for bx, by in ((-1.05, -.28), (-.42, -.42), (1.12, .05)):                                     # erbe giovani davanti al basamento
        for k in range(3):
            top = Vector((bx+S.uniform(-.07, .07), by+S.uniform(-.05, .05), S.uniform(.18, .34)))
            df_stick(mb, [(bx, by, 0), top], .006, .003, '#5E7A30', 3)
            for i in range(10):
                t = .25+.075*i; p = Vector((bx, by, 0)).lerp(top, t); a = i*2.4
                if C.lod == 0 or i % 3 == 0: df_leaf(mb, p, (math.cos(a), math.sin(a), .6), (0, 0, 1), .07, .028, '#6E9A36')
    return mb, [((-X-.12, -T-.08, 0), (X+.12, T+.08, 2.15), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


# ---------------- limone in vaso
def df_lemon(mb, p, tilt, az, s):
    n = L3(10, 7, 5)
    prof = [(0, -.078, .75), (.014, -.068, .8), (.043, -.047, .86), (.057, -.012, .98), (.055, .024, 1.08), (.038, .052, 1.12), (.014, .066, 1.1), (0, .078, 1.)] if C.lod < 2 else [(0, -.078, .8), (.057, 0, 1.), (0, .078, 1.05)]
    o = getattr(mb, 't', None); mb.t = (1.2, .74, .015)                                             # giallo pieno: senza il blu dell'intonaco dell'atlante
    with put(mb, p.x, p.y, p.z, az, tilt, 0, s): lathe(mb, prof, PLASTER, n=n)
    mb.t = o


def coast_plant_lemon(R):
    """Limone in un vaso di cotto crepato: tronco contorto, chioma a palloni di foglie lucide, limoni e fiori bianchi."""
    mb = MB()
    df_ground(mb, R, .58, .50, 11, 6)
    n = L3(18, 12, 8)
    with tint(mb, '#C0603C'):
        lathe(mb, rounded([(.0, .01, .5), (.235, .012, .6), (.255, .06, .85), (.31, .46, 1.02), (.325, .5, .95), (.362, .505, 1.0), (.368, .575, 1.16), (.352, .6, 1.2), (.315, .6, 1.0), (.30, .545, .6), (.28, .52, .45)], 2), PLASTER, n=n, wob=.008)
    with tint(mb, '#C97A50'): lathe(mb, [(.262, .085, .9), (.270, .12, 1.08), (.268, .13, .9)], PLASTER, n=n)
    if C.lod == 0:                                                                                # crepe
        for pts in (((-.10, .43), (-.02, .36), (.03, .34), (.1, .25), (.13, .2)), ((.03, .34), (.08, .36), (.12, .35))):
            df_stick(mb, [(x, -math.sqrt(max(0, (.255+(z-.06)*.14)**2-x*x))-.004, z) for x, z in pts], .0045, .002, '#6E3422', 3)
    with tint(mb, '#6E4A30'): lathe(mb, [(.3, .53, .7), (.2, .56, 1.), (0, .575, 1.1)], PLASTER, n=n, wob=.12)
    for _ in range(L3(26, 8, 0)):
        a = R.uniform(0, 6.28); d = R.random()**.5*.27; s = R.uniform(.014, .032)
        with tint(mb, R.choice(('#7E5434', '#5A3A24', '#98704A'))): lathe(mb, [(s, .555, .8), (s*.5, .555+s*.8, 1.1), (0, .555+s, 1.)], PLASTER, c=(math.cos(a)*d, math.sin(a)*d, 0), n=5, wob=.3)
    with tint(mb, '#8A6848'):
        trunk = [(.02, 0, .53), (-.02, -.01, .67), (.045, .0, .79), (-.01, .01, .91), (-.03, .0, 1.02)]
        for i, (a, b) in enumerate(zip(trunk, trunk[1:])): log(mb, R, a, b, .056-i*.006, .05-i*.006, wob=.22, seg=2, ends=(0, 0))
        fork = Vector(trunk[-1])
        limbs = ((-.27, -.06, 1.22), (.2, -.02, 1.19), (.02, .14, 1.36), (.03, -.08, 1.42))
        for e in limbs:
            e = Vector(e); m = fork.lerp(e, .5)+Vector((R.uniform(-.05, .05), R.uniform(-.04, .04), -.02))
            log(mb, R, fork, m, .028, .021, wob=.18, seg=1, ends=(0, 0)); log(mb, R, m, e, .021, .009, wob=.18, seg=1, ends=(0, 0))
    S = random.Random(51); st = df_step(3, 8)
    balls = [((-.40, -.02, 1.28), .2), ((-.19, -.1, 1.44), .22), ((.10, -.06, 1.55), .24), ((.36, .0, 1.40), .2), ((.44, -.06, 1.19), .17), ((-.33, .1, 1.53), .17),
             ((.0, .14, 1.38), .25), ((-.09, .02, 1.70), .17), ((.23, .08, 1.69), .15), ((.2, -.15, 1.28), .16), ((-.22, -.14, 1.23), .15), ((-.02, -.16, 1.36), .15)]
    for bi, (c, r) in enumerate(balls):
        c = Vector(c)
        if C.lod < 2:
            for _ in range(3):
                d = df_dir(S, -.3, .9); df_stick(mb, [c.lerp(fork, .35), c+d*r*.7], .007, .003, '#6E7A36', 3)
        for i in range(60):
            d = df_dir(S, -.75, 1.); k = S.uniform(.55, 1.08); p = c+Vector((d.x*r*k, d.y*r*k, d.z*r*k*.85))
            L = S.uniform(.10, .14); e = d+Vector((S.uniform(-.6, .6), S.uniform(-.6, .6), S.uniform(-.5, .35)))
            nrm = Vector((d.x*.5, d.y*.5-.45, .75)); col = S.choice(('#447C22', '#588E28', '#30601C', '#76AA32', '#40761E'))
            if i % st: continue
            df_leaf(mb, p, e, nrm, L*L3(1, 1.3, 2.1), L*L3(.74, .92, 1.35), col, .8+.35*max(0, d.z), .2)
    for i in range(14):                                                                           # rametti che sporgono, con foglie chiare
        c, r = balls[i % len(balls)]; c = Vector(c); d = df_dir(S, .0, 1.); a = c+d*r*.8; b = c+d*(r+S.uniform(.05, .11))
        if C.lod == 0: df_stick(mb, [a, b], .004, .002, '#6E7A36', 3)
        for j in range(4):
            e = d+df_dir(S)*.9
            if C.lod < 2 and j % L3(1, 2, 2) == 0: df_leaf(mb, b, e, (0, -.4, 1), .075, .038, '#88BC3A')
    for x, y, z, sc_ in ((-.21, -.31, 1.43, 1.08), (-.43, -.19, 1.11, 1.05), (-.27, -.25, 1.11, 1.12), (.17, -.27, 1.65, 1.05), (.38, -.2, 1.43, .95), (.45, -.2, 1.1, 1.1), (.05, .34, 1.3, 1.)):
        p = Vector((x, y, z)); df_lemon(mb, p, S.uniform(-18, 18), S.uniform(0, 180), sc_*1.18)
        df_stick(mb, [p+Vector((0, 0, .07)), p+Vector((0, .04, .12))], .006, .004, '#5E7A2A', 3)
    for i in range(24):                                                                           # fiori d'arancio a mazzetti
        c, r = balls[(i//3*5+2) % len(balls)]; c = Vector(c)
        base = c+Vector((math.sin(i//3*2.7)*r*.55, -r*.93, math.cos(i//3*1.9)*r*.5))
        p = base+Vector((S.gauss(0, .025), S.gauss(0, .012), S.gauss(0, .025))); a0 = S.uniform(0, 6.28)
        if C.lod == 2: continue
        nrm = Vector((0, -1, .4)).normalized(); u = nrm.orthogonal().normalized(); v = nrm.cross(u)
        for j in range(L3(5, 3, 0)):
            t = a0+j*6.2832/L3(5, 3, 1); e = u*math.cos(t)+v*math.sin(t)
            df_leaf(mb, p, e+nrm*.35, nrm, .027, .012*L3(1, 1.6, 1), '#FFF6E6', 1.15, .1)
        if C.lod == 0: df_col(mb, '#F2C02C', [p+nrm*.012+(u*math.cos(j*2.094)+v*math.sin(j*2.094))*.008 for j in range(3)], [(0, 1, 2)], (1., 1., 1.))
    return mb, [((-.34, -.34, 0), (.34, .34, .62), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


# ---------------- orto rialzato
def coast_plant_vegbed(R):
    """Aiuola rialzata di assi scure con quattro pali legati, terra smossa, tre file di ortaggi e i cartellini."""
    mb = MB(); X, Y, H = 1.0, .74, .30
    df_ground(mb, R, 1.34, 1.02, 16, 8)
    with tint(mb, DF_DARK):
        for row, (za, zb) in enumerate(((.015, .15), (.158, H))):
            for sg in (-1, 1):
                plank(mb, R, (R.uniform(-.015, .015), sg*(Y-.04), (za+zb)/2), (2*X+.03, .085, zb-za), bev=.016)
                plank(mb, R, (sg*(X-.04), R.uniform(-.01, .01), (za+zb)/2), (.085, 2*Y-.17, zb-za), long=1, bev=.016)
    nx, ny = L3(20, 10, 4), L3(14, 7, 3); vs, cs = [], []; sd = R.uniform(0, 40)
    for j in range(ny+1):
        for i in range(nx+1):
            x = lerp(-X+.07, X-.07, i/nx); y = lerp(-Y+.07, Y-.07, j/ny); q = n3((x*5+sd, y*5, 0), 1.7); edge = i in (0, nx) or j in (0, ny)
            vs.append((x, y, H-.07+(0 if edge else .055*q+.02))); cs.append(.9+.7*q)
    with tint(mb, '#6A4028'): mb.add(vs, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], [uv(PLASTER, .5+v[0]*.4, .5+v[1]*.4) for v in vs], cs, smooth=False)
    for i in range(30):                                                                           # zolle
        x, y = R.uniform(-X+.12, X-.12), R.uniform(-Y+.12, Y-.12); s = R.uniform(.018, .042); col = R.choice(('#7A4C2E', '#8A5A36', '#54301E'))
        if i % df_step(2, 6): continue
        with tint(mb, col): lathe(mb, [(s*1.2, H-.06, .7), (s*.7, H-.05+s*.8, 1.1), (0, H-.04+s, 1.)], PLASTER, c=(x, y, 0), n=5, wob=.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*(X+.02), sy*(Y+.02); h = .74 if sy < 0 else .80
            with tint(mb, DF_WOOD):
                log(mb, R, (x, y, -.02), (x+R.uniform(-.015, .015), y+R.uniform(-.015, .015), h), .052, .046, wob=.1, seg=2, ends=(0, 1))
                lathe(mb, [(.046, h-.01, 1.), (0, h+.055, 1.15)], PLASTER, c=(x, y, 0), n=L3(8, 5, 4))
            if C.lod < 2:                                                                         # legatura di corda
                for k in range(3):
                    z = h-.19+k*.022; df_stick(mb, [(x+math.cos(q)*.056, y+math.sin(q)*.056, z+.012*q/6.28) for q in (6.2832*i/L3(8, 5, 4) for i in range(L3(9, 6, 5)))], .011, .011, '#C9A870' if k % 2 else '#B4925C', 3)
                if C.lod == 0: df_stick(mb, [(x-.056, y, h-.17), (x-.085, y-.02*sy, h-.31)], .01, .006, '#C9A870', 3)
    S = random.Random(63); st = df_step(2, 5)
    def lettuce(x, y, s):                                                                         # rosette di foglie larghe
        for j in range(15):
            a = j*2.39996; t = j/15; e = Vector((math.cos(a), math.sin(a), lerp(.35, 1.9, t))); L = s*S.uniform(.85, 1.15)*(1.-.35*t)
            col = S.choice(('#4E9428', '#66AC32', '#3C7C22', '#7CBC3A'))
            if j % st and C.lod == 2: continue
            if C.lod == 1 and j % 2: continue
            d = e.normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); nn = side.cross(d); b = Vector((x, y, H-.035)); w = L*L3(.4, .5, .65)
            pts = [b, b+d*L*.4+side*w*.6+nn*w*.25, b+d*L*.8+side*w*.55+nn*w*.15, b+d*L*1.05-Vector((0, 0, L*.08)), b+d*L*.8-side*w*.55+nn*w*.15, b+d*L*.4-side*w*.6+nn*w*.25, b+d*L*.55]
            if C.lod == 0: df_col(mb, col, pts, [(6, i, (i+1) % 6) for i in range(6)], (.6, .95, 1.12, 1.22, 1.0, .85, .92))
            else: df_col(mb, col, pts[:6], [(0, 1, 2, 3), (0, 3, 4, 5)], (.65, .95, 1.1, 1.2, 1.0, .85))
    def herb(x, y, h):                                                                            # erbe a steli con foglioline
        for k in range(7):
            top = Vector((x+S.uniform(-.13, .13), y+S.uniform(-.11, .11), H+h*S.uniform(.6, 1.05))); b = Vector((x+S.uniform(-.025, .025), y+S.uniform(-.025, .025), H-.05))
            if C.lod < 2: df_stick(mb, [b, b.lerp(top, .5)+Vector((0, 0, .02)), top], .005, .002, '#587C2A', 3)
            for j in range(10):
                t = .25+.75*j/9; a = j*2.39996+k; p = b.lerp(top, t); col = S.choice(('#4C8A2A', '#62A034', '#387222', '#76B23C')); L = S.uniform(.062, .09)
                if j % st: continue
                df_leaf(mb, p, (math.cos(a), math.sin(a), .55), (0, -.3, 1), L*L3(1, 1.5, 2.4), L*L3(.52, .8, 1.3), col, .9+.25*t)
    for i, x in enumerate((-.6, -.1, .42)): lettuce(x+S.uniform(-.04, .04), -.36+i*.02, .245)
    for i, x in enumerate((-.62, -.2)): lettuce(x, .07, .23)
    for x in (.2, .46, .72): herb(x, -.02+.06*(x > .3), .29)
    herb(.72, -.34, .24)
    for x, h in ((-.6, .2), (-.24, .22), (.3, .32), (.68, .36)): herb(x, .43, h)
    for x, y, rz in ((-.83, -.2, 8), (-.83, .24, -6), (-.34, .6, 4), (.14, .61, -8), (.83, .18, 10)):
        with put(mb, x, y, 0, rz):
            with tint(mb, DF_WOOD): plank(mb, R, (0, 0, H+.07), (.028, .018, .28), long=2, bev=.004)
            with tint(mb, '#E2C694'): plank(mb, R, (0, -.014, H+.245), (.15, .02, .105), bev=.006)
            if C.lod == 0:
                for k in range(2):
                    with tint(mb, '#6A4A30'): plank(mb, R, (0, -.026, H+.265-k*.035), (.095-k*.03, .003, .01), bev=0)
    return mb, [((-X-.07, -Y-.07, 0), (X+.07, Y+.07, H+.02), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


# ---------------- edera dalla trave
def df_ivy_leaf(mb, p, n, s, col, roll, k=1.):
    """Foglia d'edera a cinque punte che pende: p picciolo, n faccia in vista."""
    n = Vector(n).normalized(); t = n.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .05 else Vector((1, 0, 0)); u = t.cross(n)
    X, Z = t*math.cos(roll)+u*math.sin(roll), u*math.cos(roll)-t*math.sin(roll); p = Vector(p)
    P_ = lambda x, z, o=0.: p+X*x*s+Z*z*s+n*o*s
    if C.lod == 2: df_col(mb, col, [P_(0, .1), P_(-.6, -.4), P_(0, -1.), P_(.6, -.4)], [(0, 1, 2, 3)], (.8*k, k, 1.15*k, .95*k)); return
    vs = [P_(0, -.36, .13), P_(0, .04), P_(.34, .08), P_(.66, -.3, -.08), P_(.28, -.55), P_(0, -1.02, -.1), P_(-.28, -.55), P_(-.66, -.3, -.08), P_(-.34, .08)]
    if C.lod == 1: df_col(mb, col, [vs[i] for i in (1, 3, 5, 7)], [(0, 1, 2, 3)], (.8*k, k, 1.15*k, .9*k)); return
    df_col(mb, col, vs, [(0, i, i+1) for i in range(1, 8)]+[(0, 8, 1)], [1.18*k]+[q*k for q in (.62, .9, 1.02, .82, 1.1, .78, .96, .86)])


def coast_plant_ivybeam(R):
    """Trave di legno scuro su un palo, con l'edera che la scavalca e ricade fino a terra in tralci."""
    mb = MB(); zb = 2.2
    df_ground(mb, R, .95, .62, 12, 6, .05, -.05)
    with tint(mb, DF_DARK):
        plank(mb, R, (-.79, .06, (zb+.08)/2), (.15, .15, zb+.08), long=2, bev=.022)               # palo
        plank(mb, R, (.02, .06, zb+.01), (2.02, .17, .2), bev=.024)                               # trave
        plank(mb, R, (-.93, .06, zb-.19), (.15, .17, .22), long=2, bev=.02)                       # ceppo sotto il capo sinistro
        plank(mb, R, (-.55, .06, zb-.3), (.5, .08, .09), Matrix.Rotation(-math.radians(40), 4, 'Y'))
        plank(mb, R, (.02, .06-.092, zb+.04), (1.98, .018, .045))
    if C.lod == 0:
        for x, z in ((-.9, zb+.03), (.9, zb-.01), (-.79, zb-.06)):
            with put(mb, x, -.04, z, 0, 90), tint(mb, '#4A4448'): lathe(mb, [(.022, -.0, .8), (.016, .014, 1.1), (0, .018, 1.)], IRON, n=7)
    S = random.Random(77); st = df_step(3, 8); COL = ('#528C2A', '#649E32', '#3E7022', '#78AE3A', '#487E26')
    def strand(pts, dens, size, spread, front=True):
        P_ = [Vector(p) for p in pts]; D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]
        if C.lod < 2: df_stick(mb, P_, .009, .004, '#6A5A2E', 3)
        for i in range(max(2, int(D[-1]*dens))):
            q = D[-1]*(i+S.random())/max(2, int(D[-1]*dens)); j = 0
            while j < len(D)-2 and q > D[j+1]: j += 1
            c = P_[j].lerp(P_[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j]))
            p = c+Vector((S.gauss(0, spread), -abs(S.gauss(0, spread*.6)) if front else S.gauss(0, spread), S.gauss(0, spread*.6)))
            s = S.uniform(.8, 1.3)*size; nrm = Vector((S.gauss(0, .4), -1 if front else S.choice((-1, 1)), S.gauss(.25, .3))); roll = S.gauss(0, .45); col = S.choice(COL); k = S.uniform(.88, 1.12)*(1. if p.y < -.12 else .78)
            if i % st: continue
            df_ivy_leaf(mb, p+Vector((0, 0, s*.4)), nrm, s*L3(1, 1.6, 2.3), col, roll, k)
    for i in range(9):                                                                            # la cortina: tralci fitti dalla trave a terra
        x = lerp(-.34, .34, i/8)+S.uniform(-.05, .05); y = -.13-S.uniform(0, .09); low = S.choice((.04, .06, .12, .35))
        strand([(x*.7, .06, zb+.2), (x, -.09, zb+.14), (x*1.12+S.uniform(-.06, .06), y, 1.6), (x*.82+S.uniform(-.09, .09), y-.02, .95), (x*.7+S.uniform(-.13, .13), y, low)], 17, .105, .06)
    for i in range(13):                                                                           # ciuffi in cima
        x = S.uniform(-.48, .48)
        strand([(x, .14, zb+.1), (x+S.uniform(-.08, .08), -.02, zb+.24), (x+S.uniform(-.12, .12), -.17, zb-S.uniform(0, .32))], 17, .11, .05)
    for pts in (((-.45, -.04, zb+.14), (-.62, -.1, 1.9), (-.66, -.11, 1.62), (-.74, -.12, 1.42)),  # tralci liberi ai lati
                ((.42, -.04, zb+.13), (.6, -.1, 1.8), (.55, -.13, 1.2), (.64, -.15, .75), (.56, -.16, .45), (.86, -.2, .28)),
                ((.55, -.05, zb+.1), (.82, -.1, 1.9), (.92, -.11, 1.55), (1.04, -.11, 1.48)),
                ((-.3, -.14, 1.7), (-.52, -.2, 1.1), (-.46, -.22, .6), (-.6, -.26, .18)),
                ((.3, -.15, 1.3), (.42, -.22, .7), (.34, -.25, .3), (.5, -.3, .06))):
        strand(pts, 10, .08, .018)
    for x, y in ((-.2, -.38), (.12, -.3), (.4, -.36), (-.42, -.2), (.02, -.44)):                   # edera che striscia a terra
        for i in range(9):
            p = (x+S.gauss(0, .09), y+S.gauss(0, .07), .055+S.uniform(0, .07)); nrm = (S.gauss(0, .4), S.gauss(-.4, .3), 1); roll = S.uniform(-1, 1); col = S.choice(COL)
            if i % st == 0: df_ivy_leaf(mb, p, nrm, S.uniform(.06, .085)*L3(1, 1.5, 2.3), col, roll)
    return mb, [((-.88, -.03, 0), (-.70, .15, zb+.1), 'rot', 0)]     # 'rot', 0: la gonna d'erba di build.py non lo circonda (l'erba c'e' gia')


DETAIL["coast_plant_thrift"] = coast_plant_thrift; DETAIL["coast_plant_rosemary"] = coast_plant_rosemary; DETAIL["coast_plant_bougainvillea"] = coast_plant_bougainvillea
DETAIL["coast_plant_lemon"] = coast_plant_lemon; DETAIL["coast_plant_vegbed"] = coast_plant_vegbed; DETAIL["coast_plant_ivybeam"] = coast_plant_ivybeam
