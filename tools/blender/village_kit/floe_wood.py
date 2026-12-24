# ---------- The Floe: ossa di zanna, alberi morti, ceppi, tronchi e cespugli piegati dal vento (tavola concept 173)
M_BONE, M_WOOD = 7, 8                                                                               # nel gioco: grana dell'osso e della corteccia sopra il colore dei vertici
DEAD, DEAD_D, TUSK, LEAF_F = '#96846A', '#6E5F4E', '#E6DCC4', '#4F8A6A'
def painted(mb, slot, f):
    """Tutto quello che f() aggiunge prende la superficie slot (il colore resta nei vertici)."""
    nf = len(mb.f); out = f(); mb.m[nf:] = [slot if m != 2 else m for m in mb.m[nf:]]; return out
def woody(mb, R, P_, r0, r1, col=DEAD, n=12, groove=.20, twist=1.4, frost=0., tip=True):
    """Tronco o radice contorta lungo P_, da r0 a r1; frost = neve posata sopra le parti coricate e ghiaccioli sotto."""
    Q = painted(mb, M_WOOD, lambda: limb(mb, R, P_, lambda t: lerp(r0, r1, t**.85), col, n=n, groove=groove, twist=twist, sd=R.uniform(0, 90), tip=tip)); m = len(Q)-1
    if frost and C.lod < 2:
        for a in range(0, m-1, 3):
            seg = Q[a:a+4]; t = a/m; r = lerp(r0, r1, t**.85); d = (seg[-1]-seg[0]).normalized()
            if len(seg) > 1 and r > .03 and R.random() < frost: limb(mb, R, [q+Vector((-d.x*d.z*.5, -d.y*d.z*.5, 1-d.z*d.z*.5)).normalized()*r*.78 for q in seg], lambda t_, r=r: r*(.16+.42*math.sin(math.pi*t_)), FSNOW, n=8, groove=.25, twist=0, sd=R.uniform(0, 90))
            if C.lod == 0 and r > .05 and abs(d.z) < .7 and R.random() < frost*.6:
                q = seg[1]
                with put(mb, q.x, q.y, q.z-r*.7, 0, 180): ice_spike(mb, R, (0, 0, 0), R.uniform(.10, .34), .024, n=4, zr=(-.1, .4))
    return Q
def roots(mb, R, x, y, r, k=7, reach=1.4, z=.35, col=DEAD_D, a0=0., span=6.28):
    """Raggiera di radici che scendono nel ghiaccio attorno a un piede."""
    for i in range(L3(k, k, max(3, k//2))):
        a = a0+span*(i+R.uniform(-.2, .2))/L3(k, k, max(3, k//2)); c, s_ = math.cos(a), math.sin(a); L = reach*R.uniform(.7, 1.25); b = R.uniform(-.25, .25)
        woody(mb, R, [(x+c*r*.3, y+s_*r*.3, z*1.4), (x+c*r*1.1, y+s_*r*1.1, z*R.uniform(.5, .9)), (x+c*(r+L*.55)-s_*b, y+s_*(r+L*.55)+c*b, .09), (x+c*(r+L)+s_*b, y+s_*(r+L)-c*b, -.10)], r*R.uniform(.34, .5), .025, col, n=8, frost=.25)
def icy_foot(mb, R, rad, k=6, big=.9, plates=8, x=0., y=0.):
    """Cristalli, lastre di ghiaccio e neve attorno a un piede di legno o d'osso."""
    for i in range(L3(k, k//2+1, 2)):
        a = 6.28*(i+R.uniform(-.3, .3))/L3(k, k//2+1, 2); h = R.uniform(.4, 1.)*big; ice_spike(mb, R, (x+math.cos(a)*rad*R.uniform(.7, 1.1), y+math.sin(a)*rad*R.uniform(.7, 1.1), -.08), h, h*R.uniform(.22, .34), (math.cos(a)*.34, math.sin(a)*.34), zr=(-.3, h*1.2))
    for i in range(L3(plates, plates//2, 0)):
        a = 6.28*(i+R.uniform(-.25, .25))/L3(plates, plates//2, 1); s_ = R.uniform(.30, .55)*min(1.4, rad*.6+.3); ice_slab(mb, R, x+math.cos(a)*(rad+s_*.7), y+math.sin(a)*(rad+s_*.7), s_, s_*R.uniform(.7, 1.), R.uniform(-.008, .016), .10, R.uniform(0, 180), R.uniform(-1.5, 1.5), False)
    for i in range(L3(7, 4, 3)): a = R.uniform(0, 6.28); snow_heap(mb, R, x+math.cos(a)*rad*.85, y+math.sin(a)*rad*.85, R.uniform(.22, .48)*min(1.5, rad), R.uniform(.18, .34)*min(1.5, rad), R.uniform(.06, .16), R.uniform(0, 180))
def fur_charm(mb, R, p, s=1.):
    """Ciuffo di pelo chiaro legato con il cuoio: ciocche a punta, legaccio, perla d'osso e frange."""
    p = Vector(p)
    for i in range(L3(34, 14, 6)):
        a = R.uniform(0, 6.28); q = R.uniform(.02, .17)*s; top = p+Vector((math.cos(a)*q*.5, math.sin(a)*q*.5, -R.uniform(0, .14)*s)); end = p+Vector((math.cos(a)*q*1.5, math.sin(a)*q*1.5, -R.uniform(.30, .62)*s))
        with tint(mb, R.choice(('#D8D2C2', '#C4BBA8', '#E8E4D8', '#A89C88'))): limb(mb, R, [top, top.lerp(end, .5)+Vector((math.cos(a)*.05*s, math.sin(a)*.05*s, 0)), end], lambda t: s*.045*(1-t)+.006, R.choice(('#D8D2C2', '#C4BBA8', '#E8E4D8', '#A89C88')), n=6, groove=.2, twist=0)
    cord(mb, [p+Vector((0, 0, .10*s)), p+Vector((0, 0, -.04*s))], .06*s, '#4A3424')
    for sg in (-1, 1): cord(mb, [p+Vector((sg*.04*s, -.14*s, .02)), p+Vector((sg*.09*s, -.17*s, -.55*s)), p+Vector((sg*.07*s, -.16*s, -.95*s))], .016*s, '#4A3424')
    painted(mb, M_BONE, lambda: bone(mb, R, [p+Vector((0, -.18*s, -.66*s)), p+Vector((0, -.19*s, -.78*s)), p+Vector((0, -.18*s, -.90*s))], (.02*s, .045*s, .015*s), TUSK, seg=3))
def fl_lash(mb, c, axis, r, k=5, rr=.035, col='#5A4330'):
    """Fasciatura di strisce di cuoio attorno a un asse qualunque, con due giri incrociati."""
    if C.lod == 2: return
    c = Vector(c); d = Vector(axis).normalized(); a_ = d.orthogonal().normalized(); b_ = d.cross(a_); m = L3(22, 12, 8)
    for i in range(L3(k, max(2, k//2), 2)):
        off = (i-(k-1)/2)*rr*2.1; tilt = .18*(1 if i % 2 else -1)
        cord(mb, [c+d*(off+math.sin(6.28*j/m)*r*tilt)+(a_*math.cos(6.28*j/m)+b_*math.sin(6.28*j/m))*r for j in range(m+1)], rr, col)
def rune(mb, p, u, v, k, s=.16, col='#7A6A52'):
    """Segno inciso: tratti sottili e scuri nel piano (u, v) che parte da p."""
    if C.lod: return
    G = (((0, 0), (0, 1)), ((0, 1), (1, .65)), ((0, .5), (.8, .2))), (((0, 0), (1, 1)), ((1, 0), (0, 1))), (((.5, 0), (.5, 1)), ((.5, 1), (0, .6)), ((.5, 1), (1, .6))), (((0, 0), (0, 1)), ((0, 1), (1, .5)), ((1, .5), (0, 0)))
    p, u, v = Vector(p), Vector(u).normalized()*s*.7, Vector(v).normalized()*s
    for a, b in G[k % len(G)]: cord(mb, [p+u*(a[0]-.5)+v*a[1], p+u*(b[0]-.5)+v*b[1]], s*.07, col)
def tusk(mb, R, P_, rad):
    """Zanna enorme: avorio liscio con vene lunghe, spaccature scure e scheggiature."""
    painted(mb, M_BONE, lambda: bone(mb, R, P_, rad, TUSK, seg=L3(9, 4, 2)))
    if C.lod: return
    Q = catmull(P_, 60)
    def radius(t): k = t*(len(rad)-1); a = min(int(k), len(rad)-2); return lerp(rad[a], rad[a+1], k-a)
    for j in range(16):
        i0 = R.randrange(2, 48); g = R.choice((R.uniform(2.6, 3.6), R.uniform(-.6, .6), R.uniform(4.2, 5.2))); pts = []
        for i in range(i0, i0+R.randrange(4, 11)):
            d = (Q[min(i+1, 60)]-Q[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 1, 0))).normalized(); t_ = d.cross(s_); g += R.uniform(-.12, .12); pts.append(Q[i]+(s_*math.cos(g)+t_*math.sin(g))*radius(i/60)*.995)
        cord(mb, pts, .012, '#A89878')
    for i in range(5):
        k = 8+i*7; d = (Q[k+1]-Q[k-1]).normalized(); s_ = d.cross(Vector((0, 1, 0))).normalized(); r_ = radius(k/60); p = Q[k]+Vector((0, -r_*1.0, 0))
        rune(mb, p, s_, d, i+R.randrange(3), r_*.55, '#B4A488')
def floe_tusk_arch(R):
    """Due zanne di mammut che si cercano in un cerchio alto 7,8 m: fra le radici fasciate alla base ghiaccio, tronchi spaccati e un ciuffo di pelo appeso."""
    mb = MB()
    front = [(-2.9, -.35, -.4), (-3.55, -.3, 2.2), (-3.05, -.25, 4.9), (-1.35, -.2, 6.9), (1.0, -.25, 7.55), (2.95, -.35, 6.75), (3.9, -.45, 5.35)]; tusk(mb, R, front, (.74, .86, .76, .62, .46, .26, .03))
    back = [(2.75, .95, -.4), (3.05, .9, 1.8), (2.55, .85, 3.9), (1.3, .8, 5.6), (-.4, .75, 6.45), (-1.8, .65, 6.3)]; tusk(mb, R, back, (.56, .62, .52, .42, .30, .16))
    for (bx_, by_), r_ in (((-3.0, -.33), 1.05), ((2.85, .9), .82)):
        roots(mb, R, bx_, by_, r_*.75, 9, 1.7, .75)
        for i in range(L3(6, 4, 2)):
            a = 6.28*(i+R.uniform(-.2, .2))/L3(6, 4, 2); c, s_ = math.cos(a), math.sin(a); h = R.uniform(1.1, 2.3)
            woody(mb, R, [(bx_+c*r_*1.25, by_+s_*r_*1.1, -.15), (bx_+c*r_*.95, by_+s_*r_*.85, h*.45), (bx_+c*r_*1.02-s_*.2, by_+s_*r_*.9+c*.2, h*.75), (bx_+c*r_*1.45, by_+s_*r_*1.2, h)], .24, .04, n=9, frost=.3)
        fl_lash(mb, (bx_-.1*(1 if bx_ < 0 else -1), by_, 1.15), (.15*(1 if bx_ < 0 else -1), 0, 1), r_*.93, 6, .05)
        icy_foot(mb, R, r_*1.6, 9, 1.55, 10, bx_, by_)
    fl_lash(mb, (.95, -.25, 7.55), (1, 0, .05), .50, 5, .045)
    fur_charm(mb, R, (1.0, -.78, 7.25), 1.7)
    for sg_, z in ((-1, .9), (-1, 1.5)): fur_charm(mb, R, (-3.0+sg_*.35, -1.35, z+.35), .9)
    for i, (a, b, r_) in enumerate((((-2.6, -.6, .95), (1.5, -2.5, .12), .34), ((-2.2, .1, 1.15), (2.6, -.9, .20), .28))):
        a, b = Vector(a), Vector(b); d = (b-a).normalized(); woody(mb, R, [a, a.lerp(b, .5)+Vector((0, 0, .06)), b], r_, r_*.82, '#B8AE9C', n=14, groove=.16, twist=.3, frost=.55, tip=False)
        for k in range(L3(9, 4, 0)):
            g = R.uniform(0, 6.28); side = d.orthogonal().normalized(); o = (side*math.cos(g)+d.cross(side)*math.sin(g))*r_*R.uniform(.2, .75); woody(mb, R, [b+o-d*.15, b+o*1.05+d*R.uniform(.18, .55)], r_*.22, .008, '#C9C0AE', n=6, twist=0)
    snow_strip(mb, R, lambda t: Vector((3.9*math.cos(6.28*t), 2.0*math.sin(6.28*t), -.05)), 14, (.35, .75), .18)
    return mb, [((-3.9, -1.2, -.2), (-2.1, .6, 3.0)), ((2.2, .2, -.2), (3.5, 1.6, 2.8))]
def floe_dead_tree(R):
    """Albero morto incrostato di gelo, alto 5,6 m: fusto che si torce, rami nudi a forcella, radici nel ghiaccio."""
    mb = MB(); trunk = [(0, 0, -.2), (.10, .02, 1.3), (-.22, .06, 2.6), (-.28, 0, 3.9), (-.62, -.04, 5.6)]; woody(mb, R, trunk, .48, .03, n=16, groove=.24, twist=2.4, frost=.7)
    for P_, r in ((((-.05, .02, 1.9), (.65, -.05, 2.45), (1.05, -.1, 3.25), (1.65, -.12, 3.75)), .23), (((-.24, .04, 3.0), (-.95, .1, 3.45), (-1.2, .15, 4.25), (-1.55, .18, 4.75)), .17), (((-.27, 0, 3.8), (.22, .15, 4.3), (.25, .3, 5.05)), .12),
                  (((.6, -.05, 2.45), (1.35, .15, 2.55), (1.85, .25, 2.95)), .10), (((-.9, .1, 3.45), (-1.5, -.05, 3.5), (-1.85, -.1, 3.9)), .08), (((.02, .02, 1.2), (-.7, -.2, 1.5), (-.95, -.3, 2.05)), .11), (((1.05, -.1, 3.25), (1.0, -.3, 3.8), (1.2, -.4, 4.25)), .08)):
        Q = woody(mb, R, P_, r, .018, n=10, groove=.2, frost=.7)
        for i in range(L3(3, 1, 0)):
            q = Q[R.randrange(len(Q)//3, len(Q))]; d = Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(.2, .7))); woody(mb, R, [q, q+d*.5, q+d+Vector((R.uniform(-.2, .2), 0, .15))], r*.28, .006, n=6, frost=.3)
    roots(mb, R, 0, 0, .50, 9, 1.35, .55); icy_foot(mb, R, 1.15, 5, 1.0, 9)
    return mb, [((-.5, -.5, -.2), (.5, .5, 4.0))]
def floe_rune_posts(R):
    """Pietra d'osso incisa fra due pali aguzzi fasciati: segna un confine. Alta 5 m."""
    mb = MB()
    def stele():
        rings = [(0, .50, .30, 0), (1.2, .46, .27, .03), (3.4, .40, .24, .06), (4.45, .34, .20, .09), (5.05, .03, .03, .20)]; vs, cs, us = [], [], []
        for z, w, d, lean in rings:
            for i, (x, y) in enumerate(((-1, -.7), (-.62, -1), (.62, -1), (1, -.7), (1, .7), (.62, 1), (-.62, 1), (-1, .7))):
                vs.append(Vector((x*w+lean+.03*n3((i, z*2, 1), 1.), y*d+.02*n3((i, z*2, 5), 1.), z-.2 if z == 0 else z+.07*n3((i*1.7, z, 3), 1.)))); cs.append(.82+.24*n3((i*.8, z*1.3, 9), 1.)); us.append(uv(PLASTER, tri_wave(i*.3), tri_wave(z*.3)))
        n = 8; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]+[tuple(range((len(rings)-1)*n, len(rings)*n))]
        with tint(mb, '#C9BC9C'): mb.add(vs, F, us, cs, smooth=False)
    painted(mb, M_BONE, stele)
    for k, z in enumerate((3.55, 3.05, 2.55, 2.05)): rune(mb, (.05+.02*k, -(.245+.008*k)-.025, z), (1, 0, 0), (0, 0, 1), k+1, .40, '#6A5A44')
    for sg, h, lean in ((-1, 3.55, .42), (1, 3.05, .50)):
        foot, top = Vector((sg*.85, .05, -.2)), Vector((sg*(.85+lean+.30), .0, h)); woody(mb, R, [foot, foot.lerp(top, .5)+Vector((sg*R.uniform(-.06, .1), .04, 0)), top], .29, .035, '#A59880', n=12, groove=.14, twist=.8, frost=.5)
        d = (top-foot).normalized()
        for t, k in ((.20, 6), (.68, 5)): fl_lash(mb, foot.lerp(top, t), d, lerp(.29, .035, t**.85)+.035, k, .032)
        if sg > 0:
            a = foot.lerp(top, .68)+Vector((0, -.22, 0))
            for dx in (-.07, .10): cord(mb, [a, a+Vector((dx*.6, -.06, -.55)), a+Vector((dx, -.07, -1.0))], .024, '#4A3424'); fur_charm(mb, R, a+Vector((dx, -.07, -.95)), .3)
    fl_lash(mb, (-1.05, .02, .75), (-.25, 0, 1), .30, 4); fur_charm(mb, R, (-.05, -.42, 2.0), 1.0); cord(mb, [Vector((-.48, -.33, 2.25)), Vector((-.05, -.36, 2.05)), Vector((.48, -.33, 2.25))], .028, '#4A3424')
    icy_foot(mb, R, 1.25, 8, 1.15, 10)
    return mb, [((-.55, -.4, -.2), (.55, .4, 4.6)), ((-1.45, -.3, -.2), (-.6, .4, 2.2)), ((.6, -.3, -.2), (1.45, .4, 2.0))]
def floe_driftwood(R):
    """Tronco sradicato e coricato, lungo 6,4 m: radici in aria a +X, capo schiantato a -X, neve sul dorso."""
    mb = MB(); axis = [(-3.1, -.2, .22), (-1.2, -.05, .48), (.6, .1, .72), (1.5, .15, .95)]; woody(mb, R, axis, .46, .62, '#968974', n=18, groove=.22, twist=.7, frost=.8, tip=False)
    for k in range(L3(16, 8, 3)):
        a = 6.28*(k+R.random())/L3(16, 8, 3); o = Vector((0, math.cos(a), math.sin(a)))*R.uniform(.05, .42); b = Vector((-3.05, -.2, .22))+o; woody(mb, R, [b+Vector((.25, 0, 0)), b+Vector((-R.uniform(.15, .75), o.y*.25, o.z*.2))], R.uniform(.07, .13), .008, '#B7AC96', n=7, twist=0)
    c = Vector((1.45, .15, .95))
    for i in range(L3(13, 10, 6)):
        a = 6.28*(i+R.uniform(-.2, .2))/L3(13, 10, 6); d = Vector((R.uniform(.35, 1.0), math.cos(a), math.sin(a))).normalized(); L = R.uniform(1.0, 2.1); j = lambda: Vector((R.uniform(-.2, .2), R.uniform(-.25, .25), R.uniform(-.2, .25)))
        P_ = [c-d*.25, c+d*L*.4+j()*.5, c+d*L*.72+j(), c+d*L+j()+Vector((.2, 0, .2))]
        for p in P_: p.z = max(-.05, p.z)
        Q = woody(mb, R, P_, R.uniform(.17, .27), .012, '#8A7C66', n=9, groove=.22, frost=.5)
        if C.lod == 0:
            for _ in range(2): q = Q[R.randrange(len(Q)//3, len(Q))]; woody(mb, R, [q, q+j()*1.2+d*.2, q+j()*2.2+d*.35], .045, .004, n=6)
    for x in (-2.1, -.4): woody(mb, R, [(x, .1, .7), (x-.2, .55, 1.15), (x-.45, .7, 1.45)], .13, .02, n=8, frost=.5)
    icy_foot(mb, R, 1.0, 4, .6, 6, -1.6, -.1); icy_foot(mb, R, 1.2, 4, .7, 6, 1.6, .15)
    return mb, [((-3.1, -.6, -.2), (1.6, .65, 1.15))]
def stump(kind):
    def go(R):
        """Ceppo segato alto 1,3 m, radici larghe 3 m: a = taglio chiaro con gli anelli, b = cima coperta di muschio gelato."""
        mb = MB(); a_ = kind == 'a'; n = L3(36, 20, 10); H = 1.3 if a_ else 1.15
        K = [1+.10*n3((math.cos(6.28*i/n)*2.2, math.sin(6.28*i/n)*2.2, 4 if a_ else 8), 1.) for i in range(n)]
        rings = [(-.15, .98), (.12, .80), (.40, .66), (H*.7, .60), (H, .62)]; vs, cs, us = [], [], []
        for z, r in rings:
            for i in range(n):
                g = 6.28*i/n; q = r*K[i]*(1+.11*(1-.85*max(0., min(1., z/H))**2 if a_ else 1)*(1 if i % 3 == 0 else -.45))*(1+.18*max(0, .5-z)*math.sin(g*7)); vs.append(Vector((math.cos(g)*q, math.sin(g)*q, z+(.05*n3((i*.7, 3, 1), 1.) if z == H else 0)))); cs.append((.62 if i % 3 else 1.08)*(.9+.2*n3((i*.4, z*2, 7), 1.))); us.append(uv(CLEAN, tri_wave(z/1.6+i*.07), tri_wave(i*.25)))
        def bark():
            with tint(mb, DEAD): mb.add(vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rings)-1) for i in range(n)], us, cs, smooth=False)
        painted(mb, M_WOOD, bark)
        top = vs[-n:]; mid = Vector((0, 0, H+.02)); m = L3(14, 7, 3); tv, tc = [mid], [.62]
        for j in range(1, m+1):
            for i in range(n): tv.append(mid.lerp(top[i], (j/m)*(.985+.015*n3((i, j, 2), 1.)))+Vector((0, 0, .012*(j % 2)))); tc.append((1.14 if j % 2 else .74) if j < m else .9)
        F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)]
        with tint(mb, '#C4AA82' if a_ else '#7E6E56'): mb.add(tv, F, [uv(PLASTER, .5, .5)]*len(tv), tc, smooth=False)
        if a_:   # una sola spaccatura di stagionatura dal midollo, e un velo di neve a mezzaluna
            if C.lod < 2: cord(mb, [mid+Vector((0, 0, .020)), mid.lerp(top[3], .45)+Vector((.03, -.02, .020)), mid.lerp(top[3], .8)+Vector((0, 0, .014))], .007, '#5A4A38')
            snow_heap(mb, R, -.20, .22, .30, .17, .07, -40, H+.02)
        else:
            for i in range(L3(11, 7, 4)): a = 2.4*i; q = .50*math.sqrt(i/L3(11, 7, 4)); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, H+.02), .17, '#6E9474', .5, .05)
            for i in range(0, n, 2): moss(mb, R, top[i]+Vector((0, 0, -.02)), .09, '#7BA383', .5, .12)
        roots(mb, R, 0, 0, .62, 8, 1.05, .50, DEAD); icy_foot(mb, R, 1.35, 5 if a_ else 7, .5, 9)
        return mb, [((-.65, -.65, -.2), (.65, .65, H))]
    return go
def needles(mb, R, q, d, k=16, s=1.):
    """Ciuffo di foglie fredde in cima a un rametto, con qualche granello di gelo."""
    for _ in range(L3(k, k//2, 3)):
        v = (d+Vector((R.gauss(0, .7), R.gauss(0, .7), R.gauss(.25, .5)))).normalized(); lam(mb, q+v*R.uniform(0, .10)*s, v, R.uniform(.10, .19)*s*L3(1, 1.3, 2.), R.uniform(.022, .036)*s*L3(1, 1.4, 2.4), hx(R.choice((LEAF_F, '#5F9C74', '#3F7458', '#86BC98'))), R.uniform(.8, 1.2))
    if C.lod == 0 and R.random() < .3: snow_heap(mb, R, q.x, q.y, .08*s, .07*s, .04*s, R.uniform(0, 180), q.z+.03)
def krummholz(kind):
    def go(R):
        """Arbusto contorto dal vento: a = nido di rami intrecciati di 3,2 m, b = tronco strisciante di 4,6 m con le fronde tutte a valle (+X)."""
        mb = MB(); a_ = kind == 'a'
        if a_:
            for i in range(L3(34, 18, 9)):
                a = R.uniform(0, 6.28); r = R.uniform(.5, 1.45); h = R.uniform(.25, 1.05)*(1.2-r*.4); sw = R.uniform(.8, 1.9)
                P_ = [(math.cos(a)*r*.15, math.sin(a)*r*.15, -.05)]+[(math.cos(a+sw*t)*r*(.3+.7*t)+R.uniform(-.1, .1), math.sin(a+sw*t)*r*(.3+.7*t)+R.uniform(-.1, .1), max(.04, h*math.sin(math.pi*t*.8)+R.uniform(-.06, .1))) for t in (.35, .7, 1.)]
                Q = woody(mb, R, P_, R.uniform(.07, .13), .008, R.choice((DEAD, DEAD_D, '#7A6852')), n=7, frost=.15)
                if Q[-1].z > .22 or i % 3 == 0: needles(mb, R, Q[-1], (Q[-1]-Q[-3]).normalized(), 18, 1.)
                if i % 4 == 0: needles(mb, R, Q[len(Q)*2//3]+Vector((0, 0, .08)), Vector((0, 0, 1)), 12, .9)
            icy_foot(mb, R, 1.35, 3, .28, 8)
        else:
            spine = [(-2.2, 0, -.05), (-1.3, .05, .55), (-.2, -.1, .62), (.9, .08, .95), (1.9, -.05, .72)]; Q = woody(mb, R, spine, .30, .03, n=12, groove=.25, twist=2.2, frost=.4)
            roots(mb, R, -2.15, 0, .28, 6, .8, .28, DEAD_D, 1.3, 3.7)
            for i in range(L3(14, 10, 6)):
                q = Q[int(lerp(.12, .95, i/L3(14, 10, 6))*(len(Q)-1))]; sg = 1 if i % 2 else -1; L = R.uniform(.45, 1.0)
                P_ = [q, q+Vector((L*.45, sg*L*.35, L*R.uniform(.1, .5))), q+Vector((L*1.0, sg*L*R.uniform(.3, .7), L*R.uniform(-.1, .45)))]
                for p in P_: p.z = max(.05, p.z)
                S_ = woody(mb, R, P_, .08, .006, n=7, frost=.2); needles(mb, R, S_[-1], Vector((1, sg*.3, .2)).normalized(), 18); needles(mb, R, S_[len(S_)//2]+Vector((0, 0, .06)), Vector((.5, 0, 1)).normalized(), 9, .8)
            for x in (-.9, .5): woody(mb, R, [(x, 0, .6), (x+.1, .1, .25), (x+.35, .3, -.08)], .10, .02, DEAD_D, n=7)
            icy_foot(mb, R, .8, 3, .35, 7, -1.6, 0); icy_foot(mb, R, .9, 3, .30, 6, .9, 0)
        blade(mb, R, (0, .2, -.14), .03, .01, 0, 0, 1, 1.); return mb, ([((-.7, -.7, -.2), (.7, .7, .5))] if a_ else [((-2.1, -.3, -.2), (1.4, .3, .8))])
    return go
FLOE_WOOD = {n_: no_skirt(f_) for n_, f_ in (("floe_tusk_arch", floe_tusk_arch), ("floe_dead_tree", floe_dead_tree), ("floe_rune_posts", floe_rune_posts), ("floe_driftwood", floe_driftwood),
                                                  ("floe_stump_a", stump('a')), ("floe_stump_b", stump('b')), ("floe_krummholz_a", krummholz('a')), ("floe_krummholz_b", krummholz('b')))}
