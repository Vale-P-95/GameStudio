"""Cantine, soffitte e pianerottolo di Hollow Plains (D-055, zero crediti), dai concept assets/art/concept/environments/hollow-plains-interni-5..8.
Eseguito da hollow_plains_interiors.py: ogni funzione ritorna una Room e si registra in ROOMS. Aperture coerenti con il guscio
esterno: abbaino del forno sopra la porta, grate a filo terra, botola sul fianco destro della locanda e sul retro del vasaio."""
# ---------- pavimenti e gusci
def vouss(g, R, p, T, N, L, w, d, col):
    """Concio di costolone: T lungo l'arco, N verso l'interno."""
    T, N = Vector(T).normalized(), Vector(N); N = (N-T*N.dot(T)).normalized(); W = N.cross(T); o = g.M.copy(); g.M = o @ Matrix.Translation(p) @ Matrix((T, W, N)).transposed().to_4x4()
    tile(g, R, rect_poly(-L/2, L/2, -w/2, w/2), col, [S_PAINT[i] for i in (0, 2, 3, 6)], d/2, bev=.025, h=d, gap=.003); g.M = o
def leaves(mb, R, f, k, s=.12, cols=('#6F9A3E', '#8DB04C', '#557F34', '#7DA648')):
    """Foglie cuoriformi piegate lungo la nervatura su una superficie f(u, v) -> (punto, normale), senza contorno."""
    sh = ((0, 0, 0), (.42, -.08, .10), (.50, .28, .12), (.26, .66, .06), (0, 1.0, -.10), (-.26, .66, .06), (-.50, .28, .12), (-.42, -.08, .10), (0, .4, 0))
    for _ in range(k):
        p, n = f(R.random(), R.random()); p, n = Vector(p), Vector(n).normalized(); a = R.uniform(-.9, .9); t = n.cross(Vector((0, 0, 1))).normalized(); dn = (Vector((0, 0, -1))*math.cos(a)+t*math.sin(a)+n*R.uniform(.15, .6)).normalized(); sd = dn.cross(n).normalized(); up = sd.cross(dn).normalized(); q = s*R.uniform(.6, 1.3); o = p+n*R.uniform(.02, .10)
        with tint(mb, R.choice(cols)): mb.add([o+(sd*x+dn*y+up*z)*q for x, y, z in sh], [(8, i, (i+1) % 8) for i in range(8)], [uv(PLASTER, .4+.1*x, .3+.1*y) for x, y, z in sh], [.7, .95, 1., .98, .92, .98, 1., .95, .78], mat=1)
def fl_herring(mb, R, bound, w, cols):
    """Mattoni a spina di pesce, lunghi il doppio della larghezza."""
    under(mb, bound, '#7A5848'); e = max(max(abs(x), abs(y)) for x, y in bound)+3*w; n = int(e/w)+2; c = math.cos(math.pi/4); rot = lambda x, y: ((x-y)*c, (x+y)*c)
    for i in range(-2*n, 2*n):
        for j in range(-n, n):
            for x, y, lx, ly in ((i*w+4*w*j, i*w, 2*w, w), (i*w+4*w*j+2*w, i*w-w, w, 2*w)):
                q = [rot(x, y), rot(x+lx, y), rot(x+lx, y+ly), rot(x, y+ly)]; mx, my = sum(p[0] for p in q)/4, sum(p[1] for p in q)/4
                if max(abs(mx), abs(my)) < e: tile(mb, R, clip(q, bound), R.choice(cols), PLASTER, gap=.004, bev=.010, var=.16)
def fl_fan(mb, R, bound, rings, cols, z=0.):
    """Assi a raggiera: rings = raggi degli anelli, il numero di assi cresce verso l'esterno."""
    under(mb, bound, '#3A2A20', z-.025); turn(mb, [(rings[0], z, .8), (0, z+.001, 1)], cols[0], n=24)
    for r0, r1 in zip(rings, rings[1:]):
        n = round(2*math.pi*r1/.26); off = R.random()
        for i in range(n):
            a0, a1 = 2*math.pi*(i+off)/n, 2*math.pi*(i+1+off)/n; tile(mb, R, clip([(r*math.cos(a), r*math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1/math.cos((a1-a0)/2), (a0+a1)/2), (r1, a1), (r0, a1))], bound), R.choice(cols), W_PAINT, z, bev=.010, gap=.003, wood=True, var=.16)
def fl_cobbles(mb, R, bound, s, cols, moss='#6E8440'):
    """Ciottoli di fiume tondi affondati nel muschio."""
    with tint(mb, moss): 
        e = max(max(abs(x), abs(y)) for x, y in bound); m = len(bound)
        for a, b in zip(bound, bound[1:]+bound[:1]): sheet(mb, lambda u, v: Vector((lerp(0, lerp(a[0], b[0], u), v), lerp(0, lerp(a[1], b[1], u), v), -.018+.014*n3((lerp(a[0], b[0], u)*v, lerp(a[1], b[1], u)*v, 0), 3.))), 8, 9, TURF, lambda u, v: .8+.4*n3((u*3, v*5, a[0]), 2.), lambda u, v: (tri_wave(u*1.3), tri_wave(v*1.7)), flip=True)
    n = int(e/s)+2
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            cx, cy = s*(i+.5*(j % 2))+R.uniform(-.13, .13)*s, s*.87*j+R.uniform(-.13, .13)*s; a0, b0, k = R.uniform(0, 6.28), R.uniform(0, 6.28), 15; r = s*.5*R.uniform(.80, 1.06); ex = R.uniform(.82, 1.12)
            P = clip([(cx+r*ex*(1+.07*math.sin(2*a+a0)+.05*math.sin(3*a+b0))*math.cos(a), cy+r/ex*(1+.07*math.sin(2*a+a0)+.05*math.sin(3*a+b0))*math.sin(a)) for a in (2*math.pi*q/k for q in range(k))], bound)
            if len(P) > 5: tile(mb, R, P, R.choice(cols), S_PAINT, .018, bev=.045, h=.05, gap=.0, var=.16)
def cone_roof(rm, R, r, h, top, thatch='#D9AE58', wood=OAK, n=9):
    """Tetto conico di paglia visto da dentro: trave ad anello, puntoni, arcarecci. Meta' dietro in WallBack, davanti in Ceiling."""
    for a0, a1, ring, g in ((0, 180, 'WallBack', 'WallBack'), (180, 360, 'WallFront', 'Ceiling')):
        mb, mc = rm.g[ring], rm.g[g]; k = 11
        for i in range(k):
            with on_in(mb, r-.03, lerp(a0, a1, (i+.5)/k), h+.12): box(mb, R, (0, 0, 0), (math.pi*r/k+.06, .26, .42), wood, bev=.03)
        for i in range(n+(g == 'WallBack')):
            a = math.radians(lerp(a0, a1, i/n)); c, s_ = math.cos(a), math.sin(a)
            with tint(mc, wood): log(mc, R, (c*r, s_*r, h+.16), (c*.45, s_*.45, h+top), .075, .065, wob=.12)
        f = lambda u, v: (lambda a, q: Vector((math.cos(a)*q, math.sin(a)*q, h+.24+top*v)))(math.radians(lerp(a0, a1, u)), lerp(r+.12, .42, v)); k = 8
        for j in range(k):
            with tint(mc, thatch, False): sheet(mc, lambda u, v: f(u, (j+v)/k)+Vector((0, 0, -.05*(1-v)-.02*math.sin(u*60+j))), 40, 2, THATCH, lambda u, v: lerp(.62, 1, v), lambda u, v: (tri_wave(u*4+j*.3), lerp(.65, 1, v)), flip=True)
        with tint(mc, wood): [log(mc, R, tuple(f(i/12, q)-Vector((0, 0, .06))), tuple(f((i+1)/12, q)-Vector((0, 0, .06))), .028, seg=1, ends=(0, 0)) for q in (.3, .62) for i in range(12)]
def gable_in(rm, R, x0, x1, y1, h, zr, wood, boards, gcol=None, gboards=None, cover='#A05A42', over=.2, rafters=8, collar=True, holes=None):
    """Tetto a due falde visto da dentro, colmo lungo X; timpani intonacati (gcol) o di assi (gboards)."""
    Y = y1+over; an = math.atan2(zr-h, Y); Ls = math.hypot(Y, zr-h)
    for sg, g in ((1, 'WallBack'), (-1, 'Ceiling')):
        mc = rm.g[g]; [box(mc, R, (lerp(x0+.1, x1-.1, i/(rafters-1)), sg*Y/2, (h+zr)/2+.02), (.12, Ls+.05, .15), wood, 1, Matrix.Rotation(-sg*an, 4, 'X'), .02) for i in range(rafters)]; n = 12; box(mc, R, (0, sg*(y1+.06), h+.17), (x1-x0+.2, .06, .40), boards[0])                 # chiude la fessura in gronda
        for i in range(n): q = (i+.5)/n; box(mc, R, (0, sg*(Y+.1)*(1-q), lerp(h, zr, q)+.13), (x1-x0+.3, math.hypot(Y+.1, zr-h)/n-.006, .035), R.choice(boards), 0, Matrix.Rotation(-sg*an, 4, 'X'))
        roof_face(mc, R, gable_f(x0-.2, x1+.2, sg*(Y+.22), h+.12, zr+.32), 'shingle', cover, su=.34, sv=.32, T=.04, under=False)
    wb = rm.g['WallBack']; box(wb, R, (0, 0, zr-.02), (x1-x0+.4, .18, .24), wood, bev=.03); zf = lambda y: h+(zr-h)*(1-abs(y)/Y)
    for g, x in (('WallLeft', x0), ('WallRight', x1)):
        mc = rm.g[g]; f = 1 if x < 0 else -1
        if gboards: gable_boards(mc, R, x, f, -Y, Y, zf, gboards, h, 18)
        else:
            with tint(mc, gcol if isinstance(gcol, str) else gcol[x > 0]): p = [(x, -Y, h), (x, Y, h), (x, 0, zr)]; quad(mc, p if f > 0 else p[::-1], PLASTER, 1., [(0, 0), (.9, 0), (.45, .8)])
        [box(mc, R, (x+f*.04, sg*Y/2, (h+zr)/2-.06), (.14, Ls, .16), wood, 1, Matrix.Rotation(-sg*an, 4, 'X')) for sg in (-1, 1)]; box(mc, R, (x+f*.04, 0, h+(zr-h)/2), (.13, .15, zr-h), wood, 2); box(mc, R, (x+f*.04, 0, h-.02), (.14, 2*Y, .17), wood, 1)
    if collar: zc = lerp(h, zr, .52); [box(rm.g['Ceiling'], R, (lerp(x0, x1, q), 0, zc), (.12, 2*Y*.48, .15), wood, 1) for q in (.34, .67)]
def wall_split(rm, R, x0, x1, y0, y1, h, paint):
    """Applica paint(mb, larghezza, nome) alle quattro pareti, con X lungo il muro e -Y verso la stanza."""
    F = wall_frames(x0, x1, y0, y1)
    for g, (x, y, rz, w) in F.items():
        with put(rm.g[g], x, y, 0, rz): paint(rm.g[g], w, g)
    return F
def grate_window(mb, R, w=.7, h=.36):
    """Bocca di lupo con grata: luce del giorno a filo terra. Origine al centro del bordo basso, schiena su y = 0."""
    with put(mb, 0, -.03, 0): view(mb, w, h, 2.)
    for sx in (-1, 1):
        with tint(mb, '#A39A88'): stone(mb, R, sx*(w/2+.09)-.09, -.06, .18, h+.12, .12)
    for q in (-.14, h):
        with tint(mb, '#A39A88'): stone(mb, R, -w/2-.18, q, w+.36, .14, .14)
    [rod(mb, (-w/2+w*(i+.5)/5, -.08, 0), (-w/2+w*(i+.5)/5, -.08, h), .014) for i in range(5)]; rod(mb, (-w/2, -.08, h*.5), (w/2, -.08, h*.5), .012)
def ringer(rm, ap):
    """Posa contro una parete tonda o poligonale: at(pezzo, gradi, distanza dal muro)."""
    def at(p, deg, inset, z=0., g=None, solid=True, rz=0, side=0., sc=1.): t = math.radians(deg); q = ap-inset; rm.put(p, q*math.cos(t)+side*math.sin(t), q*math.sin(t)-side*math.cos(t), deg-90+rz, z, g or ('Base' if z < .3 else 'WallBack' if deg <= 180 else 'WallFront'), solid, sc)
    return at
def dim(rm, k):
    """Riscala le luci di una stanza piccola e chiara."""
    for l in rm.lights: l['energy'] = round(l['energy']*k, 3)
def walk(rm, name, st=.1, rad=.35, up=.36):
    """Percorribilita': riempie le superfici raggiungibili dal punto d'ingresso con un corpo di raggio rad e gradini <= up, poi
    sceglie per ogni uscita il punto di arrivo libero piu' comodo. Stampa le uscite che non si raggiungono."""
    import numpy as np
    n = max(52, round((max(rm.info['size'][:2])/2+.3)/st)); g = (np.arange(-n, n+1)*st); X, Y = np.meshgrid(g, g, indexing='ij'); box_ = []
    for M, a, b in rm.col:
        I = M.inverted(); x = I[0][0]*X+I[0][1]*Y+I[0][3]; y = I[1][0]*X+I[1][1]*Y+I[1][3]; z0 = M.translation.z; dx, dy = np.maximum(np.maximum(a[0]-x, x-b[0]), 0), np.maximum(np.maximum(a[1]-y, y-b[1]), 0); box_.append((np.hypot(dx, dy), a[2]+z0, b[2]+z0))
    H = [np.zeros_like(X)]
    for d, z0, z1 in box_: H.append(np.where((d < .02) & (z1 < 6), z1, np.nan))
    for k in ('ramp', 'stair'):
        if k in rm.info: p, q, w = rm.info[k]; vx, vy = q[0]-p[0], q[1]-p[1]; L = math.hypot(vx, vy); t = ((X-p[0])*vx+(Y-p[1])*vy)/L; s = abs((X-p[0])*vy-(Y-p[1])*vx)/L; H.append(np.where((t > -.05) & (t < L+.12) & (s < w/2), p[2]+(q[2]-p[2])*np.clip(t/L, 0, 1), np.nan))
    H = np.array(H); ok = ~np.isnan(H)
    for d, z0, z1 in box_: ok &= ~((d < rad) & (np.nan_to_num(H, nan=-9)+up < z1) & (np.nan_to_num(H, nan=-9)+1.5 > z0))
    sp = rm.info['spawn']; i0, j0 = round(sp[0]/st)+n, round(-sp[2]/st)+n; seen = {}; todo = [(l, i0, j0) for l in range(len(H)) if ok[l, i0, j0] and abs(H[l, i0, j0]-sp[1]) < .3][:1]
    for q in todo: seen[q] = 0
    while todo:
        l, i, j = todo.pop(0); h = H[l, i, j]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i+di, j+dj
            if not (0 <= a <= 2*n and 0 <= b <= 2*n): continue
            for m in range(len(H)):
                if ok[m, a, b] and (m, a, b) not in seen and -1. < H[m, a, b]-h < up: seen[(m, a, b)] = seen[(l, i, j)]+1; todo.append((m, a, b))
    P = [(float(g[i]), float(H[l, i, j]), float(-g[j])) for l, i, j in seen if abs(g[i]) < rm.info['size'][0]/2-.25 and abs(g[j]) < rm.info['size'][1]/2-.25]
    if os.environ.get('MAPPA'):                                                                  # . raggiunto, o libero ma isolato, # occupato
        S = {(i, j) for _, i, j in seen}; print(name); [print(''.join('.' if (i, j) in S else 'o' if ok[0, i, j] else '#' for i in range(2*n+1) if abs(g[i]) < rm.info['size'][0]/2)) for j in range(2*n, -1, -2) if abs(g[j]) < rm.info['size'][1]/2]
    if not P: print('INGRESSO BLOCCATO', name)
    for e in rm.exits:
        q = e['at']; D = [(math.hypot(p[0]-q[0], p[2]-q[2])+abs(p[1]-q[1]), p) for p in P if abs(p[1]-q[1]) < 1.3]
        if not D or min(D)[0] > 1.25: print('IRRAGGIUNGIBILE', name, e['to'], round(min(D)[0], 2) if D else None); continue
        lim = max(e.pop('lontano', .75), min(D)[0]+.15); far = [d for d in D if d[0] > lim]; p = min(far or D)[1]
        if hasattr(rm, 'ampia') and abs(p[1]-q[1]) < .1:                                               # stanza allargata: si arriva un passo dentro, davanti alla porta, e la telecamera ha posto alle spalle
            sp = rm.info['spawn']; dx, dz = (sp[0]-q[0], sp[2]-q[2]) if e['to'] == 'outside' else (-q[0], -q[2]); v = max(math.hypot(dx, dz), .01); near = [(math.hypot(t[0]-q[0]-1.3*dx/v, t[2]-q[2]-1.3*dz/v), t) for _, t in D if abs(t[1]-q[1]) < .1]; p = min(near)[1] if min(near)[0] < .8 else p
        e['arrive'] = e.pop('arrivo', None) or [round(v, 2) for v in p]                            # 'arrivo': punto fissato a mano, gia' nelle misure finali
    rm.info['walk_m2'] = round(len({(i, j) for _, i, j in seen})*st*st, 1)
# ---------- forno
def bakery_cellar(R):
    rm = Room('bakery_cellar'); r, h, rise = 3.0, 2.35, 1.15; b = rm.g['Base']; B = ngon(r, 40); brick = ('#D9B98A', '#CFAE7E', '#E2C598', '#C9A574', '#DDBD8C'); rib = ('#E6CFA6', '#DCC298'); at = ringer(rm, r)
    fl_herring(b, R, B, .15, ('#A8533A', '#B35C40', '#9A4A34', '#BA6646')); rim(rm, R, B, OAK, t=.24); poly_box(rm, B, 3.3)
    for x, y, w, k in ((-1.2, -.7, 1.5, 420), (.45, .15, 1.8, 620), (1.2, -1.9, 1.3, 380), (-.3, -2.2, 1.2, 320), (1.6, .3, .9, 220)): dust(b, R, x, y, .006, w, w*.75, ground='#A8533A', k=k)
    dome = lambda t, v: Vector((r*math.cos(v)*math.cos(t), r*math.cos(v)*math.sin(t), h+rise*math.sin(v)))
    dg = lambda u: math.degrees(u/r); door_a = 128
    for g, a0, a1 in (('WallBack', 0, math.pi), ('WallFront', math.pi, 2*math.pi)):
        arch = lambda u, v: abs(dg(u)-door_a) < 10.5 and v > .98 and g == 'WallBack' or (abs(dg(u)-14) < 9.5 and .92 < v < 1.92 and g == 'WallBack')
        P = lambda u, v: Vector((r*math.cos(-u/r), r*math.sin(-u/r), v)); brick_skin(rm.g[g], R, P, (-a1*r, -a0*r), (0, h), .36, .15, brick, .022, skip=(lambda u, v: arch(-u, v)))
        with tint(rm.g[g], '#9A7E5E'): sheet(rm.g[g], lambda u, v: Vector(((r+.03)*math.cos(lerp(a0, a1, u)), (r+.03)*math.sin(lerp(a0, a1, u)), (h+.07)*v)), 40, 4, PLASTER, .6, lambda u, v: (tri_wave(u*6), v), flip=True)
    for a0, a1, g in ((0, math.pi, 'Ceiling'), (math.pi, 2*math.pi, 'Ceiling')):
        for j in range(9):
            v0, v1 = math.radians(86*j/9), math.radians(86*(j+1)/9); rr = r*math.cos((v0+v1)/2); P = lambda u, v: dome(-u/rr, v); brick_skin(rm.g[g], R, P, (-a1*rr, -a0*rr), (v0, v1), .34, v1-v0, brick, .02, gap=.0045, back=None)
        with tint(rm.g[g], '#9A7E5E'): sheet(rm.g[g], lambda u, v: dome(lerp(a0, a1, u), v*math.pi/2)*1.008, 32, 10, PLASTER, .6, lambda u, v: (tri_wave(u*5), v), flip=True)
    for i in range(8):                                                                             # costoloni
        t = math.radians(22.5+45*i); g = rm.g['WallBack' if 0 < 22.5+45*i < 180 else 'Ceiling']; n = 9
        for j in range(n):
            v = math.radians(84*(j+.5)/n); p = dome(t, v)*.975; T = (dome(t, v+.05)-dome(t, v-.05)).normalized() ; L = (dome(t, math.radians(84*(j+1)/n))-dome(t, math.radians(84*j/n))).length
            vouss(g, R, p, T, Vector((0, 0, h))-p, L-.004, .26, .18, R.choice(rib))
        gw = rm.g['WallBack' if 0 < 22.5+45*i < 180 else 'WallFront']
        if abs(22.5+45*i-door_a) > 15:
            with on_in(gw, r, 22.5+45*i, h-.30), tint(gw, rib[0]): stone(gw, R, -.15, 0, .30, .26, .20); stone(gw, R, -.11, -.16, .22, .16, .14)
    turn(rm.g['WallBack'], [(0, h+rise-.20, .8), (.30, h+rise-.18, 1), (.40, h+rise-.06, 1), (.40, h+rise+.10, .8)], rib[0], reg=S_PAINT[0], n=24)
    # scala curva: nove gradini da 208 a 140 gradi, poi il pianerottolo della porta
    N = 7; a_ = lambda i: math.radians(lerp(206, 141, i/N)); zt = 1.08; ring = lambda t0, t1, q0, q1: [(q*math.cos(t), q*math.sin(t)) for q, t in ((q0, t1), (q0, t0), (q1, t0), (q1, (t0+t1)/2), (q1, t1))]
    st = ('#D9C4A0', '#CDB690', '#E0CDAA')
    for i in range(N): wedge(b, R, ring(a_(i+1), a_(i), 2.02, 2.99), 0, zt*(i+1)/(N+1), st, course=.16); t = (a_(i)+a_(i+1))/2; rm.col.append((Matrix.Translation((2.5*math.cos(t), 2.5*math.sin(t), 0)) @ Matrix.Rotation(t, 4, 'Z'), [-.5, -.30, 0], [.5, .30, zt*(i+1)/(N+1)]))
    wedge(b, R, ring(math.radians(114), a_(N), 2.02, 2.99), 0, zt, st, course=.16); t = math.radians(127); rm.col.append((Matrix.Translation((2.5*math.cos(t), 2.5*math.sin(t), 0)) @ Matrix.Rotation(t, 4, 'Z'), [-.5, -.6, 0], [.5, .6, zt]))
    rail = [(1.98*math.cos(a_(i)), 1.98*math.sin(a_(i)), zt*(i+.5)/(N+1)+.92) for i in range(0, N+1)]+[(1.98*math.cos(math.radians(116)), 1.98*math.sin(math.radians(116)), zt+.92)]; tube(b, rail, .032, col='#8A5636', n=10)
    for i in range(0, N+1, 1): rod(b, (1.98*math.cos(a_(i)), 1.98*math.sin(a_(i)), zt*max(0, i-.2)/(N+1)), rail[i], .018, HONEY, reg=W_PAINT[1])
    with on_in(rm.g['WallBack'], r+.01, door_a, zt): door_in(rm.g['WallBack'], R, 0, .92, 1.80, '#8A5F3C', True, None, '#E0CDA6')
    with on_in(rm.g['WallFront'], r-.01, 203, 1.62): grate_window(rm.g['WallFront'], R)                    # la grata che si vede da fuori
    with on_in(rm.g['WallBack'], r+.0, 14, .95):
        mb = rm.g['WallBack']; w, hh = .92, .95; n = 12; arc = [(w/2*math.cos(math.pi*i/n), hh-w/2+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]; P = [(w/2, 0)]+arc+[(-w/2, 0)]
        with tint(mb, '#A8865E'): mb.add([(px, -.03, pz) for px, pz in P], [tuple(range(len(P)))[::-1]], [uv(PLASTER, .5+.3*px, .3+.3*pz) for px, pz in P], [.6]*len(P), smooth=False)
        for p, q in zip(P, P[1:]): L = math.dist(p, q); k = max(1, round(L/.17)); [box(mb, R, (lerp(p[0], q[0], (j+.5)/k), -.10, lerp(p[1], q[1], (j+.5)/k)), (L/k-.006, .20, .13), '#E0CDA6', 0, Matrix.Rotation(-math.atan2(q[1]-p[1], q[0]-p[0]), 4, 'Y'), .015) for j in range(k)]
        box(mb, R, (0, -.12, -.03), (w+.3, .28, .07), OAK); niche_fill(mb, R, w-.10, hh)
    at(p_mill(R), 60, .95, rz=-4); at(p_flour_chest(R), 50, 1.98, rz=-8)
    rm.put(p_grain_bin(R, .30, .92), -.95, 1.55, 28); rm.put(p_grain_bin(R, .33, 1.0), -.42, 2.45, 8); rm.put(p_grain_bin(R, .30, .94), .28, 2.50, -6)
    at(p_sack_pile(R), 258, .52); at(p_sack_pile(R, (2, 1), '#E2D2AE'), 344, .50); at(p_provisions_rack(R), 34, .02, 2.05, solid=False)
    rm.put(p_handcart(R), .62, -1.25, 24); at(p_scale_bench(R), 314, .66, rz=8); rm.put(p_scoop(R), -1.05, -.25, -50, solid=False)
    [soft(b, (-.35+R.gauss(0, .22), 1.15+R.gauss(0, .16), 0), (.022, .03, .012), '#D9B45E', 2, 0, 5, 3) for _ in range(110)]
    at(p_wall_lantern(R), 166, .02, 2.0, solid=False); at(p_wall_lantern(R), 98, .02, 2.05, solid=False); at(p_wall_lantern(R), 352, .02, 1.95, solid=False)
    rm.light('omni', (-2.45, .7, 1.75), '#FFB45E', 2.0, 3.6); rm.light('omni', (-.4, 2.4, 1.8), '#FFB45E', 2.2, 4.0); rm.light('omni', (2.4, -.4, 1.7), '#FFB45E', 1.8, 3.8); rm.light('omni', (-2.3, -1.0, 1.7), '#DCE8F6', 1.8, 3.8); rm.light('omni', (0, -.4, 2.6), '#FFDDAA', 1.6, 5.)
    rm.exits += [dict(to='bakery', arrivo=[-1.86, 1.19, -2.2], at=[-1.63, zt, -2.05])]; dim(rm, .85); rm.info = dict(size=[6., 6., 3.5], spawn=[-1.45, zt+.05, -1.85], cam='front'); return rm
def bakery_loft(R):
    rm = Room('bakery_loft'); r, h = 2.9, 1.75; b = rm.g['Base']; B = ngon(r, 36); lime = '#EAD9B5'; at = ringer(rm, r)
    fl_fan(b, R, B, (.35, 1.25, 2.1, r+.05), ('#D3AE74', '#DBB980', '#C9A268', '#D6B27A')); rim(rm, R, B, OAK, t=.24); poly_box(rm, B, 3.)
    for g, a0, a1 in (('WallBack', 0, 180), ('WallFront', 180, 360)): radial_wall(rm.g[g], R, r, h, lime, a0, a1)
    cone_roof(rm, R, r, h, 2.15, n=9)
    for d in (0, 45, 90, 135, 180): 
        with on_in(rm.g['WallBack'], r-.05, d): box(rm.g['WallBack'], R, (0, 0, h/2), (.14, .14, h), OAK, 2, bev=.02)
    wf = rm.g['WallFront']                                                                          # abbaino con occhio tondo sopra la porta del forno
    with on_in(wf, r-.02, 278): round_window_in(wf, R, 1.12, .40, OAK); box(wf, R, (0, -.22, .52), (1.15, .46, .07), OAK, bev=.02); soft(wf, (0, -.24, .555), (1.0, .40, .10), '#A8432F', 6, .02, 20)
    chk = (('#D9A23A', '#D27A34'), ('#D27A34', '#B4472E'))
    m = MB(); bed(m, R, 1.35, 1.95, '#8A5636', chk, cover2='#D9A23A'); at(m, 172, .28, rz=6)
    m = MB(); bed(m, R, .85, 1.5, '#7E4E30', (('#E9DCC0', '#D9B49A'), ('#C4604A', '#B4472E'), ('#E9DCC0', '#D9B49A')), head=.80, foot=.52); at(m, 118, .32)
    at(p_nightstand(R), 146, .36); at(p_trunk(R, .92, .54, .60, '#A8432F', IRONC, BRASS), 78, .55); at(p_brick_hearth(R, 2.9), 27, .14); at(p_basket(R, .24, .24, '#C9A06A'), 95, .40)
    at(p_clothes_rail(R, ((-.60, .34, .78, CREAM, None), (-.18, .32, .82, '#D3A03C', None), (.24, .36, .80, '#A8432F', '#5E4030'), (.64, .36, .86, '#E0CDA6', None))), 144, .02, 1.66, solid=False); at(p_proof_shelf(R), 79, .06, 1.28, solid=False)
    rm.put(p_rug_oval(R, 1.2, .76), -.10, -.55, 14, .003, solid=False); rm.put(p_rocking_chair(R), 1.80, -.95, -28); m = p_stool(R, .15, .28, OAK); rm.put(m, 1.15, .22)
    m = p_table(R, .46, .46, .52, '#8A5636'); plant(m, R, -.08, .06, .52, .55); jar(m, .10, -.05, .52, CREAM, .22, .07); at(m, 208, .42)
    at(p_basket(R, .20, .20, '#C98A5A'), 221, .36, solid=False); [soft(b, (-.95+.16*i, -1.05+.03*i, .0), (.10, .25, .06), '#B4472E', 3, .03, 10, 6) for i in range(2)]
    rm.put(p_trapdoor(R, .85, OAK, True), 1.05, -2.05, 10, solid=False); 
    at(p_straw(R, 'ring'), 350, .02, 1.45, 'WallFront', solid=False); at(p_wall_lantern(R), 157, .02, 1.55, 'WallBack', solid=False); at(p_wall_lantern(R), 196, .02, 1.45, solid=False)
    rm.light('omni', (1.75, .55, .75), '#FF8A3A', 3.0, 4.4, True); rm.light('omni', (-2.35, 1.0, 1.35), '#FFB45E', 1.8, 3.6); rm.light('omni', (.3, -2.2, 1.25), '#DCE8F6', 2.2, 4.4); rm.light('omni', (0, 0, 2.7), '#FFD8A0', 1.8, 5.)
    rm.exits += [dict(to='bakery', at=[1.05, 0, 2.05])]; dim(rm, .85); rm.info = dict(size=[5.8, 5.8, 4.], spawn=[.55, .05, 1.55], cam='front'); return rm
# ---------- erborista
def herbalist_cellar(R):
    rm = Room('herbalist_cellar'); r, h = 3.15, 2.5; b = rm.g['Base']; B = ngon(r, 8, .5); ap = r*math.cos(math.pi/8); W = 2*r*math.sin(math.pi/8); at = ringer(rm, ap); sc = ('#66765E', '#5E7076', '#74836A', '#566A66', '#7E8A74'); wb = rm.g['WallBack']
    fl_cobbles(b, R, B, .42, ('#7E8E84', '#6E8088', '#8E9A86', '#66787A', '#98A08C')); poly_box(rm, B, h)
    for i in range(8):
        a = 45*i; g = 'WallBack' if 0 <= a <= 180 else 'WallFront'; mb = rm.g[g]
        with on_in(mb, ap, a), put(mb, -W/2, 0, 0):
            with tint(mb, '#3E4A3E'): quad(mb, [(-.05, .02, -.1), (W+.05, .02, -.1), (W+.05, .02, h+.1), (-.05, .02, h+.1)], PLASTER, .8)
            for k in range(5):
                with tint(mb, R.choice(sc)): stone_field(mb, R, 0, W, h*k/5, h*(k+1)/5, .13, row=(.22, .30), wd=(.24, .44))
            for _ in range(16): soft(mb, (R.uniform(0, W), -.05, R.choice((0, h*R.random()))), (R.uniform(.14, .40), .12, R.uniform(.06, .14)), R.choice(('#7E9A40', '#93A94C', '#6A8638')), 2.2, .35, 10, 6)
        with on_in(b, ap, a), put(b, -W/2, .16, 0), tint(b, '#6E7466'): stone_field(b, R, -.03, W+.03, -.30, .03, .18, row=(.3, .33), wd=(.25, .5))
    top = h+.95; Rg = random.Random(4)                                                               # radici che salgono dai muri e si intrecciano al centro
    for i in range(11):
        a = math.radians(4+172*i/10); q = lambda da, k: (k*math.cos(a+da), k*math.sin(a+da)); j = lambda s_: Rg.uniform(-s_, s_)
        big = i % 2 == 0; p = [(*q(j(.05), ap+.02), 0), (*q(j(.08), ap-.10), .7), (*q(j(.08), ap-.10), 1.5), (*q(j(.08), ap-.22), 2.2), (*q(j(.12), ap-.75), h+.36), (*q(j(.2), ap-1.55), h+.72), (*q(j(.4), .55), top)]
        if i in (5, 7, 8): p = p[2:] if i != 5 else p[3:]
        root(wb, R, p, .15 if big else .085, .07 if big else .04, R.choice(('#7E5E40', '#6E5238', '#8A6A48')), 9 if big else 3)
    for i in range(7): a = math.radians(192+156*i/6); root(rm.g['Ceiling'], R, [(ap*math.cos(a), ap*math.sin(a), h-.2), ((ap-.7)*math.cos(a+.1), (ap-.7)*math.sin(a+.1), h+.38), (1.2*math.cos(a-.1), 1.2*math.sin(a-.1), h+.75), (.3*math.cos(a), .3*math.sin(a), top)], .11, .05, '#7E5E40', 5)
    for a0 in range(0, 360, 45):                                                                       # volta di terra e pietra
        g = rm.g['Ceiling']; f = lambda u, v: (lambda t, k: Vector((k*math.cos(t), k*math.sin(t), h+1.15*math.sin(v*math.pi/2)+.05*n3((u*3+a0, v*4, 0), 2.))))(math.radians(a0+45*u-22.5), r*1.02*math.cos(v*math.pi/2)+.001)
        with tint(g, '#5E5A44'): sheet(g, f, 8, 8, PLASTER, lambda u, v: .8+.35*n3((u*3+a0, v*4, 5), 2.), lambda u, v: (tri_wave(u*1.2), v), flip=True)
    at(p_still(R), 146, .70, rz=4); at(p_spring(R), 101, .02); at(p_mushroom_logs(R), 48, .10); at(p_seed_shelf(R), 3, .05); rm.put(p_stone_table(R), .75, -.85, 15)
    # scala di legno sul lato sinistro, sale verso la botola
    p0, p1 = Vector((-2.35, -1.55, 0)), Vector((-2.42, .55, 2.42)); v = p1-p0; n = 10; pitch = math.atan2(v.z, v.y); wl = rm.g['WallFront']
    for sx in (-1, 1): root(b, R, [tuple(p0+Vector((sx*.36, 0, 0))), tuple((p0+p1)/2+Vector((sx*.36, 0, -.06))), tuple(p1+Vector((sx*.36, 0, 0)))], .075, .06, '#6E5238', 0)
    for i in range(n): box(b, R, tuple(p0+v*(i+.7)/n), (.84, .25, .055), R.choice(('#94704A', '#86623E')))
    root(b, R, [tuple(p0+Vector((.40, .1, .95))), tuple(p0+v*.5+Vector((.44, 0, .92))), tuple(p1+Vector((.40, -.1, .80)))], .035, .028, '#8A6A48', 0); [root(b, R, [tuple(p0+v*t+Vector((.40, 0, 0))), tuple(p0+v*t+Vector((.45, .03, .5))), tuple(p0+v*t+Vector((.42, 0, .93)))], .03, .024, '#8A6A48', 0) for t in (.08, .5, .92)]
    rm.info['ramp'] = [list(p0), list(p1), .9]
    with on_in(wb, ap-.13, 157.5, 1.92): grate_window(wb, R, .6, .30)
    for d, s_, f_, q in ((228, 1.4, None, .45), (242, 1.1, '#F0EAD8', .42), (315, 1.4, None, .5), (330, 1.2, None, .42), (76, 1.2, None, .30), (124, 1.0, '#F0EAD8', .35), (27, 1.0, None, .35)): m = MB(); plant(m, R, 0, 0, 0, s_, f_, 1.4); at(m, d, q, solid=False)
    rm.put(p_basket(R, .27, .24, 'straw'), -.15, -1.45); m = MB(); lantern_on(m, R, 0, 0, 0, 1.25); rm.put(m, .55, -2.25, solid=False)
    with put(b, -.75, -2.0, .035, -14): [box(b, R, (-.40+.036*i, 0, .008), (.032, .55, .014), R.choice((STRAWC, '#B99A50')), 1, bev=.004) for i in range(23)]
    for d, q, z, c, L in ((132, .75, 2.25, '#A8865A', .55), (118, .9, 2.30, '#A07E50', .5), (74, .9, 2.45, '#C9A058', .45), (28, .7, 2.2, '#C9B08A', .5)): m = MB(); bunch(m, R, 0, 0, 0, c, L, .15); at(m, d, q, z, 'WallBack', False)
    at(p_wall_lantern(R), 129, .12, 1.80, solid=False)
    def fw(u, v): t = math.radians(4+u*172); k = ap/math.cos(((t+math.pi/8) % (math.pi/4))-math.pi/8)-.16; return (k*math.cos(t), k*math.sin(t), h-.05-.9*v*v), (-math.cos(t), -math.sin(t), 0)
    leaves(wb, R, fw, 460, .11)
    for d in (0, 45, 90, 135, 180): leaves(wb, R, lambda u, v: (lambda t: (((ap-.14)*math.cos(t)-(u-.5)*W*math.sin(t), (ap-.14)*math.sin(t)+(u-.5)*W*math.cos(t), .02+.42*v*v), (-math.cos(t), -math.sin(t), .4)))(math.radians(d)), 34, .12)
    rm.light('omni', (1.55, 1.35, 1.05), '#5FE0CC', 2.0, 3.2); rm.light('omni', (-1.65, .55, .55), '#FF8A3A', 2.4, 3.0, True); rm.light('omni', (-1.55, 1.85, 1.6), '#FFB45E', 2.0, 3.6); rm.light('omni', (.55, -2.1, .55), '#FFB45E', 1.2, 2.6); rm.light('omni', (0, .2, 2.6), '#E6EECB', 2.0, 5.5); rm.light('omni', (-2.0, .9, 1.9), '#DCE8F6', 1.0, 3.)
    rm.exits += [dict(to='herbalist', at=[-2.42, 2.42, -.55])]; rm.info.update(size=[6.3, 6.3, 3.4], spawn=[-1.7, .05, 1.7], cam='front'); return rm
# ---------- vasaio
def potter_cellar(R):
    rm = Room('potter_cellar'); x0, x1, y0, y1, h = -3.3, 3.3, -2.5, 2.5, 2.75; b = rm.g['Base']; room_box(rm, x0, x1, y0, y1, h); wood = '#8A5F3C'
    fl_earth(b, R, x0-.1, x1+.1, y0-.1, y1+.1, '#B4583A', '#9A4832'); bands = [(0., '#9A4630'), (.30, '#B4583A'), (.62, '#E0C28A'), (.86, '#D9A25A'), (1.12, '#A84E34'), (1.46, '#C98A45'), (1.72, '#B4583A'), (2.04, '#D9A858'), (2.26, '#A84E34'), (2.5, '#C98A45'), (9, '#C98A45')]
    def strata(mb, f, w, hh, nu, nv, z0=0., flip=False):
        """Terra a strati: f(u, z) punto sul muro; una striscia netta per ogni banda, con confini ondulati."""
        sd = R.uniform(0, 40); ed_ = lambda i, u: 9. if i >= len(bands) else -9. if i == 0 else bands[i][0]+.09*n3((u*w, i*3.1, sd), .8)+.035*n3((u*w, i, sd), 3.2)
        o = getattr(mb, 't', None); mb.t = None
        for i, (_, c) in enumerate(bands[:-1]):
            za, zb = (lambda u: min(z0+hh, max(z0, ed_(i, u)))), (lambda u: min(z0+hh, max(z0, ed_(i+1, u) if i < len(bands)-2 else 9.)))
            if max(zb(k/nu)-za(k/nu) for k in range(nu+1)) < .004: continue
            col = hx(c); cs = lambda u, v: tuple(q*(.84+.30*n3((u*w*2, lerp(za(u), zb(u), v)*6, i), 1.6))*(.86 if v == 0 else 1) for q in col); m = max(2, round(min(hh, .32)/.055)); sheet(mb, lambda u, v: f(u, lerp(za(u), zb(u), v)), nu, m, PLASTER, cs, lambda u, v: (tri_wave(u*w/1.9), tri_wave(lerp(za(u), zb(u), v)/1.2)), flip=flip)
        mb.t = o
    def paint(mb, w, g):
        rl = lambda u, z: Vector((u*w, -.05-.10*n3((u*w, z, w), .8)-.05*n3((u*w, z*2.5, w), 2.4)-.035*math.sin(z*9+u*w*.6), z)); strata(mb, rl, w, h+.12, round(w/.11), 32)
    F = wall_split(rm, R, x0, x1, y0, y1, h, paint)
    for (ax, ay), (bx, by) in zip(rect_poly(x0-.1, x1+.1, y0-.1, y1+.1), rect_poly(x0-.1, x1+.1, y0-.1, y1+.1)[1:]+[(x0-.1, y0-.1)]): L = math.hypot(bx-ax, by-ay); strata(b, lambda u, z: Vector((lerp(ax, bx, u), lerp(ay, by, u), (z-.95)*.45-.01)), L, .95, round(L/.2), 10)
    xh, yh = -.95, 1.35; rm.put(p_hoist(R, 1.95, 1.75), xh, yh, solid=False); [rm.box((xh+sx*.975-.1, yh+sy*.875-.1, 0), (xh+sx*.975+.1, yh+sy*.875+.1, h)) for sx in (-1, 1) for sy in (-1, 1)]     # sotto la botola sul retro
    for x, y, a in ((-2.55, 2.0, 0), (-1.55, 1.98, 30), (-.60, 2.02, 60)): rm.put(p_buried_jar(R, 1.05 if x < -1 else .98), x, y, a)
    on_wall(rm, F, 'WallLeft', p_clay_rack(R), 1.35, out=.46); rm.put(p_slip_basin(R), 1.15, -.10, 0); rm.put(p_stool(R, .17, .36, OAK), 2.25, -.75)
    with put(b, 0, 0, .03): [box(b, R, (-2.3+.25*i+R.uniform(-.01, .01), -1.55+R.uniform(-.06, .06), 0), (.235, 1.30, .05), R.choice(('#A9794A', '#B58450', '#9A6C40')), 1) for i in range(17)]
    rm.put(p_handcart(R, '#C0603E', 1), -1.25, -1.45, -14, .055); on_wall(rm, F, 'WallBack', p_spades(R), 5.95, out=.12); 
    for x, y, f_, r_ in ((2.75, -1.35, '#C9A08A', .24), (.55, 1.75, '#C07A5A', .24)): rm.put(p_basket(R, r_, .22, f_), x, y)
    rm.put(p_bucket(R, .25, .42, '#B4583A'), 2.1, -2.05); rm.put(p_bucket(R, .16, .28, '#B9684A'), -2.05, .35)
    for k in range(6):                                                                                   # gradini tagliati nella vena d'argilla
        x = 1.05+.36*k; strata(b, lambda u, z: Vector((x+.36*u, y1-.62+.03*n3((x+u, z, 3), 2.), z)), .36, .30*(k+1)+.02, 4, 4+3*k); strata(b, lambda u, z: Vector((x, y1-.62*u, z)), .62, .30*(k+1)+.02, 5, 4+3*k)
        with tint(b, '#C0684A'): sheet(b, lambda u, v: Vector((x-.02+.38*u, y1-.64+.66*v, .30*(k+1)+.02+.02*n3((x+u, v, 0), 3.))), 4, 5, PLASTER, lambda u, v: .95+.2*n3((u, v, k), 3.))
        rm.box((x, y1-.62, 0), (x+.36, y1, .30*(k+1)))
    with tint(b, '#B4583A'): [boulder(b, R, (R.uniform(.6, 3.1), y1-.62-abs(R.gauss(0, .25)), 0), (q*1.1, q, q*.8), .25) for q in (R.uniform(.06, .22) for _ in range(24))]; [boulder(b, R, (R.uniform(x0+.1, x1-.1), R.uniform(y0+.1, y1-.8), 0), (.05, .05, .035), .25) for _ in range(46)]
    # scala dal vasaio, sul muro sinistro in alto verso il fondo
    lad = p_ladder(R, h+.15, .60, .95); on_wall(rm, F, 'WallLeft', lad, 3.05, out=.05)
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 2.25, 1.75, out=.10, solid=False); rm.put(p_wall_lantern(R), xh+.975, yh-.98, 0, 1.75, 'Base', False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 5.35, 2.35, out=.12, solid=False); rm.put(p_straw(R, 'broom'), xh-.2, yh-.88, 0, 2.35, 'Base', False)
    for g in ('WallLeft', 'WallRight', 'WallFront'):
        x, y, rz, w = F[g]
        with put(rm.g[g], x, y, 0, rz): [box(rm.g[g], R, (w*q, -.18, h/2), (.17, .17, h), wood, 2, bev=.025) for q in (.03, .97)]; box(rm.g[g], R, (w/2, -.18, h-.05), (w, .19, .19), wood, bev=.025)
    beams_ceiling(rm, R, x0, x1, y0, y1, h+.10, 6, wood, ('#94683E',), False)
    with tint(rm.g['Ceiling'], '#5A3E28'): [quad(rm.g['Ceiling'], [(ax, by, h+.20), (bx, by, h+.20), (bx, ay, h+.20), (ax, ay, h+.20)], PLASTER, .5) for ax, bx, ay, by in ((x0-.3, x1+.3, y1-.12, y1+.3), (x0-.3, x1+.3, y0-.3, y0+.35), (x0-.3, x0+.35, y0, y1), (x1-.35, x1+.3, y0, y1))]   # chiude le fessure tra assi e terra
    rm.light('omni', (xh, yh-.1, 2.2), '#CFE4F4', 5.0, 5.2); rm.light('omni', (-3.0, -.2, 1.55), '#FFB45E', 2.0, 3.8); rm.light('omni', (.35, .15, 1.6), '#FFB45E', 1.8, 3.8); rm.light('omni', (2.2, 1.6, 2.1), '#FFB45E', 1.8, 3.8); rm.light('omni', (1.0, -1.9, 2.2), '#FFD9B0', 1.8, 5.)
    rm.put(p_ladder(R, h+.05, .40, .34), xh+.84, yh, -90)                                                    # scaletta sotto la botola sul retro
    rm.exits += [dict(to='potter', at=[-2.9, .0, -.55]), dict(to='outside', at=[xh+.30, 0, -yh])]; dim(rm, .78); rm.info = dict(size=[6.6, 5., 2.9], spawn=[-1.2, .05, -.35], cam='corner'); return rm
# ---------- locanda
def inn_cellar(R):
    rm = Room('inn_cellar'); X, Y, zs, rise = 4.2, 3.0, 1.55, 1.95; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); st = ('#7286B0', '#7F93BC', '#687CA6', '#8A9CC2', '#768AB2'); blue = '#5F80B4'; wood = '#7A5236'; room_box(rm, -X, X, -Y, Y, 3.4)
    under(b, rect_poly(-X-.16, X+.16, -Y-.16, Y+.16), '#3A3A40'); fl_slabs(b, R, B, .72, ('#7A82A0', '#8890AC', '#727A98', '#9096AE'), .12, .012); rim(rm, R, B, wood, '#7E8894', .22)
    box(b, R, (.15, 0, .004), (.20, 2*Y, .03), '#3E3E44', 1); [box(b, R, (.15, -Y+2*Y*(i+.5)/46, .020), (.17, .045, .014), IRONC, bev=.004) for i in range(46)]
    arc = lambda t: (X*math.cos(t), zs+rise*math.sin(t)); per = lambda y: math.sqrt(max(0, 1-(y/X)**2))
    def lun(mb, x_door=None):
        """Lunetta di fondo: intonaco azzurro sotto, conci sopra, taglio ad arco."""
        n = 26; P = [(-X, zs)]+[(-X*math.cos(math.pi*i/n), zs+rise*math.sin(math.pi*i/n)) for i in range(1, n)]+[(X, zs)]
        with tint(mb, '#5E6A7C'): mb.add([(x, .02, z) for x, z in P], [tuple(range(len(P)))[::-1]], [uv(PLASTER, .5+x/9, .1+z/5) for x, z in P], [.7]*len(P), smooth=False)
        P_ = lambda u, v: Vector((u, 0, v)); hh = .24; k = int(rise/hh)+1
        for j in range(k): z = zs+.10+hh*j; w = X*math.sqrt(max(0, 1-((z+hh-zs)/rise)**2)); w > .3 and brick_skin(mb, R, P_, (-w, w), (z, min(z+hh, zs+rise)), .42, hh, st, .03, reg=S_PAINT[0], back=None)
    for g, x, y, rz in (('WallBack', -X, Y, 0), ('WallFront', X, -Y, 180)):
        mb = rm.g[g]
        with put(mb, x, y, 0, rz): wall_plaster_in(mb, R, 2*X, zs+.1, blue, .74); box(mb, R, (X, -.05, zs+.06), (2*X, .17, .18), wood, bev=.025)
        with put(mb, 0, y, 0, rz): lun(mb)
    for g, x, rz in (('WallLeft', -X, 90), ('WallRight', X, -90)):
        mb = rm.g[g]
        with put(mb, x, -Y if x < 0 else Y, 0, rz): wall_plaster_in(mb, R, 2*Y, zs+.1, blue, .74); box(mb, R, (Y, -.05, zs+.06), (2*Y, .17, .18), wood, bev=.025); [box(mb, R, (min(max(2*Y*i/4, .08), 2*Y-.08), -.04, zs/2), (.16, .15, zs), wood, 2, bev=.02) for i in range(5)]
    for g, t0, t1 in (('WallLeft', math.pi*.70, math.pi-.03), ('Ceiling', math.pi*.30, math.pi*.70), ('WallRight', .03, math.pi*.30)):       # volta a botte
        n = round((t1-t0)*3.3/.22)
        for i in range(n):
            a, c = lerp(t0, t1, i/n), lerp(t0, t1, (i+1)/n); L = math.dist(arc(a), arc(c)); P = lambda u, v: (lambda t: Vector((arc(t)[0], -u, arc(t)[1])))(lerp(a, c, v/L)); S = lambda u, v: g == 'WallRight' and .72 < -u < 1.78 and lerp(a, c, v/L) > .22 and lerp(a, c, v/L) < .74
            brick_skin(rm.g[g], R, P, (-Y, Y), (0, L), .44, L, st, .03, reg=S_PAINT[0], back=None, skip=S)
        with tint(rm.g[g], '#56606E'): sheet(rm.g[g], lambda u, v: Vector((arc(lerp(t0, t1, v))[0]*1.01, lerp(-Y, Y, u), arc(lerp(t0, t1, v))[1]+.01)), 14, 12, PLASTER, .7, lambda u, v: (tri_wave(u*2), v), flip=True)
    for y in (-Y+.12, -.95, .95, Y-.12):                                                                 # arconi
        for i in range(17):
            t = math.pi*(i+.5)/17; x, z = arc(t); g = rm.g['WallLeft' if x < -X*.55 else 'WallRight' if x > X*.55 and y > -Y+.5 else 'WallBack' if y > 0 else 'Ceiling']; T = math.atan2(rise*math.cos(t), -X*math.sin(t)); L = math.dist(arc(math.pi*i/17), arc(math.pi*(i+1)/17)); nx, nz = math.cos(t)*rise, math.sin(t)*X; q = math.hypot(nx, nz)
            vouss(g, R, (x-.10*nx/q, y, z-.10*nz/q), (math.cos(T), 0, math.sin(T)), (-nx, 0, -nz), L-.004, .34, .24, R.choice(('#8C9CC0', '#98A8CA', '#8292B8')))
        for sx, g in ((-1, 'WallLeft'), (1, 'WallRight')):
            with put(rm.g[g], sx*(X-.10), y, 0, -90*sx), tint(rm.g[g], '#94A2C0'): [stone(rm.g[g], R, -.19, zs*k/5, .38, zs/5, .16) for k in range(5)]
    F = wall_frames(-X, X, -Y, Y); on_wall(rm, F, 'WallLeft', p_great_casks(R, 4, 1.16), 2.72, out=.10); rm.put(p_rug(R, 2.7, 1.0, ('#6E2434', '#C99A50', '#7E2F3E', '#A8763E', '#5E1E2E')), -1.65, -.75, 90, .01, solid=False)
    on_wall(rm, F, 'WallBack', p_bottle_lattice(R, 1.75, 1.95), 1.55, out=.08); on_wall(rm, F, 'WallLeft', p_crate(R, .46, .34), 5.55, out=.55); on_wall(rm, F, 'WallBack', p_walled_arch(R), 3.55, out=.05)
    zt = .96; xs = 5.05-X; sst = ('#8A92A0', '#949CA8', '#7E8696')                                              # scala di pietra e porta verso la sala
    for i in range(5): x = xs+.32*i; wedge(b, R, rect_poly(x, x+.33, Y-1.12, Y-.02), 0, zt*(i+1)/6, sst, course=.18); rm.box((x, Y-1.12, 0), (x+.33, Y, zt*(i+1)/6))
    wedge(b, R, rect_poly(xs+1.6, xs+2.75, Y-1.12, Y-.02), 0, zt, sst, course=.18); rm.box((xs+1.6, Y-1.12, 0), (xs+2.75, Y, zt)); dx = xs+2.12
    with put(rm.g['WallBack'], 0, Y+.0, zt): door_in(rm.g['WallBack'], R, dx, .95, 1.80, '#7A5236', False, wood)
    pr = [(xs+.05, 0.)]+[(xs+.32*i+.16, zt*(i+1)/6) for i in range(5)]+[(xs+1.7, zt), (xs+2.7, zt)]; [rod(b, (x, Y-1.06, z), (x, Y-1.06, z+.92), .016) for x, z in pr]; tube(b, [(pr[0][0]-.10, Y-1.06, .72), (pr[0][0], Y-1.06, .92)]+[(x, Y-1.06, z+.92) for x, z in pr[1:]], .026, col=IRONC, reg=PLASTER)
    on_wall(rm, F, 'WallRight', p_meat_rail(R), 3.35, 1.58, out=.06, solid=False); rm.put(p_butcher_table(R), 2.35, .35, 90); [on_wall(rm, F, 'WallRight', p_crate(R, .50, .32, c), 2.75+.75*i, out=.42) for i, c in enumerate(('#A8432F', '#D9CFC0'))]
    on_wall(rm, F, 'WallRight', p_basket(R, .24, .24, '#7E9A5A'), 4.55, out=.42); on_wall(rm, F, 'WallRight', p_barrel(R, .24, .58), 5.15, out=.40); m = MB(); sack(m, R, 0, 0, 1.0); rm.put(m, 1.55, .15)
    rm.put(p_ramp(R), 2.35, -1.75, 0)
    g = rm.g['WallRight']; t0, t1 = .24, .72; c0, c1 = arc(t0), arc(t1); an = math.atan2(c1[1]-c0[1], c1[0]-c0[0])         # botola inclinata sul fianco, come da fuori
    with glow(g, '#FFFFFF'): g.t = None; g.add([(c0[0]-.01, .72, c0[1]-.01), (c0[0]-.01, 1.78, c0[1]-.01), (c1[0]-.01, 1.78, c1[1]-.01), (c1[0]-.01, .72, c1[1]-.01)], [(3, 2, 1, 0)], [uv(PLASTER, .4, .4)]*4, [hx('#A8C47C')]*2+[hx('#B4DAF0')]*2, smooth=False)
    L = math.dist(c0, c1); rt = Matrix.Rotation(-an, 4, 'Y')
    for y in (.70, 1.80): box(g, R, ((c0[0]+c1[0])/2-.03, y, (c0[1]+c1[1])/2-.03), (L+.25, .14, .16), wood, 0, rt, .025)
    for c in (c0, c1): box(g, R, (c[0]-.03, 1.25, c[1]-.03), (.15, 1.2, .16), wood, 1, bev=.025)
    tube(g, [(c1[0]-.1, 1.8, c1[1]-.1), (c1[0]-.16, 1.86, 1.9), (c1[0]-.12, 1.86, 1.35)], .012, col='#C9A46A', reg=PLASTER, n=6)
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 5.25, 1.75, out=.04, solid=False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.05, 1.72, out=.04, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 4.55, 1.95, out=.04, solid=False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), .35, 1.75, out=.04, solid=False); on_wall(rm, F, 'WallBack', p_straw(R, 'ring'), 5.0, 2.55, out=.03, solid=False)
    rm.light('omni', (-3.7, 2.2, 1.65), '#FFB45E', 3.0, 4.6); rm.light('omni', (3.65, .95, 1.7), '#FFB45E', 2.6, 4.2); rm.light('omni', (-.7, 2.45, .65), '#7FC4E6', 1.8, 2.2); rm.light('omni', (3.0, 1.2, 2.5), '#D6E8F4', 3.0, 5.0); rm.light('omni', (.45, 2.6, 1.9), '#FFB45E', 2.0, 3.8); rm.light('omni', (-3.7, -2.5, 1.65), '#FFB45E', 2.2, 4.); rm.light('omni', (0, -1.2, 2.8), '#C2CDE6', 2.4, 7.)
    on_wall(rm, F, 'WallRight', p_ladder(R, 1.75, .50, .55), 1.75, out=.55)                                 # sotto la botola inclinata che si vede da fuori
    rm.exits += [dict(to='inn_common', at=[dx, zt, -Y+.3]), dict(to='outside', at=[X-1.0, 0, -(Y-1.75)])]; dim(rm, .72); rm.info = dict(size=[8.4, 6., 3.5], spawn=[dx, zt+.05, -Y+.65], cam='corner', secret=[-.65, .6, -Y+.1]); return rm
def stair_hole(rm, R, hx0, hx1, hy0, hy1, wood, up='x'):
    """Vano di scala nel pavimento: bordo, gradini che scendono nel buio."""
    b = rm.g['Base']; n = 7
    with tint(b, '#4A3A30'):
        for p in ([(hx0, hy0, 0), (hx1, hy0, 0), (hx1, hy0, -1.5), (hx0, hy0, -1.5)][::-1], [(hx1, hy1, 0), (hx0, hy1, 0), (hx0, hy1, -1.5), (hx1, hy1, -1.5)][::-1], [(hx0, hy1, 0), (hx0, hy0, 0), (hx0, hy0, -1.5), (hx0, hy1, -1.5)][::-1], [(hx1, hy0, 0), (hx1, hy1, 0), (hx1, hy1, -1.5), (hx1, hy0, -1.5)][::-1]): quad(b, p, PLASTER, .7)
        quad(b, [(hx0, hy0, -1.45), (hx1, hy0, -1.45), (hx1, hy1, -1.45), (hx0, hy1, -1.45)], PLASTER, .25)
    for i in range(n):
        q = (i+.5)/n
        if up == 'x': box(b, R, (lerp(hx0, hx1, q), (hy0+hy1)/2, -.10-1.25*q), ((hx1-hx0)/n+.04, hy1-hy0-.04, .05), '#A27448', 1)
        else: box(b, R, ((hx0+hx1)/2, lerp(hy1, hy0, q), -.10-1.25*q), (hx1-hx0-.04, (hy1-hy0)/n+.04, .05), '#A27448', 0)
    for a, c in (((hx0, hy0), (hx1, hy0)), ((hx1, hy0), (hx1, hy1)), ((hx1, hy1), (hx0, hy1)), ((hx0, hy1), (hx0, hy0))): L = math.dist(a, c); box(b, R, ((a[0]+c[0])/2, (a[1]+c[1])/2, -.03), (L+.12, .12, .12), wood, 0, Matrix.Rotation(math.atan2(c[1]-a[1], c[0]-a[0]), 4, 'Z'), .02)
def fl_hole(mb, R, x0, x1, y0, y1, hole, w, cols):
    """Pavimento di assi con un vano rettangolare."""
    a, c, d, e = hole
    for q in ((x0, a, y0, y1), (c, x1, y0, y1), (a, c, y0, d), (a, c, e, y1)):
        if q[1]-q[0] > .02 and q[3]-q[2] > .02: fl_planks_rect(mb, R, *q, w, cols)
def fl_planks_rect(mb, R, x0, x1, y0, y1, w, cols):
    n = max(1, round((x1-x0)/w)); under(mb, rect_poly(x0, x1, y0, y1), '#3A2A20')
    for i in range(n):
        a, c = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); t = y0-R.uniform(0, 1.6)
        while t < y1: l = R.uniform(1.4, 2.6); p, q = max(t, y0), min(t+l, y1); q-p > .05 and tile(mb, R, rect_poly(a, c, p, q), R.choice(cols), W_PAINT, bev=.010, gap=.003, wood=True, var=.16); t += l
def inn_attic(R):
    rm = Room('inn_attic'); X, Y, h, zr = 4.2, 2.95, 1.65, 3.75; b = rm.g['Base']; sage = '#8C9A78'; wood = '#7E5638'; room_box(rm, -X, X, -Y, Y, h+.6); H = (2.35, 3.75, -Y+.12, -1.05)
    fl_hole(b, R, -X, X, -Y, Y, H, .26, ('#A8957A', '#B4A186', '#9A886E', '#AE9A7C')); stair_hole(rm, R, *H, wood, 'y'); rim(rm, R, rect_poly(-X, X, -Y, Y), wood)
    def paint(mb, w, g): wall_plaster_in(mb, R, w, h, sage, .80); frame_in(mb, R, w, h, 0, 4 if w > 7 else 3, wood, .16, braces=g != 'WallBack')
    F = wall_split(rm, R, -X, X, -Y, Y, h, paint); gable_in(rm, R, -X, X, Y, h, zr, wood, ('#8E6A46', '#9A7450', '#846040'), sage)
    wl = rm.g['WallLeft']; wf = rm.g['WallFront']
    with put(wl, -X, -Y, 0, 90): window_in(wl, R, 1.75, .85, 1.05, 1.15, wood, muntins=(2, 3))
    with put(wf, X, -Y, 0, 180): window_in(wf, R, 2.4, .55, 1.0, .95, wood)                                   # abbaino grande della facciata
    m = MB(); box(m, R, (0, -.24, .72), (1.45, .48, .07), OAK, bev=.02); box(m, R, (0, -.24, .36), (1.35, .40, .68), '#8C6A48', 2, bev=.02); plant(m, R, .58, -.20, .75, .55, '#D98CA6')
    with put(m, -.30, -.50, .77): drape(m, .50, .55, '#C9962F', .42, 0, 3, .03, 2)
    on_wall(rm, F, 'WallLeft', m, 1.75, out=.05); on_wall(rm, F, 'WallLeft', p_pegs(R, .7, ((-.12, .34, .95, '#C9962F'), (.18, .28, .80, '#B4803A'))), .58, 1.42, solid=False); on_wall(rm, F, 'WallLeft', p_boot_bench(R, .95), .62, out=.38); m = MB(); plant(m, R, 0, 0, 0, 1.1, '#D98CA6'); rm.put(m, -X+.4, -Y+.35, solid=False)
    on_wall(rm, F, 'WallLeft', p_trunk(R, .66, .44, .50, '#4E6A66', IRONC, BRASS), 2.95, out=.42)
    for k, (cv, st, c2, w) in enumerate((('#C9962F', 0, None, .95), ('#6E8A4E', 1, None, .95))): m = MB(); bed(m, R, w, 1.95, '#7E4E30' if k == 0 else '#8A6240', cv, style=st, cover2=c2); on_wall(rm, F, 'WallBack', m, (.78, 2.30)[k], out=.08)
    rm.put(p_hammock(R), .75, 2.10, -8); on_wall(rm, F, 'WallBack', p_stone_flue(R, 3.0), 7.15, out=.02)
    for k, (cv, y) in enumerate(((('#C9962F', '#C9622E', '#C9962F', '#8C9A78'), 1.45), (('#A8432F', '#D3A03C', '#6E8A4E', '#C9622E'), .42))): m = MB(); bed(m, R, .90, 1.85, '#94683E', cv[:3], style=2, cover2=cv[3]); on_wall(rm, F, 'WallRight', m, Y-y, out=.08)
    rm.put(p_cask_table(R), .35, -.35, 10); [rm.put(p_stool(R, .17, .42, R.choice(('#8E5C36', '#9A6840'))), .35+1.0*math.cos(t), -.35+1.0*math.sin(t), 30*i) for i, t in enumerate((.5, 1.9, 3.5, 5.1))]
    rm.put(p_rug_oval(R, .95, .62, ('#8C9A78', '#C9A050', '#B4803A', '#6E8A6A')), -2.35, -.55, 30, .003, solid=False); rm.put(p_trunk(R, 1.10, .62, .70, '#8E5230', IRONC, '#D9A23A'), -1.75, -2.25, 0); rm.put(p_trunk(R, .62, .46, .50, '#7A4A30', IRONC, '#D9A23A'), -2.80, -2.30, 8); rm.put(p_packs(R), -.45, -2.30, 0)
    on_wall(rm, F, 'WallBack', p_fiddle(R), 1.54, 1.50, out=.03, solid=False); on_wall(rm, F, 'WallBack', p_straw(R, 'broom'), 5.35, 1.50, solid=False, out=.05)
    rope_rail(b, R, [(H[0]-.08, H[2]), (H[0]-.08, (H[2]+H[3])/2), (H[0]-.08, H[3]+.08)]); rope_rail(b, R, [(H[1]+.08, H[3]+.08)]); rm.box((H[0]-.15, H[2], 0), (H[0], H[3]+.1, 1.)); rm.box((H[0], H[2], -.02), (H[1], H[3], .0))
    on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.05, 1.42, solid=False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.50, 1.45, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 6.05, 1.42, solid=False)
    rm.light('omni', (-3.6, -1.2, 1.5), '#E0ECF8', 3.2, 5.0); rm.light('omni', (-1.45, 2.4, 1.5), '#FFB45E', 1.8, 3.6); rm.light('omni', (.25, -.1, 1.35), '#FFB45E', 2.4, 4.4); rm.light('omni', (3.0, 2.2, 1.5), '#FFB45E', 2.0, 3.8); rm.light('omni', (0, 0, 3.0), '#FFDDB0', 2.0, 7.); rm.light('omni', (1.5, -2.5, 1.3), '#E0ECF8', 1.6, 4.)
    rm.exits += [dict(to='inn_landing', at=[(H[0]+H[1])/2, 0, .75])]; rm.info = dict(size=[8.4, 5.9, 3.8], spawn=[1.75, .05, 1.35], cam='corner'); return rm
def inn_landing(R):
    rm = Room('inn_landing'); X, Y, h = 4.2, 1.75, 2.65; b = rm.g['Base']; teal = '#3F7A6E'; wood = '#7E5638'; room_box(rm, -X, X, -Y, Y, h); H = (-X+.12, -X+1.75, -Y+.10, -Y+1.05)
    fl_hole(b, R, -X, X, -Y, Y, H, .26, ('#9A6238', '#A86E42', '#8E5830', '#B0784A')); stair_hole(rm, R, *H, wood); rim(rm, R, rect_poly(-X, X, -Y, Y), wood); doors = {'WallBack': ((1.15, .62), (3.25, .62), (4.62, .60)), 'WallFront': ((X-.0, .72),)}
    def paint(mb, w, g):
        wall_plaster_in(mb, R, w, h, teal, .80); n = round(w/.42)
        for i in range(n):                                                                                  # boiserie
            x = w*(i+.5)/n
            if any(abs(x-c) < q+.12 for c, q in doors.get(g, ())): continue
            box(mb, R, (x, -.025, .46), (w/n-.006, .05, .92), '#6A4430', 2, bev=.01); box(mb, R, (x, -.055, .48), (w/n-.14, .02, .56), '#7A5038', 2, bev=.008); box(mb, R, (x, -.05, .95), (w/n+.004, .11, .07), '#7A5038', bev=.012); box(mb, R, (x, -.05, .06), (w/n+.004, .09, .13), '#5E3C2A', bev=.012)
        for x in ((.08, w-.08) if w > 5 else (.08, w-.08)): box(mb, R, (x, -.05, h/2), (.17, .18, h), wood, 2, bev=.02)
        box(mb, R, (w/2, -.06, h-.08), (w, .22, .20), wood, bev=.03)
        for x, sg in ((.16, 1), (w-.16, -1)): box(mb, R, (x+sg*.22, -.06, h-.42), (.70, .10, .11), wood, 0, Matrix.Rotation(-sg*.85, 4, 'Y'))
    F = wall_split(rm, R, -X, X, -Y, Y, h, paint); wb, wf, wr = rm.g['WallBack'], rm.g['WallFront'], rm.g['WallRight']
    with put(wb, -X, Y, 0, 0):
        for x, w, hh, c, ar, fr, e in ((1.15, .95, 2.0, '#6E3A5A', True, wood, 'leaf'), (3.25, .92, 2.0, '#3E6A9A', False, wood, 'moon'), (4.62, .86, 2.0, '#C08A32', False, wood, 'wheat')):
            door_in(wb, R, x, w, hh, c, ar, fr)
            with put(wb, x, -.105, 1.52): emblem(wb, e)
    with put(wf, X, -Y, 0, 180):                                                                             # porta a vetri del balcone, al centro della facciata
        for sx in (-1, 1):
            with put(wf, X+sx*.30, -.02, .10): view(wf, .54, 1.95, 1.); [box(wf, R, (s2*.27, -.05, .98), (.07, .08, 2.0), wood, 2) for s2 in (-1, 1)]; [box(wf, R, (0, -.05, z), (.52, .07, .06), wood) for z in (.0, .62, 1.30, 1.96)]
        [box(wf, R, (X+sx*.66, -.07, 1.07), (.14, .18, 2.2), wood, 2, bev=.02) for sx in (-1, 1)]; box(wf, R, (X, -.08, 2.16), (1.6, .22, .16), wood, bev=.025); rod(wf, (X-1.0, -.16, 2.32), (X+1.0, -.16, 2.32), .018, HONEY)
        [curtain(wf, X+sx*.80, 2.31, .5, 2.2, CREAM, sx, -.16) for sx in (-1, 1)]
    with put(wr, X, Y, 0, -90): window_in(wr, R, 2.15, .92, 1.0, 1.35, wood, muntins=(1, 2), curtains=CREAM)
    on_wall(rm, F, 'WallRight', p_boot_bench(R, 1.25, '#6E3A5A', '#8E5A86'), 2.15, out=.38); on_wall(rm, F, 'WallRight', p_stick_stand(R), 3.15, out=.32)
    on_wall(rm, F, 'WallBack', p_console(R), 2.20, out=.03); on_wall(rm, F, 'WallBack', p_linen_case(R), 5.75, out=.04); on_wall(rm, F, 'WallBack', p_ladder(R, h+.05, .50, .80), 7.75, out=.10)
    on_wall(rm, F, 'WallBack', p_key_board(R), 6.75, 1.95, out=.02, solid=False); on_wall(rm, F, 'WallRight', p_tapestry(R, .80, .70), .62, 2.15, out=.03, solid=False); on_wall(rm, F, 'WallBack', p_straw(R, 'disc'), 6.75, 1.35, out=.03, solid=False)
    rm.put(p_rug(R, 3.7, 1.05), .85, -.25, 0, .003, solid=False)
    with put(b, -X+1.15, Y-.62, .003): [box(b, R, (-.50+.045*i, 0, .008), (.040, .50, .016), R.choice((STRAWC, '#B98E3E')), 1, bev=.004) for i in range(23)]
    balusters(b, R, (H[0]+.85, H[3]+.10), (H[1]+.10, H[3]+.10)); balusters(b, R, (H[1]+.10, H[3]+.10), (H[1]+.10, H[2]+.02), newels=(False, True)); rm.box((H[0]+.80, H[3], 0), (H[1]+.15, H[3]+.15, 1.)); rm.box((H[1], H[2], 0), (H[1]+.15, H[3]+.1, 1.)); rm.box((H[0], H[2], -.02), (H[1], H[3], 0))
    for t in (2.20, 5.12): on_wall(rm, F, 'WallBack', p_wall_lantern(R), t, 2.0, out=.02, solid=False)
    on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.12, 2.0, out=.02, solid=False)
    beams_ceiling(rm, R, -X, X, -Y, Y, h, 7, wood, ('#9A7048',), False)
    rm.light('omni', (-2.0, 1.3, 1.95), '#FFB45E', 2.6, 4.2); rm.light('omni', (.92, 1.3, 1.95), '#FFB45E', 2.6, 4.2); rm.light('omni', (3.7, -1.2, 1.9), '#FFB45E', 1.6, 3.2); rm.light('omni', (3.4, -.4, 1.7), '#E0ECF8', 2.4, 4.4); rm.light('omni', (0, -1.1, 1.6), '#E0ECF8', 1.8, 4.6)
    rm.exits += [dict(to='inn_common', at=[-X+.52, 0, .55]), dict(to='inn_guest', at=[-X+1.15, 0, -Y+.2]), dict(to='inn_attic', at=[X-.65, 0, -Y+.5]), dict(to='outside', at=[0, 0, Y-.2])]; dim(rm, .85); rm.info = dict(size=[8.4, 3.5, 2.7], spawn=[-1.9, .05, .55], cam='corner'); return rm
# ---------- tintoria
def dyer_attic(R):
    rm = Room('dyer_attic'); X, Y, h, zr = 2.8, 2.8, 1.75, 4.05; b = rm.g['Base']; wood = '#8A5F3C'; pale = ('#B8986E', '#C2A47C', '#AC8C62', '#C8AC86'); room_box(rm, -X, X, -Y, Y, 2.6); H = (1.45, 2.35, -Y+.25, -Y+1.15)
    fl_hole(b, R, -X, X, -Y, Y, H, .19, ('#A06C3E', '#AC7848', '#946036', '#B28050')); stair_hole(rm, R, *H, wood, 'y'); rim(rm, R, rect_poly(-X, X, -Y, Y), wood)
    F = wall_split(rm, R, -X, X, -Y, Y, h, lambda mb, w, g: (wall_planks_in(mb, R, w, h, pale, pw=.24, mat_dark='#5E4A38'), frame_in(mb, R, w, h, 0, 2, wood, .17, braces=False))); gable_in(rm, R, -X, X, Y, h, zr, wood, ('#A27C54', '#AE8860', '#94704A'), None, pale, '#6E7078', rafters=7, collar=False)
    for g, t in (('WallLeft', 1.75), ('WallLeft', 4.0), ('WallRight', 1.6), ('WallRight', 3.95)):
        x, y, rz, w = F[g]
        with put(rm.g[g], x, y, 0, rz): louvre(rm.g[g], R, t, .62, 1.0, 1.0, wood)
    x, y, rz, w = F['WallBack']
    with put(rm.g['WallBack'], x, y, 0, rz): louvre(rm.g['WallBack'], R, 4.05, .62, 1.15, 1.0, wood)
    cs = ('#3650A8', '#3E62B8', '#6A54B4', '#9A4AA0', '#B8365A', '#C4402E', '#D9702E', '#D9A23A', '#C9B03A', '#6E8E3A'); tie = lambda y: zr-.25-(zr-h)*abs(y)/(Y+.2)
    for y, c, w in ((.15, cs[:5], 2.5), (.15, cs[5:], 2.4), (1.05, cs[1:8:2], 2.6)):
        xo = -1.25 if c == cs[:5] else 1.35 if c == cs[5:] else 0; m = p_drying_pole(R, c, w, 1.50, tie(y)-2.45 if y < 1 else tie(y)-2.38); rm.put(m, xo, y, 0, tie(y), 'Base', False)
    on_wall(rm, F, 'WallLeft', p_mangle(R), 1.45, out=.75); on_wall(rm, F, 'WallBack', p_folding_table(R), 3.70, out=.50); on_wall(rm, F, 'WallRight', p_skein_rack(R), 1.75, out=.62); rm.put(p_laundry_cart(R), -.75, -1.75, 24); rm.put(p_basket(R, .24, .18, '#C9A06A'), .25, -1.95)
    rm.put(p_stool(R, .17, .42, '#94683E'), .15, -1.10); rm.put(p_stool(R, .17, .42, '#A27448'), -.95, .45); rm.put(p_drip_tray(R), .20, -.10, 6); rm.put(p_drip_tray(R, '#C0507A'), 1.35, -.75, -4); on_wall(rm, F, 'WallBack', p_basket(R, .28, .30, 'wool'), 2.35, out=.42); on_wall(rm, F, 'WallBack', p_basket(R, .26, .26, '#6A54B4'), 5.05, out=.40)
    on_wall(rm, F, 'WallLeft', p_straw(R, 'disc'), .55, 1.35, out=.03, solid=False); rm.put(p_hanging_lantern(R, .55), 2.1, 1.6, 0, 2.75, 'Base', False); rm.put(p_ladder(R, .75, .46, .18), (H[0]+H[1])/2, H[3]-.05, 0, -.05, 'Base', False)
    rm.box((H[0], H[2], -.02), (H[1], H[3], 0))
    on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 1.0, 1.78, out=.12, solid=False); lx, ly = F['WallLeft'][:2]; ld = math.radians(F['WallLeft'][2]); rm.light('omni', (lx+1.0*math.cos(ld)+.45*math.sin(ld), ly+1.0*math.sin(ld)-.45*math.cos(ld), 1.62), '#FFB45E', 2.4, 4.4)
    rm.light('omni', (-2.2, -.8, 1.5), '#EAF2FA', 3.4, 5.0); rm.light('omni', (2.2, .6, 1.5), '#EAF2FA', 3.0, 5.0); rm.light('omni', (1.2, 2.2, 1.5), '#EAF2FA', 2.2, 4.0); rm.light('omni', (2.1, 1.6, 2.0), '#FFB45E', 1.6, 3.4); rm.light('omni', (0, -1.0, 3.0), '#FFE6C4', 2.2, 6.)
    rm.exits += [dict(to='dyer', at=[1.9, 0, 2.1])]; dim(rm, .72); rm.info = dict(size=[5.6, 5.6, 4.1], spawn=[1.05, .05, 1.5], cam='corner'); return rm
ROOMS.update(bakery_cellar=bakery_cellar, bakery_loft=bakery_loft, herbalist_cellar=herbalist_cellar, potter_cellar=potter_cellar, inn_cellar=inn_cellar, inn_landing=inn_landing, inn_attic=inn_attic, dyer_attic=dyer_attic)
FURNITURE.update({'mill': p_mill, 'flour_chest': p_flour_chest, 'grain_bin': p_grain_bin, 'sack_pile': p_sack_pile, 'handcart': p_handcart, 'wheelbarrow_clay': lambda R: p_handcart(R, '#C0603E', 1), 'scale_bench': p_scale_bench, 'provisions_rack': p_provisions_rack, 'scoop': p_scoop, 'brick_hearth': p_brick_hearth,
 'rocking_chair': p_rocking_chair, 'proof_shelf': p_proof_shelf, 'ladder': p_ladder, 'trapdoor': p_trapdoor, 'trapdoor_open': lambda R: p_trapdoor(R, .95, OAK, True), 'crate_apples': lambda R: p_crate(R, .5, .32, '#A8432F'), 'crate_empty': p_crate, 'trunk_red': p_trunk, 'trunk_brown': lambda R: p_trunk(R, 1.1, .62, .70, '#8E5230', IRONC, '#D9A23A'),
 'rug_oval': p_rug_oval, 'still': p_still, 'spring_basin': p_spring, 'mushroom_logs': p_mushroom_logs, 'seed_shelf': p_seed_shelf, 'stone_table': p_stone_table, 'clay_rack': p_clay_rack, 'buried_jar': p_buried_jar, 'slip_basin': p_slip_basin, 'hoist': p_hoist, 'spades': p_spades, 'great_casks': p_great_casks, 'bottle_lattice': p_bottle_lattice,
 'walled_arch': p_walled_arch, 'meat_rail': p_meat_rail, 'butcher_table': p_butcher_table, 'barrel_ramp': p_ramp, 'hammock': p_hammock, 'cask_table': p_cask_table, 'packs': p_packs, 'fiddle': p_fiddle, 'stone_flue': p_stone_flue, 'boot_bench': p_boot_bench, 'console_table': p_console, 'linen_case': p_linen_case, 'key_board': p_key_board,
 'tapestry': p_tapestry, 'stick_stand': p_stick_stand, 'mangle': p_mangle, 'folding_table': p_folding_table, 'skein_rack': p_skein_rack, 'drip_tray': p_drip_tray, 'laundry_cart': p_laundry_cart, 'drying_pole': lambda R: p_drying_pole(R, ('#3650A8', '#9A4AA0', '#C4402E', '#D9A23A'), 1.9)})
