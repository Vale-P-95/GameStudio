# ---------- The Floe: quarto accampamento, il faro sulla roccia a est (tavole floe-estensione 1-mappa, 2-veduta, 5-moduli). Zero crediti.
# Quota 0 = neve ai piedi della roccia; il terrazzo sta a 3,0 m e si raggiunge dalla scalinata sul fronte (-Y). Il braciere e' vuoto con le braci: la fiamma animata la mette il gioco.
BCN_H, BCN_AP, BCN_RUN = 3.0, 4.2, 6.0                                                             # quota del terrazzo, apotema del piano, lunghezza in pianta della scala
BCN_STONE, BCN_WOOD, BCN_BLUE = ('#8A94A4', '#7C8898', '#98A0AC', '#6E7A8C'), ('#8A6844', '#6E5038', '#7E7262'), '#2E5E8A'
def bcn_wall(mb, R, G):
    """Parete di roccia dalla griglia G[i][j] (i lungo la parete, j in su), con la normale rivolta fuori dall'asse Z."""
    i, j = len(G)//2, len(G[0])//2; n = (G[i+1][j]-G[i][j]).cross(G[i][j+1]-G[i][j]); out = Vector((G[i][j].x, G[i][j].y, 0))
    rock_grid(mb, R, G, [[(1., 1.)]*len(G[0]) for _ in G], .52, '#77706C', n.dot(out) < 0, .08)
def bcn_slab(mb, R, p, w, d, h, rz=0):
    """Lastra di pietra squadrata a mano: spigoli netti e un poco irregolari."""
    with tint(mb, R.choice(BCN_STONE)), put(mb, *p, rz):
        j = lambda: R.uniform(-.025, .025)
        T = [Vector((x*w/2+j(), y*d/2+j(), h/2+j()*.4)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [Vector((v.x*1.03, v.y*1.03, -h/2)) for v in T]
        quad(mb, T, PLASTER, 1.05)
        for i in range(4): k = (i+1) % 4; quad(mb, [B[i], B[k], T[k], T[i]], PLASTER, .70+.08*i)
def floe_beacon_rock(R):
    """Roccia del faro, terrazzo di 8,4 m a 3 m di quota: fianchi a picco, scalinata di lastre sul fronte, parapetto di sassi aperto sulla scala."""
    mb = MB(); H, AP, RUN = BCN_H, BCN_AP, BCN_RUN; Rv = AP/math.cos(math.pi/16)
    NI, NJ = L3(48, 32, 16), L3(10, 7, 3); G = []
    for i in range(NI+1):
        a = 6.2832*(i % NI)/NI-math.pi/2+math.pi/16; front = max(0, -math.sin(a))**6; c_ = []
        ph = (a+math.pi/2) % (math.pi/8)-math.pi/16; rim = AP/math.cos(ph)                           # il bordo alto segue i sedici lati del terrazzo
        for j in range(NJ+1):
            t = j/NJ; z = lerp(-.25, H-.02, t); r = lerp(Rv+.95, rim+.02, t**.7)+(.55*n3((math.cos(a)*3.1, math.sin(a)*3.1, z*.9), 1.)+.25*n3((math.cos(a)*8, math.sin(a)*8, z*2.3), 1.))*(1-t**3)*(1-.85*front)
            st = (z*1.05+.35*n3((a*2.2, z*.3, 5), 1.)) % 1; r += .34*(st if st < .8 else (1-st)*4)*min(1, (1-t)*4)*(1-front)      # strati di roccia che sporgono
            c_.append(Vector((math.cos(a)*r, math.sin(a)*r, z)))
        G.append(c_)
    bcn_wall(mb, R, G)
    top = lambda u, v: (lambda p: Vector((p.x*v, p.y*v, H)))(G[int(round(u*NI))][NJ])                 # piano di neve battuta
    with tint(mb, FSNOW): sheet(mb, top, NI, L3(4, 3, 2), PLASTER, lambda u, v: .90+.14*n3((u*19, v*5, 3), 1.), smooth=True)
    for _ in range(L3(34, 18, 0)):
        a, rr = R.uniform(0, 6.28), 3.2*R.random()**.5; bcn_slab(mb, R, (math.cos(a)*rr, math.sin(a)*rr, H-.035), R.uniform(.35, .7), R.uniform(.3, .55), .08, R.uniform(0, 180))
    for k in range(8): bcn_slab(mb, R, (R.uniform(-.12, .12), -AP+.35+k*.55, H-.03), R.uniform(.9, 1.3), .48, .08, R.uniform(-6, 6))       # sentiero fino alla torre
    for i in range(1, 16):                                                                          # parapetto: il lato del fronte resta aperto
        a = -math.pi/2+i*math.pi/8; d = Vector((math.cos(a), math.sin(a), 0)); t_ = Vector((-d.y, d.x, 0))
        for row, (n, z, h) in enumerate(((3, .18, .38), (3, .50, .30))):
            for k in range(n):
                p = d*(AP-.25)+t_*((k-(n-1)/2)*.54+(.12 if row else 0)*(1 if i < 15 else -1))
                stone_(mb, R, (p.x, p.y, H+z), (.58, .40*R.uniform(.9, 1.1), h*R.uniform(.9, 1.2)), math.degrees(a)+90, R.choice(BCN_STONE))
        if i % 2: snow_strip(mb, R, lambda u: d*(AP-.25)+t_*lerp(-.6, .6, u)+Vector((0, 0, H+.60)), 4, (.10, .18), .08)
    for sg in (-1, 1):                                                                              # montanti d'ingresso, di legno e osso
        woody(mb, R, [(sg*1.05, -AP+.20, H-.1), (sg*1.10, -AP+.20, H+.9), (sg*1.02, -AP+.18, H+1.75)], .11, .08, BCN_WOOD[0], n=L3(11, 8, 6), tip=False)
        painted(mb, M_BONE, lambda: ball(mb, R, Vector((sg*1.02, -AP+.18, H+1.80)), .12, TUSK, n=8)); fl_lash(mb, (sg*1.07, -AP+.2, H+1.3), (0, 0, 1), .11, 5, .022); fl_tassel(mb, R, (sg*1.10, -AP+.06, H+1.3), .55, BCN_BLUE)
    y0 = -AP-RUN; ns = 15
    for s in range(ns):                                                                             # scalinata
        z = H*(s+1)/ns-.02; y = y0+RUN*(s+.5)/ns
        for k in range(3): bcn_slab(mb, R, ((k-1)*.66+R.uniform(-.03, .03), y, z-.13), .64, RUN/ns+.10, .26)
        if s % 3 == 1: snow_strip(mb, R, lambda u: Vector((R.choice((-.92, .92))+.04*u, y-.15+.3*u, z)), 3, (.08, .14), .05)
    for sg in (-1, 1):                                                                              # fianchi della scala e guardrail
        m, k_ = L3(14, 9, 5), L3(5, 4, 2); W = []
        for i in range(m+1):
            t = i/m; y = y0+(RUN+.4)*t; zt = max(.02, min(H-.05, H*(y-y0)/RUN-.14))
            W.append([Vector((sg*(1.04+(1-j/k_)*(.18+.35*t)+.14*n3((y*1.7, j*1.3, sg), 1.)*(1-j/k_)), y, lerp(-.2, zt, j/k_))) for j in range(k_+1)])
        bcn_wall(mb, R, W)
        P_ = [Vector((sg*1.06, y0+RUN*t, H*t)) for t in (.04, .36, .68, .97)]
        for p in P_:
            woody(mb, R, [p+Vector((0, 0, -.35)), p+Vector((sg*.02, 0, .95))], .075, .055, BCN_WOOD[1], n=L3(9, 7, 5), tip=False); fl_lash(mb, p+Vector((0, 0, .84)), (0, 0, 1), .072, 4, .018)
        for a, b in zip(P_, P_[1:]): cord(mb, sag(a+Vector((0, 0, .86)), b+Vector((0, 0, .86)), .10), .028, ROPE_T)
    f_rocks(mb, R, [(math.cos(a)*5.45, math.sin(a)*5.45) for a in (-.55, -.05, .5, 1.1, 1.75, 2.35, 2.95, 3.6)], (.35, .75), .75)
    f_rocks(mb, R, [(sg*1.7, y0+.5) for sg in (-1, 1)], (.25, .45), .75)
    snow_strip(mb, R, lambda t: Vector((math.cos(lerp(-1.0, 4.14, t))*5.2, math.sin(lerp(-1.0, 4.14, t))*5.2, -.05)), 18, (.4, .8), .30)
    ang = [-math.pi/2+math.pi/16+i*math.pi/8 for i in range(16)]                                     # collisione: prisma a sedici lati, rampa e parapetti
    V = [(math.cos(a)*r, math.sin(a)*r, z) for a in ang for r, z in ((Rv+.75, -.25), (Rv, H))]
    F = [(2*i, 2*((i+1) % 16), 2*((i+1) % 16)+1, 2*i+1) for i in range(16)]+[tuple(2*i+1 for i in range(16)), tuple(2*i for i in range(15, -1, -1))]
    boxes = [('mesh', V, F), ((-1.02, y0, -.25), (1.02, -AP, 0), 'rot', 0, 0., H)]
    boxes += [((sg*1.08-.07, y0, -.25), (sg*1.08+.07, -AP, .9), 'rot', 0, .9, H+.9) for sg in (-1, 1)]
    boxes += [((-.82, AP-.46, H), (.82, AP-.04, H+.68), 'rot', 180+i*22.5) for i in range(1, 16)]
    return mb, boxes
def floe_beacon_tower(R):
    """Torre del segnale, 4,4 m: zoccolo di pietra, quattro travi rastremate con croci legate, palco di tavole e conca di pietra cerchiata, vuota con le braci (fiamma nel gioco, fondo a 3,75 m)."""
    mb = MB()
    for r_, (hw, z) in enumerate(((1.10, .20), (1.04, .55), (.98, .90))):
        for q in range(4):
            a = q*math.pi/2; d = Vector((math.cos(a), math.sin(a), 0)); t_ = Vector((-d.y, d.x, 0))
            for k in range(4):
                p = d*(hw-.20)+t_*((k-1.5)*hw*.48+(.08 if r_ % 2 else -.08)); stone_(mb, R, (p.x, p.y, z), (hw*.52, .42, .38), math.degrees(a)+90, R.choice(BCN_STONE))
    with tint(mb, '#4A5260'): lathe(mb, [(0, .02, .5), (1.05, .02, .6), (.90, 1.02, .8), (0, 1.04, .8)], PLASTER, n=8)
    at = lambda sx, sy, z: Vector((sx*lerp(.92, .66, (z-.9)/2.4), sy*lerp(.92, .66, (z-.9)/2.4), z))
    C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i, (sx, sy) in enumerate(C4):
        woody(mb, R, [at(sx, sy, .85), at(sx, sy, 2.1), at(sx, sy, 3.35)], .14, .11, BCN_WOOD[i % 3], n=L3(11, 8, 6), groove=.18, tip=False)
        tx, ty = C4[(i+1) % 4]
        for z0, z1 in ((1.15, 2.95), (2.95, 1.15)): woody(mb, R, [at(sx, sy, z0)*1.0, at(tx, ty, z1)*1.0], .055, .05, BCN_WOOD[1], n=L3(8, 6, 5), tip=False)
        woody(mb, R, [at(sx, sy, 2.05), at(tx, ty, 2.05)], .06, .055, BCN_WOOD[2], n=L3(8, 6, 5), tip=False)
        for z in (1.15, 2.05, 2.95): fl_lash(mb, at(sx, sy, z), (0, 0, 1), .14, 5, .024)
    for k in range(7): bcn_plank(mb, R, (0, (k-3)*.27, 3.34), 1.9, .25, .12, BCN_WOOD[k % 3])
    N = L3(14, 11, 8)
    for i in range(N):
        a = 6.2832*(i+.5)/N
        for z, r, h in ((3.52, .48, .22), (3.74, .64, .24), (3.96, .74, .20)):
            stone_(mb, R, (math.cos(a)*r, math.sin(a)*r, z), (6.3*r/N*1.05, .22, h), math.degrees(a)+90, R.choice(STONE_B))
    with tint(mb, '#241A16'): lathe(mb, [(0, 3.40, .5), (.44, 3.45, .5), (.62, 3.72, .6), (.64, 4.02, .8), (.56, 3.98, .6), (.42, 3.76, .5), (0, 3.74, .6)], PLASTER, n=L3(18, 12, 8))
    for i in range(L3(30, 16, 8)):
        a, rr = R.uniform(0, 6.28), .42*R.random()**.5; stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, 3.77), (.14, .11, .08), R.uniform(0, 180), R.choice(('#E0782A', '#C8501C', '#3A241C', '#F0A030')))
    for z, r in ((3.66, .72), (3.92, .85)): cord(mb, [Vector((math.cos(a)*r, math.sin(a)*r, z)) for a in (6.2832*i/L3(36, 22, 12) for i in range(L3(37, 23, 13)))], .030, '#2E2A28')
    for i, (sx, sy) in enumerate(C4):                                                               # quattro forche d'osso attorno al fuoco e stendardi
        painted(mb, M_BONE, lambda: bone(mb, R, [(sx*.66, sy*.66, 3.35), (sx*.80, sy*.80, 3.95), (sx*.70, sy*.70, 4.45)], (.09, .06, .02), TUSK, seg=4))
        fl_tassel(mb, R, (sx*.90, sy*.90, 3.34), .60, BCN_BLUE)
    for sx in (-1, 1): woody(mb, R, [(sx*.28, -1.30, .0), (sx*.28, -.86, 3.40)], .045, .04, BCN_WOOD[0], n=L3(8, 6, 5), tip=False)        # scala a pioli del fuochista
    for k in range(9): z = .35+.34*k; y = lerp(-1.30, -.86, z/3.4); woody(mb, R, [(-.30, y, z), (.30, y, z)], .028, .028, BCN_WOOD[2], n=L3(7, 5, 4), tip=False)
    for sx, sy in C4: f_rocks(mb, R, [(sx*1.15, sy*1.08)], (.14, .22), .7)
    return mb, [((-1.12, -1.12, 0), (1.12, 1.12, 1.1), 'rot', 0), ((-.9, -.9, 1.1), (.9, .9, 4.0), 'rot', 0), ((-.33, -1.32, 0), (.33, -1.1, 1.2), 'rot', 0)]
def bcn_plank(mb, R, c, w, d, h, col):
    """Tavola di legno sbozzata, lunga lungo X."""
    c = Vector(c); j = lambda: R.uniform(-.012, .012)
    T = [c+Vector((x*w/2+j()*3, y*d/2+j(), h/2+j())) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [Vector((v.x, v.y, c.z-h/2)) for v in T]
    with tint(mb, col):
        quad(mb, T, W_PAINT[1], 1.0); quad(mb, B[::-1], W_PAINT[1], .55)
        for i in range(4): k = (i+1) % 4; quad(mb, [B[i], B[k], T[k], T[i]], W_PAINT[1], .68+.08*i)
def floe_beacon_shelter(R):
    """Riparo della vedetta, 2,6 x 1,9 m, alto 2,1: muretti a secco su tre lati, tetto a una falda di pelli e neve, panca con pelliccia. Aperto sul fronte."""
    mb = MB()
    for row in range(5):
        z = .15+.27*row
        for k in range(5): stone_(mb, R, ((k-2)*.50+(.10 if row % 2 else -.08), .75, z), (.55, .36, .31), R.uniform(-5, 5), R.choice(BCN_STONE))
        for sg in (-1, 1):
            for k in range(3): stone_(mb, R, (sg*1.12, .42-k*.46-(.08 if row % 2 else 0), z), (.55, .34, .31), 90+R.uniform(-5, 5), R.choice(BCN_STONE))
    for x in (-1.22, 0, 1.22):
        woody(mb, R, [(x, -.90, 1.82), (x, .1, 1.62), (x, 1.02, 1.42)], .07, .06, BCN_WOOD[0], n=L3(9, 7, 5), tip=False)
        if x: woody(mb, R, [(x*1.02, -.78, 0), (x, -.76, 1.82)], .085, .07, BCN_WOOD[1], n=L3(9, 7, 5), tip=False); fl_lash(mb, (x, -.77, 1.72), (0, 0, 1), .09, 5, .02)
    zf = lambda x, y: lerp(1.90, 1.50, (y+.95)/2.0)+.03*math.sin(x*5)
    two_faced(mb, lambda u, v: (lambda x, y: Vector((x, y, zf(x, y))))(lerp(-1.36, 1.36, u), lerp(-.98, 1.05, v)), L3(10, 7, 4), L3(8, 5, 3), '#9A6E46', lambda u, v: 1.1+.2*n3((u*7, v*7, 2), 1.), .04)
    for x, y, rx, ry in ((-.6, .25, .75, .60), (.55, .10, .70, .65), (.1, -.45, .55, .35), (.3, .70, .80, .28)): snow_drape(mb, R, zf, x, y, rx, ry, .13)
    pelt(mb, R, lambda u, v: Vector((lerp(-1.35, 1.35, u), -.98-.05*v, 1.90-.22*v)), '#6E5444', k=8, h=.04)
    for x in (-.55, .55): woody(mb, R, [(x, .15, 0), (x, .42, .40)], .09, .085, BCN_WOOD[2], n=L3(9, 7, 5), tip=False)
    for y in (.28, .52): bcn_plank(mb, R, (0, y, .44), 1.7, .23, .09, BCN_WOOD[0])
    pelt(mb, R, lambda u, v: Vector((lerp(-.55, .55, u), lerp(.14, .66, v), .51-.10*max(0, .25-v))), '#8A6A50', k=10, h=.07)
    f_rocks(mb, R, [(sg*1.42, y) for sg in (-1, 1) for y in (-.5, .6)], (.16, .28), .7); snow_strip(mb, R, lambda t: Vector((lerp(-1.3, 1.3, t), 1.02, -.04)), 8, (.2, .34), .2)
    return mb, [((-1.30, .55, 0), (1.30, .95, 1.5), 'rot', 0), ((-1.32, -.85, 0), (-.95, .6, 1.4), 'rot', 0), ((.95, -.85, 0), (1.32, .6, 1.4), 'rot', 0), ((-.85, .15, 0), (.85, .55, .5), 'rot', 0)]
def floe_beacon_sight_stone(R):
    """Pietra di mira per scoprire la mappa: cippo con disco di pietra inciso a raggi, freccia d'osso e cristallo, alto 1,2 m."""
    mb = MB()
    for w, z, h in ((.90, .10, .22), (.70, .29, .20), (.54, .46, .20), (.46, .64, .22), (.40, .81, .18)):
        stone_(mb, R, (R.uniform(-.02, .02), R.uniform(-.02, .02), z), (w, w*.9, h), R.uniform(0, 180), R.choice(BCN_STONE))
    with tint(mb, '#A8B0BC'): lathe(mb, [(0, .86, .7), (.40, .88, .8), (.50, .94, 1.0), (.49, 1.01, 1.2), (.44, 1.03, 1.0), (0, 1.035, 1.05)], S_PAINT[0], n=L3(20, 14, 8))
    for r in (.17, .38): cord(mb, [Vector((math.cos(a)*r, math.sin(a)*r, 1.04)) for a in (6.2832*i/24 for i in range(25))], .009, '#2E3440')
    for i in range(L3(8, 8, 4)):
        a = i*math.pi/4; cord(mb, [Vector((math.cos(a)*.17, math.sin(a)*.17, 1.04)), Vector((math.cos(a)*(.38 if i % 2 else .45), math.sin(a)*(.38 if i % 2 else .45), 1.04))], .009, '#2E3440')
    painted(mb, M_BONE, lambda: bone(mb, R, [(0, -.26, 1.07), (0, .05, 1.08), (0, .42, 1.07)], (.04, .025, .006), TUSK, seg=3))
    ice_block(mb, R, Vector((0, 0, 1.13)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), .11, .11, .18, 1.0)
    bind(mb, .25, .50, .68, 2, BCN_BLUE); snow_pads(mb, R, 0, 0, .52, 5, .09)
    return mb, [((-.48, -.48, 0), (.48, .48, 1.05), 'rot', 0)]
def floe_beacon_pennants(R):
    """Fila di bandierine del faro, 4 m: due pali con forcella d'osso e due corde di teli azzurri e chiari."""
    mb = MB()
    for sg in (-1, 1):
        woody(mb, R, [(sg*1.95, 0, -.05), (sg*2.02, 0, 1.3), (sg*1.96, 0, 2.65)], .085, .055, BCN_WOOD[0 if sg < 0 else 2], n=L3(10, 8, 6), tip=False)
        painted(mb, M_BONE, lambda: bone(mb, R, [(sg*1.82, 0, 2.74), (sg*1.96, 0, 2.62), (sg*2.12, 0, 2.76)], (.012, .06, .012), TUSK, seg=3))
        with put(mb, sg*1.98, 0, 0): fl_stack(mb, R, -.02, ((.50, .18), (.38, .15), (.28, .13)));
        for i in range(3): stone_(mb, R, (sg*1.98+R.uniform(-.2, .2), R.uniform(-.18, .18), .10), (.34, .28, .22), R.uniform(0, 180), R.choice(BCN_STONE))
    for z, drop, n in ((2.55, .28, 9), (1.95, .22, 8)):
        P_ = sag((-1.97, 0, z), (1.97, 0, z), drop); cord(mb, P_, .016, ROPE_T)
        for k in range(n):
            t = (k+.5)/n; q = t*(len(P_)-1); i = min(int(q), len(P_)-2); p = P_[i].lerp(P_[i+1], q-i); hh = R.uniform(.34, .46); ph = R.uniform(0, 6)
            two_faced(mb, lambda u, v: p+Vector(((u-.5)*.28*(1-.45*v), .07*math.sin(v*3+ph)*v, -hh*v-.012)), L3(3, 2, 1), L3(4, 3, 2), (BCN_BLUE, '#D8C8A8', '#4A86B0')[k % 3], 1.0, .008)
    return mb, [((sg*1.98-.14, -.14, 0), (sg*1.98+.14, .14, 2.6), 'rot', 0) for sg in (-1, 1)]
def floe_beacon_fuel(R):
    """Scorta per il segnale: castello di ceppi spaccati su travetti, vasi di grasso sigillati e una pelle a coprire, 1,9 x 1 m."""
    mb = MB()
    for y in (-.25, .25): woody(mb, R, [(-.95, y, .07), (.95, y, .07)], .065, .065, BCN_WOOD[1], n=L3(8, 6, 5), tip=False)
    for row in range(4):
        z = .22+.17*row
        for k in range(8-row % 2):
            x = -.78+k*.19+(.095 if row % 2 else 0)
            if x > .45: continue
            
            with tint(mb, R.choice(PALEW)): log(mb, R, Vector((x, -.40+R.uniform(-.05, .05), z)), Vector((x+R.uniform(-.02, .02), .40+R.uniform(-.05, .05), z)), .088, .082, wob=.12, seg=2, ends=(1, 1))
    for sg in (-1, 1): woody(mb, R, [(-.90, sg*.30, 0), (-.93, sg*.30, .95)], .05, .045, BCN_WOOD[0], n=L3(8, 6, 5), tip=False)
    zf = lambda x, y: .86-.10*(y/.45)**2
    two_faced(mb, lambda u, v: (lambda x, y: Vector((x, y, zf(x, y))))(lerp(-.98, .50, u), lerp(-.48, .48, v)), L3(8, 5, 3), L3(6, 4, 2), '#7E5A40', 1.1, .03)
    snow_drape(mb, R, zf, -.3, 0, .55, .36, .10)
    for x, y, s in ((.72, -.20, 1.0), (.78, .25, .8)):
        with tint(mb, '#8A5A40'): lathe(mb, [(0, 0, .6), (.14*s, .01, .8), (.23*s, .24*s, 1.1), (.17*s, .46*s, 1.2), (.11*s, .52*s, 1.0), (.13*s, .57*s, 1.2), (0, .56*s, .8)], PLASTER, (x, y, 0), n=L3(13, 9, 6))
        fl_lash(mb, (x, y, .50*s), (0, 0, 1), .12*s, 4, .016)
    snow_pads(mb, R, .1, 0, .75, 6, .09)
    return mb, [((-.98, -.48, 0), (.55, .48, .95), 'rot', 0), ((.50, -.45, 0), (1.02, .48, .58), 'rot', 0)]
FLOE_CAMP_LIGHT = {n_: no_skirt(f_) for n_, f_ in (("floe_beacon_rock", floe_beacon_rock), ("floe_beacon_tower", floe_beacon_tower), ("floe_beacon_shelter", floe_beacon_shelter), ("floe_beacon_sight_stone", floe_beacon_sight_stone), ("floe_beacon_pennants", floe_beacon_pennants), ("floe_beacon_fuel", floe_beacon_fuel))}
