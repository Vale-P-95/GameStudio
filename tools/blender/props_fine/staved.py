"""Famiglia: recipienti a doghe (secchio, botte dell'acqua, tino del grano, botte dei raggi, botte coricata, tini di tintura, secchio di vernice).
Come sono fatti davvero: doghe incastrate su un fondo di assi (la capruggine), cerchi di ferro battuti a caldo e ribattuti, fermi che
impediscono ai cerchi di scivolare. L'umido scurisce il piede, la ruggine cola sotto i cerchi, l'uso schiarisce il bordo."""
ST_WOOD = F_HONEY                        # stessa tinta calda di oggi
ST_COPPER = COPPER
ST_CALM = (.75, .77)                     # punto dell'intonaco senza macchie ne' crepe: superfici dei liquidi


def st_mix(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def st_ratio(col, base, k=1.):
    """Moltiplicatore che porta la tinta base al colore col (macchie di tintura sul legno)."""
    return tuple(k*c/max(b, .02) for c, b in zip(hx(col), hx(base)))


def st_rows(prof, hoops=(), extra=(), step=.11):
    """Quote delle righe di una doga: curva del profilo piu' i bordi dei cerchi, dove servono ombra e ruggine."""
    z0, z1 = prof[0][1], prof[-1][1]
    n = max(2, round((z1-z0)/step))
    zs = [lerp(z0, z1, i/n) for i in range(n+1)]
    fix = [z0, z1]+list(extra)
    for z, w in hoops:
        fix += [z-w/2-.026, z-w/2+.004, z+w/2-.004]
    fix = sorted({round(z, 4) for z in fix if z0 <= z <= z1})
    return sorted(fix+[z for z in zs if min(abs(z-f) for f in fix) > step*.42 and not any(abs(z-q) < w/2 for q, w in hoops)])


def st_belly(r0, r1, h, k=.5, r2=None, m=16):
    """Profilo panciuto: r0 al piede, r1 alla pancia (a quota k*h), r2 in cima."""
    r2 = r0 if r2 is None else r2
    out = []
    for i in range(m+1):
        t = i/m
        q = (t-k)/(k if t < k else 1-k)
        out.append((r1-(r1-(r0 if t < k else r2))*q*q, h*t))
    return out


def st_staves(mb, R, prof, n=20, t=.020, col=ST_WOOD, hoops=(), uneven=.003, floor=.04, inner=True, low_end=False, top=None, gate=None, stain=None, damp=.62, chips=2, low_in=.42):
    """Doghe vere, una per una. hoops = [(quota, larghezza)]; top = {doga: quota della testa} per le doghe-orecchio; gate = (angolo in gradi,
    mezza apertura, z0, z1) toglie le doghe davanti a uno sportello; stain(angolo, z, dentro) -> moltiplicatore RGB; low_end chiude anche la testa bassa."""
    da, top = 2*math.pi/n, top or {}
    chipped = {R.randrange(n): R.choice((-1, 1)) for _ in range(chips)}
    SEC = ((-1, .0050), (-.84, 0), (0, -.0008), (.84, 0), (1, .0050)) if n < 20 else ((-1, .0050), (-.84, 0), (.84, 0), (1, .0050))
    stain = stain or (lambda a, z, i: (1., 1., 1.))
    for i in range(n):
        a = da*(i+.5)
        reg, u0, v0 = f_wood_uv(R, col)
        q, warm, dr = R.uniform(.84, 1.06), R.uniform(-.035, .035), R.uniform(-.0014, .0014)
        tone = (q*(1+warm), q, q*(1-warm))
        z1 = top.get(i, prof[-1][1]+R.uniform(-uneven, uneven))
        z0 = prof[0][1]
        ext = prof if z1 <= prof[-1][1]+.0001 else prof+[(prof[-1][0]+(prof[-1][0]-prof[-2][0])/(prof[-1][1]-prof[-2][1])*(z1-prof[-1][1]), z1)]
        spans = [(z0, z1)]
        if gate:
            off = abs((a-math.radians(gate[0])+math.pi) % (2*math.pi)-math.pi)
            if off < math.radians(gate[1]):
                spans = [(z0, gate[2]), (gate[3], z1)]
        rust = R.uniform(.4, 1.)
        for s0, s1 in spans:
            zs = [z for z in st_rows(ext, hoops) if s0+.006 < z < s1-.006]
            zs = [s0]+zs+[s1]
            P, U, K = [], [], []
            for j, z in enumerate(zs):
                r = f_radius(ext, z)+dr
                half = da/2
                end = z == s1 or (z == s0 and low_end)
                k_ = lerp(damp, 1., min(1, (z-z0)/.16)) if not low_end else 1.
                rs = 0.
                for hz, w in hoops:                                                                 # ombra al bordo del cerchio e colatura di ruggine sotto
                    if abs(z-hz) <= w/2+.001:
                        k_ *= .58
                    if -.035 < z-hz+w/2 <= 0:
                        rs = rust*.45
                if z > z1-.02:
                    k_ *= 1.10
                row, us, cs = [], [], []
                for k, dip in SEC:
                    rr = (r if dip <= 0 else r-dr)-min(dip, t*.3)-(.004 if end else 0)                # la fessura non segue lo scarto della doga: resta chiusa
                    b = a+half*k
                    zz = z
                    if i in chipped and z == z1 and k*chipped[i] > .5:
                        zz -= .009
                    row.append((rr*math.cos(b), rr*math.sin(b), zz))
                    us.append((u0+(z-z0)/2.1, v0+(k+1)*half*r/.26))
                    m = k_*(.50 if abs(k) == 1 else 1.)
                    st = stain(b, z, False)
                    cs.append(tuple(c*m*s*l for c, s, l in zip(tone, st, (1, 1-.22*rs, 1-.40*rs))))
                P.append(row)
                U.append(us)
                K.append(cs)
            with f_tint(mb, col):
                j0 = 0
                for j in range(len(zs)):                                                             # niente facce sotto i cerchi: non si vedono
                    hid = j+1 < len(zs) and any(abs((zs[j]+zs[j+1])/2-hz) < w/2-.001 and zs[j+1]-zs[j] < w+.002 for hz, w in hoops)
                    if hid or j == len(zs)-1:
                        if j > j0:
                            f_grid(mb, P[j0:j+1], reg, U[j0:j+1], K[j0:j+1], smooth=False)
                        j0 = j+1
            # teste delle doghe: legno di testa piu' chiaro, smussate dentro e fuori
            ends = [(s1, 1)]+([(s0, 0)] if low_end or s0 != z0 else [])
            for ze, up in ends:
                r = f_radius(ext, ze)+dr
                half = da/2-.0014/r
                sg = 1 if up else -1
                rows = [(r-.004, 0), (r-t*.5, .0015*sg), (r-t+.004, 0), (r-t, -.006*sg)]
                chip = lambda k: .009 if up and ze == z1 and i in chipped and k*chipped[i] > .5 else 0.
                Q = [[(rr*math.cos(a+half*k), rr*math.sin(a+half*k), ze+dz-chip(k)) for k in (-1, 0, 1)] for rr, dz in rows]
                e = [tuple(c*s*w for c, s in zip(tone, stain(a, ze, False))) for w in (1.0, 1.16, 1.10, .85)]
                with f_tint(mb, col):
                    f_grid(mb, Q, reg, [[(u0+.4+.02*x, v0+.03*y) for y in range(3)] for x in range(4)], [[c]*3 for c in e], smooth=False, flip=not up)
            if inner:
                lo = max(s0, floor) if s0 == z0 else s0
                rows = [s1-.006, lerp(s1, lo, .30), lerp(s1, lo, .65), lo] if s1-lo > .10 else [s1-.006, lo]
                Q = [[((f_radius(ext, z)+dr-t)*math.cos(a+da/2*k*1.03), (f_radius(ext, z)+dr-t)*math.sin(a+da/2*k*1.03), z) for k in (-1, 0, 1)] for z in rows]
                cs = []
                for z in rows:
                    w = lerp(low_in, .92, max(0, (z-floor)/max(z1-floor, .01))**1.3)
                    cs.append([tuple(c*w*s*g for c, s in zip(tone, stain(a, z, True))) for g in (.72, 1., .72)])
                with f_tint(mb, col):
                    f_grid(mb, Q, reg, [[(u0+(z-z0)/2.1, v0+.1*x) for x in range(3)] for z in rows], cs, smooth=False)


def st_hoops(mb, R, prof, hoops, t=.0032, n=36, dogs=0, a=None):
    """Cerchi che seguono la pendenza delle doghe, con la giunta ribattuta; dogs = fermi di ferro inchiodati a filo del bordo."""
    for k, (z, w) in enumerate(hoops):
        r0, r1 = f_radius(prof, z-w/2), f_radius(prof, z+w/2)
        ang = (R.uniform(0, 6.28) if a is None else a+.5*k)
        f_hoop(mb, R, r0-.0008, z, w, t, cone=r1-r0, n=n, a=ang)
        up = z > prof[-1][1]/2
        for j in range(dogs):
            b = ang+1.1+2*math.pi*j/dogs
            zz = z+(w/2+.009)*(-1 if up else 1)*(1 if f_radius(prof, z) else 1)
            rr = f_radius(prof, zz)
            f_nail(mb, (rr*math.cos(b), rr*math.sin(b), zz), (math.cos(b), math.sin(b), 0), .0085, h=.8)


def st_water(mb, r, z, col, n=28, rip=.0016, foam=None, light=1.):
    """Liquido con menisco che sale alla parete, cerchi d'onda appena visibili, centro piu' fondo e un arco di cielo riflesso."""
    P, U, K = [], [], []
    rings = ((1., .0045, 1.18), (.965, .0012, 1.02), (.86, 0, .92), (.64, rip, .98), (.46, 0, .80), (.28, rip, .86), (.02, 0, .74))
    for q, dz, s in rings:
        row, us, cs = [], [], []
        for i in range(n):
            a = 6.2832*i/n
            sky = max(0, math.cos(a-2.2))**2*q*.24                                                  # schiarita dal lato opposto a chi guarda
            row.append((r*q*math.cos(a), r*q*math.sin(a), z+dz))
            us.append((ST_CALM[0]+.055*q*math.cos(a), ST_CALM[1]+.10*q*math.sin(a)))
            c = (s+sky)*light
            cs.append(foam if foam and q == 1. else (c, c, c))
        P.append(row)
        U.append(us)
        K.append(cs)
    with f_tint(mb, col):
        f_grid(mb, P[:-1], PLASTER, U[:-1], K[:-1], close=True)
        mb.add(P[-2]+[(0, 0, z)], [(i, (i+1) % n, n) for i in range(n)], [uv(PLASTER, *q) for q in U[-2]+[ST_CALM]], K[-2]+[(.74*light,)*3])


def st_drip(mb, prof, a, z1, z0, w, col, out=.0016):
    """Colatura spessa che segue la doga e finisce a goccia."""
    P, K, U = [], [], []
    m = 7
    for j in range(m+1):
        t = j/m
        z = lerp(z1, z0, t)
        k = w*(1.25-.65*t if t < .6 else .86) if t < .8 else w*(1.05 if t < .95 else .35)
        r = f_radius(prof, z)
        o = out*(1+1.6*(t > .75))
        P.append([((r+e)*math.cos(a+s*k/r), (r+e)*math.sin(a+s*k/r), z) for s, e in ((-1, -.001), (-.4, o+.0012), (.4, o+.0012), (1, -.001))])
        K.append([.82, 1.05, 1.05, .82])
        U.append([(.4+.05*s, .4+.2*t) for s in range(4)])
    with f_tint(mb, col):
        f_grid(mb, P, PLASTER, U, K, flip=True)


def st_blot(mb, R, x, y, r, col, n=20, sx=1.):
    """Goccia larga caduta a terra: sottile, dal bordo tondeggiante, senza contorno a inchiostro."""
    p = [R.uniform(0, 6.28) for _ in range(2)]
    q = [r*(1+.13*math.sin(2*a+p[0])+.07*math.sin(3*a+p[1])) for a in (6.2832*i/n for i in range(n))]
    ring = lambda k, z: [(x+sx*k*q[i]*math.cos(6.2832*i/n), y+k*q[i]*math.sin(6.2832*i/n), z) for i in range(n)]
    with tint(mb, col):
        mb.add(ring(1, .001)+ring(.90, .0030)+[(x, y, .0030)], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)],
               [uv(PLASTER, .4+.1*math.cos(i), .4+.1*math.sin(i)) for i in range(2*n+1)], [.92]*n+[1.02]*(n+1), mat=1)


def st_grains(mb, R, pts, s=.007, col='#E2B85E'):
    """Chicchi: ottaedri allungati, sparsi nei punti dati."""
    with tint(mb, col):
        for x, y, z in pts:
            a, k = R.uniform(0, 6.28), s*R.uniform(.8, 1.2)
            c_, s_ = math.cos(a), math.sin(a)
            vs = [(x+c_*k, y+s_*k, z), (x-s_*k*.5, y+c_*k*.5, z), (x-c_*k, y-s_*k, z), (x+s_*k*.5, y-c_*k*.5, z), (x, y, z+k*.5)]
            mb.add(vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .4, .4)]*5, [R.uniform(.50, .85)]*4+[R.uniform(1., 1.2)], smooth=False)


def st_cup(mb, prof, c, col, n=16, reg=None):
    """Ciotola, coppa o tazza tornita: prof dal centro sotto, su per il fuori, giu' per il dentro."""
    turn(mb, prof, col, c=c, reg=reg or PLASTER, n=n)


def st_bail(mb, R, r, z, h, grip=.058):
    """Manico di ferro piegato con l'occhiello infilato nelle orecchie e l'impugnatura di legno."""
    pts = [(-r-.004, 0, z-.010), (-r-.007, 0, z+.012), (-r*.90, 0, z+h*.52), (-r*.55, 0, z+h*.90), (0, 0, z+h), (r*.55, 0, z+h*.90), (r*.90, 0, z+h*.52), (r+.007, 0, z+.012), (r+.004, 0, z-.010)]
    f_tube(mb, pts, .0050, n=6, k=4)
    f_pole(mb, R, (-grip, 0, z+h-.0015), (grip, 0, z+h-.0015), .0125, .0125, F_WALN, n=8, seg=3, knots=0)


def st_calm(f):
    """Teste di assi e pioli nel legno naturale dell'atlante: gli anelli di ENDS su pezzi cosi' piccoli diventano macchie arancioni."""
    def g(R):
        o = ENDS[0]
        ENDS[0] = W_NAT[0]
        try:
            return f(R)
        finally:
            ENDS[0] = o
    return g


def x_bucket(R):
    mb = MB()
    r, h = .167, .300
    prof = [(r*.84, 0), (r*.92, h*.5), (r, h)]
    hoops = [(.055, .024), (.225, .024)]
    n = 16
    top = {i: h+.040 for i in (7, 8, 15, 0)}                                                        # doghe-orecchio: escono dal bordo e reggono il manico
    st_staves(mb, R, prof, n, .015, hoops=hoops, floor=.028, top=top, low_in=.34)
    f_disc(mb, R, r*.80, .028, '#7E5838', 4)
    st_hoops(mb, R, prof, hoops, t=.0028, n=32)
    re = f_radius([(r, h), (r*1.02, h+.04)], h+.02)
    for s in (-1, 1):                                                                               # piastrina di ferro ribattuta sull'orecchio
        f_board(mb, R, (s*(re+.0015), 0, h+.004), (.005, .034, .056), long=2, col=IRONC, bev=.002, wear=0, tone=1.)
        for zz in (h-.014, h+.022):
            f_nail(mb, (s*(re+.004), 0, zz), (s, 0, 0), .0055)
    st_bail(mb, R, re, h+.022, .100)
    return mb


def st_strap(mb, pts, w, t, col):
    """Bandella di metallo piegata nel piano XZ, larga 2w lungo Y e spessa t."""
    c = f_curve(pts, 4)
    N = [Vector((0, 1, 0)).cross((c[min(i+1, len(c)-1)]-c[max(i-1, 0)]).normalized()) for i in range(len(c))]
    with tint(mb, col):
        for sd, k, fl in ((t/2, 1.08, False), (-t/2, .92, True)):
            f_grid(mb, [[p+n*sd+Vector((0, y*w, 0)) for y in (-1, 0, 1)] for p, n in zip(c, N)], PLASTER, [[(.4, .4), (.42, .4), (.44, .4)]]*len(c), [[k*.9, k*1.08, k*.9]]*len(c), flip=not fl)
        for y in (-1, 1):
            f_grid(mb, [[p-n*t/2+Vector((0, y*w, 0)), p+n*t/2+Vector((0, y*w, 0))] for p, n in zip(c, N)], PLASTER, [[(.4, .4), (.42, .4)]]*len(c), [[.8, 1.15]]*len(c), smooth=False, flip=y > 0)


def st_dipper(mb, prof, t, a, zr, zw):
    """Ramaiolo di rame appeso al bordo: il gancio scavalca la doga, il manico scende dentro, la coppa sta a meta' nell'acqua."""
    r = f_radius(prof, zr)
    with put(mb, 0, 0, 0, math.degrees(a)):
        ri, ro = r-t-.006, r+.006
        pts = [(ro+.002, 0, zr-.040), (ro+.004, 0, zr-.018), (ro-.001, 0, zr+.006), (r-t/2, 0, zr+.011), (ri, 0, zr+.004), (ri-.004, 0, zr-.030), (ri-.010, 0, zw+.030)]
        cx, cr = ri-.010-.060, .060
        st_strap(mb, pts, .0095, .0035, ST_COPPER)
        st_cup(mb, [(0, -.030, .5), (cr*.62, -.027, .6), (cr*.93, -.006, .8), (cr, .030, 1.), (cr+.003, .034, 1.15), (cr-.004, .034, 1.1), (cr*.88, -.002, .70)], (cx, 0, zw), ST_COPPER, n=18)
        with tint(mb, '#7C9AA6'):
            mb.add([(cx+cr*.90*math.cos(6.2832*i/12), cr*.90*math.sin(6.2832*i/12), zw+.004) for i in range(12)], [tuple(range(12))], [uv(PLASTER, .4, .4)]*12, [.95]*12)
        for y in (-.004, .004):
            f_nail(mb, (cx+cr-.004, y*1.4, zw+.022), (-1, 0, 0), .0035, col=ST_COPPER)


def x_barrel_water(R):
    mb = MB()
    h, t = .795, .024
    prof = st_belly(.302, .362, h, .48, .310)
    hoops = [(.050, .036), (.205, .032), (.590, .032), (.740, .036)]
    wet = lambda a, z, i: st_mix((1, 1, 1), (.62, .70, .62), max(0, min(1, (z-.60)/.10))*(1 if i else 0))
    st_staves(mb, R, prof, 22, t, hoops=hoops, floor=.62, stain=wet, damp=.60, low_in=.62, chips=3)
    st_hoops(mb, R, prof, hoops, n=36, dogs=3)
    zw = .688
    st_water(mb, f_radius(prof, zw)-t+.001, zw, '#7093A4', n=32)
    # tappo di scolo in basso, davanti: un piolo battuto nella doga
    r = f_radius(prof, .118)
    f_pole(mb, R, (0, -r+.012, .118), (0, -r-.018, .118), .017, .013, F_WALN, n=8, seg=1, knots=0)
    st_dipper(mb, prof, t, math.radians(118), h, zw)
    # due foglie cadute sull'acqua
    for x, y, a, s, c in ((.115, .075, .6, .027, '#B8873E'), (-.150, .070, 2.4, .022, '#8E9A4A')):
        with put(mb, x, y, zw+.0035, math.degrees(a)), tint(mb, c):
            mb.add([(-s, 0, 0), (-s*.3, -s*.42, .002), (s*.5, -s*.30, .002), (s*1.1, 0, .004), (s*.5, s*.30, .003), (-s*.3, s*.42, .003), (s*.1, 0, .0005)], [(q, (q+1) % 6, 6) for q in range(6)], [uv(PLASTER, .4, .4)]*7, [.8, 1., 1.05, .9, 1., .95, .72], smooth=False)
    return mb


def x_grain_bin(R):
    mb = MB()
    h, t = 1.0, .024
    prof = st_belly(.296, .340, h, .48, .304)
    hoops = [(.055, .036), (.175, .030), (.700, .030), (.935, .036)]
    z0, z1 = .225, .560
    st_staves(mb, R, prof, 22, t, hoops=hoops, floor=.05, gate=(-90, 21, z0, z1), chips=0, damp=.66)
    st_hoops(mb, R, prof, hoops, n=36, dogs=3, a=.4)
    # grano dietro lo sportello: scende a scarpa fino alla soglia
    gr = '#CDA04C'
    top = lambda x, y: z0+.012+(y+.33)*.62+.010*n3((x*6, y*6, 0), 1.5, 4)
    xs, ys = [lerp(-.16, .16, i/8) for i in range(9)], [lerp(-.350, .10, j/7) for j in range(8)]
    with tint(mb, gr):
        f_grid(mb, [[(x, y, top(x, y)) for x in xs] for y in ys], PLASTER, [[(.3+x, .4+y) for x in xs] for y in ys], [[lerp(1.02, .62, j/7)]*9 for j in range(8)])
    st_grains(mb, R, [(x, y, top(x, y)+.001) for x, y in ((R.uniform(-.135, .135), R.uniform(-.335, -.15)) for _ in range(46))], .0085)
    # cornice: due montanti sagomati sulla pancia con la guida, soglia e architrave
    fy = -.352
    for s in (-1, 1):
        f_board(mb, R, (s*.160, fy+.028, (z0+z1)/2+.045), (.046, .074, z1-z0+.20), long=2, col=F_OAK, split=.05)
        for zz in (z0+.005, z1+.015, z1+.115):
            f_nail(mb, (s*.164, fy-.009, zz), (0, -1, 0), .0075)
    f_board(mb, R, (0, fy+.020, z0-.012), (.276, .070, .030), long=0, col=F_OAK)
    f_board(mb, R, (0, fy+.012, z1+.128), (.366, .030, .040), long=0, col=F_WALN)
    # saracinesca alzata a meta' nelle guide, con il suo pomello
    f_board(mb, R, (0, fy+.018, z1-.030), (.272, .018, .250), long=0, col='#A87A4E', split=.06)
    f_pole(mb, R, (0, fy+.012, z1-.085), (0, fy-.030, z1-.085), .012, .018, F_WALN, n=8, seg=1, knots=0)
    # scivolo: tre assi in pendenza fra due sponde, retto da due saette
    slope = -.50
    with put(mb, 0, fy-.012, z0-.010, 0, 0):
        rot = Matrix.Rotation(-slope, 3, 'X')
        L = .245
        d = rot @ Vector((0, -1, 0))
        up = rot @ Vector((0, 0, 1))
        for i in range(3):
            f_board(mb, R, d*L/2+Vector((-.088+.088*i, 0, 0)), (.086, L, .016), long=1, col='#A07248', rot=rot, bev=.003)
        for s in (-1, 1):
            f_board(mb, R, d*L/2+up*.018+Vector((s*.140, 0, 0)), (.018, L+.004, .058), long=1, col=F_OAK, rot=rot, bev=.004)
            for q in (.25, .75):
                f_nail(mb, d*L*q+up*.002+Vector((s*.149, 0, 0)), (s, 0, 0), .005)
        f_board(mb, R, d*(L-.008)+up*.011, (.262, .022, .006), long=0, col=IRONC, rot=rot, bev=.002, wear=0, tone=.9)
        # grano sullo scivolo: un ventaglio basso che si assottiglia
        with tint(mb, gr):
            m, k = 7, 8
            fan = lambda x, v: d*L*v*.92+up*(.0085+.022*(1-v)**1.5*max(0, 1-(x/(.116*(1-.45*v)))**2))+Vector((x, 0, 0))
            P = [[fan(lerp(-1, 1, i/k)*.116*(1-.45*j/m), j/m) for i in range(k+1)] for j in range(m+1)]
            f_grid(mb, P, PLASTER, [[(.3+.03*i, .3+.03*j) for i in range(k+1)] for j in range(m+1)], [[lerp(.95, 1.05, j/m)*(.80 if i in (0, k) else R.uniform(.88, 1.04)) for i in range(k+1)] for j in range(m+1)], flip=True)
        pts = []
        for _ in range(64):
            v = R.uniform(.02, .97)
            x = R.uniform(-1, 1)*.112*(1-.42*v)
            pts.append(fan(x, v)+up*.0015)
        st_grains(mb, R, [tuple(p) for p in pts], .0085)
        for s in (-1, 1):
            e = d*L*.62-up*.014+Vector((s*.105, 0, 0))
            zf = -(z0-.010)+.085
            f_pole(mb, R, e, (s*.105, .050+.012, zf-.005), .013, .013, F_OAK, n=6, seg=2, knots=0, wob=0)
    # coperchio di assi con due traverse e maniglia di ferro
    rl = .334
    f_disc(mb, R, rl, h+.028, '#8A5F3C', 5)
    f_disc(mb, R, rl, h+.001, '#6E4C32', 1, down=True)
    with tint(mb, '#8A5F3C'):
        m = 40
        P = [[(q*math.cos(6.2832*i/m), q*math.sin(6.2832*i/m), z) for i in range(m)] for q, z in ((rl-.002, h+.001), (rl+.003, h+.006), (rl+.003, h+.022), (rl-.003, h+.028))]
        f_grid(mb, P, W_PAINT[1], [[(.9*abs(2*i/m-1), .2+.03*k) for i in range(m)] for k in range(4)], [[q]*m for q in (.7, .85, 1., 1.15)], close=True)
    for x in (-.15, .15):
        f_board(mb, R, (x, 0, h+.040), (.060, rl*1.70, .026), long=1, col=F_HONEY, split=.05)
        for y in (-.22, 0, .22):
            f_nail(mb, (x, y, h+.053), (0, 0, 1), .0075)
    for x in (-.062, .062):
        f_board(mb, R, (x, 0, h+.031), (.030, .040, .006), long=0, col=IRONC, bev=.002, wear=0, tone=.95)
        f_nail(mb, (x*1.12, 0, h+.034), (0, 0, 1), .005)
    f_tube(mb, [(-.056, 0, h+.030), (-.056, 0, h+.070), (-.036, 0, h+.100), (0, 0, h+.110), (.036, 0, h+.100), (.056, 0, h+.070), (.056, 0, h+.030)], .0075, n=6, k=4)
    return mb


def st_spoke(mb, R, a, b, col, w=.0235):
    """Raggio da ruota finito: piede squadrato con spalla, corpo ovale che si assottiglia, codolo tondo in cima."""
    a, b = Vector(a), Vector(b)
    T = (b-a).normalized()
    L = (b-a).length
    X, Y = f_frame(T)
    reg, u0, v0 = f_wood_uv(R, col)
    ph = R.uniform(0, 6.28)
    X, Y = X*math.cos(ph)+Y*math.sin(ph), Y*math.cos(ph)-X*math.sin(ph)
    q = R.uniform(.88, 1.06)
    n = 8
    # (posizione, mezzo spessore x, mezzo spessore y, esponente: 1 = squadrato, 0 = tondo)
    sec = [(0, .80, .55, 1), (.07, .80, .55, 1), (.072, 1.05, .88, .6), (.20, 1.0, .85, .3), (.55, .86, .72, 0), (.80, .80, .72, 0), (.895, .86, .80, 0), (.90, .56, .56, 0), (.992, .54, .54, 0), (1., .44, .44, 0)]
    P, U, K = [], [], []
    for j, (t, sx, sy, e) in enumerate(sec):
        row, us = [], []
        for i in range(n):
            an = 6.2832*(i+.5)/n
            c_, s_ = math.cos(an), math.sin(an)
            k = lerp(1., 1/max(abs(c_), abs(s_)), e)
            row.append(a+T*L*t+X*c_*k*sx*w+Y*s_*k*sy*w)
            us.append((min(1, u0+t*L/2.1), v0+.30*abs(2*i/n-1)))
        P.append(row)
        U.append(us)
        K.append([q*(1.10 if t >= .9 else 1.)*(.80 if t in (.895, .072) else 1.)]*n)
    with f_tint(mb, col):
        f_grid(mb, P, reg, U, K, close=True)
        mb.add(P[-1], [tuple(range(n))], [uv(reg, u0+.01*i, v0) for i in range(n)], [q*1.22]*n, smooth=False)


def x_spoke_barrel(R):
    mb = MB()
    h, t = .60, .020
    prof = st_belly(.224, .268, h, .48, .232)
    hoops = [(.045, .032), (.165, .028), (.440, .028), (.548, .032)]
    st_staves(mb, R, prof, 18, t, hoops=hoops, floor=.035, chips=2, low_in=.30)
    f_disc(mb, R, .215, .035, '#6E4C32', 4)
    st_hoops(mb, R, prof, hoops, n=30, dogs=3)
    n = 10
    for i in range(n):                                                                             # ogni raggio poggia sul fondo e si appoggia al bordo
        a = 6.2832*(i+R.uniform(-.12, .12))/n
        L = R.uniform(.88, 1.0)
        tw = .16+R.uniform(-.06, .06)
        foot = Vector((.108*math.cos(a), .112*math.sin(a), .038))
        lip = Vector((.183*math.cos(a+tw), .183*math.sin(a+tw), h))
        if i in (2, 6):
            L *= .86
        d = (lip-foot).normalized()
        st_spoke(mb, R, foot, foot+d*L, (F_PALE, '#C29662', '#A87A4A')[i % 3])
    for a, k in ((.5, .93), (2.7, 1.0), (4.7, .90)):                                               # tre al centro, appoggiati agli altri
        st_spoke(mb, R, (.036*math.cos(a), .036*math.sin(a), .038), (.070*math.cos(a+.7), .070*math.sin(a+.7), k), F_PALE)
    return mb


def st_saddle(mb, R, y, w, cz, r, x=.345, top=.235, col=F_WALN):
    """Sella della culla: un tavolone scavato sulla curva della botte."""
    reg, u0, v0 = f_wood_uv(R, col)
    xs = [lerp(-x, x, i/16) for i in range(17)]
    zt = [min(top, cz-math.sqrt(max(0, r*r-q*q))) if abs(q) < r else top for q in xs]
    f, b = y-w/2, y+w/2
    bev = .007
    with tint(mb, col):
        us = lambda k: [(u0+(q+x)/2.1, v0+k) for q in xs]
        f_grid(mb, [[(q, f, .0) for q in xs], [(q, f, z-bev) for q, z in zip(xs, zt)], [(q, f+bev, z) for q, z in zip(xs, zt)], [(q, b-bev, z) for q, z in zip(xs, zt)], [(q, b, z-bev) for q, z in zip(xs, zt)], [(q, b, 0) for q in xs]],
               reg, [us(k) for k in (0, .2, .23, .5, .53, .6)], [[.72]*17, [1.]*17, [1.12]*17, [1.0]*17, [.9]*17, [.7]*17], smooth=False)
        for s in (-1, 1):
            q = [(s*x, f, 0), (s*x, b, 0), (s*x, b, top-bev), (s*x, b-bev, top), (s*x, f+bev, top), (s*x, f, top-bev)]
            mb.add(q, [(0, 1, 2, 3, 4, 5)] if s > 0 else [(5, 4, 3, 2, 1, 0)], [uv(reg, u0+.03*i, v0) for i in range(6)], [.62, .62, .95, 1., 1., .95], smooth=False)


def x_cask(R):
    mb = MB()
    r, L, t = .352, .75, .026
    cz = .140+.004+r
    prof = st_belly(.300, r, L, .5)
    hoops = [(.034, .036), (.160, .032), (.265, .030), (L-.265, .030), (L-.160, .032), (L-.034, .036)]
    with put(mb, 0, L/2, cz, 0, 90):                                                                # coricata: la cima del profilo guarda avanti (-Y)
        st_staves(mb, R, prof, 22, t, '#A06C40', hoops=hoops, floor=L-.034, low_end=True, chips=0, uneven=.0015, low_in=.75)
        st_hoops(mb, R, prof, hoops, n=36, a=math.radians(20))
        ri = f_radius(prof, L-.034)-t+.004
        f_disc(mb, R, ri, L-.040, '#3E2A1E', 1, gap=0)
        f_disc(mb, R, ri, .040, '#3E2A1E', 1, gap=0, down=True)
        f_disc(mb, R, ri, L-.034, '#94623A', 6)
        f_disc(mb, R, ri, .034, '#94623A', 6, down=True)
        # traversa del fondo, tenuta dai cavicchi, con il foro del rubinetto sotto
        f_board(mb, R, (0, .040, L-.028), (ri*1.90, .070, .020), long=0, col=F_WALN, split=.06)
        for x in (-.20, -.07, .07, .20):
            f_pole(mb, R, (x, .040, L-.020), (x, .040, L-.012), .009, .008, F_PALE, n=7, seg=1, knots=0)
    # cocchiume in cima: tappo di legno su un tassello di stoffa
    zt = cz+r
    turn(mb, [(.034, zt-.004, .7), (.032, zt+.004, .95), (.026, zt+.006, .8)], '#C9B48A', reg=PLASTER, n=14)
    f_pole(mb, R, (0, 0, zt-.01), (0, 0, zt+.022), .024, .027, F_WALN, n=10, seg=1, knots=0, wob=.02)
    # culla: due selle scavate, unite da due correnti, con le zeppe
    for y in (-.215, .215):
        st_saddle(mb, R, y, .090, cz, f_radius(prof, L/2+y)+.001)
    for x in (-.255, .255):
        f_board(mb, R, (x, 0, .040), (.070, .352, .070), long=1, col=F_OAK)
    # rubinetto d'ottone: rosetta, canna, chiave a farfalla, beccuccio in giu'
    yf, zt = -L/2+.034, .300
    with put(mb, 0, yf, zt, 0, 90):
        turn(mb, [(.034, -.002, .7), (.034, .008, 1.), (.024, .014, 1.1), (.018, .018, .8), (.016, .060, .9), (.022, .066, 1.), (.023, .096, 1.), (.017, .102, .85), (.014, .125, 1.), (.017, .131, 1.1), (.012, .137, 1.), (0, .139, 1.)], BRASS, reg=PLASTER, n=14)
    ys = yf-.081
    f_tube(mb, [(0, yf-.118, zt), (0, yf-.128, zt-.018), (0, yf-.130, zt-.060)], .0125, .0105, col=BRASS, n=9, k=4, reg=PLASTER)
    turn(mb, [(.013, zt+.016, .8), (.013, zt+.030, 1.), (.007, zt+.034, .9), (.007, zt+.046, 1.)], BRASS, c=(0, ys, 0), reg=PLASTER, n=10)
    f_tube(mb, [(-.044, ys, zt+.060), (-.022, ys, zt+.053), (0, ys, zt+.048), (.022, ys, zt+.053), (.044, ys, zt+.060)], .0085, col=BRASS, n=7, k=3, reg=PLASTER)
    # ciotola che raccoglie le gocce
    st_cup(mb, [(0, 0, .5), (.034, 0, .55), (.036, .008, .7), (.052, .030, .95), (.056, .046, 1.1), (.050, .046, 1.05), (.040, .022, .62), (0, .020, .55)], (0, yf-.130, .001), F_HONEY, n=18, reg=W_PAINT[1])
    with put(mb, 0, yf-.130, 0):
        f_liquid(mb, .043, .028, '#A85A32', n=14)
    return mb


def st_cloth(mb, prof, t, a, w, z_in, z_out, h, col, seed=0.):
    """Pezza messa a scolare a cavallo del bordo: dentro nella tinta, fuori pende a pieghe. Due facce, cosi' ha spessore."""
    r = f_radius(prof, h)
    path = [(r-t-.012, z_in), (r-t-.010, lerp(z_in, h, .5)), (r-t-.007, h-.006), (r-t*.75, h+.008), (r-t*.25, h+.009), (r+.007, h-.004)]
    m = 7
    path += [(f_radius(prof, lerp(h, z_out, j/m))+.011, lerp(h, z_out, j/m)) for j in range(1, m+1)]
    k = 16
    P, K, U = [], [], []
    for j, (rr, z) in enumerate(path):
        v = max(0, (j-5)/m)
        row, cs = [], []
        for i in range(k+1):
            u = i/k
            wv = math.sin(u*6.2832*2.6+seed+.5*v)
            half = w/2/r*(1-.10*v+.05*math.sin(3*v+seed))
            hem = (.020*math.sin(u*4+seed)+.012*wv)*v
            q = rr+(.008*wv+.008)*(.25+.75*min(1, v*2))
            b = a+half*(2*u-1)
            row.append((q*math.cos(b), q*math.sin(b), z+hem))
            cs.append((.92+.16*wv)*(1-.10*v))
        P.append(row)
        K.append(cs)
        U.append([(.2+.5*u_/k, .2+.05*j) for u_ in range(k+1)])
    with tint(mb, col):
        f_grid(mb, P, PLASTER, U, K, flip=True)
        # rovescio e orlo: la stessa superficie rientrata di 4 mm
        Q = [[(x-.004*math.cos(math.atan2(y, x)), y-.004*math.sin(math.atan2(y, x)), z-(.004 if 2 < j < 6 else 0)) for x, y, z in row] for j, row in enumerate(P)]
        f_grid(mb, Q, PLASTER, U, [[c*.6 for c in r_] for r_ in K])
        for e in (0, k):
            f_grid(mb, [[p[e], q[e]] for p, q in zip(P, Q)], PLASTER, [[(.3, .3), (.31, .3)]]*len(P), [[.9, .7]]*len(P), smooth=False, flip=e > 0)
        f_grid(mb, [P[-1], Q[-1]], PLASTER, [U[-1], U[-1]], [[1.]*(k+1), [.7]*(k+1)], smooth=False, flip=True)


def st_dye_tub(R, dye, cloth, deep):
    mb = MB()
    h, t, n = .550, .030, 26
    prof = [(.505, 0), (.527, h*.55), (.540, h)]
    hoops = [(.095, .042), (.420, .042)]
    base, zl = '#94683F', h-.088
    dr = st_ratio(dye, base, .95)

    def stain(a, z, inside):
        if inside:
            return st_mix((1, 1, 1), dr, .85 if z < h-.03 else .60)
        k = max(0, (z-(h-.045+.03*math.sin(3*a+1)+.02*math.sin(7*a)))/.05)                          # bordo impregnato di tinta
        return st_mix((1, 1, 1), dr, min(.62, k*.62))
    ears = (6, 8, 19, 21)
    st_staves(mb, R, prof, n, t, base, hoops=hoops, floor=zl-.03, stain=stain, top={i: h+.085 for i in ears}, chips=2, low_in=.75, damp=.62)
    st_hoops(mb, R, prof, hoops, n=48, t=.0038, dogs=4)
    da = 6.2832/n
    for i, j in ((6, 8), (19, 21)):                                                                # maniglie: un piolo infilato fra due doghe alte
        a, b = da*(i+.5), da*(j+.5)
        r = .5405-t/2
        p, q = Vector((r*math.cos(a), r*math.sin(a), h+.055)), Vector((r*math.cos(b), r*math.sin(b), h+.055))
        d = (q-p).normalized()*.040
        f_pole(mb, R, p-d, q+d, .0125, .0125, F_WALN, n=8, seg=3, knots=0)
    ri = f_radius(prof, zl)-t
    st_water(mb, ri+.001, zl, dye, n=36, rip=.003, light=.92)
    # schiuma della tinta raccolta contro la parete e in qualche isola
    with tint(mb, deep):
        for a0, a1, w in ((1.0, 1.9, .030), (3.4, 4.1, .024), (4.9, 5.5, .030)):
            m = 12
            P = [[((ri-.002-w*k*math.sin(math.pi*min(1, max(0, j/m)))**.7*(1+.25*math.sin(j*2.1)))*math.cos(lerp(a0, a1, j/m)), (ri-.002-w*k*math.sin(math.pi*j/m)**.7*(1+.25*math.sin(j*2.1)))*math.sin(lerp(a0, a1, j/m)), zl+z) for j in range(m+1)] for k, z in ((0, .006), (.6, .0085), (1, .001))]
            f_grid(mb, P, PLASTER, [[(.3+.03*j, .3+.05*i) for j in range(m+1)] for i in range(3)], [[1.05]*(m+1), [1.12]*(m+1), [.9]*(m+1)])
    for a, ln, w in ((-1.95, .20, .0075), (-1.80, .10, .006), (-2.35, .26, .008), (-.02, .13, .006), (2.7, .17, .007), (1.0, .22, .007)):
        st_drip(mb, prof, a, h-.012, h-ln, w, dye)
    st_cloth(mb, prof, t, math.radians(-31), .31, zl-.01, .215, h, cloth, seed=1.2)
    # pala per rimestare: sta sul fondo e si appoggia al bordo, tinta fin dove e' stata immersa
    a = math.radians(24)
    ca, sa = math.cos(a), math.sin(a)
    lip = f_radius(prof, h)-t-.020
    foot, rim = Vector(((lip-.105)*ca, (lip-.105)*sa, .03)), Vector((lip*ca, lip*sa, h))
    d = (rim-foot).normalized()
    at = lambda z: foot+d*((z-foot.z)/d.z)
    f_pole(mb, R, at(zl-.03), at(.60), .0195, .019, dye, n=9, seg=2, knots=0, cut=False)
    f_pole(mb, R, at(.60), at(1.0), .019, .0175, F_OAK, n=9, seg=4, knots=1, cut=False)
    top = at(1.040)
    tan = Vector((-sa, ca, 0))
    f_pole(mb, R, top-tan*.062, top+tan*.062, .0165, .0165, F_OAK, n=8, seg=2, knots=0)
    f_pole(mb, R, at(.99), at(1.035), .0175, .017, F_OAK, n=9, seg=1, knots=0, cut=False)
    return mb


def x_paint_bucket(R):
    mb = MB()
    r, h, red = .174, .280, '#B8362A'
    prof = [(r*.85, 0), (r*.93, h*.5), (r, h)]
    hoops = [(.050, .024), (.205, .024)]
    n, zl = 16, .222
    sr = st_ratio(red, ST_WOOD, .95)

    def stain(a, z, inside):
        if inside:
            return st_mix((1, 1, 1), sr, .85 if z < h-.02+.012*math.sin(4*a) else .45)
        return st_mix((1, 1, 1), sr, .75*max(0, min(1, (z-h+.03+.012*math.sin(3*a))/.03)))
    st_staves(mb, R, prof, n, .015, hoops=hoops, floor=zl-.02, stain=stain, top={i: h+.036 for i in (7, 8, 15, 0)}, low_in=.8)
    st_hoops(mb, R, prof, hoops, t=.0028, n=32)
    st_water(mb, f_radius(prof, zl)-.014, zl, red, n=24, rip=.0022, light=1.02)
    for a, ln, w in ((-1.30, .19, .0085), (-1.12, .09, .006), (-2.2, .13, .007), (-.55, .24, .009), (1.4, .16, .008), (2.5, .10, .007)):
        st_drip(mb, prof, a, h-.004, h-ln, w, red, out=.0042 if ln > .06 else .002)
    # manico abbassato: ruota nelle orecchie e riposa contro le doghe, davanti
    zp = h+.014
    re = r+.004
    for s in (-1, 1):
        f_board(mb, R, (s*(re+.0005), 0, h-.002), (.005, .034, .056), long=2, col=IRONC, bev=.002, wear=0, tone=1.)
        f_nail(mb, (s*(re+.003), 0, h-.020), (s, 0, 0), .0055)
        f_nail(mb, (s*(re+.008), 0, zp), (s, 0, 0), .0085)
    rb = re+.008
    pts = [(rb*math.cos(math.pi*i/12), -rb*math.sin(math.pi*i/12), zp-.095*math.sin(math.pi*i/12)**.8) for i in range(13)]
    f_tube(mb, pts, .0048, n=6, k=2)
    # pennello: il manico poggia al bordo, le setole stanno nella vernice
    a = math.radians(17)
    ca, sa = math.cos(a), math.sin(a)
    rim = Vector(((r-.028)*ca, (r-.028)*sa, h+.004))
    foot = Vector((.075*ca, .075*sa, .165))
    d = (rim-foot).normalized()
    f_pole(mb, R, foot+d*.03, foot+d*.105, .026, .021, '#7A2A22', n=10, seg=2, knots=0, cut=False)
    f_pole(mb, R, foot+d*.100, foot+d*.128, .0235, .0205, F_IRON, n=10, seg=1, knots=0, wob=0, cut=False)
    f_pole(mb, R, foot+d*.125, foot+d*.215, .0135, .010, F_PALE, n=8, seg=2, knots=0, wob=0, cut=False)
    f_pole(mb, R, foot+d*.212, foot+d*.315, .010, .0135, F_PALE, n=8, seg=2, knots=0, wob=0)
    # gocce a terra, sotto le colature e dove si e' scrollato il pennello
    for x, y, q, sx in ((.075, -.215, .070, 1.2), (-.13, -.200, .045, 1.), (.215, -.115, .060, 1.), (.30, -.05, .030, 1.3), (.335, .03, .018, 1.6), (-.05, -.31, .036, 1.), (.03, -.40, .024, 1.), (-.02, -.462, .014, 1.), (-.24, -.12, .028, 1.), (-.31, -.02, .017, 1.2)):
        st_blot(mb, R, x, y, q, red, sx=sx)
    return mb


FINE.update({k: st_calm(f) for k, f in {
    "bucket": x_bucket, "barrel_water": x_barrel_water, "grain_bin": x_grain_bin, "spoke_barrel": x_spoke_barrel, "cask": x_cask,
    "dye_tub_indigo": lambda R: st_dye_tub(R, '#3E57B0', '#5670C4', '#5872C2'), "dye_tub_madder": lambda R: st_dye_tub(R, '#B8365A', '#CC5474', '#CC5E7A'),
    "paint_bucket": x_paint_bucket}.items()})
