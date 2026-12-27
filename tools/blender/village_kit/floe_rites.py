# ---------- The Floe: oggetti di rito e memoria (tavola concept 184): cerchio della memoria, conca di ghiaccio delle offerte, tamburo dell'aurora, corde annodate, amuleti
GLOW, FURG = '#9CFFC8', '#B4AC9E'
def disc(mb, R, p, r, th=.03, face=(0, -1, 0)):
    """Amuleto tondo forato con le linee incise."""
    p, f = Vector(p), Vector(face).normalized(); a = f.orthogonal().normalized(); b = f.cross(a)
    ring = [p+(a*math.cos(t)+b*math.sin(t))*r*.62 for t in (6.2832*i/L3(16, 10, 7) for i in range(L3(17, 11, 8)))]
    painted(mb, M_BONE, lambda: bone(mb, R, ring, [r*.40]*len(ring), TUSK, seg=2, flat=th/r))
    if C.lod == 0:
        for k in (.48, .66, .86): cord(mb, [p+f*(th*.62)+(a*math.cos(t)+b*math.sin(t))*r*k for t in (6.2832*i/18 for i in range(14))], r*.028, '#6A5A48')
def braid(mb, pts, r, col):
    cord(mb, pts, r, col)
    if C.lod == 0:
        for i in range(len(pts)-1):
            p, q = pts[i], pts[i+1]; m = max(1, int((q-p).length/(r*2.6)))
            for k in range(m): o = p.lerp(q, (k+.5)/m); cord(mb, [o+Vector((-r, 0, -r*.6)), o+Vector((0, -r*1.15, 0)), o+Vector((r, 0, r*.6))], r*.45, col)
def flame_cup(mb, R, p, s):
    """Coppa di pietra appesa a tre fili con la fiamma verde."""
    p = Vector(p)
    with tint(mb, '#A8A494'): lathe(mb, [(0, -s*.75, .7), (s*.62, -s*.62, .9), (s, -s*.08, 1.15), (s*.94, 0, 1.3), (s*.76, -s*.10, .8), (0, -s*.20, .6)], PLASTER, tuple(p), n=L3(18, 11, 7))
    cord(mb, [p+Vector((math.cos(a)*s*.99, math.sin(a)*s*.99, -s*.22)) for a in (6.2832*i/18 for i in range(19))], s*.05, DEEP)
    o = getattr(mb, 't', None); mb.t = None
    for k in range(L3(6, 3, 2)):
        cx, cy = R.uniform(-.4, .4)*s, R.uniform(-.3, .3)*s; hh = s*R.uniform(.7, 1.6); w = s*.24
        base = p+Vector((cx, cy, -s*.18))
        vs = [base+Vector((w*.6, 0, 0)), base+Vector((w, 0, hh*.3)), base+Vector((0, 0, hh)), base+Vector((-w, 0, hh*.3)), base+Vector((-w*.6, 0, 0))]
        mb.add(vs, [(4, 3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*5, [(.5, 1.5, .9), (.7, 1.7, 1.1), (1.3, 1.9, 1.6), (.7, 1.7, 1.1), (.5, 1.5, .9)], mat=2, smooth=False)
    mb.t = o
def pendant(mb, R, p, l, fur=False):
    p = Vector(p); braid(mb, [p, p-Vector((0, 0, l*.55))], .010, '#4A3424')
    painted(mb, M_BONE, lambda: bone(mb, R, [p-Vector((0, 0, l*.55)), p-Vector((0, 0, l*.66)), p-Vector((0, 0, l*.76))], (.034, .022, .034), TUSK, seg=3))
    ice_block(mb, R, p-Vector((0, 0, l*.85)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), l*.09, l*.07, l*.14, 1.1)
    if C.lod == 0:
        for i in range(40): a = R.uniform(0, 6.28); lam(mb, p-Vector((0, 0, l*.93)), Vector((math.cos(a)*.3, math.sin(a)*.3, -1)), l*.20, .016, hx(FURG if fur else '#5A4028'), R.uniform(.8, 1.2))
def floe_memory_ring(R):
    """Cerchio della memoria, 2,8 m: anello di legni e ossa su ghiaccio, pelliccia in cima, quattro coppe di fiamma verde e cristalli al centro."""
    mb = MB(); base_ice(mb, R, 1.05, .26)
    cz, r = 1.55, 1.02
    for sg in (-1, 1):
        fl_branch(mb, R, [(sg*.22, sg*.02, .34)]+[(sg*math.sin(t)*r, sg*.03, cz-math.cos(t)*r*1.08) for t in (.5, .95, 1.4, 1.85, 2.3, 2.75)]+[(-sg*.10, -sg*.03, cz+r*1.07)], .135, .085, ('#8E8270', '#7E7262')[sg > 0])
        for t in (.75, 1.55, 2.30):
            p = Vector((sg*math.sin(t)*r, sg*.03, cz-math.cos(t)*r*1.08)); tang = Vector((sg*math.cos(t), 0, math.sin(t))).normalized()
            fl_lash(mb, p, tang, .145, 6, .020)
            out = Vector((sg*math.sin(t), 0, -math.cos(t))); painted(mb, M_BONE, lambda: bone(mb, R, [p-out*.04+Vector((0, -.14, -.10)), p+out*.14+Vector((0, -.10, 0)), p+out*.30+Vector((0, -.06, .08))], (.070, .038, .075), TUSK, seg=4))
    top = Vector((0, 0, cz+r*1.08))
    def drape(u, v):
        t = lerp(-1.05, 1.05, u); p = Vector((math.sin(t)*r, -.14+.06*v, cz+math.cos(t)*r*1.08+.06)); return p-Vector((0, v*.04, (1-v)*0+v*(.62-.40*abs(u-.5)*2)))
    pelt(mb, R, drape, FURG, k=12, h=.16)
    pelt(mb, R, lambda u, v: drape(u, v*.85)+Vector((0, .24, 0)), DEEP, k=8, h=.10)
    disc(mb, R, (0, -.30, cz+r*.92), .17, .05); fl_lash(mb, (0, -.12, cz+r*1.08), (1, 0, 0), .10, 6, .016)
    ice_block(mb, R, Vector((0, -.30, cz+r*.60)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), .10, .08, .16, 1.2)
    for x, z, s, y in ((-.52, cz-.20, .20, -.12), (.52, cz-.28, .20, -.12), (-.02, cz+.22, .165, -.20), (-.10, cz-.14, .14, .14)):
        hang = Vector((x, y, z)); anchor = Vector((x*.9, y*.5, cz+math.sqrt(max(.01, 1-(x*.9/r)**2))*r*1.0))
        braid(mb, [anchor, hang+Vector((0, 0, s*2.5))], .014, '#4A3424')
        painted(mb, M_BONE, lambda: ball(mb, R, hang+Vector((0, 0, s*2.4)), .040, TUSK, n=8))
        for k in range(3): a = 2.094*k+.5; cord(mb, [hang+Vector((0, 0, s*2.4)), hang+Vector((math.cos(a)*s*.96, math.sin(a)*s*.96, -.01))], .007, '#4A3424')
        flame_cup(mb, R, hang, s)
    for sg in (-1, 1): pendant(mb, R, (sg*1.02, -.12, cz+(.30 if sg < 0 else -.05)), .72 if sg < 0 else .95)
    for y in (-.30, .28): woody(mb, R, [(-.85, y, .36), (0, y*1.1, .42), (.85, y, .34)], .085, .075, '#6E6254', n=10, groove=.2, tip=False)
    for i in range(8):
        a = 6.2832*i/8; stone_(mb, R, (math.cos(a)*.26, math.sin(a)*.22-.04, .52), (.24, .18, .20), math.degrees(a)+90, '#C8BCA4')
    for x, y, h, tx in ((0, -.02, .60, 0), (-.14, -.06, .36, -.3), (.13, -.04, .40, .25), (.05, .08, .46, .05), (.45, -.52, .28, .2), (.56, -.46, .18, .5)):
        z = .58 if abs(x) < .3 else .30
        ice_block(mb, R, Vector((x, y, z+h*.45)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((tx, 0, 1)).normalized(), h*.22, h*.20, h, 1.1)
    disc(mb, R, (-.10, -.40, .48), .15, .06)
    pelt(mb, R, lambda u, v: Vector((lerp(.15, .92, u)+.1*v, lerp(-.30, -.82, v), lerp(.44, .26, min(1, v*1.6))+.02*math.sin(u*9))), FURG, k=8, h=.09)
    return mb, [((-1.2, -.7, 0), (1.2, .5, .6), 'rot', 0), ((-1.2, -.15, .6), (-.85, .15, 2.7), 'rot', 0), ((.85, -.15, .6), (1.2, .15, 2.7), 'rot', 0)]
def floe_offering_ice(R):
    """Conca di ghiaccio, 1,3 m, con pelliccia blu, sasso levigato, scheggia verde e amuleto."""
    mb = MB()
    n = 9
    for i in range(n):
        a = 6.2832*(i+R.uniform(-.2, .2))/n; h = .44*R.uniform(.8, 1.15) if math.sin(a) > -.55 else .26
        fl_block(mb, R, (math.cos(a)*.48, math.sin(a)*.44, h*.5), .34, .30, h, .88)
    fl_block(mb, R, (0, 0, .12), .72, .66, .24, .95)
    pelt(mb, R, lambda u, v: (lambda a, k: Vector((math.cos(a)*k*.40, math.sin(a)*k*.36-.04, .27-.10*max(0, k-.7)+.015*math.sin(a*7))))(6.2832*u, v*(1+.18*math.sin(u*25))), DEEP, k=9, h=.08)
    with tint(mb, FURG): fl_cushion(mb, R, (0, .0, .285), .44, .38, .06, FURG, 420)
    stone_(mb, R, (-.10, -.08, .35), (.26, .20, .11), 20, '#6E7E98'); disc(mb, R, (.14, -.10, .345), .085, .03, (0, -.2, 1))
    flame_cup(mb, R, (.0, .08, .33), .035)
    ice_block(mb, R, Vector((.0, .06, .43)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((.2, 0, 1)).normalized(), .09, .08, .22, 1.4)
    woody(mb, R, [(-.12, .14, .32), (.20, .12, .36), (.40, .06, .42)], .035, .028, '#8E8270', n=8, tip=False)
    cord(mb, [Vector((.30, .06, .42)), Vector((.36, -.20, .36)), Vector((.46, -.42, .30)), Vector((.48, -.52, .10))], .012, '#3A2A1C'); pendant(mb, R, (.48, -.52, .28), .24)
    snow_pads(mb, R, 0, 0, .62, 5, .08); shards(mb, R, 0, 0, .66, 6, .2)
    return mb, [((-.68, -.62, 0), (.68, .62, .45), 'rot', 0)]
def floe_aurora_drum(R):
    """Grande tamburo, 1,5 m di diametro, con l'aurora dipinta, tiranti d'osso, pelliccia e mazza."""
    mb = MB(); r, h = .74, .52; N = L3(36, 22, 14)
    with tint(mb, '#8E8270'): sheet(mb, lambda u, v: Vector((math.cos(6.2832*u)*r*(.97+.03*v), math.sin(6.2832*u)*r*(.97+.03*v), .04+v*(h-.04))), N, L3(3, 2, 1), PLASTER, lambda u, v: .85+.3*n3((u*40, v*5, 2), 1.))
    def skin(u, v): a = 6.2832*u; k = v*r*1.03; return Vector((math.cos(a)*k, math.sin(a)*k, h+.085*(1-v*v)+.008*math.sin(a*5)*v))
    def paint_at(x, y):                                                                            # l'aurora e' dipinta sulla pelle: stessa superficie, colore diverso (strisce sottili sopra verrebbero coperte dal contorno)
        for y0, amp, w, col, x0, x1 in ((-.06, .10, .16, '#2A64A8', -.66, .66), (-.30, .09, .09, '#2A64A8', -.56, .50), (.14, .11, .05, '#4A90C8', -.60, .58), (.30, .08, .09, '#58D890', -.20, .56)):
            if x0 < x < x1 and abs(y-y0-amp*math.sin(x*5.2)) < w/2*math.sin(math.pi*(x-x0)/(x1-x0))**.4: return col
        return '#2A64A8' if math.hypot(x-.46, y-.08) < .09 else None
    nu, nv = L3(128, 48, 16), L3(44, 16, 5); o = getattr(mb, 't', None); mb.t = None; vs, cs, fs = [], [], []
    for i in range(nu):
        for j in range(nv):
            q = [skin((i+a_)/nu, (j+b_)/nv) for a_, b_ in ((0, 0), (0, 1), (1, 1), (1, 0))] if j else [skin(i/nu, 0), skin(i/nu, 1/nv), skin((i+1)/nu, 1/nv)]
            cs += [tuple(z*(.95+.12*n3((v_.x*9, v_.y*9, 4), 1.)) for z in hx(paint_at(v_.x, v_.y) or '#DCD0B4')) for v_ in q]
            fs.append(tuple(range(len(vs), len(vs)+len(q)))); vs += q
    mb.add(vs, fs, [uv(PLASTER, .3+v_.x*.3, .5+v_.y*.3) for v_ in vs], cs, mat=3, smooth=True); mb.t = o
    with tint(mb, '#D0C2A4'): sheet(mb, lambda u, v: (lambda a: Vector((math.cos(a)*r*(1.03+.012*v), math.sin(a)*r*(1.03+.012*v), h-v*(.11+.03*math.sin(a*11)))))(6.2832*u), N, 2, PLASTER, .92)
    M = 16
    for i in range(M):
        a, b = 6.2832*i/M, 6.2832*(i+.5)/M; c = 6.2832*(i+1)/M
        P_ = lambda t, z: Vector((math.cos(t)*r*1.045, math.sin(t)*r*1.045, z))
        cord(mb, [P_(a, h-.12), P_(b, .10), P_(c, h-.12)], .013, '#3A2A1C')
        if i % 4 == 2: painted(mb, M_BONE, lambda: bone(mb, R, [P_(a, .06)*1.04, P_(a, h*.45)*1.06, P_(a, h*.80)*1.04], (.060, .034, .060), TUSK, seg=4))
    for z in (.08, .16): cord(mb, [Vector((math.cos(t)*r*1.02, math.sin(t)*r*1.02, z)) for t in (6.2832*i/N for i in range(N+1))], .022, '#5A4430')
    pelt(mb, R, lambda u, v: (lambda a: Vector((math.cos(a)*r*(1.07+.05*v), math.sin(a)*r*(1.07+.05*v), h-.06-v*(.36-.20*abs(u-.5)*2))))(lerp(-1.75, -.75, u)), FURG, k=9, h=.11)
    if C.lod == 0: stitches(mb, (-.30, -.40, h+.085*(1-.45)+.02), (1, 0, 0), (0, 1, 0), .24, .20, '#4A3A2A')
    woody(mb, R, [(.82, -.66, .06), (1.04, -.42, .06), (1.18, -.24, .07)], .038, .045, '#8E8270', n=9, tip=False)
    fl_cushion(mb, R, (.78, -.70, .09), .20, .18, .17, '#C8BCA8', 160); fl_lash(mb, (.86, -.62, .07), (1, 1, 0), .052, 3, .012)
    return mb, [((-.8, -.8, 0), (.8, .8, .58), 'rot', 0)]
def fl_coil(mb, R, c, a, b, turns, r, col):
    """Matassa a otto stesa a terra con il nodo in mezzo."""
    c = Vector(c)
    for k in range(turns):
        s = 1-.10*k; off = Vector((R.uniform(-.015, .015), R.uniform(-.015, .015), r*1.3*(k % 3)))
        pts = [c+off+Vector((math.sin(t)*a*s, math.sin(2*t)*b*s*.55+math.sin(t)*R.uniform(-.004, .004), .0)) for t in (6.2832*i/L3(34, 22, 12) for i in range(L3(35, 23, 13)))]
        braid(mb, pts, r, col)
    for k in range(L3(5, 3, 2)):
        x = (k-2)*r*1.7; braid(mb, [c+Vector((x+math.sin(t)*r, math.cos(t)*b*.30, r*2.6+math.sin(t*2)*r)) for t in (6.2832*i/10 for i in range(11))], r, col)
def floe_rope_coils(R):
    """Tre matasse di corda annodata (blu notte, canapa, intrecciata) con anelli d'osso e perle."""
    mb = MB()
    fl_coil(mb, R, (-.55, .14, .035), .46, .22, 4, .026, DEEP); painted(mb, M_BONE, lambda: bone(mb, R, [(-1.02, -.02, .04), (-.90, -.10, .05), (-.78, -.18, .04)], (.055, .028, .055), TUSK, seg=3))
    fl_coil(mb, R, (.20, -.10, .035), .44, .26, 4, .024, '#8A7454'); disc(mb, R, (.20, -.34, .06), .12, .05, (0, 0, 1))
    fl_coil(mb, R, (.86, .12, .035), .34, .14, 3, .022, '#34508A')
    for i in range(7): y = R.uniform(-.05, .02); cord(mb, [Vector((1.10, .10+y, .04)), Vector((1.32, .06+i*.035, .02)), Vector((1.46, .02+i*.05, .015))], .010, ('#34508A', '#8A7454', DEEP)[i % 3])
    disc(mb, R, (1.06, .08, .085), .08, .035, (0, 0, 1))
    return mb, [((-1.1, -.4, 0), (1.4, .42, .14), 'rot', 0)]
def floe_amulets(R):
    """Lastra di pietra chiara con gli amuleti d'osso incisi e i loro lacci."""
    mb = MB()
    stone_(mb, R, (0, 0, .13), (1.10, .72, .24), 6, '#7C8898')
    for x, y, rr in ((-.34, .10, .13), (.0, .16, .11), (.32, .06, .10), (-.18, -.16, .09), (.22, -.17, .12)):
        disc(mb, R, (x, y, .30), rr, .036, (0, -.1, 1))
        braid(mb, [Vector((x, y+rr, .305)), Vector((x+R.uniform(-.06, .06), y+rr+.10, .30)), Vector((x+R.uniform(-.1, .1), y+rr+.18, .27))], .008, '#4A3424')
        ice_block(mb, R, Vector((x, y-rr*.55, .33)), Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), .045, .04, .04, 1.3)
    pendant(mb, R, (.50, -.33, .30), .26, True); snow_pads(mb, R, 0, 0, .66, 5, .09)
    return mb, [((-.58, -.4, 0), (.58, .4, .3), 'rot', 0)]
FLOE_RITES = {n_: no_skirt(f_) for n_, f_ in (("floe_memory_ring", floe_memory_ring), ("floe_offering_ice", floe_offering_ice), ("floe_aurora_drum", floe_aurora_drum), ("floe_rope_coils", floe_rope_coils), ("floe_amulets", floe_amulets))}
