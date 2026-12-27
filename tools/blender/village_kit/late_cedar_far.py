# Cedar Deep, villaggio dei boscaioli: pezzi di sfondo della tavola 02-cedar-boscaioli, visti da 45-60 m tra i tronchi nella nebbia.
@contextmanager
def far_detail(*q):
    """Dettaglio usato in ciascun LOD per una parte: il pezzo non si vede mai da vicino, i triangoli vanno a sagoma e luci."""
    global C
    o = C; C = LodCfg(q[o.lod])
    try: yield
    finally: C = o
def far_log(mb, R, a, b, r0, r1=None, wob=.14, seg=None, ends=(1, 1)): log(mb, R, a, b, r0, r1, wob=wob, seg=1 if C.lod == 2 else seg, ends=ends)
def far_window(mb, R, x, y, z, w, h, panes=3):
    """Finestra accesa per intero, senza tenda: e' il segno che la vedetta e' abitata."""
    with tint(mb, '#F0B24E'): mb.add([(x-w/2, y-.02, z), (x+w/2, y-.02, z), (x+w/2, y-.02, z+h), (x-w/2, y-.02, z+h)], [(0, 1, 2, 3)], [uv(LITC, *q) for q in ((.3, .3), (.8, .3), (.5, .5), (.2, .5))], [.72, .85, 1., .95], smooth=False)
    with tint(mb, '#8A5A3C'):
        for sg in (-1, 1): plank(mb, R, (x+sg*(w/2+.02), y-.06, z+h/2), (.10, .13, h+.08), long=2)
        plank(mb, R, (x, y-.06, z+h+.02), (w+.22, .14, .11))
        if C.lod < 2: plank(mb, R, (x, y-.10, z-.04), (w+.30, .22, .09))
        if C.lod < 2: [plank(mb, R, (x-w/2+w*i/panes, y-.045, z+h/2), (.04, .05, h), long=2) for i in range(1, panes)]; plank(mb, R, (x, y-.045, z+h*.55), (w, .05, .04))
def signal_lantern(mb, R, p, s=1.):
    """Lanterna da segnalazione appesa: p = gancio. Gabbia di cedro larga 0,8 m e alta 1,15 m, cappello di assi col muschio, fiamma grande che si legge da lontano."""
    with put(mb, p.x, p.y, p.z, 18, s=s):
        w, zb, zt = .33, -1.32, -.52
        cord(mb, [Vector((0, 0, z)) for z in (.02, -.12, -.24)], .035)
        with tint(mb, '#F2A23E'): lathe(mb, [(.05, zb+.06, 1), (.24, zb+.16, 1), (.27, zb+.42, 1), (.20, zt-.10, 1), (.05, zt, 1)], FIRE, n=L3(10, 8, 5))
        with tint(mb, CEDAR):
            for sx in (-1, 1):
                for sy in (-1, 1): log(mb, R, (sx*w, sy*w, zb-.08), (sx*w*.9, sy*w*.9, zt+.05), L3(.042, .042, .055), .038, wob=.12, seg=1, ends=(C.lod == 0, 0))
            for z, t in ((zb, .09), (zt, .08)): plank(mb, R, (0, 0, z), (2*w+.16, 2*w+.16, t))
            if C.lod < 2:
                for a in range(4):
                    with put(mb, 0, 0, 0, 90*a): plank(mb, R, (0, -w*.96, (zb+zt)/2), (2*w, .035, .045))
        e, h = .60, .42                                                                           # cappello a quattro falde
        for a in range(4):
            with put(mb, 0, 0, 0, 90*a): 
                f = lambda u, v: Vector(((2*u-1)*e*(1-v*.93), -e*(1-v*.93), zt-.06+h*(.72*v+.28*v*v)))
                for flip, o_ in ((False, 0), (True, -.045)):
                    with tint(mb, '#7A5A42'): sheet(mb, lambda u, v, o_=o_: f(u, v)+Vector((0, 0, o_)), L3(4, 2, 1), L3(3, 2, 1), W_PAINT[0], .8, lambda u, v: (u*.9, v*.6), flip=flip, smooth=False)
        for a in range(0, 360, L3(30, 60, 90)): q = polar(R.uniform(.25, .52), a+R.uniform(-9, 9)); cushion(mb, R, Vector((q.x, q.y, zt-.05+h*(1-max(abs(q.x), abs(q.y))/e)*.85)), L3(.17, .22, .30), R.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
def warning_horn(mb, R, p, az, tilt=14, L0=.75, L1=1.95):
    """Corno di legno lungo 2,7 m legato in cima a un cavalletto: p = appoggio, az = verso della campana in gradi, L0 bocchino e L1 campana."""
    with put(mb, p.x, p.y, p.z, az+90, 90-tilt), tint(mb, '#C08450'):
        P_ = [(.030, -L0, 1.1), (.045, -L0+.05, 1), (.055, 0, .95), (.085, L1*.5, 1), (.13, L1*.78, 1), (.22, L1*.94, 1.08), (.33, L1, 1.18), (.30, L1+.01, 1.2), (.16, L1*.90, .5), (.05, L1*.75, .3), (0, L1*.75, .3)]
        lathe(mb, P_, W_PAINT[1], n=L3(14, 9, 6))
        if C.lod == 0:
            with far_detail(1, 1, 1): [wrap(mb, 0, 0, z, r) for z, r in ((-.35, .062), (0, .078), (L1*.42, .094), (L1*.72, .128))]
    d = polar(1, az); s_ = Vector((-d.y, d.x, 0)); g = Vector((p.x, p.y, 0))
    with tint(mb, CEDAR):
        for k in (-1, 1): log(mb, R, g+s_*k*.46+d*.12+Vector((0, 0, -.02)), Vector((p.x, p.y, p.z+.16))-s_*k*.13, .06, .05, wob=.14, seg=1, ends=(0, C.lod == 0))
        log(mb, R, g-d*.55+Vector((0, 0, -.02)), Vector((p.x, p.y, p.z-.07)), .055, .045, wob=.14, seg=1) if C.lod < 2 else None
        if C.lod < 2: log(mb, R, g+s_*.36+d*.09+Vector((0, 0, .42)), g-s_*.36+d*.09+Vector((0, 0, .42)), .035, wob=.12, seg=1)
def rope_ladder_roll(mb, R, a, r, z):
    """Scala di corda arrotolata: pioli a spirale legati sul fianco esterno del parapetto, con due pioli che pendono."""
    if C.lod == 2:                                                                                # da lontano: il rotolo e un piolo che pende
        c = polar(r, a, z); t = polar(.38, a+90); e = Vector((0, 0, .72))
        with tint(mb, '#C49A68'): log(mb, R, c-t, c+t, .27, wob=.1, seg=1); log(mb, R, c-t*.95-e, c+t*.95-e, .045, seg=1); [log(mb, R, c+t*k-e, c+t*k, .03, seg=1, ends=(0, 0)) for k in (-.8, .8)]
        return
    c = polar(r, a, z); o = polar(1, a); t = Vector((-o.y, o.x, 0)); up = Vector((0, 0, 1)); w = .36; n = L3(12, 8, 5); S = []
    for i in range(n): q = i/n; th = 2*math.pi*2.1*q; k = lerp(.27, .07, q); S.append(c+o*math.cos(th)*k+up*math.sin(th)*k)
    tail = [S[0]-up*h+o*.02 for h in (1.30, .86, .42)]
    with tint(mb, '#B8926A'):
        for q in tail+S: log(mb, R, q-t*w, q+t*w, L3(.034, .042, .05), wob=.12, seg=1)
    for sg in (-1, 1):
        cord(mb, [q+t*sg*w*.84 for q in tail+S], .024)
        if C.lod == 0: cord(mb, [c+t*sg*.2+o*.31-up*.02, c+t*sg*.2+up*.34-o*.02, c+t*sg*.2-o*.30+up*.24, c+t*sg*.2-o*.26-up*.14, c+t*sg*.2-up*.31, c+t*sg*.2+o*.31-up*.02], .026)
def forest_far_lookout(R):
    """Vedetta dei boscaioli su un cedro lontano: asse del tronco (raggio 3,5 m) nell'origine, quota 0 = piano dell'anello.
    Garitta appesa verso -Y, braccio con la lanterna da segnalazione a destra, corno a sinistra, scala di corda arrotolata."""
    mb = MB(); r0, r1, rr = 3.4, 5.2, 5.06; X, YF, YB, F = 1.2, -6.55, -4.75, .06; am = -40; up = Vector((0, 0, 1)); fine = C.lod
    ring_deck(mb, R, r0, r1, wide=L3(.34, .48, .56))
    with tint(mb, CEDAR):                                                                         # raggiera di travi incastrate nel tronco e puntoni
        N = L3(14, 14, 7)
        for i in range(N):
            a = 270+360*(i+.5)/N
            with far_detail(1, 2, 2):
                if fine < 2: far_log(mb, R, polar(3.30, a, -.20), polar(5.32, a, -.17), .13, .11, ends=(0, 1))
                far_log(mb, R, polar(3.05, a, -2.12+R.uniform(-.18, .18)), polar(4.85, a+R.uniform(-1.5, 1.5), -.25), L3(.125, .14, .16), .11, wob=.16, ends=(0, 0))
        k = L3(18, 0, 0); [far_log(mb, R, polar(5.0, 360*i/k, -.12), polar(5.0, 360*(i+1)/k, -.12), .06, wob=.12, seg=1, ends=(0, 0)) for i in range(k)]
        for sg in (-1, 1):                                                                        # la garitta: due mensole lunghe e due puntoni profondi
            far_log(mb, R, (sg*1.02, -3.20, -.20), (sg*1.02, YF-.38, -.18), .15, .125, wob=.13); far_log(mb, R, (sg*.62, -3.02, -3.60), (sg*1.02, YF+.30, -.26), .165, .13, wob=.16)
            if C.lod < 2: far_log(mb, R, (sg*.80, -4.62, -2.05), (sg*1.02, -4.70, -.28), .09, wob=.14, seg=2)
        for y in (YF-.02, -5.55): far_log(mb, R, (-X-.28, y, -.075), (X+.28, y, -.075), .075, wob=.12)
        if C.lod < 2: far_log(mb, R, (-.98, -5.05, -1.65), (.98, -5.05, -1.65), .08, wob=.14, seg=2)
    deck(mb, R, -X-.12, X+.12, YF-.12, YB+.02, F, 'x')
    # tetto: falda lunga verso il villaggio, falda corta verso il tronco, colmo a corna
    XR, yE, zE, yC, zC, yK, zK = X+.52, -7.20, 1.70, -5.35, 4.05, -4.22, 2.42; sw = lambda u: .16*(2*u-1)**2
    zf = lambda y: zE+(zC-zE)*(lambda v: .40*v+.60*v*v)((y-yE)/(yC-yE)); zk = lambda y: zK+(zC-zK)*(lambda v: .55*v+.45*v*v)((yK-y)/(yK-yC)); ztop = lambda y: min(zf(y) if y < yC else 9, zk(y) if y >= yC else 9)-.12
    ff = lambda u, v: Vector((lerp(-XR, XR, u), lerp(yE, yC, v), zf(lerp(yE, yC, v))+sw(u))); fk = lambda u, v: Vector((lerp(XR, -XR, u), lerp(yK, yC, v), zk(lerp(yK, yC, v))+sw(u)))
    ww, wz, wh = 1.24, F+.78, .86                                                                 # finestra grande verso il villaggio
    wall_boards(mb, R, -X, X, YF, F-.02, ztop(YF)+.02, gaps=[(-ww/2, ww/2, wz, wz+wh)] if fine == 0 else ()); far_window(mb, R, 0, YF-.045, wz, ww, wh, 4)
    yc, hy = (YF+YB)/2, (YB-YF)/2
    for sg in (-1, 1):
        with far_detail(1, 1, 2), put(mb, sg*X, yc, 0, 90*sg): wall_boards(mb, R, -hy, hy, 0, F-.02, lambda x, sg=sg: ztop(yc+sg*x)+.03); far_window(mb, R, -sg*.28, -.045, wz, .70, .78, 2)
    with far_detail(1, 1, 2), put(mb, 0, YB, 0, 180):                                                                  # retro sull'anello: porta di assi verde acqua
        wall_boards(mb, R, -X, X, 0, F-.02, ztop(YB)+.03, gaps=[(-.42, .42, F, F+1.92)])
        with tint(mb, TEAL):
            m = L3(4, 3, 1); [plank(mb, R, ((i+.5)*.84/m-.42, -.02, F+.96), (.84/m*.96, .06, 1.90), long=2) for i in range(m)]
        if C.lod < 2:
            with tint(mb, '#7E4C36'): [plank(mb, R, (0, -.065, z), (.78, .035, .11)) for z in (F+.35, F+1.5)]; [plank(mb, R, (sg*.48, -.05, F+.98), (.11, .10, 1.96), long=2) for sg in (-1, 1)]; plank(mb, R, (0, -.06, F+1.99), (1.24, .12, .13))
    with far_detail(1, 2, 2), tint(mb, '#7E4C36'):                                                # ossatura a vista
        for x in (-X, X):
            for y in (YF, YB)[:2 if fine < 2 else 1]: far_log(mb, R, (x, y, -.12), (x, y, ztop(y)+.04), .10, wob=.14)
        far_log(mb, R, (-XR+.12, YF-.03, ztop(YF)-.03), (XR-.12, YF-.03, ztop(YF)-.03), .10, wob=.12); far_log(mb, R, (-XR+.12, YB+.03, ztop(YB)-.03), (XR-.12, YB+.03, ztop(YB)-.03), .09, wob=.12)
        if C.lod < 2: [far_log(mb, R, (sg*X, YF-.08, 1.55), (sg*X, yE+.12, zf(yE+.12)-.10), .055, wob=.12, seg=1) for sg in (-1, 1)]
    with far_detail(1, 1, 2): plank_roof(mb, R, ff, 2*XR, 3, (.30, .32, .32)[fine], 2.2, hang=.30); plank_roof(mb, R, fk, 2*XR, 2, .30, 2.0 if fine == 0 else 0, hang=.22)
    for i in range((26, 8, 3)[fine]):                                                             # cuscini di muschio chiaro: da lontano il tetto resta verde, mai nero
        u, v = R.uniform(.04, .96), R.choice((0, .03, R.uniform(.1, .9), .95)); cushion(mb, R, ff(u, v)+up*.09, R.uniform(.16, .30)*(1, 1.3, 2.)[fine], R.choice(('#8A9A48', '#7E8E40', '#9AA652')))
    with tint(mb, '#8A5238'):
        m = L3(5, 3, 1)
        with far_detail(1, 1, 2):
         for sg in (0, 1):                                                                         # tavole di bordo che seguono la curva
             x = Vector(((2*sg-1)*.05, 0, -.03))
             for g in (ff, fk): u = sg if g is ff else 1-sg; [lay(mb, R, g(u, i/m)+x, g(u, (i+1)/m)+x, .11, .24, Vector((1, 0, 0)), .02) for i in range(m)]
        far_log(mb, R, (-XR-.10, yC, zC+.14), (XR+.10, yC, zC+.14), .14, wob=.1)
    with far_detail(1, 2, 2): [horn(mb, R, Vector((sg*(XR+.02), yC, zC+.14)), (sg, 0, 0), .17, 1.05) for sg in (-1, 1)]
    # parapetto, aperto dove l'anello entra nella garitta
    n = L3(18, 14, 8); A = [-73+326*i/n for i in range(n+1)]
    with far_detail(1, 2, 2):
        for a, b in zip(A, A[1:]+[None]):
            p = polar(rr, a); far_log(mb, R, p-up*.28, p+up*1.10, L3(.075, .075, .085), .065, ends=(0, fine < 2), seg=1)
            if b is not None: [far_log(mb, R, p+up*h, polar(rr, b, h), q, ends=(0, 0), seg=2) for h, q in ((.98, .058), (.49, .044))[:2 if fine < 2 else 1]]
    for sg in (-1, 1):                                                                            # la ringhiera si chiude contro gli stipiti
        p = polar(rr, -73 if sg > 0 else 253)
        for h, q in ((.98, .055), (.49, .042))[:2 if fine < 2 else 1]: far_log(mb, R, p+up*h, (sg*(X-.02), -4.92, h), q, seg=1, ends=(0, 0))
    # braccio della lanterna: trave incastrata nel tronco, retta dal palo e dalla saetta
    B = lambda q: polar(q, am, 3.30+.085*(q-3.4)); rm, rl = 4.92, 7.0; m0 = polar(rm, am)
    with tint(mb, '#9A5A3C'):
        far_log(mb, R, m0-up*.45, m0+up*3.62, .15, .125, wob=.14); far_log(mb, R, B(3.15), B(7.25), .135, .10, wob=.13); far_log(mb, R, polar(rm+.03, am, 2.05), B(6.35)-up*.05, .095, .08, wob=.15, seg=2)
    horn(mb, R, B(7.18), tuple(polar(1, am)), .105, .55)
    if C.lod < 2:
      with far_detail(1, 1, 1):
        if fine == 0: [wrap(mb, m0.x, m0.y, z+d_, .165) for z in (3.16, 2.08, .92) for d_ in (-.035, .035)]
        q = B(rl); s_ = polar(1, am+90)*.13; cord(mb, [q-up*.12, q+s_*.9, q+up*.13, q-s_*.9, q-up*.12], .035)
        if fine == 0:
            cord(mb, sag(tuple(q+up*.12), tuple(B(rm+.2)+up*.14), .02), .024); cord(mb, [B(rm+.2)+up*.14, m0+polar(.19, am)+up*2.6, m0+polar(.18, am)+up*1.35], .024)   # drizza per calarla e accenderla
        o = m0+polar(.17, am); [cord(mb, [Vector((o.x, o.y, 1.35))+polar(.05*math.sin(t), am)+polar(.09*math.cos(t), am+90)+up*(.16*math.sin(t)-.10) for t in (6.28*i/L3(10, 6, 3) for i in range(L3(10, 6, 3)+1))], .024)]
    signal_lantern(mb, R, B(rl)-up*.06, 1.3)
    warning_horn(mb, R, polar(4.66, 203, 1.34), 236)
    with far_detail(1, 2, 2): rope_ladder_roll(mb, R, -59, rr+.36, .80)
    if C.lod < 2:                                                                                 # corda che stringe i puntoni al tronco e cose di chi sta di guardia
        k = L3(32, 14, 0)
        with far_detail(1, 2, 2): [cord(mb, [polar(3.55, 360*i/k, z+.03*math.sin(i)) for i in range(k+1)], L3(.05, .07, .07)) for z in (-1.98, -1.86)[:2-fine]]
        p = polar(4.25, 150)
        with far_detail(0, 2, 2), put(mb, p.x, p.y, 0): barrel(mb, R, .25, .62)
        p = polar(4.15, -20)
        if fine == 0:
            with far_detail(1, 1, 1): merge(mb, woodpile(R, .8, 5), p.x, p.y, 0, 70)
    with far_detail(1, 2, 2): moss_run(mb, R, lambda t: polar(R.choice((3.62, 5.16, 5.16)), 360*t, .01), 22, (.08, .18)); moss_run(mb, R, lambda t: Vector((lerp(-X, X, t), YF-.14, F)), 6, (.06, .14))
    return mb, []
LATE["forest_far_lookout"] = forest_far_lookout   # sfondo: non raggiungibile a piedi, nessuna collisione
