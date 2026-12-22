# ---------- tavola 5: strutture che completano il villaggio (stalle, birraio, torre campanaria, falegname, granaio, casa del ricordo, pollaio, porta)
def gate_leaf(R, sg, W, H, col='#8A6A4C', ang=37):
    """Anta di portone: origine sul cardine, si stende verso il centro. Assi, traverse, saetta e bandelle di ferro."""
    lf = MB(); n = 6
    with tint(lf, col):
        for i in range(n): plank(lf, R, (W*(i+.5)/n, -.03, H/2+.04), (W/n-.014, .06, H), long=2)
        for z in (.18*H, .82*H): plank(lf, R, (W/2, -.08, z), (W*.97, .05, .16)); plank(lf, R, (W/2, .03, z), (W*.97, .05, .16))
        plank(lf, R, (W/2, -.08, H/2), (math.hypot(W, H*.55), .045, .13), Matrix.Rotation(-math.atan2(H*.55, W), 4, 'Y'))
    for z in (.18*H, .82*H): log_iron(lf, R, (.02, -.12, z), (W*.62, -.12, z))
    with put(lf, W*.88, -.11, H*.5, 0, 90): lathe(lf, [(.05, 0, .8), (.07, .012, 1.2), (.05, .024, .8)], IRON, n=8)
    blade(lf, R, (W/2, 0, .3), .04, .01, .1, 0, 0); return lf
def gate_pair(mb, R, W, H, col='#8A6A4C'):
    """Due ante sul piano y = 0, luce W; da lontano fanno parte del corpo."""
    for sg in (-1, 1):
        if C.lod == 0:
            q = mb.M @ Vector((sg*W/2, 0, 0)); X_ = mb.M.to_3x3() @ Vector((1, 0, 0)); a = math.degrees(math.atan2(X_.y, X_.x)); DOORS.append((gate_leaf(R, sg, W/2-.02, H, col), tuple(round(k, 3) for k in q), round(a+(0 if sg < 0 else 180), 1), round(W/2, 2), H, -70 if sg < 0 else 70))
        else:
            with tint(mb, col): [plank(mb, R, (sg*W/4*(.5+k), -.03, H/2), (W/4-.02, .06, H), long=2) for k in (0, 1)]
def boards(mb, R, pts, L=2.4, col='#E0B878'):
    """Assi appoggiate al muro: pts = (x, y al piede, lunghezza relativa)."""
    with tint(mb, col):
        for x, y, k in pts: plank(mb, R, (x, y+.28*k, L*k/2*.97), (.24, .05, L*k), Matrix.Rotation(-.22, 4, 'X'), long=2)
def stables(R):
    mb = MB(); x0, x1, y0, y1, H = -5.3, 2.4, -1.6, 2.0, 2.45; och, sh, gr = '#E2C48A', '#A8957C', '#6F8F5A'; W = (x1-x0)/4
    for q, (x, y, rz, w) in enumerate(face_sides(x0, x1, y0, y1)):
        if q == 0: continue
        with put(mb, x, y, 0, rz):
            with tint(mb, och): plaster_wall(mb, R, w, H-.05, 0)
            with tint(mb, HONEY): stone_field(mb, R, 0, w, -.4, .75, .10, row=(.24, .34), wd=(.35, .75), top_jag=.16)
            with tint(mb, OAK): [beam(mb, R, (a, 0), (a, H), .2, .17) for a in (.1, w/2, w-.1)]; beam(mb, R, (0, H-.1), (w, H-.1), .19, .17)
    for i in range(4):                                                                            # quattro box con mezza porta
        c = x0+W*(i+.5)
        with put(mb, c, y0, 0):
            for sg in (-1, 1):
                a = min(sg*.62, sg*W/2); wd = W/2-.62
                with tint(mb, och), put(mb, a, 0, 0): plaster_wall(mb, R, wd, H, 0)
                with tint(mb, HONEY): stone_field(mb, R, a, a+wd, -.4, .70, .10, row=(.24, .34), wd=(.22, .5), top_jag=.14)
                with tint(mb, OAK): log(mb, R, (sg*.64, -.05, -.05), (sg*.64, -.05, H), .10, wob=.08, ends=(0, 0))
            depth_room(mb, R, .90, H-.02, 1.75, 'stall', .10)
            with tint(mb, och): [quad(mb, p if sg > 0 else p[::-1], PLASTER, .55) for sg in (-1, 1) for p in [[(sg*.62, .0, 0), (sg*.62, .0, H), (sg*.62, .12, H), (sg*.62, .12, 0)]]]
            with tint(mb, OAK): log(mb, R, (-.75, -.06, 2.12), (.75, -.06, 2.12), .10, wob=.08)
            with tint(mb, gr):
                for k in range(5): plank(mb, R, (-.5+.25*k, -.05, .63), (.235, .06, 1.18), long=2)
                for z in (.28, 1.02): plank(mb, R, (0, -.10, z), (1.18, .04, .13))
                plank(mb, R, (0, -.09, 1.26), (1.26, .12, .07))
            for z in (.28, 1.02): log_iron(mb, R, (-.6, -.13, z), (.05, -.13, z))
            for _ in range(L3(60, 20, 7)): blade(mb, R, (R.uniform(-.55, .55), R.uniform(.06, .24), 1.12+R.uniform(0, .1)), R.uniform(.14, .34), L3(.03, .06, .11), R.uniform(.4, 1.2), R.uniform(0, 6.28), 1, .9)
    with tint(mb, OAK): log(mb, R, (x0-.1, y0-.04, H+.03), (x1+.1, y0-.04, H+.03), .13, wob=.07)
    ym, zm = .35, 3.62                                                                            # falda davanti, lucernario col fienile, falda dietro
    roof_face(mb, R, lambda u, v: Vector((lerp(x0-.45, x1+.1, u), lerp(y0-.75, ym, v), lerp(2.32, zm-.08, v)-.10*math.sin(math.pi*u))), 'shingle', sh, su=.42, sv=.40, T=.10)
    with put(mb, x0, ym-.06, 0):
        L = x1-x0
        with tint(mb, och):
            for a, b in ((0, L/2-.85), (L/2+.85, L)):
                with put(mb, a, 0, 0): plaster_wall(mb, R, b-a, .95, zm-.15, foot=.9)
        with tint(mb, OAK): [beam(mb, R, (a, zm-.15), (a, zm+.78), .15, .15) for a in (.08, L/4, L/2-.85, L/2+.85, L*.75, L-.08)]; beam(mb, R, (0, zm+.74), (L, zm+.74), .17, .18)
        with tint(mb, '#241C18'): quad(mb, [(L/2-.85, .25, zm-.2), (L/2+.85, .25, zm-.2), (L/2+.85, .25, zm+.75), (L/2-.85, .25, zm+.75)], PLASTER, .5)
        for _ in range(L3(520, 150, 40)): a = R.gauss(0, .42); blade(mb, R, (L/2+a, -.10-abs(R.gauss(0, .32)), zm-.12+R.uniform(-.22, .40)*(1-abs(a)*.8)), R.uniform(.18, .42), L3(.028, .055, .12), R.uniform(.5, 1.3), R.uniform(3.4, 6.0), 1, .95)
        with tint(mb, '#D8B35A'), put(mb, L/2, -.18, zm-.28): lathe(mb, [(.72, 0, .7), (.66, .22, .9), (.36, .48, 1), (0, .58, 1)], PLASTER, n=L3(12, 8, 6), wob=.10)
        with tint(mb, OAK): log(mb, R, (L/2, .3, zm+.92), (L/2, -2.0, zm+1.12), .10, wob=.06); log(mb, R, (L/2, .05, zm+.35), (L/2, -1.0, zm+1.0), .07, wob=.06)
        with tint(mb, '#C9B48A'): log(mb, R, (L/2, -1.88, zm+1.08), (L/2+.03, -1.88, zm-1.25), .022, .022, wob=.05, seg=2)
        log_iron(mb, R, (L/2+.03, -1.88, zm-1.25), (L/2+.03, -1.88, zm-1.45))
    roof_face(mb, R, lambda u, v: Vector((lerp(x0-.45, x1+.25, u), lerp(y1+.6, ym-.45, v), lerp(2.45, zm+1.02, v)-.10*math.sin(math.pi*u))), 'shingle', sh, su=.42, sv=.40, T=.10)
    for x, rz in ((x0, -90), (x1, 90)):
        with put(mb, x, 0, 0, rz), tint(mb, och):
            s = -1 if rz < 0 else 1; p = [(s*y1, 0, 2.3), (s*y1, 0, 2.72), (s*(ym-.06), 0, zm+.85), (s*(ym-.06), 0, zm-.12), (s*y0, 0, 2.45), (s*y0, 0, 2.3)]; mb.add(p if s < 0 else p[::-1], [(0, 1, 2, 3), (0, 3, 4, 5)] if s < 0 else [(5, 4, 3, 2), (5, 2, 1, 0)], [uv(PLASTER, .3+.1*a[0], a[2]/5) for a in (p if s < 0 else p[::-1])], [.92]*6, smooth=False)
    # tettoia del maniscalco
    a0, a1 = x1, 5.35
    with tint(mb, OAK):
        for x, y in ((a1, -1.9), (a1, 1.6), (a0+.35, -1.9)): log(mb, R, (x, y, -.4), (x, y, 2.05), .14, .12, wob=.12, seg=4); [corbel(mb, R, (x, y, 1.45), (x+dx*.55, y+dy*.55, 2.02), .065) for dx, dy in (((-1, 0), (0, 1)) if y < 0 and x == a1 else ((1, 0),) if x < a1 else ((0, -1),))]
        log(mb, R, (a0-.1, -1.9, 2.10), (a1+.2, -1.9, 2.10), .12, wob=.08); log(mb, R, (a1, -2.1, 2.12), (a1, 1.8, 2.12), .12, wob=.08); log(mb, R, (a0+.2, 1.6, 2.10), (a1+.2, 1.6, 2.10), .11, wob=.08); log(mb, R, (a0+.1, -.7, 2.0), (a1, -.7, 2.0), .07, wob=.08)
    for f in (lambda u, v: Vector((lerp(a0-.05, lerp(a1+.55, a0+.6, v), u), lerp(-2.4, -.15, v), 2.10+1.05*v)), lambda u, v: Vector((lerp(a0-.05, lerp(a1+.55, a0+.6, v), u), lerp(2.1, -.15, v), 2.10+1.05*v)), lambda u, v: Vector((lerp(a1+.55, a0+.6, v), lerp(lerp(-2.4, -.15, v), lerp(2.1, -.15, v), u), 2.10+1.05*v))): roof_face(mb, R, f, 'shingle', sh, su=.40, sv=.38, T=.08)
    for sg, y in ((-1, -2.4), (1, 2.1)): log(mb, R, (a1+.55, y, 2.20), (a0+.6, -.15, 3.22), .075, wob=.08)
    for i in range(5):                                                                            # ferri di cavallo appesi
        with put(mb, a0+.75+.42*i, -.80, 1.78), tint(mb, '#5E6068'): H_ = [(.12*math.sin(math.radians(p)), 0, .14*math.cos(math.radians(p))) for p in range(-145, 146, L3(29, 58, 145))]; [log(mb, R, p, q, .022, .022, wob=.05, seg=1, ends=(0, 0)) for p, q in zip(H_, H_[1:])]
    with put(mb, 4.1, -1.15, 0): anvil(mb, R)
    with put(mb, 4.75, -2.55, 0, 6): trough_stone(mb, R, 1.5, .62, .50)
    with put(mb, 3.6, 1.0, 0): table(mb, R, 1.5, .6, .8); heap(mb, R, 0, 0, .84, .9, .3, '#5A5450', 5, .07)
    merge(mb, bench(R), 2.95, .35, 0, 90, .75); lantern(mb, R, x1+.12, -2.02, 1.95)
    with put(mb, -4.9, -2.35, 0): haypile(mb, R, .75, .42)
    with put(mb, -.45, -2.2, 0): haypile(mb, R, .5, .25)
    with put(mb, -3.3, -2.35, 0): barrel(mb, R, .30, .62, '#6E9AAF')
    return mb, [((x0, y0, -.4), (x1, y1, 4.3)), ((a1-.15, -2.05, -.3), (a1+.15, -1.75, 2.1)), ((a1-.15, 1.45, -.3), (a1+.15, 1.75, 2.1)), ((a0+.2, -2.05, -.3), (a0+.5, -1.75, 2.1)), ((3.85, -1.4, 0), (4.35, -.9, .9)), ((4.0, -2.9, 0), (5.5, -2.2, .5)), ((2.85, .7, 0), (4.35, 1.3, .84))]
def anvil(mb, R):
    log(mb, R, (0, 0, -.05), (0, 0, .50), .27, .25, wob=.08)
    with tint(mb, '#5E6068'): [plank(mb, R, c, s_, bev=.02) for c, s_ in (((0, 0, .56), (.34, .22, .12)), ((0, 0, .67), (.18, .15, .14)), ((.04, 0, .79), (.56, .19, .12)), ((-.32, 0, .80), (.22, .11, .08)))]
def trough_stone(mb, R, L, D, h):
    """Vasca scavata in un solo blocco: quattro sponde spesse e fondo."""
    global WOODS
    with tint(mb, '#B4A998'):
        nw = WOODS; WOODS = [STONES[2]]
        for sy in (-1, 1): plank(mb, R, (0, sy*(D/2-.06), h/2-.05), (L, .12, h+.10), bev=.03)
        for sx in (-1, 1): plank(mb, R, (sx*(L/2-.06), 0, h/2-.06), (.12, D-.20, h+.07), bev=.03)
        WOODS = nw
    with tint(mb, '#7FA9B5'): quad(mb, [(-L/2+.08, -D/2+.08, h-.07), (L/2-.08, -D/2+.08, h-.07), (L/2-.08, D/2-.08, h-.07), (-L/2+.08, D/2-.08, h-.07)], PLASTER, .9)
def table(mb, R, L, D, h, col='#A07C54'):
    with tint(mb, col):
        for k in range(3): plank(mb, R, (0, D*(k-1)/3, h), (L, D/3-.01, .07))
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*(L/2-.12), sy*(D/2-.08), -.05), (sx*(L/2-.16), sy*(D/2-.10), h), .05, wob=.1, seg=2)
            log(mb, R, (sx*(L/2-.13), -D/2+.08, h*.35), (sx*(L/2-.13), D/2-.08, h*.35), .03, wob=.1, seg=1)
def haypile(mb, R, r, h):
    with tint(mb, '#D8B35A'): lathe(mb, [(r, -.05, .6), (r*.82, h*.45, .85), (r*.45, h*.85, 1), (0, h, 1)], PLASTER, n=L3(12, 8, 6), wob=.14)
    for _ in range(L3(int(420*r), int(110*r), int(26*r))): a = R.uniform(0, 6.28); q = r*math.sqrt(R.random())*1.1; blade(mb, R, (math.cos(a)*q, math.sin(a)*q, max(0, h*(1-(q/r)**2))-.04), R.uniform(.12, .30), L3(.026, .05, .11), R.uniform(.6, 1.4), a+R.uniform(-.8, .8), 1, .95)
def cooperage(R):
    """Birraio e bottaio: volta a botte di doghe color rame, camino di mattoni con cappa."""
    mb = MB(); X, Y, H, RH = 3.0, 3.5, 1.65, 2.75; plum, cop = '#9A4F4A', '#B4713F'; top = lambda x: H+RH*math.sqrt(max(0, 1-(x/X)**2))
    for x, y, rz, w in ((X, -Y, 90, 2*Y), (-X, Y, -90, 2*Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, plum): plaster_wall(mb, R, w, H+.25, 0)
            with tint(mb, HONEY): stone_field(mb, R, 0, w, -.4, .75, .10, row=(.24, .36), wd=(.35, .75), top_jag=.2)
            with tint(mb, OAK): [beam(mb, R, (a, 0), (a, H+.1), .2, .18) for a in (.12, w*.33, w*.67, w-.12)]; beam(mb, R, (0, H+.08), (w, H+.08), .22, .22)
            for a in (w*.5, w*.17): 
                with put(mb, a, -.05, .85): win(mb, R, .55, .55, frame='#7A5A40', lit=a == w*.5)
    N = L3(24, 16, 10)
    for y, rz in ((-Y, 0), (Y, 180)):
        with put(mb, 0, y, 0, rz):
            pts = [(-X+2*X*i/N, 0, top(-X+2*X*i/N)) for i in range(N+1)]
            with tint(mb, plum): [mb.add([(a[0], 0, 0), (b[0], 0, 0), b, a], [(0, 1, 2, 3)], [uv(PLASTER, tri_wave((q[0]+X)/3), q[2]/4.6) for q in ((a[0], 0, 0), (b[0], 0, 0), b, a)], [.72, .72, 1., 1.], smooth=False) for a, b in zip(pts, pts[1:])]
            with tint(mb, HONEY): stone_field(mb, R, -X, X, -.4, .72, .10, row=(.24, .36), wd=(.35, .75), top_jag=.2, hole=(-1.35, 1.35, -1, 3) if y < 0 else None)
            with tint(mb, OAK):
                k = L3(12, 9, 6); arc = [(-(X+.02)*math.cos(math.pi*i/k), H+(RH+.02)*math.sin(math.pi*i/k)) for i in range(k+1)]
                for a, b in zip(arc, arc[1:]): beam(mb, R, a, b, .24, .26)
                for sg in (-1, 1): beam(mb, R, (sg*(X-.1), 0), (sg*(X-.1), H+.1), .22, .2)
    # portone ad arco
    with put(mb, 0, -Y-.03, 0):
        r, zs = 1.12, 1.35; n = L3(9, 8, 5)
        f0 = len(mb.f); arch_ = [(-r, .0), (r, .0)]+[(r*math.cos(math.pi*i/12), zs+r*math.sin(math.pi*i/12)) for i in range(13)]
        if C.lod:
            with tint(mb, '#2A201B'): mb.add([(x, 0, z) for x, z in arch_], [tuple(range(15))], [uv(PLASTER, .5, .5)]*15, [.5]*15, smooth=False)
        else:
            with tint(mb, '#A3937C'): tube(mb, arch_, (-.01, .30), (.8, .5))
            depth_room(mb, R, 1.75, 2.62, 3.0, 'casks', .29); hole(mb, arch_, 3., f0, ())
        with tint(mb, OAK):
            ar = [(r+.10, 0)]+[((r+.10)*math.cos(math.pi*i/n), zs+(r+.10)*math.sin(math.pi*i/n)) for i in range(n+1)]+[(-r-.10, 0)]
            for a, b in zip(ar, ar[1:]): beam(mb, R, a, b, .22, .24)
        for sg in (-1, 1):
            lf = MB() if C.lod == 0 else mb; base = Vector((0, 0, 0)) if C.lod == 0 else Vector((sg*r, 0, 0)); s = -sg
            def go(m):
                n_ = L3(7, 5, 4)
                for i in range(n_):
                    x = (i+.5)*r/n_; h = zs+math.sqrt(max(0, r*r-(r-x)**2)); plank(m, R, base+Vector((s*x, -.06, h/2)), (r/n_-.012, .07, h), long=2)
                for z in (.45, 1.35): plank(m, R, base+Vector((s*r/2, -.11, z)), (r*.95, .05, .14)); log_iron(m, R, base+Vector((s*.05, -.15, z)), base+Vector((s*r*.7, -.15, z)))
            if C.lod == 0: 
                with tint(lf, '#8E6A46'): go(lf)
                blade(lf, R, (s*.5, 0, .3), .04, .01, .1, 0, 0); q = mb.M @ Vector((sg*r, 0, 0)); DOORS.append((lf, tuple(round(k, 3) for k in q), 0., round(r, 2), 2.4, -70 if sg < 0 else 70))
            else:
                with tint(mb, '#8E6A46'): go(mb)
    # tetto: doghe larghe color rame, quattro cerchiature
    for sg in (-1, 1): roof_face(mb, R, (lambda sg: lambda u, v: (lambda a: Vector((sg*(X+.22)*math.cos(a), lerp(-Y-.45, Y+.45, u), H+.06+(RH+.16)*math.sin(a))))(math.pi/2*v))(sg), 'shingle', cop, su=1.35, sv=.36, T=.10)
    with tint(mb, '#7A4E30'):
        for y in (-Y-.42, -Y*.33, Y*.33, Y+.42):
            k = L3(14, 10, 6); arc = [Vector((-(X+.30)*math.cos(math.pi*i/k), y, H+.10+(RH+.24)*math.sin(math.pi*i/k))) for i in range(k+1)]; [log(mb, R, a, b, .085, .085, wob=.05, seg=1, ends=(0, 0)) for a, b in zip(arc, arc[1:])]
    # camino a gradoni con cappe di rame
    with put(mb, 2.05, -Y-.42, 0):
        def brick(hx_, z0, z1):
            with tint(mb, '#B4604A'):
                for x, y, rz, w in face_sides(-hx_, hx_, -hx_, hx_):
                    with put(mb, x, y, 0, rz): quad(mb, [(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)], PLASTER, (.5, .4, .36)); stone_field(mb, R, 0, w, z0, z1, .022, row=(.12, .14), wd=(.26, .36))
        with tint(mb, HONEY): merge_block(mb, R, .72, -.4, 1.0)
        brick(.62, 1.0, 2.35); brick(.42, 2.9, 5.35)
        with tint(mb, '#BC6432'):
            for z, a, b, h in ((2.30, .98, .42, .85), (5.30, .82, .30, .62)): lathe(mb, [(a*1.02, z-.06, .7), (a, z, 1.), (lerp(a, b, .62), z+h*.38, .95), (b, z+h, 1.)], PLASTER, n=L3(14, 10, 7), wob=.02)
            lathe(mb, [(.30, 5.90, .9), (.30, 6.08, .8)], PLASTER, n=L3(12, 8, 6)); lathe(mb, [(.56, 6.16, .7), (.54, 6.22, 1.), (.30, 6.42, 1.), (0, 6.52, 1.)], PLASTER, n=L3(12, 8, 6))
        for a in range(4): log_iron(mb, R, (.24*math.cos(a*1.57), .24*math.sin(a*1.57), 6.05), (.26*math.cos(a*1.57), .26*math.sin(a*1.57), 6.20))
    lantern(mb, R, 1.35, -Y-.28, 2.35)
    for x, y, s_ in ((-3.75, -2.35, .62), (-3.85, -.95, .64), (-3.80, .50, .60)):                 # tini giganti
        with put(mb, x, y, 0): barrel(mb, R, s_, 1.45, '#D9B25F')
    def lying(x, y, z, r=.27, L=.78):
        with put(mb, x, y+L/2, z, 0, 90):
            barrel(mb, R, r, L)
            with tint(mb, '#A9774A'): lathe(mb, [(r*.76, L*.93, .8), (0, L*.93, .95)], WOODS[0], n=L3(12, 8, 6))
    for i in range(4): lying(3.35+.56*i, -3.0, .27)
    for i in range(3): lying(3.63+.56*i, -3.0, .75)
    for i in range(2): lying(3.91+.56*i, -3.0, 1.23)
    for x, y, r_, rz, ln in ((-1.85, -4.05, .46, 14, -18), (-2.05, -4.15, .40, 30, -22), (3.05, -4.05, .36, -15, -20)):
        with put(mb, x, y, r_, rz, ln): k = L3(16, 11, 7); [log_iron(mb, R, (r_*math.cos(2*math.pi*i/k), 0, r_*math.sin(2*math.pi*i/k)), (r_*math.cos(2*math.pi*(i+1)/k), 0, r_*math.sin(2*math.pi*(i+1)/k))) for i in range(k)]
    with put(mb, -1.35, -4.75, 0, 10): crate(mb, R, .62, .46)
    with put(mb, -1.35, -4.75, .30): barrel(mb, R, .19, .42)
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, 3.4)), ((-2.0, -Y, 3.4), (2.0, Y, 4.4)), ((1.35, -Y-1.15, -.4), (2.8, -Y, 5.4)), ((-4.5, -3.0, -.1), (-3.1, 1.15, 1.45)), ((3.1, -3.4, 0), (5.3, -2.6, 1.4))]
def merge_block(mb, R, a, z0, z1):
    for x, y, rz, w in face_sides(-a, a, -a, a):
        with put(mb, x, y, 0, rz): stone_wall(mb, R, w, z1, z0=z0, d=.08, row=(.24, .34), wd=(.32, .6))
def bell_tower(R):
    """Torre campanaria d'allarme: tamburo di pietra, corpo di assi svasato, cella aperta, scala che gira su due lati."""
    mb = MB(); r, H1, z2, zb, zt = 1.78, 4.15, 6.35, 6.50, 8.75; a0, a1 = 1.42, 1.95; teal = '#3F8078'
    with tint(mb, '#CDBB98'): drum(mb, R, r, -.4, H1, r*.95)
    sk = [(247, 293, -1, 2.25)]
    with tint(mb, HONEY): drum_stones(mb, R, r*1.01, -.45, H1-.05, .10, row=(.26, .38), wd=(.34, .72), skip=sk, r1=r*.96)
    with on_drum(mb, r+.05, 270): door(mb, R, 1.0, 2.0, col='#5A4636')
    for a, z in ((215, 2.9), (330, 2.5)):
        with on_drum(mb, r+.06, a, z): grate(mb, R, .20, .62)
    pt = lambda k, z: (lambda t: (lerp(a0, a1, t)))(max(0, min(1, (z-H1)/(z2-H1)))**.8)
    for q, (x, y, rz, w) in enumerate(face_sides(-1, 1, -1, 1)):                                  # assi svasate
        n = L3(12, 8, 5); m = L3(4, 3, 2)
        with put(mb, 0, 0, 0, (0, 90, 180, 270)[q]), tint(mb, teal):
            for i in range(n):
                e = R.uniform(.86, 1.)
                for j in range(m):
                    za, zb_ = lerp(H1-.05, z2, j/m), lerp(H1-.05, z2, (j+1)/m); A, B_ = pt(0, za), pt(0, zb_); u0, u1 = -1+2*(i+.03)/n, -1+2*(i+.97)/n
                    mb.add([(u0*A, -A, za), (u1*A, -A, za), (u1*B_, -B_, zb_), (u0*B_, -B_, zb_)], [(0, 1, 2, 3)], [uv(W_PAINT[(i+q) % 4], .2*j+u, v) for u, v in ((0, .1), (0, .9), (.2, .9), (.2, .1))], [e*(.75 if j == 0 else 1), e*(.75 if j == 0 else 1), e, e], smooth=False)
            quad(mb, [(-a0*.99, -a0*.985, H1-.05), (a0*.99, -a0*.985, H1-.05), (a1*.985, -a1*.98, z2), (-a1*.985, -a1*.98, z2)], PLASTER, .25)
    with tint(mb, OAK):
        for sx in (-1, 1):
            for sy in (-1, 1):
                zz = [H1-.35, H1+.75, H1+1.5, z2]; p = [Vector((sx*pt(0, z), sy*pt(0, z), z)) for z in zz]; [log(mb, R, u, v, .13, .13, wob=.06, seg=1, ends=(i == 0, 0)) for i, (u, v) in enumerate(zip(p, p[1:]))]
                log(mb, R, (sx*a1, sy*a1, z2-.1), (sx*a1, sy*a1, zt), .14, .13, wob=.08, seg=3); plank(mb, R, (sx*a1, sy*a1, zb+.05), (.38, .38, .16), bev=.03); plank(mb, R, (sx*a1, sy*a1, z2-.62), (.36, .36, .12), bev=.03)
                corbel(mb, R, (sx*a1, sy*a1, zt-.75), (sx*(a1-.62), sy*a1, zt-.08), .075); corbel(mb, R, (sx*a1, sy*a1, zt-.75), (sx*a1, sy*(a1-.62), zt-.08), .075)
        for rz in (0, 90, 180, 270):
            with put(mb, 0, 0, 0, rz):
                for z, t in ((H1-.02, .12), (z2+.02, .13), (zt-.02, .13)): e = a0+.08 if z < 5 else a1; log(mb, R, (-e-.12, -e, z), (e+.12, -e, z), t, t, wob=.06)
                log(mb, R, (-a1, -a1, zb+.80), (a1, -a1, zb+.80), .06, wob=.08); [log(mb, R, (x, -a1, zb), (x, -a1, zb+.8), .04, wob=.1, seg=1) for x in (-1.2, -.6, 0, .6, 1.2)]
        deck(mb, R, -a1, a1, -a1, a1, zb-.02); log(mb, R, (-a1, 0, zt-.05), (a1, 0, zt-.05), .12, wob=.06)
    with tint(mb, '#D08A34'):
        with put(mb, 0, 0, zt-1.35): lathe(mb, [(.60, 0, .7), (.58, .06, 1.), (.44, .30, 1.), (.36, .72, 1.), (.26, .95, 1.), (0, 1.05, 1.)], PLASTER, n=L3(18, 12, 8)); lathe(mb, [(.56, .02, .5), (.34, .5, .35), (0, .8, .3)], PLASTER, n=L3(14, 9, 6))
    log_iron(mb, R, (0, 0, zt-1.0), (0, 0, zt-1.42)); log_iron(mb, R, (0, 0, zt-.35), (0, 0, zt-.05)); boulder(mb, R, (0, 0, zt-1.52), (.16, .16, .16), .02)
    with tint(mb, '#C9B48A'): log(mb, R, (.62, -a1-.12, zt-.3), (.66, -a1-.16, 4.3), .025, .025, wob=.04, seg=3)
    with tint(mb, '#B5533A'): log(mb, R, (.66, -a1-.16, 4.42), (.66, -a1-.16, 4.05), .055, .03, wob=.05, seg=1)
    E, RH = a1+.62, 2.75
    for rz in (0, 90, 180, 270):
        with put(mb, 0, 0, 0, rz):
            roof_face(mb, R, hip_f(E, E, zt-.05, RH, top=.03, flare=.42), 'slate', '#4F77A8', su=.34, sv=.30, T=.11); pr = [(-E*lerp(1, .03, v), -E*lerp(1, .03, v), zt+.03+RH*v**1.42) for v in (0, .25, .5, .75, 1)]; [log(mb, R, p, s_, .075, wob=.05, seg=1, ends=(i == 0, 0)) for i, (p, s_) in enumerate(zip(pr, pr[1:]))]
    z = zt+RH; log_iron(mb, R, (0, 0, z-.1), (0, 0, z+1.05)); boulder(mb, R, (0, 0, z+.02), (.2, .2, .2), .02); 
    
    global WOODS
    nw = WOODS; WOODS = [IRON]; log(mb, R, (-.55, 0, z+.62), (.55, 0, z+.62), .035, .03, wob=.02, seg=1); plank(mb, R, (.60, 0, z+.62), (.20, .04, .20), Matrix.Rotation(math.pi/4, 4, 'Y'), bev=.004); [plank(mb, R, (-.50, 0, z+.62+k*.09), (.24, .035, .10), Matrix.Rotation(k*.6, 4, 'Y'), bev=.004) for k in (-1, 1)]
    for c, b, a in (((0, 0, z+1.0), (.40, .05, .20), -.15), ((-.24, 0, z+1.16), (.16, .045, .40), -.5), ((.20, 0, z+1.18), (.13, .045, .30), .45), ((.30, 0, z+1.32), (.20, .045, .11), .2)): plank(mb, R, c, b, Matrix.Rotation(a, 4, 'Y'), bev=.004)      # galletto segnavento
    WOODS = nw
    # scala: rampa sul lato destro, pianerottolo, rampa sul retro fino alla botola del corpo di assi
    with tint(mb, '#8A6844'):
        stair(mb, R, (2.62, -2.9, 0), (2.62, 1.0, 2.55), .95, rails=(-1, 1)); deck(mb, R, 1.95, 3.15, 1.0, 3.05, 2.55); stair(mb, R, (2.0, 2.52, 2.55), (-.75, 2.52, 4.45), .95, rails=(-1, 1)); deck(mb, R, -1.95, -.75, 1.35, 3.05, 4.45, 'y')
        for x, y, z in ((3.08, 1.08, 2.5), (3.08, 2.98, 2.5), (2.05, 2.98, 2.5), (-1.88, 2.98, 4.4), (-.82, 2.98, 4.4), (.6, 2.98, 3.35), (3.08, -.9, 1.3)): log(mb, R, (x, y, -.4), (x, y, z), .10, wob=.12)
        rail(mb, R, (3.1, 1.05, 2.58), (3.1, 3.0, 2.58), .92, 2); rail(mb, R, (3.1, 3.0, 2.58), (2.0, 3.0, 2.58), .92, 1); rail(mb, R, (-.8, 3.0, 4.48), (-1.9, 3.0, 4.48), .92, 1); rail(mb, R, (-1.9, 3.0, 4.48), (-1.9, 1.75, 4.48), .92, 1)
    with put(mb, -.95, a0+.32, 4.50, 180), tint(mb, '#CFE0DA'): door(mb, R, .78, 1.62, arch=False, col='#2F6058', step=False)
    lantern(mb, R, .85, -r-.12, 2.35); merge(mb, pot(R, 1.05, True), -1.15, -1.85); tufts(mb, R, [(-1.9, -.9), (1.6, -1.5), (-1.6, 1.4)])
    return mb, [((-1.35, -1.35, -.4), (1.35, 1.35, zt+1.6)), ((-r-.05, -.8, -.4), (r+.05, .8, H1)), ((-.8, -r-.05, -.4), (.8, r+.05, H1)), ((-a1, -a1, 5.2), (a1, a1, zb)), ((2.12, -2.9, -.2), (3.12, 1.0, 0), 0., 2.55), ((1.95, 1.0, 2.43), (3.15, 3.05, 2.56)), ((-.75, 2.02, 2.2), (2.0, 3.02, 2.3), 4.45, 2.55, 'x'), ((-1.95, 1.35, 4.33), (-.75, 3.05, 4.46))]
def joinery(R):
    """Falegname: capannone aperto a tre frontoni in fila, come una sega rovesciata."""
    mb = MB(); X, Y0, Y1, H, zr = 4.65, -2.3, 2.3, 2.75, 4.45; B = 2*X/3; blond, tile = '#E0B477', '#DE7F44'
    with tint(mb, blond):
        for i in range(4):
            x = -X+B*i; log(mb, R, (x, Y0, -.4), (x, Y0, H), .16, .14, wob=.08, seg=4); 
            for sg in (-1, 1):
                if abs(x+sg*.7) < X: corbel(mb, R, (x, Y0, H-.75), (x+sg*.75, Y0, H-.05), .08)
            log(mb, R, (x, Y0-.15, H+.02), (x, Y1+.15, H+.02), .13, wob=.07)
        for y in (Y0, Y1): log(mb, R, (-X-.2, y, H+.04), (X+.2, y, H+.04), .15, wob=.06)
        for i in range(3):
            c = -X+B*(i+.5)
            for y in (Y0, 0., Y1):
                with put(mb, c, y, H): log(mb, R, (0, 0, .05), (0, 0, zr-H-.12), .09, wob=.08, seg=1); [log(mb, R, (sg*(B/2-.05), 0, .10), (0, 0, zr-H-.08), .095, wob=.06) for sg in (-1, 1)]; [corbel(mb, R, (0, 0, .28), (sg*B*.24, 0, (zr-H)*.50), .06) for sg in (-1, 1)] if y == Y0 else 0
    for i in range(3):
        c = -X+B*(i+.5)
        for sg in (-1, 1): roof_face(mb, R, (lambda c, sg: lambda u, v: Vector((c+sg*(B/2+(.42 if abs(c+sg*B/2) > X-.1 else 0.))*(1-v), lerp(Y0-.55, Y1+.4, u), lerp(H+.10-(.40 if abs(c+sg*B/2) > X-.1 else 0.), zr, v))))(c, sg), 'coppo', tile, su=.27, sv=.36, T=.10)
        log(mb, R, (c, Y0-.6, zr+.08), (c, Y1+.45, zr+.08), .10, wob=.08)
        with put(mb, c, Y1, H, 180): gable_tri(mb, B/2, zr-H-.08, '#CDA878', PLASTER)
    for i in (1, 2): x = -X+B*i; 
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, Y0, Y1)):
        if q == 0: continue
        with put(mb, x, y, 0, rz):
            with tint(mb, HONEY): stone_field(mb, R, 0, w, -.4, .55, .11, row=(.24, .34), wd=(.35, .75), top_jag=.10); stone_field_back(mb, R, w, .55)
            if q == 2: plank_wall(mb, R, w, H-.5, .5, '#C79A62'); [None for _ in ()]
            else:
                with tint(mb, '#E6CFA0'): plaster_wall(mb, R, w, H, 0, foot=.8); 
            with tint(mb, blond): [beam(mb, R, (a, .4), (a, H), .17, .18) for a in (.1, w/2, w-.1)]
        with put(mb, x, y, 0, rz), tint(mb, '#D9BB8C'): quad(mb, [(w, .10, .55), (0, .10, .55), (0, .10, H), (w, .10, H)], PLASTER, .9)
    # dentro: banchi, sega a telaio, cavalletti, sedie, imposte
    with put(mb, -3.1, .55, 0): table(mb, R, 2.1, .75, .86, '#B98F5C'); [plank(mb, R, (-.5+.35*k, .05*k, .93+.03*k), (.9, .14, .035), Matrix.Rotation(.2*k-.2, 4, 'Z')) for k in range(3)]
    with put(mb, .1, .7, 0): table(mb, R, 1.9, .7, .84, '#B98F5C'); [log(mb, R, (sx*.55, .1, .85), (sx*.55, .1, 1.75), .04, wob=.05, seg=1) for sx in (-1, 1)]; log(mb, R, (-.65, .1, 1.72), (.65, .1, 1.72), .035, wob=.05, seg=1); log(mb, R, (-.55, .1, 1.35), (.55, .1, 1.35), .03, wob=.05, seg=1); quad(mb, [(-.5, .1, 1.02), (.5, .1, 1.02), (.5, .1, 1.10), (-.5, .1, 1.10)], IRON, 1.2); quad(mb, [(.5, .11, 1.02), (-.5, .11, 1.02), (-.5, .11, 1.10), (.5, .11, 1.10)], IRON, 1.2)
    for x in (2.6, 3.8):                                                                          # cavalletti con l'asse in lavorazione
        with put(mb, x, -.2, 0), tint(mb, blond): log(mb, R, (0, -.35, .72), (0, .35, .72), .05, wob=.05); [log(mb, R, (sx*.22, sy*.32, -.03), (0, sy*.28, .72), .035, wob=.08, seg=1) for sx in (-1, 1) for sy in (-1, 1)]
    with tint(mb, '#E8C48C'): plank(mb, R, (3.2, -.2, .80), (2.3, .36, .07)); plank(mb, R, (3.25, .02, .85), (2.0, .16, .05))
    for x, y, rz in ((1.35, -.9, 25), (-1.4, -.75, -30), (1.9, 1.35, 160)): 
        with put(mb, x, y, 0, rz): chair(mb, R)
    for x, c in ((2.4, '#4F8A8B'), (3.0, '#B5603C')):
        with put(mb, x, Y1-.35, .05, 0, -12), tint(mb, c): [plank(mb, R, (k*.17, 0, .6), (.16, .04, 1.2), long=2) for k in range(3)]; plank(mb, R, (.17, -.03, .3), (.48, .03, .09)); plank(mb, R, (.17, -.03, .9), (.48, .03, .09))
    boards(mb, R, [(-X-.62, -1.6, 1.), (-X-.62, -1.2, .9)]); 
    with put(mb, -X-.05, 0, 0, -90): boards(mb, R, [(-1.2, -.62, 1.), (-.9, -.66, .86), (-.62, -.6, .95), (-.3, -.7, .75), (.3, -.62, .9)])
    with put(mb, X+.05, 0, 0, 90): boards(mb, R, [(-1.5, -.62, .9), (-1.2, -.66, 1.), (-.9, -.6, .8)], col='#B98450')
    with tint(mb, '#E0B878'):
        for k in range(4):
            for j in range(3): plank(mb, R, (-3.0+R.uniform(-.06, .06), -3.35+.28*j, .06+.09*k), (2.3, .26, .07), Matrix.Rotation(R.uniform(-.04, .04), 4, 'Z'))
        for x, y, a in ((3.4, -3.2, .3), (3.7, -3.0, -.15), (.6, -3.1, .7)): plank(mb, R, (x, y, .04), (1.5, .2, .05), Matrix.Rotation(a, 4, 'Z'))
    for x in (-X+B, -X+2*B): lantern(mb, R, x-.24, Y0-.10, 2.05)
    return mb, [((-X-.1, Y1-.1, -.4), (X+.1, Y1+.15, H)), ((-X-.1, Y0, -.4), (-X+.15, Y1, H)), ((X-.15, Y0, -.4), (X+.1, Y1, H))]+[((-X+B*i-.16, Y0-.16, -.3), (-X+B*i+.16, Y0+.16, H)) for i in (1, 2)]+[((-4.15, .2, 0), (-2.05, .95, .9)), ((-.85, .35, 0), (1.05, 1.05, .9)), ((-4.2, -3.5, -.1), (-1.85, -2.65, .4)), ((2.1, -.5, 0), (4.3, .2, .8))]
def stone_field_back(mb, R, w, h): quad(mb, [(w, .10, -.3), (0, .10, -.3), (0, .10, h), (w, .10, h)], PLASTER, (.5, .43, .36))
def chair(mb, R, col='#D9AC6C'):
    with tint(mb, col):
        plank(mb, R, (0, 0, .46), (.42, .40, .05)); [log(mb, R, (sx*.17, sy*.16, -.02), (sx*.16, sy*.15, .46 if sy < 0 else 1.0), .026, wob=.06, seg=1) for sx in (-1, 1) for sy in (-1, 1)]; [plank(mb, R, (0, .155, z), (.36, .03, .08)) for z in (.70, .90)]
def tithe_barn(R):
    """Granaio grande: tetto di paglia fin quasi a terra, avancorpo per i carri, porta di cantina nel terrapieno a destra."""
    mb = MB(); X, Y, Hw, zR = 6.3, 3.3, 1.75, 7.4; st = '#D9BE86'
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            hole = (X-1.35, X+1.35, -1, 3) if q == 0 else None
            with tint(mb, HONEY): stone_wall(mb, R, w, Hw, hole=hole, row=(.26, .38), wd=(.36, .85))
            if q % 2 == 0:
                for i, a in enumerate([w*k for k in (.07, .13, .19, .25, .75, .81, .87, .93)]):
                    with tint(mb, '#2A211C'): quad(mb, [(a-.07, -.135, .72), (a+.07, -.135, .72), (a+.07, -.135, 1.32), (a-.07, -.135, 1.32)], PLASTER, .5)
            with tint(mb, OAK):
                beam(mb, R, (0, Hw+.05), (w, Hw+.05), .24, .24)
                for a in ((.1, w-.1) if q == 0 else (.1, w*.25, w*.5, w*.75, w-.1)): log(mb, R, (a, -.08, -.3), (a, -.08, Hw+.05), .14, wob=.08, ends=(0, 0))
    zg = lambda y: lerp(zR, 1.45, abs(y)/(Y+.75))-.30
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, 0, rz):
            with put(mb, -Y, 0, 0): plank_wall(mb, R, 2*Y, 1, Hw+.1, '#A9805A', top=lambda q: max(0, zg(q-Y)-Hw-.1), step=.27)
            with tint(mb, OAK):
                for sg in (-1, 1): beam(mb, R, (sg*Y, Hw+.45), (0, zg(0)-.05), .22, .22)
                beam(mb, R, (-Y*.62, 3.55), (Y*.62, 3.55), .2, .2); beam(mb, R, (0, 5.2), (0, zg(0)), .18, .18); beam(mb, R, (-Y*.30, 5.2), (Y*.30, 5.2), .18, .18)
            with tint(mb, '#7E5A3C'):                                                             # sportelli del fienile
                for sg in (-1, 1): [plank(mb, R, (sg*(.12+.22*k), -.09, 4.38), (.21, .06, 1.35), long=2) for k in range(4)]; [plank(mb, R, (sg*.46, -.13, z), (.86, .04, .13)) for z in (3.95, 4.8)]
    gable_roof(mb, R, -X-.65, X+.65, Y+.75, 1.45, zR, 'thatch', sag=.22, flare=.14, T=.30)
    with tint(mb, st, False): roof_face(mb, R, lambda u, v: Vector((lerp(-X-.6, X+.6, u), -.62*math.cos(math.pi*v), zR+.02+.22*(2*u-1)**2-.55*abs(math.cos(math.pi*v))**1.4+.10)), 'thatch', T=.05, under=False)
    for sg in (-1, 1):
        roof_face(mb, R, (lambda sg: lambda u, v: Vector((sg*(X+lerp(1.15, .30, v)), sg*lerp(-1.72, 1.72, u)*(1-v*.97), lerp(5.15, zR+.30, v)-.22*(1-abs(2*u-1))*(1-v))))(sg), 'thatch', T=.24)
    n = L3(18, 12, 6)
    with tint(mb, '#8A6844'):
        for i in range(n): x = lerp(-X-.3, X+.3, (i+.5)/n); [log(mb, R, (x-.22, sg*.10, zR+.30+.22*(2*(i+.5)/n-1)**2), (x+.22, sg*.62, zR-.42+.22*(2*(i+.5)/n-1)**2), .03, wob=.08, seg=1) for sg in (-1, 1)] if C.lod < 2 else 0
    # avancorpo
    px, pd = 1.55, 2.15
    with put(mb, 0, -Y, 0):
        for sg in (-1, 1):
            with put(mb, sg*px, -pd if sg > 0 else 0, 0, 90*sg):
                with tint(mb, HONEY): stone_field(mb, R, 0, pd, -.4, .8, .11, row=(.26, .36), wd=(.36, .7)); 
                with put(mb, 0, 0, 0): plank_wall(mb, R, pd+.6, 2.1, .7, '#A9805A') if sg < 0 else plank_wall(mb, R, pd, 2.1, .7, '#A9805A')
            with tint(mb, OAK): log(mb, R, (sg*px, -pd, -.4), (sg*px, -pd, 2.85), .15, wob=.08, seg=3); corbel(mb, R, (sg*px, -pd-.02, 2.1), (sg*(px-.55), -pd-.02, 2.72), .07)
        with tint(mb, OAK): log(mb, R, (-px-.25, -pd, 2.80), (px+.25, -pd, 2.80), .14, wob=.06); [log(mb, R, (sg*px, -pd-.05, 2.85), (0, -pd-.05, 4.25), .10, wob=.06) for sg in (-1, 1)]; log(mb, R, (0, -pd-.05, 2.85), (0, -pd-.05, 4.2), .08, wob=.06); [corbel(mb, R, (0, -pd-.05, 3.05), (sg*.72, -pd-.05, 3.52), .05) for sg in (-1, 1)]
        with put(mb, 0, -pd+.04, 2.85): gable_tri(mb, px, 1.38, '#A9805A', W_PAINT[1])
        with put(mb, 0, -pd+.10, 0):
            f0 = len(mb.f); depth_room(mb, R, px-.02, 2.72, 3.4, 'hay', .06)
            if C.lod == 0: a = px-.02; globals()['hole'](mb, [(-a, .0), (a, .0), (a, 2.72), (-a, 2.72)], 3.4, f0, ()); HOLES[-1]['y'] = (.02, 3.5)   # il tetto grande non entra nell'androne
            gate_pair(mb, R, 2*px-.28, 2.6, '#8E6A46')
        for sg in (-1, 1): roof_face(mb, R, (lambda sg: lambda u, v: Vector((sg*(px+.55)*(1-v), lerp(-pd-.55, 2.0, u), lerp(2.35, 4.45, v**1.08))))(sg), 'thatch', T=.22)
        log(mb, R, (0, -pd-.6, 4.50), (0, 1.9, 4.50), .12, wob=.08)
    # terrapieno con la cantina
    with put(mb, X+.05, -.35, 0):
        def f(u, v): a = lerp(0, 2.3, u); y = lerp(-2.3, 2.3, v); return Vector((a, y, (1.85-.12*u)*max(0, 1-abs(y/2.35)**2.6)**.8*(1 if u < 1 else 1)-.12+.05*n3((a, y, 0), 1.3)))
        turf(mb, R, f, L3(6, 4, 3), L3(16, 11, 7), 34, (.10, .26))
        with put(mb, 2.32, 0, 0, 90):
            hz = lambda b: 2.35*(max(0, 1-(max(0, b)/1.85)**1.25))**(1/2.6)
            with tint(mb, HONEY): rows_wall(mb, R, lambda a, b: ([(-hz(b)-.1, -.68), (.68, hz(b)+.1)] if a < 1.62 and hz(b) > .8 else [(-hz(b)-.1, hz(b)+.1)]), -.4, 1.92, .11, row=(.24, .34), wd=(.34, .7), both=True, th=.35)
            with put(mb, 0, -.02, 0): door(mb, R, 1.05, 1.6, col='#7A5A40')
    lantern(mb, R, 1.25, -Y-pd-.24, 2.45); merge(mb, basket(R, .3), -2.2, -Y-.65); merge(mb, sheaf(R), -3.2, -Y-.95, 0, 0, .9); merge(mb, sheaf(R), -3.9, -Y-.8, 0, 40, .85)
    with put(mb, 3.0, -Y-.75, 0): barrel(mb, R, .32, .8)
    with put(mb, 3.8, -Y-.8, 0, 8): crate(mb, R, .6, .42)
    return mb, [((-X-.1, -Y-.1, -.4), (X+.1, Y+.1, 2.6)), ((-X, -2.3, 2.6), (X, 2.3, 4.6)), ((-X, -1.1, 4.6), (X, 1.1, 6.6)), ((-px-.1, -Y-pd, -.4), (px+.1, -Y, 3.2)), ((X, -2.2, -.4), (X+2.5, 1.5, 1.4))]
def remembrance(R):
    """Casa del ricordo: padiglione a otto lati in calce bianca, cupola a squame lilla, lanternino acceso, cerchio di pietre basse."""
    mb = MB(); r, z0, H = 2.55, .42, 3.05; W = 2*r*math.sin(math.pi/8); ap = r*math.cos(math.pi/8); wht, lil = '#F0E9DA', '#9A8FB0'; oh, zs, k = .62, 1.62, 1.75; off = oh*(k-1); top = lambda x: zs+math.sqrt(max(0, (oh*k)**2-(abs(x)+off)**2)); th = .26
    with tint(mb, HONEY):
        for z, q in ((-.4, .52), (.0, .22)):
            for i in range(8):
                a = 45*i+22.5+45/2-22.5
                rr = (r+q)*math.cos(math.pi/8); w = 2*(r+q)*math.sin(math.pi/8); h1 = .20 if q > .4 else z0
                with on_drum(mb, rr, a): stone_field(mb, R, -w/2, w/2, z, h1, .07, row=(.18, .24), wd=(.4, .7))
                with on_drum(mb, rr-.30, a, h1-.04): m = 3; [put_top(mb, R, -w/2+w*(j+.5)/m, w/m) for j in range(m)]
    with tint(mb, '#D6C9AE'): lathe(mb, [(r+.05, z0-.03, .8), (1.2, z0-.02, .9), (0, z0-.02, .95)], PLASTER, n=8, rep=2)
    n = L3(10, 8, 5); xs = [-oh+2*oh*i/n for i in range(n+1)]
    for i in range(8):
        a = 45*i
        with on_drum(mb, ap, a, 0), tint(mb, wht):
            for y, fl in ((0, False), (th, True)):
                w = W if y == 0 else W-2*th*math.tan(math.pi/8)
                F = [[(-w/2, z0), (-oh, z0), (-oh, H), (-w/2, H)], [(oh, z0), (w/2, z0), (w/2, H), (oh, H)]]+[[(p, top(p)), (q, top(q)), (q, H), (p, H)] for p, q in zip(xs, xs[1:])]
                for p in F: g = [(x, y, z) for x, z in p]; g = g[::-1] if fl else g; mb.add(g, [(0, 1, 2, 3)], [uv(PLASTER, .5+c[0]*.4, c[2]/3.4) for c in g], [.80 if c[2] < 1 else 1. for c in g], smooth=False)
            for p, q in zip(xs, xs[1:]): quad(mb, [(q, 0, top(q)), (p, 0, top(p)), (p, th, top(p)), (q, th, top(q))], PLASTER, .72)
            for sg in (-1, 1): g = [(sg*oh, 0, z0), (sg*oh, th, z0), (sg*oh, th, zs), (sg*oh, 0, zs)]; quad(mb, g[::-1] if sg > 0 else g, PLASTER, .78)
            ar = [(x, top(x)+.05) for x in xs]
            for (xa, za), (xb, zb) in zip(ar, ar[1:]):                                            # ghiera dell'arco
                L = math.hypot(xb-xa, zb-za)*1.12
                with put(mb, (xa+xb)/2, 0, (za+zb)/2, 0, 0, -math.degrees(math.atan2(zb-za, xb-xa))): stone(mb, R, -L/2, -.05, L, .15, .07)
            if i % 2 and i != 6 or i == 2:
                with tint(mb, wht): plank(mb, R, (0, th/2, z0+.27), (2*oh+.04, .18, .50), bev=.02); plank(mb, R, (0, th/2, z0+.56), (2*oh+.08, .30, .09), bev=.02)
        with on_drum(mb, r-.05, a+22.5), tint(mb, wht):                                          # colonna d'angolo
            lathe(mb, [(.24, z0-.02, .7), (.24, z0+.16, .9), (.145, z0+.24, .9), (.13, zs-.12, 1.), (.15, zs-.04, .9), (.21, zs+.06, 1.), (.215, zs+.16, .95), (.15, zs+.17, .8), (.14, H, .95)], PLASTER, n=L3(10, 8, 6))
        with on_drum(mb, ap+.05, a), tint(mb, wht): plank(mb, R, (0, 0, H-.02), (W+.10, .30, .16), bev=.03); plank(mb, R, (0, -.06, H+.12), (W+.18, .42, .12), bev=.03)
    f8 = lambda u, v: (lambda t, rr: (lambda s: Vector((math.cos(2*math.pi*u)*rr*s, math.sin(2*math.pi*u)*rr*s, H+.10+2.30*math.sin(math.pi/2*v)**.86)))(math.cos(math.pi/8)/math.cos((t % (math.pi/4))-math.pi/8)))(2*math.pi*u+math.pi/8*0+math.pi/8, lerp(r+.34, .50, 1-math.cos(math.pi/2*v))+.22*(1-v)**6)
    roof_face(mb, R, f8, 'slate', lil, su=.30, sv=.27, curved=3, T=.10)
    with tint(mb, '#6E6690'):
        m = L3(12, 8, 5)
        for i in range(8): u = (i+.5)/8-0; u = i/8+1/16-1/16; pr = [f8(min(1, max(0, i/8+1/16-1/16)), v/m)+Vector((0, 0, .05)) for v in range(m+1)]; [log(mb, R, p, q, .055, .055, wob=.05, seg=1, ends=(0, 0)) for p, q in zip(pr, pr[1:])]
    zl = H+2.36                                                                                    # lanternino
    with tint(mb, wht): lathe(mb, [(.60, zl-.05, .8), (.62, zl+.08, 1), (.50, zl+.10, .9)], PLASTER, n=8)
    with tint(mb, '#F2B64E'): lathe(mb, [(.40, zl+.08, .85), (.40, zl+.78, 1.05)], PLASTER, n=8)
    with tint(mb, OAK): [log(mb, R, (.44*math.cos(a), .44*math.sin(a), zl+.05), (.44*math.cos(a), .44*math.sin(a), zl+.82), .042, wob=.05, seg=1) for a in [math.pi/4*i for i in range(8)]]; lathe(mb, [(.47, zl+.38, .8), (.47, zl+.43, 1)], W_PAINT[0], n=8)
    roof_face(mb, R, cone_f(.66, .03, zl+.78, .52, lambda v: math.sqrt(max(0, 1-v**1.8))), 'slate', lil, su=.22, sv=.18, curved=1, T=.05); log_iron(mb, R, (0, 0, zl+1.25), (0, 0, zl+1.62)); boulder(mb, R, (0, 0, zl+1.36), (.13, .13, .13), .02)
    with tint(mb, HONEY):                                                                         # panca dentro e fuori
        for a in (45, 135, 90):
            with on_drum(mb, ap-.62, a, z0): plank(mb, R, (0, 0, .42), (1.25, .36, .09), bev=.02); [plank(mb, R, (sx*.45, 0, .20), (.18, .30, .38), bev=.02) for sx in (-1, 1)]
        with put(mb, 2.5, -2.9, 0, 32): plank(mb, R, (0, 0, .44), (1.5, .42, .12), bev=.03); [boulder(mb, R, (sx*.52, 0, -.06), (.30, .38, .46), .06) for sx in (-1, 1)]
    with tint(mb, '#B9B2A8'):
        for i in range(12):
            a = 360*(i+.5)/12
            if 240 < a < 300 or 305 < a < 320: continue
            h = R.uniform(.55, .85)
            with put(mb, math.cos(math.radians(a))*4.05, math.sin(math.radians(a))*4.05, 0, a+90+R.uniform(-8, 8), R.uniform(-4, 4)): boulder(mb, R, (0, 0, -.18), (R.uniform(.38, .5), .20, h+.18), .07)
    for a, c in ((200, '#E8D9F0'), (222, '#D9A441'), (322, '#B9A4D9'), (345, '#EFE3CA'), (20, '#C9607A'), (165, '#B9A4D9')):
        x, y = math.cos(math.radians(a))*3.4, math.sin(math.radians(a))*3.4; flowers(mb, R, [(x+R.gauss(0, .16), y+R.gauss(0, .16)) for _ in range(5)], c)
    for a in (228, 312): x, y = math.cos(math.radians(a))*3.3, math.sin(math.radians(a))*3.3; merge(mb, pot(R, 1.2, True), x, y)
    B = [((-r-.35, -1.05, -.3), (r+.35, 1.05, z0)), ((-1.05, -r-.35, -.3), (1.05, r+.35, z0)), ((-2.05, -2.05, -.3), (2.05, 2.05, z0)), ((-1.6, -3.1, -.3), (1.6, -2.3, .20)), ((-r, -r, H), (r, r, H+.2))]+[((math.cos(math.radians(a+22.5))*r-.2, math.sin(math.radians(a+22.5))*r-.2, z0), (math.cos(math.radians(a+22.5))*r+.2, math.sin(math.radians(a+22.5))*r+.2, H)) for a in range(0, 360, 45)]
    return mb, B
def put_top(mb, R, x, w):
    with put(mb, x, 0, 0, 0, -90): stone(mb, R, -w/2, -.32, w, .62, .045)
def poultry_yard(R):
    """Pollaio giallo su palafitte basse con tetto di zolle, cassette per le uova e recinto tondo di salice."""
    mb = MB(); yel = '#E3B84A'; cx, X, Y0, Y1, zf, H = -1.9, 1.15, -1.45, 1.55, .72, 1.45
    with put(mb, cx, 0, 0):
        with tint(mb, OAK):
            for x in (-X+.08, X-.08):
                for y in (Y0+.1, 0, Y1-.1): log(mb, R, (x+R.uniform(-.08, .08), y, -.4), (x, y, zf), .09, wob=.14)
            log(mb, R, (-X-.1, Y0+.1, zf-.02), (X+.1, Y0+.1, zf-.02), .08, wob=.08); log(mb, R, (-X-.1, Y1-.1, zf-.02), (X+.1, Y1-.1, zf-.02), .08, wob=.08); deck(mb, R, -X-.05, X+.05, Y0-.05, Y1+.05, zf+.05, 'y')
        for q, (x, y, rz, w) in enumerate(face_sides(-X, X, Y0, Y1)):
            with put(mb, x, y, 0, rz):
                rise = (lambda a: H+.95*(1-abs(a-w/2)/(w/2))) if q % 2 == 0 else (lambda a: H); plank_wall(mb, R, w, H, zf+.06, yel, top=rise, step=.2)
                with tint(mb, OAK): [beam(mb, R, (a, zf), (a, zf+H), .12, .13) for a in (.05, w-.05)]; beam(mb, R, (0, zf+H), (w, zf+H), .12, .13)
        with put(mb, -.05, Y0-.04, zf+.08): door(mb, R, .62, 1.05, arch=False, col='#7A5A40', step=False)
        with put(mb, 0, Y0-.05, zf+H+.38): round_win(mb, R, .13)
        for sg in (-1, 1):
            g = (lambda sg: lambda u, v: Vector((sg*(X+.42)*(1-v), lerp(Y0-.45, Y1+.35, u), zf+H-.26+1.38*v**.85+.05*n3((u*4, v*3, sg), 1.))))(sg); turf(mb, R, g, L3(10, 7, 4), L3(5, 4, 2), 95, (.10, .28)); WD = W_NAT[1]
            low = lambda u, v, g=g: g(u, v)-Vector((0, 0, .13)); a, b, c = low(.4, .5), low(.6, .5), low(.5, .6); fl = (b-a).cross(c-a).z > 0; sheet(mb, low, 4, 3, WD, .55, flip=fl)
            for q in (0, 1): p = [g(q, v) for v in (0, .5, 1)]; [log(mb, R, s-Vector((0, 0, .07)), t-Vector((0, 0, .07)), .07, wob=.08, seg=1) for s, t in zip(p, p[1:])]
            log(mb, R, g(0, 0)-Vector((0, 0, .07)), g(1, 0)-Vector((0, 0, .07)), .065, wob=.08)
        with put(mb, X+.03, 0, zf+.42, 90):                                                       # cassette
            for i in range(4):
                x = -1.05+.70*i
                with tint(mb, '#C99A3C'): plank(mb, R, (x, -.20, .15), (.46, .36, .32), bev=.015); plank(mb, R, (x, -.22, .34), (.54, .46, .045), Matrix.Rotation(.22, 4, 'X'))
                with tint(mb, '#2A201B'): quad(mb, [(x-.09, -.392, .08), (x+.09, -.392, .08), (x+.09, -.392, .24), (x-.09, -.392, .24)], PLASTER, .6)
        L = 1.55; ang = math.atan2(zf, L)                                                          # rampa con i listelli
        with tint(mb, '#8A6844'), put(mb, -.05, Y0-.08, zf): [plank(mb, R, (sx*.17, -L/2, -zf/2+.04), (.32, math.hypot(L, zf), .05), Matrix.Rotation(ang, 4, 'X'), long=1) for sx in (-1, 1)]; [plank(mb, R, (0, -L*t, -zf*t+.09), (.68, .05, .04), Matrix.Rotation(ang, 4, 'X')) for t in [(i+.5)/7 for i in range(7)]]
        ladder(mb, R, (-X-.45, .7, 0), (-X-.08, .7, 2.1), .34)
    px, py, pr = 1.75, -.35, 1.75; n = 20                                                          # recinto intrecciato
    ang_ = lambda i: math.radians(200+18*i)
    skip = (2,)
    with tint(mb, '#8E6E4C'):
        for i in range(n): a = ang_(i); log(mb, R, (px+pr*math.cos(a), py+pr*math.sin(a), -.35), (px+pr*math.cos(a), py+pr*math.sin(a), .98+R.uniform(-.06, .1)), .045, wob=.15, seg=2)
        rows = L3(9, 6, 3)
        for z_ in range(rows):
            z = .08+.80*z_/(rows-1)
            for i in range(n):
                if i in skip: continue
                a, b = ang_(i), ang_(i+1); s = .05*(1 if (i+z_) % 2 else -1); log(mb, R, (px+(pr+s)*math.cos(a), py+(pr+s)*math.sin(a), z), (px+(pr-s)*math.cos(b), py+(pr-s)*math.sin(b), z+R.uniform(-.02, .02)), .034*L3(1, 1.35, 2.2), .034*L3(1, 1.35, 2.2), wob=.12, seg=1, ends=(0, 0))
        a, b = ang_(2), ang_(3); p, q = Vector((px+pr*math.cos(a), py+pr*math.sin(a), 0)), Vector((px+pr*math.cos(b), py+pr*math.sin(b), 0))
        for z in (.2, .5, .8): log(mb, R, p+Vector((0, 0, z)), q+Vector((0, 0, z)), .035, wob=.08, seg=1)
        log(mb, R, p+Vector((0, 0, .15)), q+Vector((0, 0, .85)), .03, wob=.08, seg=1)
    with put(mb, px-.35, py-.45, 0, 20), tint(mb, '#A07C54'): plank(mb, R, (0, 0, .10), (1.0, .26, .04)); [plank(mb, R, (0, sy*.14, .17), (1.0, .04, .16)) for sy in (-1, 1)]; [plank(mb, R, (sx*.5, 0, .17), (.04, .28, .16)) for sx in (-1, 1)]
    with put(mb, px+.45, py+.72, 0):
        for a in range(5): b = a*2*math.pi/5+.5; log(mb, R, (.46*math.cos(b), .46*math.sin(b), -.2), (.52*math.cos(b), .52*math.sin(b), .80), .04, wob=.12, seg=1)
        with tint(mb, '#D9BE86', False): roof_face(mb, R, cone_f(.86, .04, .70, .52, lambda v: math.sqrt(max(0, 1-v**1.6))), 'thatch', curved=1, T=.08)
    for _ in range(L3(150, 45, 14)): a = R.uniform(0, 6.28); q = pr*.86*math.sqrt(R.random()); blade(mb, R, (px+q*math.cos(a), py+q*math.sin(a), .0), R.uniform(.06, .16), L3(.025, .05, .1), 1.4, R.uniform(0, 6.28), 1, .95)
    merge(mb, basket(R), -.35, -1.95); merge(mb, basket(R, .27), 1.0, -2.45); heap(mb, R, -.35, -1.95, .14, .2, .2, '#F0E3CC', 7, .05)
    return mb, [((cx-X-.1, Y0-.1, -.3), (cx+X+.45, Y1+.1, 3.0)), ((cx-.4, Y0-1.6, -.1), (cx+.35, Y0, 0), 0., zf)]+[((px+pr*math.cos(ang_(i+.5))-.27, py+pr*math.sin(ang_(i+.5))-.27, -.1), (px+pr*math.cos(ang_(i+.5))+.27, py+pr*math.sin(ang_(i+.5))+.27, .95)) for i in range(n)]
def gatehouse(R):
    """Porta del villaggio: due torri disuguali, arco a punta e stanza-ponte coperta; due ante che si aprono."""
    mb = MB(); red, moss_ = '#A8453A', '#6F7F4A'; T_ = ((-3.45, 1.75, 5.3, 2.5), (3.65, 2.10, 7.1, 3.2)); th = 1.7; zs, rr = 1.75, 1.5
    for cx, r, H, rh in T_:
        with put(mb, cx, 0, 0):
            with tint(mb, '#D9BE8C'): drum(mb, R, r, -.4, H+.1, r*.97)
            with tint(mb, '#E6C48E'): drum_stones(mb, R, r*1.0, -.45, H, .075, row=(.27, .40), wd=(.36, .82), r1=r*.98)
            for a, z in ((250, H*.45), (290, H*.78), (90, H*.6)):
                with on_drum(mb, r+.06, a, z): grate(mb, R, .16, .60)
            with tint(mb, OAK):
                k = L3(14, 10, 7)
                for i in range(k): 
                    with on_drum(mb, r-.05, 360*i/k, H-.05): log(mb, R, (0, .15, 0), (0, -.42, -.02), .075, wob=.08, seg=1)
            roof_face(mb, R, cone_f(r+.62, .06, H-.02, rh, lambda v: (1-v)**1.14), 'shingle', moss_, su=.34, sv=.30, curved=3, T=.12)
            lathe(mb, [(.14, H+rh-.12, .8), (.17, H+rh+.05, 1), (.07, H+rh+.22, 1), (.10, H+rh+.36, 1), (0, H+rh+.62, 1)], S_NAT[2], n=L3(9, 7, 5))
    x0, x1 = -2.1, 2.0; H = 3.75                                                                    # corpo dell'arco
    with put(mb, 0, -th/2, 0):
        with tint(mb, HONEY): rows_wall(mb, R, arch_spans(x0, x1, rr, zs, 1.25), -.4, H, .10, row=(.26, .36), wd=(.34, .72), both=True, th=th)
        with tint(mb, '#D9C7A2'): voussoirs(mb, R, rr, zs, th, L3(7, 6, 4), 1.25, h=.36)
    z0, z1 = H+.06, H+1.62
    for y, rz in ((-th/2-.12, 0), (th/2+.12, 180)):
        with put(mb, 0, y, 0, rz), put(mb, x0 if rz == 0 else -x1, 0, 0):
            timber_wall(mb, R, x1-x0, z1-z0, z0, red, 4, (0, 3), wood='#6E5038')
            for a in ((x1-x0)*.30, (x1-x0)*.70):
                with put(mb, a, -.06, z0+.52): win(mb, R, .56, .66, frame='#6E5038', lit=True)
    with tint(mb, OAK): [log(mb, R, (x, -th/2-.32, H+.03), (x, th/2+.32, H+.03), .10, wob=.08) for x in (-1.6, -.8, 0, .8, 1.6)]
    gable_roof(mb, R, x0-.1, x1+.1, th/2+.62, z1-.12, z1+1.05, 'shingle', moss_, su=.34, sv=.30, T=.10)
    with put(mb, 0, -th/2+.42, 0): gate_pair(mb, R, 2*rr-.10, 2.5, '#96704A')
    with put(mb, 3.65, 0, 0), on_drum(mb, 2.12, 244, 3.35): log_iron(mb, R, (0, .1, 0), (0, -.75, .06)); log_iron(mb, R, (0, 0, -.55), (0, -.55, .03)); lantern(mb, R, 0, -.66, -.42)
    for cx, sg, L in ((-3.45-1.65, -1, 1.9), (3.65+2.0, 1, 1.9)):                                  # ali di muro a secco
        a, b = (cx-L, cx) if sg < 0 else (cx, cx+L)
        with tint(mb, RUIN), put(mb, 0, -.23, 0): rows_wall(mb, R, lambda p, q: [(a, b)], -.45, .95, .08, row=(.18, .28), wd=(.26, .62), both=True, th=.46); caps(mb, R, a, b, .93, .46)
    with tint(mb, '#B9A98F'):
        for i in range(L3(9, 6, 4)): boulder(mb, R, (R.uniform(-1.4, 1.4), R.choice((-1, 1))*R.uniform(1.2, 2.2), -.10), (R.uniform(.4, .7), R.uniform(.35, .5), .13), .08)
    with put(mb, 3.65, 0, 0):
        creep = lambda u, v: (lambda a, z: ((2.24*math.cos(a), 2.24*math.sin(a), z), (math.cos(a), math.sin(a), .1)))(math.radians(300+42*(u-.5)*(1-v*.7)+8*math.sin(v*7)), 5.6*(1-v)+.2)
        ivy(mb, R, creep, 330, .16)
    tufts(mb, R, [(-1.9, -1.1), (1.75, -1.15), (-1.8, 1.2)])
    return mb, [((-3.45-1.3, -1.3, -.4), (-3.45+1.3, 1.3, 7.)), ((-3.45-1.8, -.8, -.4), (-1.65, .8, 5.3)), ((-3.45-.8, -1.8, -.4), (-3.45+.8, 1.8, 5.3)), ((3.65-1.55, -1.55, -.4), (3.65+1.55, 1.55, 9.)), ((3.65-2.15, -.9, -.4), (3.65+2.15, .9, 7.1)), ((3.65-.9, -2.15, -.4), (3.65+.9, 2.15, 7.1)), ((-rr-.2, -th/2, 3.4), (rr+.2, th/2, 5.4)), ((-7.0, -.27, -.4), (-5.1, .27, 1.08)), ((5.65, -.27, -.4), (7.55, .27, 1.08))]
YARDS = {"stables": stables, "cooperage": cooperage, "bell_tower": bell_tower, "joinery": joinery, "tithe_barn": tithe_barn, "remembrance_house": remembrance, "poultry_yard": poultry_yard, "gatehouse": gatehouse}
