"""Interni delle strutture comuni di Hollow Plains (D-055, zero crediti), dai concept assets/art/concept/environments/hollow-plains-interni-9..12:
granaio con cantina, bottaio, portale, campanile, sotterraneo del mastio e archivio murato. Eseguito da hollow_plains_interiors.py: ogni
funzione ritorna una Room e si registra in ROOMS. Porte e botole stanno dove le mostra il guscio esterno di village_kit."""
# ---------- aperture ad arco
def arch_pts(w, h, k=1., z0=0., n=14):
    """Contorno di un'apertura ad arco, da destra in basso a sinistra in basso; k = 1 tutto sesto, k > 1 sesto acuto."""
    r = k*w/2; cx = w/2-r; a = math.acos((r-w/2)/r) if k > 1 else math.pi/2; hs = h-r*math.sin(a); m = n//2; q = [(cx+r*math.cos(a*i/m), hs+r*math.sin(a*i/m)) for i in range(m+1)]
    return [(w/2, z0)]+q+[(-x, z) for x, z in q[::-1][1:]]+[(-w/2, z0)]
def in_arch(x, z, w, h, k=1., m=0.):
    """Vero se (x, z) cade dentro l'apertura allargata di m."""
    r = k*w/2; cx = w/2-r; a = math.acos((r-w/2)/r) if k > 1 else math.pi/2; hs = h-r*math.sin(a)
    return abs(x) < w/2+m and (z < hs or math.hypot(abs(x)-cx, z-hs) < r+m)
def recess(mb, R, w, h, d=.30, k=1., z0=0., col='#A8865E', back=.55, ring='#E0CDA6', t=.13, dark=.72, front=-.10, trim=True):
    """Nicchia o vano ad arco scavato dietro la parete (y > 0), con fondo, fianchi e giro di conci."""
    P = arch_pts(w, h, k, z0)
    with tint(mb, col):
        mb.add([(x, d, z) for x, z in P], [tuple(range(len(P)))], [uv(PLASTER, .5+.3*x, .3+.3*z) for x, z in P], [back]*len(P), smooth=False)
        for p, q in zip(P, P[1:]): quad(mb, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], d, q[1]), (p[0], d, p[1])], PLASTER, dark)
        quad(mb, [(-w/2, 0, z0), (w/2, 0, z0), (w/2, d, z0), (-w/2, d, z0)], PLASTER, dark)
    if trim: arch_ring(mb, R, w, h, k, max(z0, 0), ring, t, front)
STONE_CLEAR = [S_PAINT[i] for i in (0, 2, 3, 6)]                                                    # le pietre dell'atlante senza righe orizzontali, che da vicino sembrano legno
def arch_stone(mb, R, c, s, col, rot=None, bev=.018):
    """Come box(), ma la faccia e' di pietra."""
    global WOODS, ENDS
    with tint(mb, col):
        keep_ = WOODS, ENDS; WOODS = ENDS = STONE_CLEAR
        try: plank(mb, R, c, s, rot, 0, bev)
        finally: WOODS, ENDS = keep_
def arch_ring(mb, R, w, h, k, z0, col, t=.13, front=-.10, step=.19, dep=.20):
    """Giro di conci attorno a un'apertura ad arco."""
    P = arch_pts(w+t, h+t/2, k, z0); cols = col if isinstance(col, (list, tuple)) else (col,)
    for p, q in zip(P, P[1:]):
        L = math.dist(p, q); n = max(1, round(L/step)); an = -math.atan2(q[1]-p[1], q[0]-p[0])
        for j in range(n): e = R.uniform(.95, 1.); arch_stone(mb, R, (lerp(p[0], q[0], (j+.5)/n), front, lerp(p[1], q[1], (j+.5)/n)), (L/n+.004, dep*e, t*R.uniform(.95, 1.08)), R.choice(cols), Matrix.Rotation(an, 4, 'Y'))
def block_wall(mb, R, w, h, cols, holes=(), bw=.40, bh=.21, d=.03, top=None, back='#8E7A60', z0=0., x0=0.):
    """Parete di conci squadrati con aperture ad arco (x, z0, w, h, k) e cima top(x)."""
    sk = lambda u, v: any(v > z and in_arch(u-x, v-z, a, b, k, .05) for x, z, a, b, k in holes) or (top is not None and v > top(u)+.03); Q = lambda u, v: Vector((u, 0, v)); brick_skin(mb, R, Q, (x0, x0+w), (z0, z0+h), bw, bh, cols, d, reg=S_PAINT[0], skip=sk, back=None)
    nu, nv = max(4, round(w/.10)), max(4, round(h/.10)); f = lambda i, j: (x0+w*i/nu, z0+h*j/nv); ho = lambda u, v: any(v > z and in_arch(u-x, v-z, a, b, k, -.01) for x, z, a, b, k in holes) or (top is not None and v > top(u)+.10)
    vs, fs, us = [], [], []
    for i in range(nu):
        for j in range(nv):
            a, b = f(i, j), f(i+1, j+1); c = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            if ho(*c): continue
            q = len(vs); vs += [(a[0], .012, a[1]), (b[0], .012, a[1]), (b[0], .012, b[1]), (a[0], .012, b[1])]; fs.append((q, q+1, q+2, q+3)); us += [uv(PLASTER, tri_wave(x/3), tri_wave(z/3)) for x, _, z in vs[-4:]]
    with tint(mb, back): mb.add(vs, fs, us, [.55]*len(vs), smooth=False)
def x_vault(rm, R, X, Y, zs, rise, cols, bw=.42, rows=9, groups=('WallBack', 'Ceiling'), back='#8E7A60'):
    """Volta a botte con asse lungo X: meta' dietro e meta' davanti in gruppi diversi."""
    arc = lambda t: (Y*math.cos(t), zs+rise*math.sin(t))
    for sg, g in ((1, groups[0]), (-1, groups[1])):
        mb = rm.g[g]
        for i in range(rows):
            a, c = math.pi/2*i/rows, math.pi/2*(i+1)/rows; L = math.dist(arc(a), arc(c)); P = lambda u, v: (lambda t: Vector((sg*u, sg*arc(t)[0], arc(t)[1])))(lerp(a, c, v/L)); brick_skin(mb, R, P, (-X, X), (0, L), bw, L, cols, .028, reg=S_PAINT[0], back=None)
        with tint(mb, back): sheet(mb, lambda u, v: Vector((lerp(-X, X, u), sg*(arc(math.pi/2*v)[0]+.015), arc(math.pi/2*v)[1]+.015)), 20, 12, PLASTER, .6, lambda u, v: (tri_wave(u*3), v), flip=sg < 0)
def x_ribs(rm, R, xs, Y, zs, rise, col, w=.26, d=.16, n=17, groups=('WallBack', 'Ceiling')):
    """Arconi di concio sotto una volta lungo X."""
    for x in xs:
        for i in range(n):
            t = math.pi*(i+.5)/n; y, z = Y*math.cos(t), zs+rise*math.sin(t); L = math.hypot(Y*math.sin(t), rise*math.cos(t))*math.pi/n; N = Vector((0, -math.cos(t)*rise, -math.sin(t)*Y)).normalized(); vouss(rm.g[groups[0] if y > .01 else groups[1]], R, (x, y+N.y*d*.4, z+N.z*d*.4), (0, -Y*math.sin(t), rise*math.cos(t)), N, L-.004, w, d, R.choice(col))
def straw_litter(mb, R, x0, x1, y0, y1, k=200, z=.006, cols=('#E2BC5E', '#D2A848', '#C0933C')):
    """Steli di paglia sparsi sul pavimento."""
    for _ in range(k):
        x, y, a, L = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, 6.28), R.uniform(.10, .26); dx, dy = L/2*math.cos(a), L/2*math.sin(a); s, c = .009*math.sin(a), .009*math.cos(a)
        with tint(mb, R.choice(cols)): quad(mb, [(x-dx+s, y-dy-c, z), (x+dx+s, y+dy-c, z+.012), (x+dx-s, y+dy+c, z+.012), (x-dx-s, y-dy+c, z)], PLASTER, R.uniform(.8, 1.05))
def fl_rings(mb, R, bound, rings, z=0.):
    """Pavimento ad anelli di lastre o tessere: rings = (raggio interno, esterno, lunghezza pezzo, colori, materiale)."""
    under(mb, bound, '#6A5A4C')
    for r0, r1, s, cols, reg in rings:
        n = max(6, round(2*math.pi*r1/s)); off = R.random()
        for i in range(n):
            a0, a1 = 2*math.pi*(i+off)/n, 2*math.pi*(i+1+off)/n; am = (a0+a1)/2; tile(mb, R, clip([(q*math.cos(a), q*math.sin(a)) for q, a in ((r0, a0), (r1, a0), (r1, am), (r1, a1), (r0, a1), (r0, am))], bound), cols[i % len(cols)] if isinstance(cols, tuple) else R.choice(cols), reg, z, bev=min(.016, (r1-r0)*.12), gap=.003)
def fl_endgrain(mb, R, bound, s, cols):
    """Ceppi di quercia posati di testa: ogni blocco mostra i propri anelli."""
    under(mb, bound, '#4A3224'); xs, ys = [p[0] for p in bound], [p[1] for p in bound]; y = min(ys); r = 0
    while y < max(ys)-.02:
        x = min(xs)-s*.5*(r % 2)
        while x < max(xs):
            P = clip(rect_poly(x, x+s, y, y+s), bound); cx, cy = x+s/2+R.uniform(-.06, .06)*s, y+s/2+R.uniform(-.06, .06)*s; x += s
            if len(P) < 3: continue
            mx, my = sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P); E = R.choice(ENDS); q = R.uniform(.84, 1.06); dz = R.uniform(-.004, .004); n = len(P); I = lambda e, zz: [(p[0]+math.copysign(min(e, abs(mx-p[0])), mx-p[0]), p[1]+math.copysign(min(e, abs(my-p[1])), my-p[1]), zz) for p in P]
            V = I(.004, -.02)+I(.018, dz)
            with tint(mb, R.choice(cols)): mb.add(V, [tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], [uv(E, .5+.62*(p[0]-cx)/s, .5+.62*(p[1]-cy)/s) for p in V], [.5*q]*n+[q]*n, smooth=False)
        y += s; r += 1
def slit(mb, R, x, z, w, h, frame):
    """Feritoia alta e stretta con la luce del giorno."""
    with put(mb, x, 0, z):
        with put(mb, 0, -.045, 0): view(mb, w, h, x)
        for s_ in (-1, 1): box(mb, R, (s_*(w/2+.04), -.07, h/2), (.09, .13, h+.12), frame, 2, bev=.015)
        for q in (-.05, h+.05): box(mb, R, (0, -.08, q), (w+.24, .16, .10), frame, bev=.018)
# ---------- granaio
def tithe_barn(R):
    rm = Room('tithe_barn'); X, Y, h, w = 6.0, 3.0, 2.55, '#6A4630'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, 5.); stc = '#C2A67E'
    fl_earth(b, R, -X-.1, X+.1, -Y-.1, Y+.1, '#C49A58', '#A67E48'); rim(rm, R, B, w, t=.26)
    with put(b, 0, 0, .03): [box(b, R, (x+R.uniform(-.02, .02), y, 0), (1.92, .285, .05), R.choice(('#C08C52', '#CB985C', '#B58048', '#D0A064')), 1, bev=.010) for x in (-2.35, -.40, 1.55, 3.5, 5.0) for y in (-.88, -.59, -.295, 0, .295, .59, .88)]
    straw_litter(b, R, -5.8, 5.8, -2.8, 2.8, 900, .010); straw_litter(b, R, -5., 5., -.9, .9, 160, .060); straw_litter(b, R, -1.5, 2.6, 1.0, 2.6, 260, .012)
    P = [(2.85, 0), (2.84, 1.5), (2.62, 2.75), (2.05, 4.05), (1.10, 5.35), (.06, 6.45)]; T = [(3.22, 2.36), (2.92, 3.0), (2.34, 4.22), (1.36, 5.58), (0, 6.98)]; zf = lambda y: next(lerp(z0, z1, (p0-abs(y))/(p0-p1)) for (p0, z0), (p1, z1) in zip(T, T[1:]) if p1-1e-6 <= min(abs(y), 3.22) <= p0+1e-6)
    cx = (-5.86, -3.70, -1.66, 1.66, 3.70, 5.86)
    def paint(mb, W, g):
        hole = (W/2-1.42, W/2+1.42, -1, 3) if g == 'WallFront' else None
        with tint(mb, stc): stone_field(mb, R, 0, W, -.05, 1.05, .10, row=(.15, .25), wd=(.18, .40), hole=hole, top_jag=.04); 
        wall_planks_in(mb, R, W, h-1.0, ('#6E5040', '#7A5A46', '#64483A', '#80604C'), 1.0, .20)
        with tint(mb, '#5E4C3C'): quad(mb, [(0, .01, -.05), (W, .01, -.05), (W, .01, 1.05), (0, .01, 1.05)], PLASTER, .6)
        box(mb, R, (W/2, -.06, h-.06), (W, .22, .22), w, bev=.03); box(mb, R, (W/2, -.05, 1.08), (W, .16, .12), w, bev=.02)
        if g in ('WallBack', 'WallFront'):
            for x in (cx if g == 'WallBack' else [-q for q in cx][::1]):                                # saette sotto la gronda
                for s_ in (-1, 1):
                    if abs(x+X+s_*.5-X) < 5.9 and not (g == 'WallFront' and abs(x+s_*.6) < 1.5): seg(mb, R, (x+X+s_*.10, -.08, h-.78), (x+X+s_*.52, -.08, h-.14), (.09, .13), w)
            for x in ((-4.78, -2.68, 2.68, 4.78) if g == 'WallBack' else (-4.78, 4.78)): slit(mb, R, x+X, 1.22, .15, .92, w)
        else: slit(mb, R, W/2, 1.22, .15, .92, w) if g == 'WallRight' else None
    F = wall_split(rm, R, -X, X, -Y, Y, h, paint)
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):                                              # paglia a corsi, arcarecci e centine ricurve
        mc = rm.g[g]; k = 9; S = lambda v: (lambda q: Vector((0, lerp(T[min(3, int(q))][0], T[min(3, int(q))+1][0], q-min(3, int(q))), lerp(T[min(3, int(q))][1], T[min(3, int(q))+1][1], q-min(3, int(q))))))(4*v)
        for j in range(k):
            f = lambda u, v, j=j: (lambda p: Vector((lerp(-X-.12, X+.12, u), sg*(p.y+.02), p.z-.05*(1-v)-.02*math.sin(u*90+2*j))))(S((j+v)/k))
            with tint(mc, '#DDB25A', False): sheet(mc, f, 60, 2, THATCH, lambda u, v: lerp(.60, 1, v), lambda u, v, j=j: (tri_wave(u*7+j*.3), lerp(.65, 1, v)), flip=sg < 0)
        for (y0_, z0_) in ((2.72, 3.05), (2.02, 4.42), (1.12, 5.62)): box(mc, R, (0, sg*y0_, z0_), (2*X+.2, .15, .15), w, 0, Matrix.Rotation(-sg*.9, 4, 'X'), .02)
        for x in cx:
            for i, (p, q) in enumerate(zip(P, P[1:])): seg(mc, R, (x, sg*p[0], p[1]-.05*(i > 0)), (x, sg*q[0], q[1]+.05), (.24, .30-.02*i), w, .03)
            for y0_, z0_ in ((2.72, 3.05), (2.02, 4.42), (1.12, 5.62)): rod(mc, (x-.20, sg*(y0_-.10), z0_-.08), (x+.20, sg*(y0_-.10), z0_-.08), .028, '#8E6440', reg=W_PAINT[0])
    box(rm.g['WallBack'], R, (0, 0, 6.62), (2*X+.5, .22, .26), w, bev=.04)
    for x in cx[1:-1]: box(rm.g['Ceiling'], R, (x, 0, 4.72), (.18, 3.1, .22), w, 1, bev=.03); [seg(rm.g['Ceiling'], R, (x, s_*.95, 4.78), (x, s_*1.42, 4.10), (.12, .12), w) for s_ in (-1, 1)]
    for g, x in (('WallLeft', -X), ('WallRight', X)):                                                # timpani
        mc = rm.g[g]; f = 1 if x < 0 else -1; gable_boards(mc, R, x, f, -3.15, 3.15, lambda y: zf(y)-.02, ('#B48646', '#C09250', '#A67A3E'), h-.05, 26)
        box(mc, R, (x+f*.08, 0, 4.30), (.16, 4.2, .18), w, 1, bev=.025); box(mc, R, (x+f*.08, 0, 5.35), (.15, .17, 2.3), w, 2); [seg(mc, R, (x+f*.08, s_*1.5, 4.36), (x+f*.08, s_*.12, 5.5), (.12, .13), w) for s_ in (-1, 1)]
    with put(rm.g['WallFront'], X, -Y, 0, 180):                                                      # portone a due ante e pali
        mf = rm.g['WallFront']; [box(mf, R, (X+s_*1.46, -.08, 1.28), (.20, .24, 2.56), w, 2, bev=.03) for s_ in (-1, 1)]
        for s_ in (-1, 1): [box(mf, R, (X+s_*(.14+.262*i), -.03, 1.20), (.25, .06, 2.38), R.choice(('#8E6040', '#9A6A46', '#825638')), 2, bev=.010) for i in range(5)]; [box(mf, R, (X+s_*.70, -.09, z), (1.28, .06, .15), '#6E4A30') for z in (.35, 1.95)]; seg(mf, R, (X+s_*.12, -.09, .42), (X+s_*1.28, -.09, 1.88), (.05, .14), '#6E4A30'); [box(mf, R, (X+s_*1.0, -.125, z), (.62, .015, .06), IRONC, bev=.004) for z in (.35, 1.95)]
        box(mf, R, (X, -.17, 1.15), (1.6, .09, .13), '#5E4030', bev=.02)
    # fienile sul lato sinistro
    lx, lz = -3.42, 2.72; m = b
    [box(m, R, (lerp(-X, lx, (i+.5)/11), 0, lz-.03), ((lx+X)/11-.006, 2*Y-.1, .06), R.choice(('#A87A4A', '#B58654', '#9C7044')), 1, bev=.008) for i in range(11)]; [box(m, R, ((lx-X)/2, y, lz-.16), (lx+X, .16, .20), w, bev=.025) for y in (-2.72, -1.4, 0, 1.4, 2.72)]; box(m, R, (lx, 0, lz-.16), (.22, 2*Y, .26), w, 1, bev=.035); rm.box((-X, -Y, lz-.28), (lx, Y, lz))
    for y in (-2.35, .55):
        box(m, R, (lx, y, lz/2-.1), (.22, .22, lz-.2), w, 2, bev=.03); rm.box((lx-.11, y-.11, 0), (lx+.11, y+.11, lz)); [seg(m, R, (lx, y+s_*.08, lz-.95), (lx, y+s_*.58, lz-.24), (.12, .13), w) for s_ in (-1, 1)]
    sy = 1.32; p0, p1 = Vector((-.50, sy, 0)), Vector((lx+.02, sy, lz)); rm.info['ramp'] = [tuple(p0), tuple(p1+(p1-p0)*.025), .86]
    for s_ in (-1, 1): seg(m, R, p0+Vector((0, s_*.42, -.02)), p1+Vector((0, s_*.42, .10)), (.08, .20), '#7A5236', .02)
    for i in range(1, 11): q = i/11; box(m, R, tuple(lerp(p0[k], p1[k], q) for k in range(3)), (.24, .80, .05), '#A67648', 1, bev=.012)
    for y0_, y1_ in ((-Y+.05, sy-.5), (sy+.5, Y-.05)):                                                  # parapetto del fienile
        n = max(1, round((y1_-y0_)/.95)); [box(m, R, (lx, lerp(y0_, y1_, i/n), lz+.45), (.11, .11, .92), w, 2, bev=.02) for i in range(n+1)]; [box(m, R, (lx, (y0_+y1_)/2, lz+z), (.08, y1_-y0_, .10), w, 1, bev=.018) for z in (.46, .86)]; rm.box((lx-.06, y0_, lz), (lx+.06, y1_, lz+1.))
    with put(m, -5.0, -.55, lz): hay(m, R, 1.75, 3.6, .72, 700)
    rm.box((-5.7, -2.1, lz), (-4.3, 1.0, lz+.5)); straw_litter(m, R, -5.8, lx-.1, -2.8, 2.8, 420, lz+.012)
    rm.put(p_barn_tools(R, 2.0), -X+.07, -.2, 90, lz+.55, 'WallLeft', False)
    g = b; box(g, R, (-4.1, -.2, 5.42), (.13, 3.7, .15), w, 1); turn_x(g, (-4.1, -1.5, 5.12), .13, .06, '#8E6440'); rope(g, (-4.1, -1.63, 5.12), (-4.1, -1.66, 3.75), '#C9A468', .016); rope(g, (-4.1, -1.37, 5.12), (-4.1, -1.34, 3.35), '#C9A468', .016); ring_rod(g, (-4.1, -1.34, 3.27), .075, .016, IRONC, 10, 'y')
    # arredi
    red = '#B0463A'; on_wall(rm, F, 'WallLeft', p_sack_pile(R, (4, 3, 2), '#CDB083', red), 1.55, out=.62); on_wall(rm, F, 'WallBack', p_sack_pile(R, (3, 2, 1), '#C6A878', red), 1.55, out=.55); on_wall(rm, F, 'WallBack', p_sack_pile(R, (3, 2), '#D3BC8E', red), 3.35, out=.60); on_wall(rm, F, 'WallLeft', p_barn_tools(R, 2.1), 4.15, .05, out=.05, solid=False)
    on_wall(rm, F, 'WallLeft', p_trunk(R, .9, .55, .62, '#8A5A38', IRONC), 3.45, out=.50); on_wall(rm, F, 'WallBack', p_winnower(R), 6.20, out=.52); on_wall(rm, F, 'WallBack', p_grain_bay(R, 1.78, .95), 8.68, out=.30); rm.put(p_harvest_wagon(R), 4.75, 1.72, 180)
    rm.put(p_big_scale(R), 5.15, -1.55, 90); rm.put(p_crate(R, .55, .34, STRAWC), 1.95, -1.95, 14); rm.put(p_crate(R, .48, .30, None), 2.75, -1.55, -20); rm.put(p_crate(R, .48, .30, '#D6762C'), 2.55, -2.4, 40)
    m = MB(); [sheaf(m, R, x, y, 0, s_, q, q2) for x, y, s_, q, q2 in ((0, 0, 1.05, 4, 0), (.34, .05, .95, 0, 6), (.15, -.28, 1.0, -5, 3))]; rm.put(m, -1.95, -2.35); rm.put(p_straw(R, 'broom'), lx+.20, -.05+.6, 90, 1.15, 'Base', False, 1.5)
    rm.put(p_bucket(R, .18, .32), -2.7, -2.4); on_wall(rm, F, 'WallRight', p_straw(R, 'ring'), 1.3, 1.75, solid=False, out=.05)
    for x, y, rz, z in ((-1.52, 2.62, 0, 1.85), (3.84, 2.62, 0, 1.85)): rm.put(p_wall_lantern(R), x, y, rz, z, 'WallBack', False)
    rm.put(p_wall_lantern(R), lx-.02, .42, 0, 1.75, 'Base', False); rm.put(p_wall_lantern(R), -X+.12, -2.2, 90, 1.7, 'WallLeft', False)
    for x in (-4.78, -2.68, 2.68, 4.78): rm.light('omni', (x, 2.3, 1.75), '#C8C6EE', 1.5, 2.8)
    rm.light('omni', (-1.5, 2.2, 1.9), '#FFB45E', 2.4, 4.4); rm.light('omni', (3.8, 2.2, 1.95), '#FFB45E', 2.4, 4.4); rm.light('omni', (-4.4, .2, 1.7), '#FFA64E', 3.0, 4.); rm.light('omni', (0, -.4, 4.2), '#FFD79A', 3.2, 9.); rm.light('omni', (-4.6, -.3, 4.6), '#FFD08A', 2.2, 5.); rm.light('omni', (4.4, -.8, 3.6), '#FFD79A', 1.8, 6.); rm.light('omni', (.2, -2.2, 1.7), '#FFE8C0', 1.6, 4.5)
    m = MB(); lantern_on(m, R, 0, 0, 0, 1.25); rm.put(m, -3.85, 2.25, 0, lz+.01, 'Base', False); rm.light('omni', (-3.85, 2.25, lz+.34), '#FFB45E', 2.2, 4.6)          # un lume sul soppalco e uno appeso al colmo
    rm.put(p_hanging_lantern(R, 2.7), 1.15, 0, 0, 6.45, 'WallBack', False); rm.light('omni', (1.15, 0, 3.28), '#FFB45E', 2.9, 5.4)
    rm.exits += [dict(to='outside', at=[0, 0, 2.85])]; rm.info.update(size=[12., 6., 7.], spawn=[0, .08, 2.1], cam='corner', sky=2.6); return rm
def barn_cellar(R):
    rm = Room('barn_cellar'); X, Y, zs, rise, w = 3.5, 2.25, 2.12, 1.25, '#7A5236'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); lime = ('#EFE4CC', '#E6D9BE', '#F4EBD6', '#DDCFB2', '#EADFC6'); room_box(rm, -X, X, -Y, Y, 3.4)
    fl_slabs(b, R, B, .62, ('#D2A876', '#C79B68', '#DAB384', '#BE935F'), .12, .012); under(b, B, '#7A6248'); rim(rm, R, B, w, '#E0D2B4', .24)
    nic = [(.62+1.12*i, .62, .82, 1.18, 1.) for i in range(4)]; dx, zt = 6.05, .48; dr = (dx, zt, .98, 1.58, 1.)
    top = lambda sgn: (lambda u: zs+rise*math.sqrt(max(0, 1-((u-Y)/Y)**2)))
    for g, (x, y, rz, W) in wall_frames(-X, X, -Y, Y).items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            if g in ('WallLeft', 'WallRight'): block_wall(mb, R, W, zs+rise, lime, top=top(1), back='#B8A68A')
            else: block_wall(mb, R, W, zs+.06, lime, nic+[dr] if g == 'WallBack' else (), back='#B8A68A')
            box(mb, R, (W/2, -.08, zs), (W, .20, .22), w, bev=.03); [box(mb, R, (q, -.07, zs/2), (.18, .18, zs), w, 2, bev=.025) for q in ((.09, W-.09) if g != 'WallBack' else (.09, 5.24, W-.09))]
            if g == 'WallBack':
                for (nx, nz, nw, nh, k), kind in zip(nic, ('apples', 'cheese', 'jars', 'honey')):
                    with put(mb, nx, 0, nz):
                        recess(mb, R, nw, nh, .30, 1., 0., '#D8C6A4', .62, ('#F2E8D2', '#E8DBC0'), .15, .85)
                        box(mb, R, (0, -.10, -.05), (nw+.30, .24, .09), '#EADFC6', bev=.02)
                        with put(mb, 0, .27, 0): niche_store(mb, R, nw-.06, nh, kind)
                with put(mb, dx, 0, zt): recess(mb, R, .98, 1.58, .22, 1., 0., '#D8C6A4', .7, ('#F2E8D2', '#E8DBC0'), .17, .85)
                with put(mb, 0, .16, zt): door_in(mb, R, dx, .94, 1.54, '#7A4E32', True, '#6A4630')
                for s_, q in ((1, 5.24), (-1, W-.09)): seg(mb, R, (q+s_*.06, -.10, zs-.52), (q+s_*.40, -.10, zs-.10), (.09, .12), w)
                for q in (1.0, 2.9, 4.2, 5.24): rod(mb, (q, -.02, zs), (q, -.30, zs), .055, '#8E6440', reg=W_PAINT[1])
    x_vault(rm, R, X, Y, zs, rise, lime, .46, 8, back='#C8B89A'); x_ribs(rm, R, (-X+.14, -1.17, 1.17, X-.14), Y, zs, rise, ('#F2E8D2', '#E8DBC0'), .20, .10)
    for i in range(3): rm.box((dx-X-.72, Y-.30*(3-i)-.32, 0), (dx-X+.72, Y, zt*(i+1)/4)); wedge(b, R, rect_poly(dx-X-.72+.0*i, min(X-.02, dx-X+.72), Y-.30*(3-i)-.32, Y-.30*(2-i)-.32), 0, zt*(i+1)/4, ('#EFE4CC', '#E2D5BA'), course=.16)
    wedge(b, R, rect_poly(dx-X-.72, min(X-.02, dx-X+.72), Y-.32, Y-.0), 0, zt, ('#EFE4CC', '#E2D5BA'), course=.16); rm.box((dx-X-.72, Y-.32, 0), (dx-X+.72, Y, zt))
    F = wall_frames(-X, X, -Y, Y); on_wall(rm, F, 'WallLeft', p_veg_rail(R, 2.3), 2.45, 1.0, out=.06, solid=False)
    on_wall(rm, F, 'WallLeft', p_wicker_cage(R, .95, .30, '#C79A5E'), .95, out=.42); on_wall(rm, F, 'WallLeft', p_wicker_cage(R, .92, .29, '#B98A5A'), 3.05, out=.40); on_wall(rm, F, 'WallLeft', p_wicker_cage(R, 1.02, .30, '#A8794A'), 4.05, out=.42)
    rm.put(p_salt_trough(R), -1.95, .30, 28); rm.put(p_milk_bench(R), .95, 1.28, 0)
    for x, y, z, s_, c, a in ((-.85, 1.86, 0, .46, None, 0), (-.36, 1.80, 0, .46, STRAWC, 8), (-.62, 1.84, .34, .42, '#D98A3A', -6), (2.0-.55, -1.75, 0, .46, None, 12), (1.95, -1.72, 0, .42, STRAWC, -14), (2.30, .30-.1, 0, .40, '#C23A2A', 20)): rm.put(p_crate(R, s_, .32, c), x, y, a, z)
    on_wall(rm, F, 'WallLeft', p_straw(R, 'ring'), 2.25, 2.60, out=.04, solid=False, ) ; on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.42, 2.30, out=.16, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), .14, 1.62, out=.17, solid=False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.2, 1.75, out=.04, solid=False)
    m = MB(); jar(m, 0, 0, 0, '#C98A5A', .56, .22, .55); jar(m, .46, .10, 0, '#DDC79C', .42, .17, .55); rm.put(m, -2.95, -1.75); straw_litter(b, R, -3.3, 3.3, -2.1, 2.1, 170, .010)
    rm.light('omni', (0, 1.6, 2.25), '#FFB45E', 2.4, 4.4); rm.light('omni', (-2.9, 1.7, 1.6), '#FFB45E', 1.6, 3.4); rm.light('omni', (2.9, -.6, 1.7), '#FFB45E', 1.5, 3.4); rm.light('omni', (2.5, 1.3, 1.6), '#DDE6F8', 1.6, 3.); rm.light('omni', (0, -.8, 2.5), '#FFE2B4', 1.5, 6.); rm.light('omni', (-1.6, -.6, .5), '#A8A0E0', .9, 2.2)
    rm.exits += [dict(to='outside', at=[dx-X, zt, -Y+.15])]; dim(rm, .8); rm.info = dict(size=[7., 4.5, 3.4], spawn=[dx-X, .05, .4], cam='corner'); return rm
# ---------- bottaio
def cooperage(R):
    rm = Room('cooperage'); X, Y, zs, rise, w = 4.0, 3.3, 2.45, 1.85, '#7E5434'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); plum = '#7E3E50'; room_box(rm, -X, X, -Y, Y, 3.4); st = ('#A8683A', '#B87644', '#99602F', '#C28250', '#A46C3C')
    fl_endgrain(b, R, B, .44, ('#B87C48', '#C48A54', '#A86E3E', '#CB9560')); rim(rm, R, B, w, '#B8A488', .24)
    def paint(mb, W, g):
        hl = (W/2, 1.22) if g == 'WallFront' else None
        wall_plaster_in(mb, R, W, zs+.05, plum, .70); n = 3 if g != 'WallFront' else 4; frame_in(mb, R, W, zs, 0, n, w, .18); box(mb, R, (W/2, -.08, zs-.02), (W+.1, .24, .22), w, bev=.03)
    F = wall_split(rm, R, -X, X, -Y, Y, zs, paint); arc = lambda t: (Y*math.cos(t), zs+rise*math.sin(t))
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):                                              # volta a doghe con quattro cerchi di ferro
        mc = rm.g[g]; n = 11
        for i in range(n):
            a, c = math.pi/2*i/n, math.pi/2*(i+1)/n; p, q = arc(a), arc(c); L = math.dist(p, q); an = math.atan2(q[1]-p[1], -(q[0]-p[0])); x = -X-.15; ty = R.choice(st)
            while x < X+.15:
                l = min(R.uniform(1.8, 3.4), X+.15-x); l = X+.15-x if X+.15-x-l < .5 else l; box(mc, R, (x+l/2, sg*(p[0]+q[0])/2, (p[1]+q[1])/2+.03), (l-.006, L+.012, .07), R.choice(st), 0, Matrix.Rotation(-sg*an, 4, 'X'), .010); x += l
        for x in (-2.75, -.92, .92, 2.75):
            m = 14
            for i in range(m):
                a, c = math.pi/2*i/m, math.pi/2*(i+1)/m; p, q = arc(a), arc(c); an = math.atan2(q[1]-p[1], -(q[0]-p[0])); k = .985; cy, cz = (p[0]+q[0])/2*k, zs+((p[1]+q[1])/2-zs)*k; box(mc, R, (x, sg*cy, cz), (.17, math.dist(p, q)+.02, .035), '#54525A', 0, Matrix.Rotation(-sg*an, 4, 'X'), .006); i % 2 or soft(mc, (x, sg*cy*.99, zs+(cz-zs)*.985-.02), (.05, .05, .035), '#77757C', 2, 0, 7, 4)
    for g, x in (('WallLeft', -X), ('WallRight', X)):                                                # lunette color prugna con ghiera di doghe
        mc = rm.g[g]; f = 1 if x < 0 else -1; gable_boards(mc, R, x, f, -Y+.02, Y-.02, lambda y: zs+rise*math.sqrt(max(0, 1-(y/Y)**2)), ('#874656', '#7A3A4C', '#90505E'), zs, 20)
        for i in range(18): t = math.pi*(i+.5)/18; p, q = arc(math.pi*i/18), arc(math.pi*(i+1)/18); seg(mc, R, (x+f*.07, p[0]*.97, zs+(p[1]-zs)*.97), (x+f*.07, q[0]*.97, zs+(q[1]-zs)*.97), (.20, .17), w, .02)
        box(mc, R, (x+f*.06, 0, zs+rise*.48), (.13, .16, rise*.96), w, 2)
    with put(rm.g['WallFront'], X, -Y, 0, 180):
        mf = rm.g['WallFront']; [box(mf, R, (X+s_*1.20, -.07, 1.12), (.18, .22, 2.24), w, 2, bev=.03) for s_ in (-1, 1)]; box(mf, R, (X, -.08, 2.26), (2.6, .22, .18), w, bev=.03)
        for s_ in (-1, 1): [box(mf, R, (X+s_*(.115+.22*i), -.05, 1.09), (.21, .06, 2.12), R.choice(('#A06A40', '#AC7448', '#925E38')), 2, bev=.010) for i in range(5)]; [box(mf, R, (X+s_*.56, -.11, z), (1.05, .05, .13), '#6E4A30') for z in (.32, 1.80)]; [box(mf, R, (X+s_*.80, -.14, z), (.52, .015, .055), IRONC, bev=.004) for z in (.32, 1.80)]
        window_in(mf, R, 1.25, 1.0, .8, .9, w); window_in(mf, R, 5.75, 1.0, .8, .9, w)
    with put(rm.g['WallRight'], X, Y, 0, -90): window_in(rm.g['WallRight'], R, 4.4, 1.0, .85, .95, w)
    on_wall(rm, F, 'WallLeft', p_cask_pyramid(R), 1.30, out=.72); on_wall(rm, F, 'WallLeft', p_open_vat(R, .60, .92), 3.0, out=.82); on_wall(rm, F, 'WallLeft', p_open_vat(R, .58, 1.02, None), 4.45, out=.85)
    m = p_shelf(R, 1.55, 1, .30, .4, HONEY); [merge(m, p_barrel(R, .10+.015*(i % 2), .24+.03*(i % 3)), -.55+.27*i, -.16, .03) for i in range(5)]; on_wall(rm, F, 'WallLeft', m, 3.55, 1.52, out=.03, solid=False)
    on_wall(rm, F, 'WallBack', p_stave_fan(R, 2.0, 2.2), 1.75, out=.08); on_wall(rm, F, 'WallBack', p_hoop_rail(R, 2.0), 3.95, 0, out=.07, solid=False); rm.put(p_anvil(R), .25, 1.95, 15); rm.put(p_cooper_fire(R), 2.45, 1.35)
    turn(rm.g['WallBack'], [(.15, 2.55, .8), (.15, 4.3, .9)], '#A8603A', c=(2.45, 1.35, 0), reg=PLASTER, n=16)
    m = p_joiner_bench(R); rm.put(m, -.35, .15, 12); rm.put(p_jointer(R), -1.55, -1.35, -14); rm.put(p_chop_block(R), 1.05, -.75, 10); rm.put(p_bucket(R, .16, .30), .28, -.95); rm.put(p_stool(R, .17, .36, OAK), -2.15, -.85+.1)
    on_wall(rm, F, 'WallBack', p_logs(R, .8, 3), 5.05, out=.05); rm.put(p_logs(R, .75, 2), 3.05, .15, -90, solid=False); rm.put(p_barrel(R, .30, .72), 2.95, -2.45); rm.put(p_barrel(R, .30, .72), 2.30, -2.55); rm.put(p_barrel(R, .24, .56), 2.75, -1.95)
    for x, y, r_ in ((-1.35, 1.55, .20), (-1.2, 1.62, .15), (.75, -1.75, .22)): [ring_rod(b, (x+.02*q, y, .018+.02*q), r_-.012*q, .012, IRONC, 18) for q in range(3)]
    for x, y, W, D, k in ((-.6, -.6, 2.8, 2.6, 260), (1.0, -.7, 1.7, 1.5, 130), (-1.6, .6, 1.6, 2., 90)): shavings(b, R, x, y, .004, W, D, k, '#E2BC86')
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.15, 1.75, out=.10, solid=False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 5.20, 1.95, out=.10, solid=False); on_wall(rm, F, 'WallLeft', p_straw(R, 'ring'), .72, 1.95, out=.05, solid=False); on_wall(rm, F, 'WallRight', p_tool_rail(R, ('saw', 'mallet', 'hammer', 'blade', 'blade'), 1.4, .42), 2.4, 1.7, out=.05, solid=False)
    rm.light('omni', (2.45, .75, .95), '#FF8A3A', 4.5, 5.2, True); rm.light('omni', (-3.0, -.9, 1.9), '#FFB45E', 2.2, 4.2); rm.light('omni', (-3.0, 2.1, 2.05), '#FFB45E', 2.0, 3.8); rm.light('omni', (.1, 1.9, 2.6), '#FFC890', 1.8, 5.); rm.light('omni', (0, -1.6, 3.0), '#FFD6A4', 2.4, 7.); rm.light('omni', (1.8, -2.2, 1.7), '#DCE6F8', 1.6, 4.)
    rm.exits += [dict(to='outside', at=[0, 0, 3.2])]; rm.info = dict(size=[8., 6.6, 4.4], spawn=[0, .05, 2.6], cam='corner'); return rm
# ---------- portale
def stair_mouth(rm, R, g, F, t, w, h, up=False, cols=('#D9BE8C', '#CDB080', '#E4CB9C')):
    """Vano ad arco nella torre con gradini che scendono (o salgono) oltre la parete."""
    x, y, rz, W = F[g]; mb = rm.g[g]; n = 4; d = 1.15
    with put(mb, x, y, 0, rz), put(mb, t, 0, 0):
        recess(mb, R, w, h, d, 1.3, -.70 if not up else 0, '#8E7858', .22, cols, .20, .50, -.06)
        for i in range(n):
            y0 = d*i/n; z = -.16*(i+1)+.04 if not up else .19*(i+1); box(mb, R, (0, y0+d/n/2, z/2-.35 if not up else z/2), (w-.01, d/n, z+.70 if not up else z), cols[i % 3], 0, bev=.02)
def gate_room(R):
    rm = Room('gate_room'); X, Y, h, zr, w = 3.25, 2.05, 2.15, 3.75, '#7A5236'; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); red = '#A8453A'; sc = ('#D9BE8C', '#CDB080', '#E4CB9C', '#C6A876'); room_box(rm, -X, X, -Y, Y, 3.)
    fl_planks(b, R, B, .25, ('#A8764A', '#B58252', '#9A6A40', '#BE8C5A'), 'x', 0, (1.5, 2.8)); rim(rm, R, B, w, t=.26); aw, ah, ay = 1.02, 1.92, -.85; F = wall_frames(-X, X, -Y, Y)
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            if g in ('WallBack', 'WallFront'): wall_plaster_in(mb, R, W, h, red, .78); frame_in(mb, R, W, h, 0, 4, w, .17)
            else:
                t = ay+Y if g == 'WallLeft' else Y-ay; block_wall(mb, R, W, h, sc, [(t, 0, aw, ah, 1.3)], .34, .20, .05, back='#8E7858'); box(mb, R, (W/2, -.05, h-.06), (W, .20, .18), w, bev=.025)
    stair_mouth(rm, R, 'WallLeft', F, ay+Y, aw, ah); stair_mouth(rm, R, 'WallRight', F, Y-ay, aw, ah, True)
    gable_in(rm, R, -X, X, Y, h, zr, w, ('#6E4C34', '#7A5640', '#64442E'), red, cover='#6F8A44', over=.30, rafters=9)
    for g, x in (('WallLeft', -X), ('WallRight', X)): m = rm.g[g]; f = 1 if x < 0 else -1; [seg(m, R, (x+f*.05, s_*.10, h+.05), (x+f*.05, s_*1.05, h+.62), (.10, .12), w) for s_ in (-1, 1)]
    with put(rm.g['WallRight'], X-.02, ay, 0, -90): merge(rm.g['WallRight'], p_iron_gate(R, aw-.02, ah), 0, 0, 0)
    wb, wf = rm.g['WallBack'], rm.g['WallFront']
    with put(wb, -X, Y, 0, 0): [(window_in(wb, R, x_, .98, .72, .82, w, sill='#E6D6B4' if x_ < 3 else None, muntins=(0, 0)), [seg(wb, R, (x_+a, -.075, .98+c), (x_+a2, -.075, .98+c2), (.012, .018), '#5E564E', .002) for k in range(-3, 4) for a, c, a2, c2 in diag(k*.24, .72, .82)]) for x_ in (2.45, 5.0)]
    with put(wf, X, -Y, 0, 180): [window_in(wf, R, x_, .98, .72, .82, w) for x_ in (1.6, 4.9)]
    rm.put(p_windlass(R), -2.08, 1.18, 0); rm.put(p_iron_stove(R, 2.4), .20, 1.50, 0); on_wall(rm, F, 'WallBack', p_pole_rack(R), 4.12, out=.05); on_wall(rm, F, 'WallBack', p_logs(R, .42, 1), 2.92, out=.12, solid=False)
    m = MB(); bed(m, R, .82, 1.75, '#8A5F3C', '#6E8A4E', style=0, cover2='#5E7A44'); on_wall(rm, F, 'WallRight', m, 1.05-.52, out=.06)
    for i in range(4): on_wall(rm, F, 'WallBack', p_round_shield(R, *(('#5F7A42', '#E0D0A8'), ('#5F7A42', '#A8453A'), ('#E0D0A8', '#5F7A42'), ('#A8453A', '#E0D0A8'))[i], r=.21), 4.75+.40*i, .74, out=.10, solid=False)
    m = p_table(R, 1.45, .80, .74, '#A8764A'); candle(m, R, -.45, .14, .74, .10); lantern_on(m, R, -.12, .10, .74, .8); loaf(m, R, .42, .10, .74, .20); cup(m, .18, -.20, .74)
    for x_, y_, a in ((-.30, -.18, 10), (-.12, -.24, 40), (.02, -.12, 70), (.40, -.22, 25)): 
        with put(m, x_, y_, .775, a): box(m, R, (0, 0, 0), (.065, .065, .065), '#EADDC0', bev=.010); [box(m, R, (dx_, -.033, dz_), (.012, .004, .012), '#3A2A20', bev=.001) for dx_, dz_ in ((-.016, -.016), (.016, .016))]
    rm.put(m, -.55, -.15, -8); [rm.put(p_stool(R, .17, .42, c), x_, y_, a) for x_, y_, a, c in ((-.95, -.92, 0, '#8E5C36'), (-.20, -.98, 30, '#9A6840'), (.58, .10, 60, '#8E5C36'))]
    rm.put(p_floor_grate(R, 1.05, .80), 1.35, -.95, 0, .012, solid=False); rm.put(p_horn(R), 2.75, -.05-.15, -40); on_wall(rm, F, 'WallRight', p_boot_bench(R, .8), 3.60, out=.34)
    on_wall(rm, F, 'WallBack', p_pegs(R, .7, ((-.15, .30, .80, '#5F7A42'), (.17, .28, .78, '#A8453A'))), 6.02, 1.58, out=.05, solid=False); on_wall(rm, F, 'WallBack', p_straw(R, 'ring'), 3.32, 1.30, out=.10, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 1.72, 1.65, out=.12, solid=False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.05, 1.62, out=.08, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 3.25, 1.65, out=.10, solid=False)
    rm.put(p_bucket(R, .15, .28, '#4A4746'), -.42, 1.62); ring_rod(b, (-2.6, .10, .02), .10, .018, IRONC, 12); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 1.85, 1.65, out=.10, solid=False)
    rm.light('omni', (-1.5, 1.5, 1.8), '#FFB45E', 2.4, 4.2); rm.light('omni', (-.6, -.1, 1.25), '#FFB45E', 1.6, 3.); rm.light('omni', (.2, 1.0, .5), '#FF8A3A', 2.2, 2.8, True); rm.light('omni', (1.75, 1.3, 1.5), '#DDE4FA', 2.2, 3.6); rm.light('omni', (-.8, 1.4, 1.5), '#DDE4FA', 1.4, 3.); rm.light('omni', (-2.7, -.85, .9), '#FFB45E', 2.0, 3.); rm.light('omni', (1.0, -1.1, 2.2), '#FFD9A8', 2.0, 5.); rm.light('omni', (1.35, -.95, .35), '#8E9AE0', .9, 1.8)
    rm.exits += [dict(to='outside', at=[-X+.25, 0, -ay])]; dim(rm, .85); rm.info = dict(size=[6.5, 4.1, 3.75], spawn=[-2.3, .05, .85], cam='corner'); return rm
def diag(c, w, h):
    """Segmenti dei listelli a losanga di una finestra w x h, per la diagonale di scostamento c."""
    out = []
    for s in (1, -1):
        p = [(x, h/2+s*(x-c)*1.35) for x in (-w/2, w/2)]; q = []
        (x0, z0), (x1, z1) = p
        t0, t1 = 0., 1.; dz = z1-z0
        a, b = sorted(((0-z0)/dz, (h-z0)/dz)); t0, t1 = max(t0, a), min(t1, b)
        if t1-t0 > .05: out.append((x0+(x1-x0)*t0, z0+dz*t0, x0+(x1-x0)*t1, z0+dz*t1))
    return out
