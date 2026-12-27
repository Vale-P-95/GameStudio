# ---------- botteghe di Narrows, tavola narrows-dettagli-1 (in alto): il cordaio e il pescivendolo, con ogni oggetto del concept
# coast_shop_ropes: banco sul fronte (-Y), timpano con la porta a sinistra (-X), rete appesa. coast_shop_fish: timpano sul fronte col pesce, secondo banco a destra (+X).
da_PINK, da_WOOD, da_WOOD2, da_DARK, da_ROPE, da_ROPE2, da_BRASS, da_STEEL, da_IRONC, da_TEAL, da_STONE = '#D9827A', '#8A5A36', '#70462C', '#4E3224', '#C99A4E', '#B5833C', '#C29446', '#AEB6BC', '#4C4440', '#1F6F72', ('#B4A690', '#9D9282', '#C3B298')

def da_tube(mb, pts, r, col, k=5, close=False, twist=False, cell=None):
    """Tubo lungo una spezzata (corde, ferri, ganci): r numero o lista, twist = chiari e scuri a spirale come i trefoli."""
    P_ = [Vector(p) for p in pts]; n = len(P_); k = L3(k, 3, 3); cell = cell or PLASTER; vs, cs, us = [], [], []
    for i, p in enumerate(P_):
        d = (P_[(i+1) % n if close else min(i+1, n-1)]-P_[(i-1) % n if close else max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else Vector((1, 0, 0)); t = s_.cross(d); rr = r[i] if isinstance(r, list) else r
        for j in range(k):
            a = 2*math.pi*j/k+(i*.7 if twist else 0); vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr); us.append(uv(cell, .2+.6*j/k, .2+.6*tri_wave(i*.37)))
            cs.append((.6 if (i+j) % 3 == 0 else 1.08) if twist else .92+.16*math.sin(a))
    m = n if close else n-1
    F = [(i*k+j, i*k+(j+1) % k, ((i+1) % n)*k+(j+1) % k, ((i+1) % n)*k+j)[::-1] for i in range(m) for j in range(k)]
    if not close: F += [tuple(range(k)), tuple(range((n-1)*k, n*k))[::-1]]
    with tint(mb, col): mb.add(vs, F, us, cs)

def da_ring(mb, c, r, th, col=da_ROPE, axis='z', n=13, twist=True, k=3, ry=None):
    """Anello chiuso (spira di cima, grillo, anello di ferro) attorno all'asse indicato."""
    n = L3(max(7, n*3//4), max(5, n*2//5), 5); c = Vector(c); ry = r if ry is None else ry
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n; u, v = math.cos(a)*r, math.sin(a)*ry
        pts.append(c+Vector({'z': (u, v, 0), 'y': (u, 0, v), 'x': (0, u, v)}[axis]))
    da_tube(mb, pts, th, col, k=k, close=True, twist=twist)

def da_coil(mb, R, x, y, z, r=.24, turns=3, th=.032, top=None, col=da_ROPE, tail=False):
    """Matassa di cima a spire sovrapposte; top = raggio dell'ultima spira (mucchio a cono)."""
    top = r*.92 if top is None else top
    if C.lod == 2:                                             # da lontano un tronco di cono pieno
        h = th*2+(turns-1)*th*1.65
        with tint(mb, col): lathe(mb, [(r+th, z, .7), (top+th, z+h, 1.1), (max(.02, top-th*3), z+h, .6)], PLASTER, c=(x, y, 0), n=8)
        return
    n = L3(turns, max(2, turns*2//3), max(1, turns//3))
    for i in range(n):
        t = i/max(1, n-1); rr = lerp(r, top, t)
        zz = z+th+t*(turns-1)*th*1.65
        da_ring(mb, (x+R.uniform(-.008, .008), y+R.uniform(-.008, .008), zz), rr, th*(1 if C.lod == 0 else 1.3), col if i % 3 else da_ROPE2, n=14)
        if rr > th*4 and C.lod == 0 and turns <= 2: da_ring(mb, (x, y, zz), rr-th*1.8, th*.9, col, n=12)
    if tail and C.lod < 2:
        a = R.uniform(0, 6.28)
        da_tube(mb, [(x+math.cos(a+i*.35)*(r+i*.05), y+math.sin(a+i*.35)*(r+i*.05), max(th, z+th*3-i*th*.9) if z < .3 else z+th) for i in range(6)], th*.85, col, twist=True)

def da_ball(mb, c, rx, ry, rz, col, n=12, m=8, cell=None):
    """Ellissoide liscio (guance dei bozzelli, corpo delle lanterne, frutti)."""
    n, m = L3(min(n, 8), 6, 4), L3(min(m, 4), 4, 3); cell = cell or WOODS[1]; c = Vector(c); vs, us, cs = [], [], []
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 2*math.pi*(i % n)/n; vs.append(c+Vector((math.sin(ph)*math.cos(th)*rx, math.sin(ph)*math.sin(th)*ry, -math.cos(ph)*rz))); us.append(uv(cell, i/n, .1+.8*j/m)); cs.append(.85+.3*j/m)
    w = n+1
    with tint(mb, col): mb.add(vs, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)], us, cs)

def da_block(mb, R, x, y, z, s=1., col='#B98A4A', hook=False, loop=True, rz=0):
    """Bozzello di legno: due guance, gola, staffa di ferro, perno, occhiello in cima; z = punto d'aggancio in alto. hook = gancio sotto."""
    with put(mb, x, y, z, rz):
        if loop: da_ring(mb, (0, 0, -.06*s), .045*s, .016*s, da_ROPE, 'x', 10, ry=.08*s)
        da_ring(mb, (0, 0, -.17*s), .04*s, .014*s, da_IRONC, 'y', 10, False, 4)
        cz = -.39*s
        for sg in (-1, 1): da_ball(mb, (0, sg*.045*s, cz), .14*s, .055*s, .19*s, col)
        with tint(mb, da_DARK): da_tube(mb, [(0, 0, cz+.17*s), (.09*s, 0, cz+.11*s), (.115*s, 0, cz), (.08*s, 0, cz-.12*s), (0, 0, cz-.17*s), (-.08*s, 0, cz-.12*s), (-.115*s, 0, cz), (-.09*s, 0, cz+.11*s)], .025*s, da_DARK, close=True)
        for sg in (-1, 1):
            da_tube(mb, [(0, sg*.103*s, cz+.2*s), (0, sg*.103*s, cz-.06*s)], .016*s, da_IRONC, k=4)
            da_ball(mb, (0, sg*.11*s, cz), .03*s, .018*s, .03*s, da_BRASS, 8, 6, IRON)
        if hook:
            zz = cz-.2*s
            da_ring(mb, (0, 0, zz-.03*s), .04*s, .017*s, da_IRONC, 'x', 10, False, 4)
            for i in range(L3(3, 2, 0)): da_ring(mb, (0, 0, zz-.08*s-i*.035*s), .034*s, .018*s, da_ROPE, 'z', 9)
            da_hook(mb, (0, 0, zz-.16*s), s*1.15, '#D8B46A')

def da_hook(mb, p, s=1., col=da_STEEL):
    """Gancio a J rastremato con l'occhio in cima; p = occhio."""
    p = Vector(p)
    da_ring(mb, p, .032*s, .012*s, col, 'y', 10, False, 4)
    q = [(0, -.03), (0, -.12), (.015, -.19), (.07, -.245), (.01, -.29), (-.07, -.27), (-.10, -.21), (-.095, -.16)]
    q = [(.0, -.03), (.0, -.10), (.04, -.17), (.06, -.235), (.03, -.285), (-.035, -.29), (-.085, -.245), (-.085, -.17)]
    da_tube(mb, [p+Vector((a*s, 0, b*s)) for a, b in q], [w*s for w in (.018, .024, .028, .030, .028, .024, .017, .004)], col, k=6)

def da_shackle(mb, x, y, z, s=1.):
    """Cappio di cima sulla trave, grillo d'acciaio e anello; z = sotto la trave."""
    da_ring(mb, (x, y, z+.02), .085, .02, da_ROPE, 'x', 12, ry=.11)
    da_tube(mb, [(x, y-.02, z-.07), (x, y, z-.2*s)], .018, da_ROPE, twist=True)
    da_ring(mb, (x, y, z-.26*s), .05*s, .017*s, da_STEEL, 'y', 12, False, 5, ry=.075*s)
    da_ring(mb, (x, y, z-.38*s), .06*s, .019*s, da_STEEL, 'y', 12, False, 5, ry=.065*s)

def da_lantern(mb, x, y, z, s=1.):
    """Lanterna di ottone col vetro acceso; z = base."""
    with put(mb, x, y, z, 0, 0, 0, s):
        with tint(mb, '#8C6A30'):
            lathe(mb, [(0, 0, .7), (.10, .0, .9), (.11, .04, 1.1), (.07, .07, .8)], IRON, n=L3(8, 6, 4))
            lathe(mb, [(.085, .26, .9), (.12, .28, 1.15), (.05, .35, 1.), (.02, .39, .8), (0, .395, .8)], IRON, n=L3(8, 6, 4))
        with tint(mb, '#FFB448'): lathe(mb, [(.065, .065, .8), (.088, .15, 1.), (.072, .265, .85)], FIRE, n=L3(8, 6, 4))
        if C.lod < 2:
            for i in range(4):
                a = math.pi/4+i*math.pi/2; c, s_ = math.cos(a), math.sin(a)
                da_tube(mb, [(c*.085, s_*.085, .05), (c*.102, s_*.102, .16), (c*.09, s_*.09, .28)], .009, '#7A5A28', k=3)
            da_ring(mb, (0, 0, .43), .045, .009, '#7A5A28', 'y', 9, False, 3)

def da_bracket_lantern(mb, R, x, y, z, out):
    """Lanterna a muro: piastra di ottone, braccio verso out (vettore) e lanterna appesa."""
    o = Vector(out).normalized(); p = Vector((x, y, z))
    with put(mb, x+o.x*.02, y+o.y*.02, z-.1, math.degrees(math.atan2(o.y, o.x))):
        with tint(mb, '#B08A45'): plank(mb, R, (0, 0, 0), (.04, .11, .36), long=2)
    da_tube(mb, [p, p+o*.2+Vector((0, 0, .03)), p+o*.27], .016, '#9A7838')
    da_tube(mb, [p+Vector((0, 0, -.2)), p+o*.18+Vector((0, 0, .0))], .012, '#9A7838')
    da_tube(mb, [p+o*.27, p+o*.27+Vector((0, 0, -.06))], .007, da_IRONC, k=3)
    q = p+o*.27; da_lantern(mb, q.x, q.y, q.z-.5, 1.05)

def da_beam(mb, R, a, b, r=.09, col=da_WOOD, sq=True):
    """Trave squadrata fra due punti qualsiasi."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length
    with tint(mb, col):
        M = d.to_track_quat('X', 'Z').to_matrix().to_4x4()
        plank(mb, R, (a+b)/2, (L, r*1.75, r*1.9), M, bev=r*.3)

def da_post(mb, R, x, y, h, r=.11, col=da_WOOD):
    """Pilastro squadrato su plinto di pietra, con i chiodi."""
    with tint(mb, R.choice(da_STONE)): hewn_block(mb, R, (x, y, .09), (r*3, r*3, .2))
    with tint(mb, col): plank(mb, R, (x, y, (h+.16)/2), (r*2, r*2, h-.16), long=2, bev=.035)
    if C.lod == 0:
        for sx, sy in ((-1, 0), (0, -1)): da_ball(mb, (x+sx*r, y+sy*r, h-.42), .028, .028, .028, da_IRONC, 6, 4, IRON)

def da_plaster(mb, R, w, h, z0):
    """Intonaco mosso, scuro in basso: griglia leggera senza crepe (i dettagli li danno travi e oggetti)."""
    st = L3(.5, 1., 4.); nx, nz = max(1, round(w/st)), max(1, round(h/st)); sd = R.uniform(0, 50)
    sheet(mb, lambda u, v: Vector((w*u, -.03*n3((u*w+sd, 0, v*h), 1.3)*(1 if 0 < u < 1 else 0), z0+h*v)), nx, nz, PLASTER, lambda u, v: lerp(.74, 1, min(1, v*2.6))*(1-.1*(v > .95))*(1+.07*n3((u*w*2+sd, v*h*2, 0), 1.)), lambda u, v: (tri_wave((u*w+sd)/4.), tri_wave((v*h+z0)/2.4)))

def da_wall(mb, R, a, b, h, col=da_PINK, stones=True):
    """Muro intonacato rosa a due facce da a a b (l'esterno e' a destra del verso), zoccolo di pietra."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b-a; L = d.length; rz = math.degrees(math.atan2(d.y, d.x))
    for p, ang, inner in ((a, rz, False), (b, rz+180, True)):
        with put(mb, p.x, p.y, 0, ang), put(mb, 0, -.07, 0):
            with tint(mb, '#A8645C' if inner else col): da_plaster(mb, R, L, h-.05, .05)
    with put(mb, a.x, a.y, 0, rz):
        with tint(mb, da_WOOD2):
            for z in (h, ):
                plank(mb, R, (L/2, 0, z), (L+.12, .19, .13))
        if stones and C.lod < 2:
            x = 0
            while x < L-.1:
                w = min(R.uniform(.28, .5), L-x)
                with tint(mb, R.choice(da_STONE)): hewn_block(mb, R, (x+w/2, -.02, .11), (w-.02, .2, .22))
                x += w

def da_door(mb, R, x, y, rz, w=1.02, h=2.2):
    """Porta di assi verde petrolio con telaio grosso, traverse e soglia."""
    with put(mb, x, y, 0, rz):
        with tint(mb, da_TEAL):
            for i in range(5): plank(mb, R, (-w/2+(i+.5)*w/5, -.11, h/2), (w/5-.012, .055, h-.02), long=2)
            for z in (.38, h-.5): plank(mb, R, (0, -.15, z), (w-.08, .03, .13))
        for z in (.38, h-.5):
            with tint(mb, da_IRONC): plank(mb, R, (-w*.25, -.172, z), (w*.45, .012, .045))
        da_ring(mb, (w*.3, -.17, 1.05), .05, .012, da_IRONC, 'y', 10, False, 4)
        with tint(mb, da_WOOD):
            for sg in (-1, 1): plank(mb, R, (sg*(w/2+.09), -.12, (h+.05)/2), (.15, .14, h+.05), long=2)
            plank(mb, R, (0, -.13, h+.12), (w+.56, .18, .18))
        with tint(mb, da_STONE[0]): hewn_block(mb, R, (0, -.26, .05), (w+.25, .34, .1))

def da_counter(mb, R, x0, x1, y, rz=0, depth=.56):
    """Banco: piano spesso di assi a quota .95, fronte di assi verticali, mensole. Fronte verso -Y locale, y = filo del muro."""
    L = x1-x0
    with put(mb, 0, 0, 0, rz):
        with tint(mb, da_WOOD2):
            n = L3(int(L/.24), int(L/.5), 3)
            for i in range(n): plank(mb, R, (x0+(i+.5)*L/n, y+.02, .45), (L/n-.012, .07, .76), long=2)
            plank(mb, R, ((x0+x1)/2, y-.02, .12), (L+.04, .12, .12)); plank(mb, R, ((x0+x1)/2, y-.02, .8), (L+.02, .1, .09))
        with tint(mb, '#9C6A40'):
            for k, dy in enumerate((-.19, .09)): plank(mb, R, ((x0+x1)/2, y+dy, .9), (L+.16-k*.04, depth/2-.012, .1), bev=.022)
        if C.lod < 2:
            with tint(mb, da_WOOD):
                for i in range(int(L/1.3)+1):
                    x = x0+.12+i*(L-.24)/max(1, int(L/1.3))
                    plank(mb, R, (x, y-.19, .73), (.09, .07, .36), Matrix.Rotation(-.72, 4, 'X'), long=2)

def da_shelves(mb, R, x0, x1, y, z=(.55, 1.12, 1.66, 2.18), d=.34):
    """Scaffale di legno scuro con fondale: fronte verso -Y."""
    with tint(mb, '#59382A'):
        n = L3(int((x1-x0)/.24), 3, 1)
        for i in range(n): plank(mb, R, (x0+(i+.5)*(x1-x0)/n, y+d/2, 1.2), ((x1-x0)/n-.008, .04, 2.36), long=2)
    with tint(mb, da_WOOD):
        for x in (x0, x1): plank(mb, R, (x, y, 1.2), (.09, d, 2.4), long=2)
        for zz in z: plank(mb, R, ((x0+x1)/2, y, zz), (x1-x0, d+.02, .055))

def da_jar(mb, R, x, y, z, r, col, stripe=da_ROPE2):
    with put(mb, x, y, z):
        with tint(mb, col): lathe(mb, [(r*.6, 0, .6), (r, r*.9, 1.1), (r*.5, r*1.85, .9), (r*.62, r*2.1, 1.15), (0, r*2.15, .7)], PLASTER, n=L3(9, 7, 5))
        if C.lod == 0: da_ring(mb, (0, 0, r*1.85), r*.55, r*.11, stripe, n=10)

def da_basket(mb, R, x, y, z, r, h):
    """Cesto intrecciato: fasce chiare e scure e orlo ritorto."""
    with put(mb, x, y, z):
        with tint(mb, '#A87C46'): lathe(mb, [(r*.7, 0, .6), (r*.86, h*.2, 1.1), (r*.84, h*.38, .65), (r*.97, h*.56, 1.12), (r*.93, h*.74, .65), (r*1.03, h*.95, 1.1), (r*.9, h*.95, .6), (r*.82, h*.75, .4), (0, h*.7, .35)], WICK, n=L3(14, 9, 6), rep=4, wob=.04)
        da_ring(mb, (0, 0, h), r*.98, r*.085, '#C49A5C', n=16)

def da_bottle(mb, x, y, z, s=1., col='#6E8E6A'):
    with put(mb, x, y, z), tint(mb, col): lathe(mb, [(0, 0, .6), (.055*s, .005, .8), (.06*s, .12*s, 1.15), (.022*s, .17*s, 1.), (.022*s, .23*s, 1.), (.03*s, .235*s, 1.2), (0, .24*s, .8)], PLASTER, n=L3(7, 5, 4))

def da_keg(mb, R, x, y, z, r=.12, h=.24, col=da_WOOD):
    """Barilotto a doghe coi cerchi di ferro."""
    with put(mb, x, y, z):
        with tint(mb, '#A86E40'): lathe(mb, [(0, 0, .6), (r*.85, .002, .7), (r*1.05, h*.5, 1.1), (r*.85, h, .9), (r*.72, h, .7), (r*.7, h*.9, .55), (0, h*.9, .7)], WOODS[1], n=L3(10, 7, 5), rep=3)
        for t, rr in ((.2, .97), (.8, .97)): da_ring(mb, (0, 0, h*t), r*rr, r*.07, '#57514E', 'z', 12, False, 3)

def da_crate(mb, R, x, y, w=.7, d=.55, h=.4, rz=0):
    """Cassa con le cantonali e la croce sui fianchi."""
    with put(mb, x, y, 0, rz):
        with tint(mb, '#9A6438'):
            for i in range(3):
                z = h*(i+.5)/3
                for sg in (-1, 1): plank(mb, R, (0, sg*d/2, z), (w, .035, h/3-.012)); plank(mb, R, (sg*w/2, 0, z), (.035, d, h/3-.012), long=1)
            plank(mb, R, (0, 0, h*.55), (w, d, .03))
        with tint(mb, da_WOOD2):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*w/2, sy*d/2, h/2), (.07, .07, h+.03), long=2)
            plank(mb, R, (0, -d/2-.025, h/2), (math.hypot(w, h)*.86, .02, .055), Matrix.Rotation(-math.atan2(h, w), 4, 'Y'))

def da_net(mb, f, nu, nv, col, r=.007, edge=True):
    """Rete a rombi su f(u, v), v = 0 in alto."""
    nu, nv = L3(nu, nu//2, 4), L3(nv, nv//2, 4); k = L3(1, 1.8, 3.5)
    def strand(a, b):
        m = L3(3, 2, 2); pts = []
        for i in range(m+1):
            t = i/m; u = a[0]+(b[0]-a[0])*t; v = a[1]+(b[1]-a[1])*t
            pts.append(f(u, v))
        da_tube(mb, pts, r*k, col, k=3)
    for s_ in (1, -1):
        for i in range(-nv, nu):
            u0 = i/nu; du = nv/nu
            t0 = max(0, -u0/du); t1 = min(1, (1-u0)/du)
            if t1-t0 < .06: continue
            a = (u0+du*t0, t0); b = (u0+du*t1, t1)
            if s_ < 0: a, b = (1-a[0], a[1]), (1-b[0], b[1])
            strand(a, b)
    if edge:
        for v in (0, 1): da_tube(mb, [f(i/10, v) for i in range(11)], .018*(1 if C.lod < 2 else 1.6), da_ROPE, twist=True)
        for u in (0, 1): da_tube(mb, [f(u, i/10) for i in range(11)], .016*(1 if C.lod < 2 else 1.6), da_ROPE, twist=True)

def da_apron(mb, R, x0, x1, y0, y1, hole=(-1.9, 1.9, -1.4, 1.8)):
    """Bordo di lastre irregolari attorno alla bottega, terra, sassi e ciuffi d'erba."""
    step = L3(.62, .85, 1.4); y = y0
    while y < y1-.2:
        d = min(step*R.uniform(.8, 1.1), y1-y); x = x0+R.uniform(-.1, .1)
        while x < x1-.2:
            w = min(step*R.uniform(.85, 1.4), x1-x)
            cx, cy = x+w/2, y+d/2
            edge = cx < hole[0] or cx > hole[1] or cy < hole[2] or cy > hole[3]
            corner = min(cx-x0, x1-cx)+min(cy-y0, y1-cy) < .6
            if edge and not corner and R.random() < .93:
                with tint(mb, R.choice(da_STONE)), put(mb, cx+R.uniform(-.03, .03), cy+R.uniform(-.03, .03), R.uniform(-.035, -.015), R.uniform(-7, 7)): hewn_block(mb, R, (0, 0, 0), (w-.06, d-.06, .09))
            x += w
        y += d
    for _ in range(L3(34, 14, 0)):
        side = R.randrange(4); t = R.random()
        px, py = ((lerp(x0, x1, t), y0), (lerp(x0, x1, t), y1), (x0, lerp(y0, y1, t)), (x1, lerp(y0, y1, t)))[side]
        with tint(mb, R.choice(da_STONE)): chunk(mb, R, (px+R.uniform(-.1, .1), py+R.uniform(-.1, .1), .02), (R.uniform(.09, .2), R.uniform(.08, .16), R.uniform(.05, .11)))

def da_tufts(mb, R, spots, h=.3):
    for x, y in spots:
        for _ in range(L3(16, 8, 3)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .07), .0), R.uniform(h*.5, h), L3(.028, .045, .09), R.uniform(.25, .8), R.uniform(0, 6.28), 0, .7)

def da_roof_surf(a0, a1, ye, ze, yr, zr, sag=.13, lift=.0, eyebrow=None):
    """Falda (colmo lungo X locale): gronda che si rialza alle punte, colmo insellato, eventuale 'sopracciglio' in gronda (centro u, mezza ampiezza, altezza)."""
    def f(u, v):
        e = (2*u-1)**2
        z = lerp(ze, zr, v**1.22)+sag*e**2*1.25+lift*e
        y = lerp(ye, yr, v)
        if eyebrow:
            uc, hw, hh = eyebrow; q = abs(u-uc)/hw
            if q < 1: z += hh*(math.cos(q*math.pi)*.5+.5)*(1-v)**1.5
        return Vector((lerp(a0, a1, u), y, z))
    return f

def da_roof(mb, R, surfs, col, cover, ridge_col, barge=da_WOOD):
    """Due falde f, con travi di bordo sui timpani, gronda, colmo a conci e punte rialzate."""
    for f in surfs:
        roof_face(mb, R, f, cover, col, .30, .29, .11, curved=L3(2, 2, 1))
        for u in (0, 1):
            n = L3(5, 3, 2); pts = [f(u, i/n)+Vector((0, 0, -.02)) for i in range(n+1)]
            for a, b in zip(pts, pts[1:]): da_beam(mb, R, a, b+(b-a).normalized()*.02, .085, barge)
            d = (pts[0]-pts[1]).normalized()
            da_beam(mb, R, pts[0]-d*.02, pts[0]+d*.2+Vector((0, 0, .09)), .1, barge)
        n = L3(8, 5, 3); pts = [f(i/n, 0)+Vector((0, 0, -.11)) for i in range(n+1)]
        for a, b in zip(pts, pts[1:]): da_beam(mb, R, a, b+(b-a).normalized()*.02, .05, da_WOOD2)
    f = surfs[0]; n = L3(11, 6, 4)
    pts = [f(i/n, 1)+Vector((0, 0, .1)) for i in range(n+1)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): da_beam(mb, R, a+Vector((0, 0, R.uniform(-.01, .02))), b-(b-a).normalized()*.02, .09, ridge_col)
    for i, sg in ((0, -1), (n, 1)):
        d = (pts[i]-pts[i-sg]).normalized()
        da_beam(mb, R, pts[i]-d*.1, pts[i]+d*.22+Vector((0, 0, .08)), .125, ridge_col)

# ---------------- cordaio ----------------
def da_shop_ropes(R):
    mb = MB(); X, YF, YB = 2.2, -1.55, 1.95
    zE, zR = 2.55, 3.8
    # pavimento e muri
    with tint(mb, '#7A5438'):
        n = L3(14, 7, 3)
        for i in range(n): plank(mb, R, (0, lerp(YF, YB, (i+.5)/n), .03), (2*X-.1, (YB-YF)/n-.012, .06))
    da_wall(mb, R, (X, YF+.95), (X, YB), 2.5)              # destra
    da_wall(mb, R, (X, YB), (-X, YB), 2.2)                 # retro
    da_wall(mb, R, (-X, YB), (-X, .45), 2.3)               # sinistra, parte chiusa con la rete
    da_wall(mb, R, (-1.55, .45), (-1.55, YF+.3), 2.62, stones=False)   # muro arretrato della porta
    da_wall(mb, R, (-1.55, .45), (-X, .45), 2.45, stones=False)
    da_door(mb, R, -1.55, -.45, -90)
    # pilastri e travi
    for x, y, h in ((-X, YF, 2.55), (X, YF, 2.55), (-X, .45, 2.55), (-X, YB, 2.25), (X, YB, 2.3)): da_post(mb, R, x, y, h)
    da_beam(mb, R, (-X-.15, YF, 2.4), (X+.25, YF, 2.4), .11)                 # architrave del banco (porta ganci e bozzelli)
    da_beam(mb, R, (-X, YF-.15, 2.52), (-X, .75, 2.52), .1)                   # catena del timpano
    da_beam(mb, R, (-X, -.1, 2.55), (-X, -.1, 3.72), .075)                    # monaco
    for sg in (-1, 1): da_beam(mb, R, (-X, -.1, 2.7), (-X, -.1+sg*.75, 3.22), .06)
    da_beam(mb, R, (-X, YF+.05, 2.55), (-X, -.1, 3.75), .075); da_beam(mb, R, (-X, -.1, 3.75), (-X, 1.45, 2.65), .075)
    for y, sg in ((YF, 1), (.45, -1)): da_beam(mb, R, (-X, y+sg*.05, 1.9), (-X, y+sg*.55, 2.47), .065)
    for x, sg in ((-X, 1), (X, -1)): da_beam(mb, R, (x+sg*.05, YF, 1.85), (x+sg*.55, YF, 2.34), .065)
    da_beam(mb, R, (X, YF, 2.4), (X, YB, 2.4), .08)
    # tetto di tegole marroni: falda davanti col sopracciglio sopra la lanterna, falda dietro lunga e bassa
    front = da_roof_surf(-X-.38, X+.42, YF-.2, 2.7, -.1, zR, sag=.13, eyebrow=(.42, .22, .34))
    back_ = da_roof_surf(-X-.38, X+.42, YB+.55, 2.2, -.1, zR, sag=.14)
    da_roof(mb, R, (front, back_), '#A8623A', 'shingle', '#8A5232')
    # timpano destro chiuso con assi
    for i in range(L3(9, 6, 3)):
        n = L3(9, 6, 3); y = lerp(YF+.2, YB-.3, (i+.5)/n); t = (y-YF)/(-.1-YF) if y < -.1 else (YB+.3-y)/(YB+.4); h = max(.1, min(1, t)*1.3)
        with tint(mb, da_WOOD2): plank(mb, R, (X, y, 2.45+h/2), (.06, (YB-YF-.5)/n-.01, h), long=2)
    # banco sul fronte, risvolto sull'angolo sinistro
    da_counter(mb, R, -X+.05, X-.02, YF)
    with tint(mb, '#9C6A40'): plank(mb, R, (-X-.13, YF+.14, .9), (.34, .8, .1), bev=.022)
    with tint(mb, da_WOOD2):
        for i in range(3): plank(mb, R, (-X-.05, YF+.02+i*.2, .45), (.07, .19, .76), long=2)
    # scaffali pieni dietro il banco
    da_shelves(mb, R, -.05, 2.05, -.35)
    da_shelves(mb, R, -1.4, -.2, .2)
    for x, z, r, t in ((.3, 1.69, .2, 3), (1.75, 2.2, .15, 2), (.35, 1.14, .14, 3), (1.6, .58, .2, 3), (.75, .58, .18, 2)): da_coil(mb, R, x, -.4, z, r, t, .028)
    for x, z in ((.72, 1.69), (1.0, 1.69)): da_ring(mb, (x, -.45, z+.14), .11, .035, da_ROPE, 'y', 12)
    da_hook(mb, (1.35, -.45, 2.0), .9); da_hook(mb, (1.6, -.45, 1.98), .75, da_IRONC)
    for i, (x, z, c) in enumerate(((.68, 1.14, '#6E8E6A'), (.83, 1.14, '#8AA08C'), (1.6, 1.14, '#5E7E6E'), (1.78, 1.14, '#A8884E'), (1.9, 1.69, '#6E8E6A'), (1.62, 1.69, '#B89A60'))): da_bottle(mb, x, -.42, z+.02, 1.+.15*(i % 3), c)
    for x, z in ((1.05, 1.14), (1.3, 1.14), (.55, 2.2), (.9, 2.2)): da_jar(mb, R, x, -.42, z+.02, .09, R.choice(('#9A6E3E', '#B08A4A', '#7E6A50')))
    for x, z in ((-1.1, 1.14), (-.55, 1.69), (-.95, .58), (-.5, 2.2)): da_keg(mb, R, x, .16, z+.02, .11, .22)
    for x, z in ((-.6, 1.14), (-1.05, 1.69), (-.55, .58)): da_coil(mb, R, x, .15, z, .15, 3, .028)
    # merce appesa all'architrave
    yb = YF-.15
    da_block(mb, R, -1.45, yb, 2.36, .95); da_ring(mb, (-1.45, YF, 2.4), .14, .026, da_ROPE, 'x', 12)
    da_tube(mb, [(-1.45, yb, 2.36), (-1.45, yb, 2.18)], .024, da_ROPE, twist=True)
    da_tube(mb, [(-.75, yb, 2.33), (-.75, yb, 2.2)], .026, da_ROPE, twist=True); da_ring(mb, (-.75, YF, 2.4), .14, .026, da_ROPE, 'x', 12)
    da_block(mb, R, -.75, yb, 2.2, 1.12, hook=True)
    for x, s in ((.35, 1.0), (.82, 1.1), (1.38, .9)): da_shackle(mb, x, yb, 2.33, s); da_ring(mb, (x, YF, 2.4), .14, .022, da_ROPE, 'x', 10)
    da_hook(mb, (.35, yb, 1.88), .8, '#D8B46A')
    da_block(mb, R, 1.8, yb, 2.36, .72); da_ring(mb, (1.8, YF, 2.4), .14, .022, da_ROPE, 'x', 10)
    # lanterna appesa sotto il sopracciglio
    da_tube(mb, [(-.45, YF-.3, 3.0), (-.45, YF-.3, 2.82)], .01, da_IRONC, k=3); da_beam(mb, R, (-.45, YF+.02, 3.0), (-.45, YF-.34, 3.0), .035)
    da_beam(mb, R, (-.45, YF+.02, 2.45), (-.45, YF+.02, 3.05), .05)
    da_lantern(mb, -.45, YF-.3, 2.4, 1.05)
    # sul banco
    top = .95
    da_lantern(mb, -X-.1, YF-.08, top, 1.15); da_lantern(mb, 1.93, YF-.08, top, 1.1)
    da_coil(mb, R, -1.5, YF-.1, top, .24, 5, .033, .2)
    da_bottle(mb, -1.5, YF-.1, top+.3, 1.25, '#B89658')
    da_coil(mb, R, -1.0, YF-.08, top, .19, 2, .03)
    da_ring(mb, (-.4, YF-.1, top+.03), .12, .032, da_ROPE, n=14); da_ring(mb, (-.4, YF-.1, top+.075), .05, .016, da_STEEL, 'y', 10, False, 4)
    da_coil(mb, R, .72, YF-.08, top, .27, 3, .037, .2)
    da_coil(mb, R, 1.35, YF+.02, top, .2, 5, .031, .1)
    da_bottle(mb, 1.62, YF+.04, top, 1.0, '#6E8E6A'); da_bottle(mb, .25, YF+.08, top, 1.2, '#7E9C8A'); da_keg(mb, R, 1.66, YF-.15, top, .07, .13)
    # cime che pendono dal banco
    da_tube(mb, [(-1.3, YF-.25, 1.0), (-1.22, YF-.4, .94), (-1.2, YF-.42, .72), (-1.12, YF-.42, .52), (-1.04, YF-.42, .5)], .026, da_ROPE, twist=True)
    da_ring(mb, (-.98, YF-.42, .49), .06, .02, da_STEEL, 'y', 10, False, 4)
    for dx, l in ((-.12, .62), (.06, .5)):
        da_ring(mb, (-X-.13+dx, YF-.3, .92-l/2), .09, .022, da_ROPE, 'y', 16, ry=l/2)
    da_tube(mb, [(-X-.16, YF-.1, .98), (-X-.16, YF-.3, .94), (-X-.16, YF-.32, .6)], .03, da_ROPE, twist=True)
    for z in (.25, .34): da_ring(mb, (-X-.2, YF-.25, z), .1, .02, da_ROPE, 'y', 12, ry=.16)
    # fianco sinistro: doppio bozzello sul pilastro, bozzello piccolo, lanterna a muro, fregio
    px, py = -X-.17, .45
    da_ring(mb, (-X, py, 2.42), .16, .03, da_ROPE, 'z', 12); da_ring(mb, (px, py, 2.33), .06, .02, da_IRONC, 'x', 10, False, 4)
    da_tube(mb, [(px, py, 2.3), (px, py, 1.95)], .03, da_ROPE, twist=True)
    da_ring(mb, (px, py, 1.72), .07, .03, da_ROPE, 'x', 16, ry=.24)
    da_tube(mb, [(px, py, 1.48), (px, py, 1.22)], .045, da_ROPE, twist=True)
    for z in (1.42, 1.36, 1.3): da_ring(mb, (px, py, z), .05, .022, da_ROPE2, 'z', 9)
    for dy in (-.1, .11): da_block(mb, R, px-.02, py+dy, 1.27, 1.0, loop=False, rz=90+dy*80)
    da_tube(mb, [(-X-.05, 1.0, 2.32), (-X-.14, 1.0, 2.0)], .018, da_ROPE, twist=True); da_block(mb, R, -X-.15, 1.0, 2.05, .62, rz=90)
    da_bracket_lantern(mb, R, -1.63, .2, 1.95, (-1, 0, 0))
    da_ring(mb, (-1.65, .24, 1.15), .05, .018, '#9A7838', 'x', 10, False, 4); da_ball(mb, (-1.65, .24, 1.03), .02, .045, .07, '#9A7838')
    # rete appesa a sinistra: due teli (ocra e azzurro) a sacco
    def net1(u, v):
        y = lerp(YB+.35, .72, u); w = 1-.35*v*v
        y = 1.55+(y-1.55)*w
        z = 2.18-v*(1.9+.12*math.sin(math.pi*u))-.14*math.sin(math.pi*u)*(1-v)
        return Vector((-X-.2-.22*math.sin(math.pi*u)*math.sin(math.pi*v*.9), y, max(.05, z)))
    def net2(u, v):
        p = net1(.3+u*.62, v*.82); return p+Vector((-.09*math.sin(math.pi*u), 0, -.05*v))
    da_net(mb, net1, 13, 18, '#B8925A')
    da_net(mb, net2, 7, 12, '#4E8490', .007, edge=False)
    da_beam(mb, R, (-X-.22, .65, 2.2), (-X-.22, YB+.4, 2.14), .045, da_WOOD2)
    for y in (.75, 1.5, YB+.3): da_ring(mb, (-X-.22, y, 2.17), .065, .018, da_ROPE, 'y', 10)
    for y in (.85, YB+.15): da_beam(mb, R, (-X+.05, y, 2.2), (-X-.26, y, 2.18), .04)
    # a terra
    da_coil(mb, R, -X-.15, .2, .0, .17, 9, .03, .13)                  # rocchio alto accanto al pilastro
    da_coil(mb, R, -X-.55, -.45, .0, .36, 2, .036, tail=True)         # matassa piatta a sinistra
    da_coil(mb, R, -X-.35, -1.95, .0, .34, 2, .032, tail=True)        # all'angolo
    da_keg(mb, R, -1.72, YF-.62, 0, .2, .38)
    for i in range(3): da_ring(mb, (-1.72+R.uniform(-.04, .04), YF-.62+R.uniform(-.04, .04), .37+i*.03), .1-i*.02, .028, da_ROPE, n=10)
    da_ring(mb, (-1.62, YF-.66, .03), .3, .026, da_ROPE, n=18)
    da_coil(mb, R, -.65, YF-.62, .0, .36, 9, .036, .1)                # cono alto
    da_tube(mb, [(-.3, YF-.62, .04), (-.2, YF-.9, .035), (-.55, YF-1.02, .035), (-1.0, YF-.92, .035), (-1.25, YF-.72, .035)], .028, da_ROPE, twist=True)
    da_keg(mb, R, .75, YF-.55, 0, .2, .46)
    da_keg(mb, R, .75, YF-.55, .46, .045, .07, da_ROPE)
    da_crate(mb, R, 1.72, YF-.5, .8, .56, .42, -4)
    for x, y, z, r in ((1.55, -2.05, .34, .2), (1.9, -2.02, .36, .18), (1.72, -2.1, .43, .17)): da_coil(mb, R, x, y, z, r, 2, .032)
    da_ring(mb, (1.72, -2.08, .52), .2, .03, da_ROPE, 'y', 14, ry=.09)
    da_apron(mb, R, -3.05, 2.75, -3.0, 2.6, (-2.2, 2.2, -1.6, 2.0))
    da_tufts(mb, R, [(-2.6, 2.1), (-2.55, 1.2), (-2.2, 2.35), (2.45, -1.9), (2.5, -.8), (2.35, .6), (-2.75, -1.2), (-1.9, .85)])
    boxes = [((-X-.45, YF-.35, 0), (X+.1, YF+.15, 1.0)),
             ((X-.12, YF, 0), (X+.12, YB+.12, 2.5)), ((-X-.12, YB-.12, 0), (X+.12, YB+.12, 2.2)),
             ((-X-.3, .45, 0), (-X+.12, YB, 2.3)), ((-1.67, YF+.3, 0), (-1.43, .55, 2.5)),
             ((-X-.13, YF-.13, 0), (-X+.13, YF+.13, 2.5)), ((X-.13, YF-.13, 0), (X+.13, YF+.13, 2.5)), ((-X-.13, .32, 0), (-X+.13, .58, 2.5))]
    return mb, boxes

# ---------------- pescivendolo ----------------
def da_fish(mb, R, l=.5, back='#3E6A96', belly='#C9D8DE'):
    """Pesce con la testa nell'origine e la coda verso -Z: dorso scuro su +X, ventre argento, pinne, coda a forca, occhi. Schiacciato lungo Y."""
    n, m = L3(6, 4, 3), L3(6, 5, 4); vs, us, cs = [], [], []
    prof = lambda t: max(.04, math.sin(math.pi*min(1, t*.86+.06))**.8*(1-.6*t*t))
    cb, cl, cm = hx(back), hx(belly), hx('#8FB0C4' if back != '#4E8A4E' else '#A8C080')
    for i in range(n+1):
        t = i/n; w = l*.125*prof(t)
        for k in range(m):
            a = 2*math.pi*k/m; q = math.cos(a); vs.append(Vector((q*w, math.sin(a)*w*.55, -t*l*.9))); us.append(uv(PLASTER, .2+.5*t, .2+.6*k/m))
            cs.append(cb if q > .35 else cm if q > -.35 else cl)
    F = [(i*m+k, (i+1)*m+k, (i+1)*m+(k+1) % m, i*m+(k+1) % m) for i in range(n) for k in range(m)]+[tuple(range(m)), tuple(range(n*m, n*m+m))[::-1]]
    mb.add(vs, F, us, cs)
    with tint(mb, back):
        for tri in (((0, 0, -l*.86), (l*.15, 0, -l*1.12), (0, 0, -l*.99)), ((0, 0, -l*.86), (0, 0, -l*.99), (-l*.15, 0, -l*1.12)), ((l*.1, 0, -l*.33), (l*.19, 0, -l*.55), (l*.09, 0, -l*.55))):
            mb.add([Vector(p) for p in tri], [(0, 1, 2), (2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .4, .2), uv(PLASTER, .3, .4)], [1.1, .9, .9], smooth=False)
    if C.lod == 0:
        for sg in (-1, 1):
            c = Vector((0, sg*l*.064, -l*.11)); q = [c+Vector((l*.03, -sg*l*.012, 0)), c+Vector((0, -sg*l*.012, l*.03)), c+Vector((-l*.03, -sg*l*.012, 0)), c+Vector((0, -sg*l*.012, -l*.03)), c]
            with tint(mb, '#2A2420'): mb.add(q, [(i, (i+1) % 4, 4) if sg < 0 else ((i+1) % 4, i, 4) for i in range(4)], [uv(PLASTER, .3, .3)]*5, [1.]*5, smooth=False)

def da_lie(mb, R, x, y, z, rz, l=.55, **k):
    """Pesce coricato sul fianco, centro in (x, y, z), testa verso l'angolo rz."""
    with put(mb, x, y, z+l*.05, rz), put(mb, l*.5, 0, 0, 0, 90, 90): da_fish(mb, R, l, **k)

def da_ice(mb, R, x, y, z, w, d, h, n):
    """Ghiaccio tritato: ottaedri chiari a mucchio."""
    for _ in range(L3(n*2//3, n//3, n//8)):
        a, q = R.uniform(0, 6.28), R.random()**.5; p = Vector((x+math.cos(a)*q*w/2, y+math.sin(a)*q*d/2, z+R.uniform(0, h)*(1-q*.7))); s = R.uniform(.03, .06)*L3(1, 1.4, 2.4)
        with tint(mb, R.choice(('#BFE4EE', '#E4F6F8', '#A4CEDE', '#FFFFFF'))):
            vs = [p+Vector(v)*s*R.uniform(.7, 1.3) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, .9), (0, 0, -.6))]
            mb.add(vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], [uv(PLASTER, .3, .3)]*6, [1.05, .9, .8, .95, 1.2, .7], smooth=False)

def da_straw(mb, R, x0, x1, y0, y1, z, n):
    for _ in range(L3(n, n//4, n//12)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); a = R.uniform(0, 6.28); l = R.uniform(.1, .24); w = R.uniform(.008, .014)*L3(1, 2, 3.5)
        d = Vector((math.cos(a)*l, math.sin(a)*l, R.uniform(-.02, .04))); s_ = Vector((-math.sin(a)*w, math.cos(a)*w, 0)); p = Vector((x, y, z+R.uniform(0, .045)))
        if p.y+d.y < y0-.07: p.y += .08
        with tint(mb, R.choice(('#D9B25A', '#C49A44', '#E8C878', '#B4873A'))):
            mb.add([p-s_, p+s_, p+d+s_*.4, p+d-s_*.4], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .3, .3), uv(PLASTER, .34, .3), uv(PLASTER, .34, .5), uv(PLASTER, .3, .5)], [.85, .95, 1.15, 1.1], smooth=False)

def da_leaves(mb, R, x, y, z, r, h, n=60):
    """Ciuffo di erbe aromatiche: foglie a rombo."""
    for _ in range(L3(n, n//3, n//8)):
        a = R.uniform(0, 6.28); q = R.random()**.6*r; p = Vector((x+math.cos(a)*q, y+math.sin(a)*q, z+R.uniform(0, h)*(1-.4*q/r)))
        s = R.uniform(.045, .085)*L3(1, 1.5, 2.6); u = Vector((math.cos(a)*.7, math.sin(a)*.7, R.uniform(.1, .9))).normalized(); w = u.cross(Vector((0, 0, 1))).normalized()*s*.45
        with tint(mb, R.choice(('#5E8E36', '#7AA446', '#46762E'))): mb.add([p, p+u*s*.6+w, p+u*s*1.25, p+u*s*.6-w], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .2, .2), uv(PLASTER, .4, .2), uv(PLASTER, .4, .45), uv(PLASTER, .2, .45)], [.8, 1.05, 1.2, 1.05], smooth=False)

def da_awning(mb, R, a, b, c, d):
    """Tenda verde acqua e crema con l'onda dipinta: a, b = capi alti, c, d = capi bassi."""
    a, b, c, d = map(Vector, (a, b, c, d)); nu = L3(16, 9, 4)
    def f(u, v):
        p = a.lerp(b, u).lerp(c.lerp(d, u), v)
        p.z += -.14*math.sin(math.pi*u)*math.sin(math.pi*v)+.035*math.sin(u*17)*v-(.09*abs(math.sin(u*23+1)) if v > .97 else 0)
        p.y += .04*math.sin(u*21)*v
        return p
    W_ = (0, .2, .42, .50, .66, .72, .84, .88, 1.); bands = ('#E9DDBC', '#E9DDBC', '#8FC0BA', '#4E9A98', '#D5E4D2', '#4E9A98', '#D5E4D2', '#4E9A98')
    wave = lambda u, w: w+.11*math.sin(u*7.5+.6)*4*w*(1-w)
    for i in range(nu):
        for j in range(len(W_)-1):
            q = [(i/nu, wave(i/nu, W_[j])), ((i+1)/nu, wave((i+1)/nu, W_[j])), ((i+1)/nu, wave((i+1)/nu, W_[j+1])), (i/nu, wave(i/nu, W_[j+1]))]
            vs = [f(*p) for p in q]; cc = hx(bands[j]); us = [uv(PLASTER, .1+.8*p[0], .1+.8*p[1]) for p in q]
            mb.add(vs, [(0, 3, 2, 1)], us, [cc]*4, mat=3)
            mb.add([v-Vector((0, 0, .008)) for v in vs], [(0, 1, 2, 3)], us, [tuple(k*.75 for k in cc)]*4, mat=3)
    da_tube(mb, [f(i/10, 0) for i in range(11)], .02, da_ROPE, twist=True)

def da_shop_fish(R):
    mb = MB(); X, YF, YB = 2.15, -1.6, 1.95
    with tint(mb, '#7A5438'):
        n = L3(14, 7, 3)
        for i in range(n): plank(mb, R, (0, lerp(YF, YB, (i+.5)/n), .03), (2*X-.1, (YB-YF)/n-.012, .06))
    da_wall(mb, R, (-X, YB), (-X, YF+.1), 2.5)          # sinistra
    da_wall(mb, R, (X, YB), (-X, YB), 2.5)              # retro
    da_wall(mb, R, (X, .42), (X, YB), 2.5)              # destra, muro rosa con le cime
    da_wall(mb, R, (.95, YF+1.25), (.95, .42), 2.5, stones=False)    # muro arretrato della porta, dietro il banco destro
    da_wall(mb, R, (.95, .42), (X, .42), 2.5, stones=False)
    da_door(mb, R, .95, -.02, 90, .72, 2.2)
    for x, y in ((-X, YF), (X, YF), (-X, YB), (X, YB), (X, .42)): da_post(mb, R, x, y, 2.55, .12 if y == YF else .11, '#8A6648')
    da_beam(mb, R, (-X-.25, YF, 2.5), (X+.25, YF, 2.5), .11)
    for x in (-X, X): da_beam(mb, R, (x, YF, 2.48), (x, YB, 2.48), .1)
    da_beam(mb, R, (-X-.1, YF-.16, 2.27), (.85, YF-.16, 2.27), .075, da_WOOD2)     # pertica del pesce
    for x in (-X, .85): da_beam(mb, R, (x, YF-.02, 2.32), (x, YF-.22, 2.27), .05)
    da_beam(mb, R, (0, YF, 2.55), (0, YF, 3.62), .075)
    for sg in (-1, 1):
        da_beam(mb, R, (sg*X, YF, 2.55), (0, YF, 3.65), .085)
        da_beam(mb, R, (0, YF, 2.75), (sg*.8, YF, 3.18), .06)
        da_beam(mb, R, (sg*(X-.06), YF, 1.95), (sg*(X-.55), YF, 2.45), .07)
    da_beam(mb, R, (X, YF+.06, 1.95), (X, YF+.55, 2.45), .07)
    # tetto d'ardesia col colmo lungo Y
    zR = 3.82
    for f_ in (None,):
        a0, a1 = YF-.42, YB+.45
        def side(sg):
            base = da_roof_surf(a0, a1, -(X+.42), 2.6, 0., zR, sag=.12)
            def f(u, v):
                p = base(u, v); return Vector((-sg*p.y, p.x, p.z))
            return f
        da_roof(mb, R, (side(-1), side(1)), '#485A78', 'slate', '#3A4660', '#7A563A')
    for i in range(L3(14, 8, 4)):   # timpano posteriore
        n = L3(14, 8, 4); x = lerp(-X+.1, X-.1, (i+.5)/n); h = max(.1, (1-abs(x)/X)*1.3)
        with tint(mb, da_WOOD2): plank(mb, R, (x, YB, 2.5+h/2), ((2*X-.2)/n-.01, .06, h), long=2)
    # banco del pesce sul fronte e secondo banco a destra
    da_counter(mb, R, -X+.05, X-.04, YF, depth=.62)
    da_counter(mb, R, YF+.1, .38, -X, 90, depth=.52)
    top = .955
    # paglia, ghiaccio, pesci
    with tint(mb, '#C9A04E'):
        sheet(mb, lambda u, v: Vector((lerp(-1.95, .55, u), lerp(YF-.34, YF+.26, v), top+.005+.06*math.sin(math.pi*u)**.4*math.sin(math.pi*v)**.5)), L3(12, 6, 3), L3(5, 3, 2), PLASTER, .9, lambda u, v: (tri_wave(u*3), v))
    da_straw(mb, R, -2.0, .6, YF-.36, YF+.3, top+.04, 320)
    da_ice(mb, R, -.75, YF-.04, top+.06, 1.3, .48, .11, 150)
    for i, (x, y, z, rz) in enumerate(((-1.55, YF+.14, top+.1, 190), (-1.38, YF, top+.11, 200), (-1.05, YF+.06, top+.13, 196), (-.32, YF-.1, top+.13, 188), (-.18, YF-.22, top+.1, 194), (-.05, YF+.04, top+.11, 186))):
        da_lie(mb, R, x, y, z, rz, .62 if i < 3 else .55)
    with tint(mb, '#A0663C'), put(mb, 1.1, YF-.08, top+.03, 8): plank(mb, R, (0, 0, 0), (.72, .42, .06), bev=.015)
    with put(mb, 1.12, YF-.12, top+.07, -18):
        with tint(mb, '#C8D2D8'): mb.add([Vector((-.28, -.03, .006)), Vector((.08, -.04, .006)), Vector((.08, .025, .006)), Vector((-.2, .02, .006))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .3, .3)]*4, [1.2, 1.25, 1., 1.05], smooth=False)
        with tint(mb, da_DARK): plank(mb, R, (.17, -.008, .012), (.18, .04, .028))
    # secondo banco: pesciolini, cesta di ghiaccio, mortaio col pestello
    xr = X+.08
    for i, (y, rz) in enumerate(((-1.38, 8), (-1.22, -4), (-1.07, 12), (-.92, 0))): da_lie(mb, R, xr-.02+.03*(i % 2), y, top+.015, rz+(180 if i % 2 else 0)*0, .42)
    da_basket(mb, R, xr, -.45, top, .28, .15)
    da_ice(mb, R, xr, -.45, top+.13, .4, .4, .09, 55)
    with put(mb, xr, .08, top):
        with tint(mb, '#D2B48C'): lathe(mb, [(0, 0, .6), (.11, .0, .7), (.15, .1, 1.05), (.14, .22, 1.1), (.11, .27, .9), (.135, .31, 1.2), (.11, .32, .7), (.09, .25, .4), (0, .24, .4)], PLASTER, n=L3(14, 9, 6))
    da_tube(mb, [(xr, .08, top+.24), (xr+.1, .17, top+.55)], [.03, .022], da_WOOD2)
    # bilancia appesa al banco destro
    sx, sy = X+.1, -1.02
    da_tube(mb, [(sx, sy, 2.45), (sx, sy, 2.12)], .008, da_IRONC, k=3); da_ring(mb, (sx, sy, 2.1), .03, .01, '#B08A45', 'x', 9, False, 4)
    da_ball(mb, (sx, sy, 1.95), .05, .09, .12, da_BRASS, cell=IRON)
    da_ball(mb, (sx+.05, sy, 1.96), .016, .035, .035, '#EDE0C0', 8, 6, PLASTER)
    da_ring(mb, (sx, sy, 1.79), .03, .01, '#B08A45', 'x', 9, False, 4)
    for k in range(3):
        a = k*2.094+.3; da_tube(mb, [(sx, sy, 1.76), (sx+math.cos(a)*.19, sy+math.sin(a)*.19, 1.46)], .006, '#B08A45', k=3)
    with put(mb, sx, sy, 1.4), tint(mb, '#D2A448'): lathe(mb, [(0, 0, .7), (.14, .012, .9), (.2, .05, 1.2), (.215, .066, 1.3), (.18, .05, .8), (0, .035, .9)], IRON, n=L3(16, 10, 6))
    # cestino di erbe e attrezzi appeso accanto alla porta
    hxp, hyp = X-.1, -.2
    da_tube(mb, [(hxp, hyp, 2.45), (hxp, hyp, 2.05)], .012, da_ROPE, twist=True)
    da_basket(mb, R, hxp, hyp, 1.68, .18, .24); da_leaves(mb, R, hxp-.03, hyp-.13, 1.86, .17, .2, 55)
    for dx, dz in ((.04, .2), (.09, .24), (-.02, .26)): da_tube(mb, [(hxp+dx, hyp+.04, 1.86), (hxp+dx*1.8, hyp+.08, 1.9+dz)], .012, da_DARK)
    for dy in (-.12, .12): da_tube(mb, [(hxp, hyp+dy, 1.91), (hxp, hyp, 2.1)], .009, da_ROPE, k=3)
    # pesci appesi
    for i, x in enumerate((-1.78, -1.55, -1.2, -.83, -.45, -.02, .46)):
        y = YF-.17+(.06 if i == 1 else 0); green = i in (4, 6)
        da_ring(mb, (x, YF-.16, 2.27), .085, .018, da_ROPE, 'x', 10)
        da_tube(mb, [(x, y-.02, 2.2), (x, y, 2.06)], .014, da_ROPE, twist=True)
        l = .72 if i > 1 else .64
        with put(mb, x, y, 2.08, R.uniform(-14, 14), 0, R.uniform(-3, 3)): da_fish(mb, R, l, '#4E8A4E' if green else '#3E6A96', '#D2E0D0' if green else '#C9D8DE')
    # scaffale interno
    da_shelves(mb, R, -.45, .9, -.35, (.55, 1.12, 1.66, 2.16))
    for x, z in ((-.22, 1.69), (.1, 1.14), (.55, 1.14), (-.2, 2.18), (.5, 1.69)): da_keg(mb, R, x, -.4, z+.02, .13, .25)
    for i, (x, z) in enumerate(((.08, 1.69), (.28, 1.69), (.75, 1.69), (-.22, 1.14), (.3, 2.18), (.68, 2.18), (-.18, .58))): da_jar(mb, R, x, -.42, z+.02, .08, ('#A8683C', '#8A6A50', '#B88A50')[i % 3])
    da_basket(mb, R, .45, -.45, .58, .2, .15); da_basket(mb, R, .6, -.45, 1.14, .14, .1)
    for i in range(3): da_bottle(mb, .38+i*.09, -.45, .7, .9, '#6E8E6A')
    da_keg(mb, R, X-.35, .2, .06, .22, .55); da_keg(mb, R, X-.35, .2, .61, .2, .45)
    # lanterna davanti, sotto la tenda
    da_beam(mb, R, (-X, YF, 2.05), (-X+.05, YF-.3, 2.05), .035)
    da_tube(mb, [(-X+.05, YF-.28, 2.05), (-X+.05, YF-.28, 1.93)], .008, da_IRONC, k=3)
    da_lantern(mb, -X+.05, YF-.28, 1.46, 1.15)
    # muro rosa di destra: tre ganci di ferro con le cime, barile con le erbe
    da_tube(mb, [(X+.14, .7, 2.22), (X+.14, 1.72, 2.22)], .02, da_IRONC)
    for i, y in enumerate((.8, 1.2, 1.62)):
        da_ring(mb, (X+.15, y, 2.24), .06, .016, da_STEEL, 'x', 12, False, 4)
        if i == 0:
            da_ring(mb, (X+.16, y, 1.78), .09, .024, da_ROPE, 'x', 18, ry=.36); da_tube(mb, [(X+.18, y, 2.18), (X+.18, y, 1.5)], .024, da_ROPE2, twist=True)
        else:
            da_tube(mb, [(X+.17, y, 2.18), (X+.17, y, 1.62 if i == 1 else 1.55)], .03, da_ROPE, twist=True)
            for z in (2.02, 1.96, 1.9): da_ring(mb, (X+.17, y, z), .035, .022, da_ROPE2, 'z', 9)
            da_ring(mb, (X+.17, y, 1.55 if i == 1 else 1.48), .035, .02, da_ROPE, 'x', 10, ry=.07)
    da_keg(mb, R, X+.3, 1.25, .92, .2, .32); da_leaves(mb, R, X+.3, 1.25, 1.2, .26, .24, 110)
    da_beam(mb, R, (X+.05, 1.25, .9), (X+.45, 1.25, .9), .04)
    # tenda, pertica a sinistra e rete col pesce
    pole0, pole1 = (-X-1.05, YF-.38, 2.66), (-X+.1, YF-.05, 2.6)
    da_beam(mb, R, pole0, pole1, .055, da_WOOD2)
    da_awning(mb, R, (-X-.82, YF-.38, 2.66), (-.72, YF-.3, 3.0), (-X-.6, YF-.8, 2.27), (-1.05, YF-.7, 2.42))
    for p in ((-.72, YF-.3, 3.0), (-X-.82, YF-.38, 2.66)): da_ring(mb, p, .05, .016, da_ROPE, 'y', 9)
    cx, cy = -X-.9, YF-.36
    da_ring(mb, (cx, cy, 2.62), .07, .022, da_ROPE, 'x', 10); da_tube(mb, [(cx, cy, 2.58), (cx, cy, 2.26)], .022, da_ROPE, twist=True)
    da_ring(mb, (cx, cy, 2.22), .045, .016, da_ROPE, 'y', 9)
    for dx, dy in ((-.33, 0), (.33, 0), (0, -.24), (0, .24)): da_tube(mb, [(cx, cy, 2.2), (cx+dx*.5, cy+dy*.5, 1.82), (cx+dx, cy+dy, 1.45 if dy == 0 else 1.5)], .013, da_ROPE, twist=True)
    def bag(u, v):
        a = u*2*math.pi; r = math.sin(math.pi*(.5+v*.47))
        return Vector((cx+math.cos(a)*.4*r, cy+math.sin(a)*.3*r, 1.5-.68*v+.07*math.cos(2*a)*(1-v)))
    da_net(mb, bag, 18, 7, '#BC9A62', .006, edge=False)
    da_tube(mb, [bag(i/16, 0) for i in range(17)], .022, da_ROPE, twist=True)
    for i, (dx, dy, rz) in enumerate(((-.05, 0, 200), (.06, -.04, 320), (0, .06, 90))):
        with put(mb, cx+dx, cy+dy, .98+i*.07, rz, 0, 35): da_lie(mb, R, 0, 0, 0, 0, .38)
    # barile col pesce, cesto di pesci, ciambella di cima, piante
    bx, by = -X-.12, YF-.55
    with put(mb, bx, by, 0): barrel(mb, R, .33, .74)
    for i, (dx, dy, rz) in enumerate(((-.08, -.03, 60), (.1, .02, 75), (0, .1, 110))):
        with put(mb, bx+dx, by+dy, .78, rz, 0, -48-i*6), put(mb, 0, 0, 0, 0, 90, 90): pass
        with put(mb, bx+dx, by+dy, .98, rz-60), put(mb, 0, 0, 0, 0, 0, 38), put(mb, 0, 0, 0, 90): da_fish(mb, R, .46)
    with put(mb, bx-.25, by+.5, 0): lathe(mb, [(.1, 0, .7), (.16, .26, 1.), (.0, .24, .5)], TERRA, n=L3(10, 7, 5))
    da_leaves(mb, R, bx-.25, by+.5, .28, .3, .75, 110)
    fx, fy = -1.35, YF-.75
    da_basket(mb, R, fx, fy, 0, .36, .3)
    for dx, dy, dz, rz in ((-.08, -.08, .3, 200), (.06, .06, .33, 215), (-.02, .0, .4, 195), (.1, -.1, .31, 230)): da_lie(mb, R, fx+dx, fy+dy, dz, rz, .5)
    da_coil(mb, R, -.85, YF-.82, 0, .17, 2, .032)
    with put(mb, X+.28, YF-.38, 0):
        with tint(mb, '#B5683E'): lathe(mb, [(0, 0, .6), (.11, 0, .7), (.16, .2, 1.05), (.185, .23, 1.2), (.14, .25, .7), (0, .22, .4)], TERRA, n=L3(12, 8, 5))
    for i in range(3): da_tube(mb, [(X+.28, YF-.38, .2), (X+.28+(i-1)*.08, YF-.38+(i % 2)*.05, .55+.08*(i % 2))], .01, '#5E7A36', k=3)
    da_leaves(mb, R, X+.28, YF-.38, .34, .2, .34, 70)
    da_apron(mb, R, -3.1, 2.95, -2.8, 2.55, (-2.15, 2.15, -1.6, 2.0))
    da_tufts(mb, R, [(-2.75, -1.6), (-2.6, -2.45), (-.5, -2.3), (1.3, -2.15), (2.5, -1.85), (2.6, -.4), (2.45, .6), (2.55, 2.0), (2.5, 1.55)], .34)
    boxes = [((-X-.1, YF-.36, 0), (X+.1, YF+.15, 1.0)), ((X-.14, YF, 0), (X+.36, .42, 1.0)),
             ((-X-.12, YF, 0), (-X+.12, YB+.12, 2.5)), ((-X-.12, YB-.12, 0), (X+.12, YB+.12, 2.5)), ((X-.12, .42, 0), (X+.14, YB+.12, 2.5)), ((.83, YF+1.25, 0), (1.07, .54, 2.5)),
             ((-X-.14, YF-.14, 0), (-X+.14, YF+.14, 2.5)), ((X-.14, YF-.14, 0), (X+.14, YF+.14, 2.5)), ((bx-.33, by-.33, 0), (bx+.33, by+.33, .75))]
    return mb, boxes

BARE |= {"coast_shop_ropes", "coast_shop_fish"}   # l'erba ai piedi e' quella di da_tufts e di grassy, senza la gonna fitta di build.py
DETAIL["coast_shop_ropes"] = grassy(da_shop_ropes)
DETAIL["coast_shop_fish"] = grassy(da_shop_fish)
