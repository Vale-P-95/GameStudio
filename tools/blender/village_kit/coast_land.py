import bmesh
# ---------- paesaggio di Narrows (tavole 155, 156, 158): relitto, ancore, faro caduto, arco in rovina, legni di mare, ceppi, piante di riva e pino del vento
# Quota 0 = sabbia. Scogli blu ardesia con i denti di cane, legni sbiancati, ruggine e verde acqua. Usa le funzioni di coast_props.py.
SLATE_B, DRIFT_P, DRIFT_D, RUST, KELP, SUCC, ANEM = ('#4F6478', '#5E7486', '#445868'), '#B9A58C', '#8D7862', '#8A4A2C', ('#A08A3C', '#8C7A34', '#B59A4A'), ('#8CB88A', '#A4C896', '#78A67C'), '#E8603C'

def rocks(mb, R, x, y, r, k, z=0.):
    """Gruppo di scogli d'ardesia con i denti di cane chiari sui fianchi."""
    for _ in range(L3(k, max(2, k*2//3), max(2, k//3))):
        px, py = x+R.gauss(0, r*.45), y+R.gauss(0, r*.35); s = r*R.uniform(.28, .62)
        with tint(mb, R.choice(SLATE_B)): boulder(mb, R, (px, py, z+s*.3), (s*1.3, s, s*.8), .22)
        if C.lod == 0:
            for _ in range(9):
                a = R.uniform(0, 6.28); q = Vector((px+math.cos(a)*s*.55, py+math.sin(a)*s*.42, z+s*R.uniform(.35, .68)))
                with put(mb, q.x, q.y, q.z, R.uniform(0, 360), R.uniform(-30, 30)), tint(mb, '#E4DCC8'): lathe(mb, [(.038, 0, .8), (.026, .034, 1.1), (.012, .038, .6), (0, .022, .4)], PLASTER, n=6)

def silver_log(mb, R, pts, r0, r1, col=DRIFT_P):
    """Tronco sbiancato dal mare, a solchi, fra punti successivi, con le teste scheggiate."""
    P_ = [Vector(p) for p in pts]; n = len(P_)-1
    for i, (a, b) in enumerate(zip(P_, P_[1:])):
        with tint(mb, col): log(mb, R, a, b+(b-a).normalized()*.05, lerp(r0, r1, i/n), lerp(r0, r1, (i+1)/n), wob=.26, seg=3, ends=(i == 0, i == n-1))
    for e, d in ((P_[0], (P_[0]-P_[1]).normalized()), (P_[-1], (P_[-1]-P_[-2]).normalized())):
        rr = r0 if e == P_[0] else r1
        for _ in range(L3(5, 3, 0)):
            q = e+Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))*rr*.45
            with tint(mb, col): log(mb, R, q, q+d*R.uniform(.12, .34), rr*.22, .012, wob=.3, seg=1)

def chain(mb, R, pts, r=.075, col=RUST):
    """Catena ad anelli alternati lungo una spezzata."""
    P_ = [Vector(p) for p in pts]; D = [0.]; [D.append(D[-1]+(b-a).length) for a, b in zip(P_, P_[1:])]
    k = max(1, int(D[-1]/(r*1.35))); j = 0
    for i in range(L3(k, k*2//3, k//3)):
        q = D[-1]*(i+.5)/max(1, L3(k, k*2//3, k//3))
        while j < len(D)-2 and q > D[j+1]: j += 1
        d = (P_[j+1]-P_[j]).normalized(); c = P_[j].lerp(P_[j+1], (q-D[j])/max(1e-6, D[j+1]-D[j]))
        side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
        o = side if i % 2 else d.cross(side).normalized()
        with tint(mb, col): cord(mb, [c+d*math.cos(a)*r+o*math.sin(a)*r*.6 for a in (2*math.pi*t/8 for t in range(9))], .016, col)

def coast_wreck(R):
    """Il relitto sugli scogli: scafo sventrato a fasciame, ordinate, albero spezzato con la vela stracciata, barili e cime. 9 m."""
    mb = MB(); L, W = 8.4, 2.9; tilt = -15
    half = lambda t: W/2*max(.04, 1-abs(t)**2.4)**.75
    gun = lambda t: 1.55+.95*abs(t)**2.4+(.35 if t < 0 else 0)
    keel = lambda t: .18+.75*abs(t)**4
    with put(mb, 0, 0, .12, 0, tilt):
        for sg in (-1, 1):
            for i in range(7):   # corsi di fasciame: il lato a terra (-Y) ha lo squarcio
                va, vb = i/7, (i+1)/7-.012
                for k in range(L3(14, 9, 5)):
                    t0 = -1+2*k/L3(14, 9, 5); t1 = -1+2*(k+1)/L3(14, 9, 5)
                    jag = .09*math.sin(i*2.7+.6)
                    if sg < 0 and -.36+jag < (t0+t1)/2 < .46-jag*1.3 and i >= 1: continue
                    if sg > 0 and i >= 5 and -.15+jag < (t0+t1)/2 < .2+jag: continue
                    def p(t, v, sg=sg): return Vector((t*L/2, sg*half(t)*(.25+.75*math.sin(v*math.pi/2)), lerp(keel(t), gun(t), v)))
                    col = TEAL if i == 5 else R.choice(('#8E6B48', '#7A5A3E', '#A07C54'))
                    ov = R.uniform(0, .05) if i < 6 else R.uniform(0, .22)
                    q = [p(t0, va), p(t1, va), p(t1, vb), p(t0, vb)]; n_ = Vector((0, sg, -.25)).normalized()
                    with tint(mb, col):
                        mb.add([v+n_*(.025+ov*.2) for v in q], [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [uv(W_PAINT[1], tri_wave(t0*2+i*.3), va), uv(W_PAINT[1], tri_wave(t1*2+i*.3), va), uv(W_PAINT[1], tri_wave(t1*2+i*.3), vb), uv(W_PAINT[1], tri_wave(t0*2+i*.3), vb)], [.86+R.uniform(0, .18)]*4, smooth=False)
                        mb.add([v-n_*.025 for v in q], [(3, 2, 1, 0) if sg < 0 else (0, 1, 2, 3)], [uv(W_PAINT[1], .2, .2), uv(W_PAINT[1], .6, .2), uv(W_PAINT[1], .6, .4), uv(W_PAINT[1], .2, .4)], [.5]*4, smooth=False)
        with tint(mb, '#6E5238'):
            log(mb, R, (-L/2, 0, keel(1)), (0, 0, .12), .14, wob=.1, seg=5); log(mb, R, (0, 0, .12), (L/2, 0, keel(1)), .14, wob=.1, seg=5)
            for i in range(L3(10, 7, 4)):   # ordinate
                t = lerp(-.82, .82, i/(L3(10, 7, 4)-1))
                for sg in (-1, 1): cord(mb, [Vector((t*L/2, sg*half(t)*(.25+.75*math.sin(v/6*math.pi/2))*.95, lerp(keel(t), gun(t)+R.uniform(0, .12), v/6))) for v in range(7)], .06, '#7A5A3E')
        for sg in (-1, 1):
            pts = [Vector((t*L/2, sg*half(t)*1.02, gun(t)+.04)) for t in (-1, -.7, -.4, -.1, .2, .45, .7, 1)]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                if sg < 0 and i in (2, 3, 4, 5): continue
                with tint(mb, DRIFT_D): log(mb, R, a, b, .085, .08, wob=.12, seg=2)
        for i in range(1, 7):   # fasciame strappato: punte sui bordi dello squarcio
            v = (i+.5)/7; jag = .09*math.sin(i*2.7+.6)
            for t, d in ((-.36+jag, 1), (.46-jag*1.3, -1)):
                for _ in range(L3(3, 2, 1)):
                    a = Vector((t*L/2+R.uniform(-.1, .1), -half(t)*(.25+.75*math.sin(v*math.pi/2))-.03, lerp(keel(t), gun(t), v)+R.uniform(-.1, .1)))
                    with tint(mb, R.choice(('#B89468', '#A07C54'))): log(mb, R, a, a+Vector((d*R.uniform(.2, .6), R.uniform(-.28, .05), R.uniform(-.2, .14))), .05, .008, wob=.3, seg=1)
        for _ in range(L3(9, 6, 3)):   # tavole cadute fuori dallo squarcio
            with put(mb, R.uniform(-1.7, 1.9), R.uniform(-2.5, -1.5), R.uniform(.45, .75), R.uniform(0, 180), R.uniform(-22, 22), R.uniform(-18, 18)), tint(mb, R.choice(('#8E6B48', '#A07C54', '#6E5238'))): plank(mb, R, (0, 0, 0), (R.uniform(1.0, 2.0), .22, .06), long=0)
        for i in range(L3(12, 8, 4)):   # tavolato del ponte rimasto a poppa e a prua
            t = -.86+.5*i/L3(12, 8, 4)
            with tint(mb, '#9A7752'): plank(mb, R, (t*L/2, R.uniform(-.1, .1), gun(t)-.45), (.5*L/2/L3(12, 8, 4)-.03, half(t)*1.8, .06), long=1)
        for sg in (-1, 1): silver_log(mb, R, [(sg*L/2*.96, 0, gun(1)-.25), (sg*(L/2+.45), 0, gun(1)+.25), (sg*(L/2+.85), .05*sg, gun(1)+.62)], .11, .04, '#8E6B48')
        mt = Vector((.7, .1, 5.2))
        silver_log(mb, R, [(.35, 0, .3), (.55, .05, 2.9), mt], .15, .085, '#8E6B48')
        silver_log(mb, R, [(-1.7, -.15, 3.55), (.55, .05, 3.85), (2.3, .2, 3.6)], .075, .05, '#8E6B48')
        sd = R.uniform(0, 6)
        def sail(u, v):   # gonfia, afflosciata al centro, con pieghe verticali e l'orlo a lembi
            x = lerp(-1.55, 2.15, u)*(1-.14*v*v) + .06*math.sin(u*19+sd)*v
            top = 3.66+.16*u - .16*math.sin(math.pi*u)*(1-v)
            drop = 1.5+.45*math.sin(math.pi*u*1.15) - .85*max(0, math.sin(u*13+sd))**3 - .28*abs(math.sin(u*31+sd))
            belly = .5*math.sin(math.pi*min(1, v*1.15))*math.sin(math.pi*u)
            fold = .09*math.sin(u*24+sd+v*2)*v
            return Vector((x, -.2-belly-fold, top-drop*v))
        with tint(mb, '#8E6B48'): cord(mb, [sail(i/12, 0) for i in range(13)], .035, '#8E6B48')
        for u0, u1 in ((0, .36), (.372, .71), (.726, 1)):   # tre teli cuciti male: fra l'uno e l'altro si vede il cielo
            patched_cloth(mb, R, lambda u, v, u0=u0, u1=u1: sail(lerp(u0, u1, u), v*(1-.1*abs(math.sin(u*3.1+u0*9))*v)), '#C7B48A',
                          [(.2, .24, .3, .22, '#A89470')] if u0 != .372 else [(.45, .52, .34, .2, '#B9755C')], 16, 16, mat=3)
        for a, b in (((mt.x, mt.y, mt.z), (-L/2*.95, 0, gun(1)+.1)), ((mt.x, mt.y, mt.z), (L/2*.9, 0, gun(1))), ((.55, .05, 4.4), (-.6, half(0), gun(0))), ((-1.7, -.15, 3.55), (-2.6, -half(.6), gun(.6)))):
            cord(mb, sag(a, b, .14), .022)
        drape(mb, R, -L/2*.72, -half(.72)-.02, gun(.72)+.02, .8, .1, .95, CORAL)
        for x, y, z, rx in ((-2.1, .2, 1.45, 8), (-2.7, -.25, 1.6, 0), (1.9, .25, 1.35, 70), (2.5, -.3, 1.25, 20), (.1, -.35, .45, 84)):
            with put(mb, x, y, z, R.uniform(0, 360), rx): barrel(mb, R, .27, .62)
        for x, y in ((-.5, -1.0), (.9, -.95)):
            with put(mb, x, y, .5, R.uniform(-30, 30), R.uniform(60, 80)), tint(mb, '#8E6B48'): plank(mb, R, (0, 0, 0), (.24, 1.9, .06), long=1)
    for x, y, r, k in ((-3.6, -.9, 1.3, 7), (-1.4, -1.5, .9, 5), (1.8, -1.45, 1.1, 6), (3.9, -.5, 1.2, 7), (2.6, 1.4, 1.2, 5), (-2.6, 1.5, 1.3, 5)):
        rocks(mb, R, x, y, r, k)
    for x, y in ((-3.2, -2.0), (.4, -2.05), (3.4, -1.7)):
        rope_coil(mb, R, x, y, .04, .34, 3)
        for _ in range(L3(14, 7, 3)): blade(mb, R, (x+R.gauss(0, .3), y+R.gauss(0, .2), .02), R.uniform(.25, .6), L3(.07, .1, .18), R.uniform(.3, .8), R.uniform(0, 6.28), 0, .5)
    return mb, [((-L/2-.2, -W*.55, 0), (L/2+.2, W*.55, 2.0))]

def coast_anchors(R):
    """Due ancore arrugginite piantate nella sabbia, con le catene e il ceppo legato."""
    mb = MB()
    def anchor(x, y, h, lean, rz):
        with put(mb, x, y, -.18, rz, 0, lean):
            with tint(mb, RUST):
                log(mb, R, (0, 0, .2), (0, 0, h), .085, .07, wob=.08, seg=4)
                for sg in (-1, 1):
                    pts = [(0, 0, .18), (sg*h*.17, 0, .22), (sg*h*.30, 0, .42), (sg*h*.35, 0, .66)]
                    for a, b in zip(pts, pts[1:]): log(mb, R, a, b, .085, .07, wob=.08, seg=2)
                    tip = Vector((sg*h*.36, 0, .86)); base = Vector((sg*h*.34, 0, .6))
                    for d in (Vector((sg*.17, 0, -.08)), Vector((-sg*.12, 0, -.02))):
                        mb.add([tip, base+d+Vector((0, .05, 0)), base+d+Vector((0, -.05, 0))], [(0, 1, 2), (2, 1, 0)], [uv(W_PAINT[1], .3, .3), uv(W_PAINT[1], .5, .3), uv(W_PAINT[1], .4, .6)], [1., .85, .85], smooth=False)
                log(mb, R, (0, -h*.28, h*.82), (0, h*.28, h*.82), .05, wob=.08, seg=2)
            cord(mb, [Vector((math.cos(a)*.17, 0, h+.15+math.sin(a)*.17)) for a in (2*math.pi*i/14 for i in range(15))], .032, RUST)
            wrap(mb, 0, 0, h*.62, .11, 4, '#6E5A40')
    anchor(-.55, 0, 2.2, -16, 8); anchor(1.15, .15, 1.45, 20, -24)
    silver_log(mb, R, [(.25, -.2, 0), (.3, -.18, .55)], .15, .13); wrap(mb, .29, -.19, .36, .17, 4)
    chain(mb, R, [(-.85, .02, 1.9), (-.35, -.25, .95), (.29, -.36, .38), (.55, -.75, .06), (-.2, -.95, .05), (-1.0, -.7, .05)])
    chain(mb, R, [(1.3, .2, 1.15), (.75, .05, .55), (.42, -.1, .4)], .06)
    rocks(mb, R, 1.55, -.55, .45, 3); shells_at(mb, R, -1.4, 1.6, -1.2, -.4, L3(10, 5, 0))
    return mb, [((-1.2, -.35, 0), (.0, .35, 1.6)), ((.1, -.4, 0), (.5, 0, .6)), ((.8, -.2, 0), (1.55, .45, 1.1))]

def coast_fallen_light(R):
    """Il vecchio faro spezzato, coricato fra gli scogli: fusto a fasce bianche e verde acqua, ringhiera contorta e anello."""
    mb = MB()
    with put(mb, -1.6, 0, .55, 0, 0, 58):
        bands = (('#E4D9C2', 0, 1.3), ('#3F9C96', 1.3, 1.75), ('#E4D9C2', 1.75, 3.1), ('#3F9C96', 3.1, 3.5), ('#E4D9C2', 3.5, 4.4))
        for col, z0, z1 in bands:
            with tint(mb, col): lathe(mb, [(lerp(1.05, .7, z0/4.4), z0, .9), (lerp(1.05, .7, (z0+z1)/8.8), (z0+z1)/2, 1.05), (lerp(1.05, .7, z1/4.4), z1, .95)], PLASTER, n=L3(22, 12, 8), rep=3, wob=.018)
        with tint(mb, '#3A2E2A'): lathe(mb, [(.66, 4.36, .5), (0, 4.05, .2)], PLASTER, n=L3(22, 12, 8))
        for i in range(L3(14, 9, 4)):   # cima spezzata: denti di muro
            a = i*2*math.pi/L3(14, 9, 4)
            with tint(mb, R.choice(('#D9CDB4', '#B8A58C'))): boulder(mb, R, (math.cos(a)*.66, math.sin(a)*.66, 4.4+R.uniform(-.05, .28)), (.3, .26, .3*R.uniform(.7, 1.6)), .3)
        for _ in range(L3(70, 25, 0)):   # intonaco caduto: mattoni a vista
            z = R.uniform(.2, 4.2); a = R.choice((R.uniform(.4, 1.3), R.uniform(3.2, 3.9))); rr = lerp(1.05, .7, z/4.4)
            with put(mb, math.cos(a)*rr, math.sin(a)*rr, z, math.degrees(a)+90), tint(mb, R.choice(('#B9785A', '#A8664C', '#C9896A'))): plank(mb, R, (0, 0, 0), (.24, .05, .12))
        for z in (1.5, 3.62):
            with tint(mb, '#4A3A32'): lathe(mb, [(lerp(1.05, .7, z/4.4)+.03, z-.06, .8), (lerp(1.05, .7, z/4.4)+.09, z, 1.1), (lerp(1.05, .7, z/4.4)+.03, z+.06, .8)], IRON, n=L3(22, 12, 8))
        for i in range(9):
            a = i*.55-1.2; p = Vector((math.cos(a)*.98, math.sin(a)*.98, 3.62)); q = p+Vector((math.cos(a)*.18, math.sin(a)*.18, R.uniform(.25, .5)))
            cord(mb, [p, q], .025, '#4A3A32')
        cord(mb, [Vector((math.cos(a)*.26, 1.0+.04, 2.6+math.sin(a)*.26)) for a in (2*math.pi*i/16 for i in range(17))], .045, '#4A3A32')
    for x, y, r, k in ((-2.1, 0, 1.3, 9), (-.5, -1.0, .8, 5), (1.3, .9, .9, 5), (2.6, -.4, .8, 4)):
        rocks(mb, R, x, y, r, k)
    silver_log(mb, R, [(-2.8, -1.3, .25), (-1.4, -1.05, .5), (-.4, -1.5, 1.15)], .16, .07, DRIFT_D); silver_log(mb, R, [(.6, -1.2, .1), (2.4, -.9, .35)], .12, .08, DRIFT_D)
    chain(mb, R, [(.9, -.95, 1.35), (1.4, -1.35, .3), (2.3, -1.6, .06)])
    return mb, [((-2.8, -1.1, 0), (1.0, 1.1, 1.8)), ((1.0, -.9, 0), (2.7, .9, 1.0))]

def hewn_block(mb, R, c, size):
    """Concio libero: parallelepipedo smussato con gli angoli consumati e la pietra del muro su ogni faccia."""
    h = [q/2 for q in size]; bev = min(.05, min(size)*.18); P_ = []
    for corner in ((sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)):
        p = [corner[i]*(h[i]-R.uniform(0, .025)) for i in range(3)]
        for ax in range(3): P_.append(Vector([c[i]+p[i]-(0 if i == ax else corner[i]*bev) for i in range(3)]))
    bm = bmesh.new(); [bm.verts.new(p) for p in P_]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); cell = R.choice(STONES); ou, ov = R.uniform(.1, .3), R.uniform(.1, .3); vs, F, us, cs = [], [], [], []
    for f in bm.faces:
        n = f.normal; i, j = [k for k in range(3) if k != max(range(3), key=lambda k: abs(n[k]))]; k0 = len(vs); shade = 1.08 if n.z > .5 else .82 if n.z < -.5 else .96
        for v in f.verts: vs.append(v.co.copy()); us.append(uv(cell, ou+(v.co[i]-c[i])*.55+.25, ov+(v.co[j]-c[j])*.55+.2)); cs.append(shade)
        F.append(tuple(range(k0, len(vs))))
    bm.free(); mb.add(vs, F, us, cs, smooth=False)

def coast_ruin_arch(R):
    """Arco di pietra in rovina con la catena: due piloni a conci, ghiera, gradini. Passaggio largo 1,9 m, alto 3 m."""
    mb = MB()
    def block(x, y, z, sx, sy, sz):
        with tint(mb, R.choice(('#8E9EA4', '#7E929C', '#A0ACA8', '#74868E'))): hewn_block(mb, R, (x+R.uniform(-.025, .025), y+R.uniform(-.025, .025), z), (sx-.02, sy, sz-.02))
    for sx in (-1, 1):
        for i in range(8):
            w = .92 if i < 2 else .76 if i < 7 else .9
            z = i*.36+.18
            if i % 2: block(sx*1.38-w/4, 0, z, w/2, .8, .36); block(sx*1.38+w/4, 0, z, w/2, .8, .36)
            else: block(sx*1.38, 0, z, w, .82, .36)
        block(sx*1.38, 0, 2.94, .98, .94, .18)
        for i in range(3): block(sx*1.38, -.62-i*.26, .3-i*.11, .9-i*.08, .28, .2)
    for i in range(11):
        a = math.pi*(i+.5)/11; c = Vector((math.cos(a)*1.17, 0, 2.15+math.sin(a)*1.02))
        with put(mb, c.x, c.y, c.z, 0, 0, 90-math.degrees(a)), tint(mb, R.choice(('#8E9EA4', '#A0ACA8', '#B0B8B0'))): hewn_block(mb, R, (0, 0, 0), (.34, .74, .36))
    for x, z, w in ((-1.45, 3.22, .9), (-.55, 3.38, .8), (.3, 3.42, .9), (1.35, 3.2, .75), (-.9, 3.66, .55)): block(x, 0, z, w, .72, .3)
    chain(mb, R, [(-.72, -.42, 3.0), (-.66, -.44, 1.9), (-.78, -.42, 1.35)])
    for x, y, r, k in ((-2.0, -.3, .7, 5), (2.0, .2, .75, 5), (1.7, -.9, .4, 3)): rocks(mb, R, x, y, r, k)
    for sx in (-1, 1):
        for _ in range(L3(40, 16, 6)): blade(mb, R, (sx*R.uniform(.95, 1.8), R.choice((-.45, .45)), R.uniform(0, .5)), R.uniform(.12, .3), L3(.04, .06, .1), .6, R.uniform(0, 6.28), 0, .7)
    silver_log(mb, R, [(1.7, -.7, .08), (2.7, -.3, .5)], .11, .06)
    return mb, [((sx*1.38-.46, -.42, 0), (sx*1.38+.46, .42, 3.0)) for sx in (-1, 1)]

def coast_driftlog(R):
    """Tronco spiaggiato, legato, con i denti di cane. 2,8 m."""
    mb = MB()
    silver_log(mb, R, [(-1.35, 0, .2), (-.3, .06, .27), (.6, -.04, .25), (1.35, .05, .18)], .26, .19)
    silver_log(mb, R, [(-.5, .05, .34), (-.9, .5, .5), (-1.15, .75, .78)], .11, .04); silver_log(mb, R, [(.35, -.05, .36), (.75, -.34, .62)], .09, .04)
    wrap(mb, .55, -.02, .25, .0, 1)
    for x in (.52, .6, .68): cord(mb, [Vector((x, math.cos(a)*.25, .25+math.sin(a)*.25)) for a in (2*math.pi*i/14 for i in range(15))], .026)
    rocks(mb, R, -1.0, -.35, .24, 3); shells_at(mb, R, -1.4, 1.4, -.55, -.3, L3(6, 3, 0))
    return mb, [((-1.35, -.26, 0), (1.35, .26, .5))]

def coast_driftroot(R):
    """Ceppaia rovesciata sbiancata, con le radici in aria."""
    mb = MB()
    silver_log(mb, R, [(-1.0, 0, .22), (.05, 0, .38), (.35, 0, .55)], .22, .33)
    for i in range(11):
        a = i*2*math.pi/11+R.uniform(-.2, .2); L_ = R.uniform(.55, .95)
        p0 = Vector((.35, 0, .55)); p1 = p0+Vector((R.uniform(.2, .4), math.cos(a)*L_*.5, math.sin(a)*L_*.45)); p2 = p1+Vector((R.uniform(.05, .35), math.cos(a+R.uniform(-.6, .6))*L_*.45, math.sin(a)*L_*.4)); p2.z = max(.03, p2.z); p1.z = max(.05, p1.z)
        silver_log(mb, R, [p0, p1, p2], .12, .03)
    rocks(mb, R, .2, -.5, .26, 3)
    return mb, [((-1.0, -.35, 0), (.9, .35, .8))]

def coast_stump(R):
    """Ceppo cavo con le radici e una cima legata."""
    mb = MB()
    with tint(mb, '#9A7A58'):
        lathe(mb, rounded([(.56, 0, .55), (.40, .16, .8), (.33, .5, 1.), (.34, .86, 1.05), (.36, .9, 1.2), (.26, .9, .9), (.22, .55, .35), (.0, .5, .25)]), WOODS[0], n=L3(20, 12, 8), wob=.09, rep=4)
    for i in range(6):
        a = i*1.05+R.uniform(-.25, .25)
        silver_log(mb, R, [(math.cos(a)*.3, math.sin(a)*.3, .24), (math.cos(a)*.66, math.sin(a)*.66, .09), (math.cos(a+.2)*.95, math.sin(a+.2)*.95, .01)], .13, .03, '#9A7A58')
    wrap(mb, 0, 0, .56, .37, 4)
    for _ in range(L3(26, 10, 4)):
        a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.5, math.sin(a)*.5, .02), R.uniform(.08, .2), L3(.035, .05, .09), .6, R.uniform(0, 6.28), 0, .8)
    return mb, [((-.42, -.42, 0), (.42, .42, .9))]

if "spray_crown" not in globals(): exec(compile(open(f"{HERE}/spray_crown.py").read(), "spray_crown.py", "exec"), globals())   # chiome di rametti dipinti
def leaf_pad(mb, R, c, r, h, col, k):
    """Cuscino di chioma: tante foglioline su una cupola schiacciata."""
    c = Vector(c)
    with tint(mb, col): lathe(mb, [(r*.55, -h*.12, .5), (r*.82, h*.1, .72), (r*.55, h*.55, .95), (0, h*.72, 1.05)], PLASTER, c=(c.x, c.y, c.z), n=L3(14, 9, 6), wob=.3)
    for _ in range(L3(k, k//2, k//5)):
        a = R.uniform(0, 6.28); d = R.random()**.45*r; p = c+Vector((math.cos(a)*d, math.sin(a)*d, h*max(0, 1-(d/r)**2)*.7*R.uniform(.5, 1.1)-.02))
        s = L3(.085, .13, .24)*R.uniform(.7, 1.3); u = Vector((math.cos(a+R.uniform(-.8, .8)), math.sin(a+R.uniform(-.8, .8)), R.uniform(-.25, .45))); w = u.cross(Vector((0, 0, 1))).normalized()*s*.42
        with tint(mb, col): mb.add([p, p+u*s*.55+w, p+u*s*1.2, p+u*s*.55-w], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .4, .2), uv(PLASTER, .4, .45), uv(PLASTER, .2, .45)], [.75, 1.05, 1.2, 1.05], smooth=False)

def coast_windpine(R):
    """Pino del vento contorto sugli scogli, chioma verde acqua a palchi. 4,5 m."""
    R.seed(900+515*31)                                                                              # il seme con cui il pezzo sta nel gioco: la sua riga in ALL si e' spostata
    mb = MB(); old = MB(); pads = []                                                               # `old` consuma i sorteggi della chioma di prima e tiene fermo il legno
    trunk = [(0, 0, .1), (-.35, .05, .9), (.3, -.05, 1.6), (.55, .05, 2.4), (-.05, 0, 3.05), (-.3, -.05, 3.7)]
    silver_log(mb, R, trunk, .30, .09, '#9A7A58')
    for a, pts, pr in ((2, [(1.2, -.1, 1.95), (1.75, -.15, 2.05)], .95), (3, [(1.2, .25, 3.0), (1.5, .3, 3.2)], .8), (4, [(-.9, -.15, 3.3), (-1.55, -.2, 3.35)], .9), (1, [(-1.0, .3, 1.55), (-1.35, .4, 1.62)], .62)):
        silver_log(mb, R, [trunk[a]]+pts, .11, .04, '#9A7A58')
        end = Vector(pts[-1])
        for dx, dy, s in ((0, 0, 1.), (-pr*.55, .2, .66), (pr*.45, -.25, .6)):
            leaf_pad(old, R, (end.x+dx, end.y+dy, end.z+.04), pr*s*.82, .42*s+.1, R.choice(('#1F6E70', '#27807C', '#1C5C66')), int(150*s)); pads.append(((end.x+dx, end.y+dy, end.z+.10), (pr*s*.95, pr*s*.95, .32*s+.08)))
    for dx, dz, pr in ((0, 0, .95), (.55, -.2, .6), (-.55, -.15, .55)):
        leaf_pad(old, R, (-.3+dx, -.05, 3.78+dz), pr, .5, R.choice(('#27807C', '#2F8A80')), int(170*pr)); pads.append(((-.3+dx, -.05, 3.86+dz), (pr*1.08, pr*1.08, .42)))
    spray_crown('coast_windpine', 'floe_flora', FULL_FLOE, pads, .42, 6.0, low=-.6, fit=.94, hang=.05, tufts=.8, side=.25, room=(0., .035, 0.))
    for i in range(6):
        a = i*1.05+.3; silver_log(mb, R, [(0, 0, .45), (math.cos(a)*.55, math.sin(a)*.55, .2), (math.cos(a)*1.0, math.sin(a)*1.0, .02)], .14, .03, '#9A7A58')
    rocks(mb, R, .1, 0, .9, 8)
    return mb, [((-.45, -.4, 0), (.45, .4, 2.2))]

def lit_blades(fn):
    """L'erba a doppia faccia nel gioco e' nera vista da dietro (normale girata verso terra): qui ogni filo diventa due facce opposte sulla superficie del kit."""
    def go(R):
        mb, boxes = fn(R); grass = [i for i, m in enumerate(mb.m) if m == 1]
        for i in grass[1:]:                                                       # il primo filo resta erba: il kit vuole quella superficie
            f = mb.f[i]; k = len(mb.v); mb.v += [mb.v[q].copy() for q in f]; mb.c += [tuple(min(1., c*1.25) for c in mb.c[q]) for q in f]
            for q in f: mb.c[q] = tuple(min(1., c*1.25) for c in mb.c[q])
            mb.m[i] = 0; mb.sm[i] = False; mb.f.append([k+j for j in range(len(f))][::-1]); mb.uv.append(list(mb.uv[i])[::-1]); mb.m.append(0); mb.sm.append(False)
        return mb, boxes
    return go

def coast_kelp(R):
    """Mucchio di alghe brune con le vesciche, lasciato dalla marea."""
    mb = MB()
    for _ in range(L3(26, 12, 5)):
        a = R.uniform(0, 6.28); r0 = R.uniform(0, .18); p = Vector((math.cos(a)*r0, math.sin(a)*r0, R.uniform(.08, .3)))
        d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0)); pts = [p]
        for i in range(1, 5): pts.append(p+d*i*R.uniform(.12, .2)+side*math.sin(i*1.8+a)*.09+Vector((0, 0, max(.012-p.z, -i*R.uniform(.05, .09)))))
        with tint(mb, R.choice(KELP)):
            for i, (u, v) in enumerate(zip(pts, pts[1:])):
                w0, w1 = side*(.055-i*.009), side*(.046-i*.009)
                mb.add([u-w0, u+w0, v+w1, v-w1], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .2, i*.2), uv(PLASTER, .3, i*.2), uv(PLASTER, .3, i*.2+.2), uv(PLASTER, .2, i*.2+.2)], [.8, 1.1, 1.15, .85], smooth=False)
    for _ in range(L3(9, 4, 0)):
        a = R.uniform(0, 6.28); d = R.uniform(.05, .32)
        with put(mb, math.cos(a)*d, math.sin(a)*d, .22-d*.3, math.degrees(a), R.uniform(40, 90)), tint(mb, '#4E7A3A'): lathe(mb, [(0, 0, .7), (.04, .05, 1), (.052, .1, 1.2), (.02, .16, 1), (0, .17, .9)], PLASTER, n=8)
    shells_at(mb, R, -.5, .5, -.5, .5, L3(4, 2, 0))
    return mb, [((-.3, -.3, 0), (.3, .3, .18))]

def coast_anemones(R):
    """Pozza nello scoglio con anemoni corallo e azzurri."""
    mb = MB()
    with tint(mb, '#46606E'): lathe(mb, [(.62, 0, .6), (.6, .2, .95), (.5, .26, 1.15), (.40, .2, .7), (.0, .12, .5)], STONES[0], n=L3(14, 10, 7), wob=.16)
    with tint(mb, '#3FA6AE'): lathe(mb, [(.44, .205, 1.05), (0, .208, .8)], PLASTER, n=L3(18, 12, 8))
    for x, y, col, s in ((-.18, .12, ANEM, 1.2), (.17, .18, '#9A8FD0', .95), (.05, -.12, '#8FC4DA', .8), (-.3, -.16, '#F08A50', .7)):
        with tint(mb, col): lathe(mb, [(.05*s, .16, .6), (.07*s, .26, .9), (.05*s, .3, 1.1), (0, .31, 1.)], PLASTER, c=(x, y, 0), n=L3(10, 7, 5))
        for i in range(L3(22, 10, 5)):
            a = i*2.4; o = .035*s+.035*s*(i % 3)/2
            p = Vector((x+math.cos(a)*o, y+math.sin(a)*o, .29)); q = p+Vector((math.cos(a)*.09*s, math.sin(a)*.09*s, .10*s+.04*(i % 2)))
            with tint(mb, col): log(mb, R, p, q, .013*s, .008*s, wob=.1, seg=1)
    rocks(mb, R, .55, -.25, .22, 3)
    return mb, [((-.55, -.55, 0), (.55, .55, .26))]

def coast_thrift(R):
    """Cuscino d'armeria dai capolini corallo."""
    mb = MB()
    for _ in range(L3(120, 50, 16)):
        a = R.uniform(0, 6.28); d = R.random()**.5*.3
        blade(mb, R, (math.cos(a)*d, math.sin(a)*d, .03), R.uniform(.12, .26), L3(.014, .024, .05), R.uniform(.2, .6), a+R.uniform(-.5, .5), 0, .6)
    for _ in range(L3(18, 10, 4)):
        a = R.uniform(0, 6.28); d = R.random()**.5*.26; p = Vector((math.cos(a)*d, math.sin(a)*d, .05)); q = p+Vector((math.cos(a)*d*.3, math.sin(a)*d*.3, R.uniform(.2, .34)))
        with tint(mb, '#5E7A4A'): log(mb, R, p, q, .006, .005, wob=.05, seg=1)
        with put(mb, q.x, q.y, q.z), tint(mb, R.choice(('#F08068', '#E86A58', '#F59A80'))): lathe(mb, [(0, -.012, .7), (.03, 0, 1), (.026, .022, 1.2), (0, .034, 1.15)], PLASTER, n=L3(9, 6, 4))
    rocks(mb, R, 0, 0, .2, 2)
    return mb, [((-.25, -.25, 0), (.25, .25, .2))]

def coast_succulent(R):
    """Pianta grassa verde acqua a dita, con un sasso."""
    mb = MB()
    for i in range(L3(16, 9, 5)):
        a = i*2.4; d = R.uniform(0, .17); p = Vector((math.cos(a)*d, math.sin(a)*d, .02))
        q = p+Vector((math.cos(a)*d*.9, math.sin(a)*d*.9, R.uniform(.16, .42))); r = R.uniform(.038, .055); col = R.choice(SUCC)
        m = p.lerp(q, .6)
        with tint(mb, col):
            log(mb, R, p, m, r*.8, r, wob=.08, seg=1, ends=(0, 0)); log(mb, R, m, q, r, r*.55, wob=.08, seg=1, ends=(0, 1))
            if C.lod == 0 and i % 2: s = m+Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), R.uniform(.06, .14))); log(mb, R, m, s, r*.7, r*.45, wob=.08, seg=1, ends=(0, 1))
    rocks(mb, R, .2, -.15, .2, 2)
    return mb, [((-.25, -.25, 0), (.25, .25, .35))]

def coast_lavender(R):
    """Lavanda di mare: steli sottili e nuvole di fiorellini azzurri sopra un ciuffo di foglie."""
    mb = MB()
    for _ in range(L3(60, 26, 9)):
        a = R.uniform(0, 6.28); d = R.random()*.14
        blade(mb, R, (math.cos(a)*d, math.sin(a)*d, 0), R.uniform(.14, .26), L3(.03, .045, .08), R.uniform(.5, .9), a, 0, .6)
    for i in range(L3(15, 9, 5)):
        a = i*2.4; e = Vector((math.cos(a)*R.uniform(.05, .34), math.sin(a)*R.uniform(.05, .34), R.uniform(.34, .66)))
        with tint(mb, '#7A7258'): log(mb, R, (0, 0, .02), e, .009, .006, wob=.1, seg=2)
        for _ in range(L3(14, 6, 3)):
            q = e+Vector((R.gauss(0, .045), R.gauss(0, .045), R.gauss(0, .03))); s = L3(.022, .034, .055)
            with tint(mb, R.choice(('#9AA8E0', '#B8C4F0', '#8490CC'))): mb.add([q+Vector((-s, 0, 0)), q+Vector((0, -s, 0)), q+Vector((s, 0, 0)), q+Vector((0, s, 0)), q+Vector((0, 0, s*.7))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .3, .3)]*5, [.85, .9, .85, .9, 1.15], smooth=False)
    return mb, [((-.2, -.2, 0), (.2, .2, .3))]

LAND_N = {"coast_wreck": coast_wreck, "coast_anchors": coast_anchors, "coast_fallen_light": coast_fallen_light, "coast_ruin_arch": coast_ruin_arch,
          "coast_driftlog": coast_driftlog, "coast_driftroot": coast_driftroot, "coast_stump": coast_stump, "coast_windpine": coast_windpine,
          "coast_kelp": coast_kelp, "coast_anemones": coast_anemones, "coast_thrift": coast_thrift, "coast_succulent": coast_succulent, "coast_lavender": coast_lavender}
LAND_N = {n_: grassy(f_) for n_, f_ in LAND_N.items()}
LAND_N.update({n_: lit_blades(LAND_N[n_]) for n_ in ('coast_kelp', 'coast_succulent', 'coast_thrift')})
