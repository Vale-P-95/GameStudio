# Bottega dei cartai e rilegatori di Scrivenhold: sala a terra (paper_shop) e soppalco stenditoio (paper_loft). Eseguito da hollow_plains_interiors.py.
# Gli arredi p_sh_* stanno in _31.._36: qui ci sono muri, solai, scala, tetto, i pezzi che mancavano e il montaggio.
# Verso del lavoro: stracci dalla porta -> tavolo del taglio -> magli -> tini -> telai -> torchio -> scala -> fili del soppalco -> brunitura -> banco del rilegatore -> bancone.
C37_ST = ('#A89C8C', '#988E84', '#B0A492', '#8C847E', '#9E9488', '#A6977F'); C37_WD = ('#6E4A30', '#7E5638', '#5E3E28', '#74502F'); C37_PL = ('#7E5638', '#8A6040', '#6E4A30', '#84583A'); C37_GOLD, C37_PAP = '#FFB968', ('#EADFC4', '#E2D4B4', '#F0E6CE')
@contextmanager
def c37_thin(q=.62):
    """Arredi di molti pezzi piccoli con meno facce: torniti, tubi e forme morbide a giri radi, assicelle senza smusso."""
    G = globals(); old = {k: G[k] for k in ('turn', 'tube', 'soft', 'plank')}; t0, u0, s0, p0 = old.values(); f = lambda n, m: max(min(n, m), round(n*q))
    def plank_(mb, R, c, size, rot=None, long=0, bev=.012):
        o = C.lod; C.lod = 1 if min(size) < .022 or sorted(size)[1] < .05 else o
        try: p0(mb, R, c, size, rot, long, bev)
        finally: C.lod = o
    G['turn'] = lambda mb, prof, col=None, c=(0, 0, 0), reg=None, n=12, sm=0, **k: t0(mb, prof, col, c, reg, f(n, 7), min(sm, 1), **k)
    G['tube'] = lambda mb, pts, r0, r1=None, col=OAK, n=8, reg=None, k=5, wob=0., caps=True: u0(mb, pts, r0, r1, col, f(n, 5), reg, max(1, round(k*.55)), wob, caps)
    G['soft'] = lambda mb, c, s, col, e=2.6, wob=.04, n=14, m=8, reg=None, dark=.62: s0(mb, c, s, col, e, wob, f(n, 7), f(m, 4), reg, dark); G['plank'] = plank_
    try: yield
    finally: G.update(old)
def c37_lite(fn, R, *a, keep=.62, **k):
    """Arredo pronto alleggerito: giri radi e poi riduzione delle facce che non cambiano la sagoma (smussi, tubi sottili). keep = quota di triangoli che resta."""
    FIXED.insert(0, True)                                                                           # cio' che sta sopra resta parte dell'arredo: gli oggetti sciolti li sceglie la stanza
    try:
        with c37_thin(.72): mb = fn(R, *a, **k)
    finally: FIXED.pop(0)
    return c37_reduce(mb, keep)
def c37_reduce(mb, keep):
    n = len(mb.v); me = bpy.data.meshes.new('c37'); me.from_pydata(mb.v, [], mb.f); ci = [i for f in mb.f for i in f]; s = (list(getattr(mb, 's', []))+[(0., .8)]*n)[:n]
    me.uv_layers.new(name='u').data.foreach_set('uv', np.array([q for u in mb.uv for q in u], 'f4').ravel()); me.uv_layers.new(name='s').data.foreach_set('uv', np.array([s[i] for i in ci], 'f4').ravel()); me.uv_layers.new(name='rg').data.foreach_set('uv', np.array([mb.c[i][:2] for i in ci], 'f4').ravel()); me.uv_layers.new(name='b').data.foreach_set('uv', np.array([(mb.c[i][2], 0) for i in ci], 'f4').ravel())
    me.polygons.foreach_set('material_index', mb.m); o = bpy.data.objects.new('c37', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = keep; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); g = {k: q.uv_layers[k].data for k in ('u', 's', 'rg', 'b')}; w = MB()
    c, z = [(1., 1., 1.)]*len(q.vertices), [(0., .8)]*len(q.vertices)
    for f in q.polygons:
        w.f.append(tuple(f.vertices)); w.uv.append([tuple(g['u'][i].uv) for i in f.loop_indices]); w.m.append(f.material_index); w.sm.append(True)
        for i, v in zip(f.loop_indices, f.vertices): c[v] = (*g['rg'][i].uv, g['b'][i].uv[0]); z[v] = tuple(g['s'][i].uv)
    w.v = [x.co.copy() for x in q.vertices]; w.c, w.s = c, z; [setattr(w, k, getattr(mb, k)) for k in ('fires', 'props', 'hung', 'movable', 'nome') if hasattr(mb, k)]; e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return w
# ---------- muri di conci
def c37_half(H, z, m=0.):
    """Mezza larghezza di un'apertura H = (centro, z0, larghezza, altezza, ad arco) alla quota z."""
    x, z0, w, h, arch = H
    if not arch: return w/2+m
    r = w/2; s = z0+h-r; return r+m if z <= s else math.sqrt(max(0, (r+m)**2-(z-s)**2))
def c37_wall(mb, R, w, h, holes=(), top=None, zt=None, wear=()):
    """Muro di conci squadrati visto da dentro (muro y = 0, stanza a -Y): malta scura dietro, faccia bocciardata, spigoli smussati.
    holes = aperture; top = (zr) timpano fino al colmo zr sopra la quota h; wear = tratti (x0, x1) bagnati, piu' scuri in basso."""
    lo = lambda z: 0. if z <= h or not top else (z-h)/(top-h)*w/2
    cut = sorted({0., h, *([top] if top else []), *(q for H in holes for q in ((H[1], H[1]+H[3]) if not H[4] else (H[1],)) if q > .05)})
    for a, b in zip(cut, cut[1:]):
        if b-a < .02: continue
        n = max(1, round((b-a)/.285)); Z = [a]+[lerp(a, b, (i+R.uniform(-.14, .14))/n) for i in range(1, n)]+[b]
        for z0, z1 in zip(Z, Z[1:]):
            E = [lo, *(f for H in sorted(holes) if z1 > H[1]+.02 and z0 < H[1]+H[3]-.02 for f in ((lambda z, H=H: H[0]-c37_half(H, z)), (lambda z, H=H: H[0]+c37_half(H, z)))), lambda z: w-lo(z)]
            for f, g in zip(E[::2], E[1::2]):
                a0, a1, b0, b1 = f(z0), f(z1), g(z0), g(z1); L = (b0+b1-a0-a1)/2
                if L < .03: continue
                with tint(mb, '#5E564E'): quad(mb, [(a0, 0, z0), (b0, 0, z0), (b1, 0, z1), (a1, 0, z1)], PLASTER, .75)
                k = max(1, round(L/R.uniform(.44, .60))); Q = [0.]+[(i+R.uniform(-.22, .22))/k for i in range(1, k)]+[1.]
                for q0, q1 in zip(Q, Q[1:]):
                    P = [(lerp(a0, b0, q0), z0), (lerp(a0, b0, q1), z0), (lerp(a1, b1, q1), z1), (lerp(a1, b1, q0), z1)]; cx, cz = sum(p[0] for p in P)/4, (z0+z1)/2; hx_, hz = (P[1][0]-P[0][0]+P[2][0]-P[3][0])/4, (z1-z0)/2
                    if hx_ < .03 or hz < .03: continue
                    d = R.uniform(.030, .058); wet = any(u < cx < v for u, v in wear) and cz < 1.1; e = R.uniform(.86, 1.06)*(.74 if wet else 1.)*(.88 if cz < .35 else 1.); sq = lambda g_, jit=0.: [(cx+(x-cx)*max(0, 1-g_/hx_)+R.uniform(-jit, jit), cz+(z-cz)*max(0, 1-g_/hz)+R.uniform(-jit, jit)) for x, z in P]
                    A, B_, T = sq(.004), sq(.010, .003), sq(.030, .005); r = R.choice(S_PAINT); u0, v0 = R.uniform(0, .4), R.uniform(0, .4)
                    with tint(mb, R.choice(C37_ST)): mb.add([(x, 0, z) for x, z in A]+[(x, -d*.72, z) for x, z in B_]+[(x, -d, z) for x, z in T], [(8, 9, 10, 11)]+[(k_+i, k_+(i+1) % 4, k_+4+(i+1) % 4, k_+4+i) for k_ in (0, 4) for i in range(4)], [uv(r, u0+(x-cx)/1.5+.25, v0+(z-cz)/1.2+.2) for x, z in A+B_+T], [.52*e]*4+[.84*e]*4+[e*R.uniform(.95, 1.05) for _ in range(4)], smooth=False)
def c37_reveal(mb, R, H, d=.24, col='#9C928C', floor=True):
    """Spalle, architrave e davanzale di un'apertura, dentro lo spessore del muro."""
    x, z0, w, h, arch = H; P = arch_pts(w, h, 1., 0.) if arch else [(w/2, 0), (w/2, h), (-w/2, h), (-w/2, 0)]
    with put(mb, x, 0, z0), tint(mb, col):
        for p, q in zip(P, P[1:]): quad(mb, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], d, q[1]), (p[0], d, p[1])], S_PAINT[0], .72)
        if floor: quad(mb, [(-w/2, 0, 0), (w/2, 0, 0), (w/2, d, 0), (-w/2, d, 0)], S_PAINT[0], .9)
def c37_pane(mb, H, y=.20, seed=.3):
    """Vetrata ad arco: cielo dello shader dei vetri, registrata per la luce del giorno."""
    x, z0, w, h, arch = H
    if not arch:
        with put(mb, x, y, z0): view(mb, w, h, seed)
        return
    P = arch_pts(w, h, 1., 0.); V = [(0, h*.45)]+P; o = getattr(mb, 'sky', False); mb.sky = True
    with put(mb, x, y, z0):
        WINDOWS.append((mb.M.copy(), w*.9, h*.92))
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(a, 0, b) for a, b in V], [(0, i, i+1) for i in range(1, len(P))]+[(0, len(P), 1)], [(0, 0)]*len(V), [(a/w+.5, b/h, seed) for a, b in V], smooth=False)
    mb.sky = o
def c37_window(mb, R, H, nx=4, sill=True, wood='#5E3E28'):
    """Finestra a piccoli riquadri nel vano del muro: telaio di rovere, ferri sottili, davanzale di pietra e giro di conci se ad arco."""
    x, z0, w, h, arch = H; c37_reveal(mb, R, H); c37_pane(mb, H, .20, x*.17 % 1); top = lambda q: c37_half((0, 0, w, h, arch), 0) and (h if not arch else h-w/2+math.sqrt(max(0, (w/2)**2-q*q)))
    with put(mb, x, .155, z0):
        for i in range(1, nx): q = -w/2+w*i/nx; box(mb, R, (q, 0, top(q)/2), (.030 if i*2 != nx else .055, .035, top(q)), IRONC if i*2 != nx else wood, 2, bev=.004)
        n = max(2, round(h/(w/nx)/1.15))
        for j in range(1, n): z = h*j/n; a = c37_half((0, 0, w, h, arch), z); a > .1 and box(mb, R, (0, .004, z), (2*a, .028, .026), IRONC, 0, bev=.004)
        P = arch_pts(w-.07, h-.035, 1., 0., 18) if arch else [(w/2-.035, 0), (w/2-.035, h-.035), (-w/2+.035, h-.035), (-w/2+.035, 0)]; [seg(mb, R, (p[0], -.005, p[1]), (q[0], -.005, q[1]), (.08, .075), wood, .010) for p, q in zip(P, P[1:]+P[:1])]
    if arch:
        with put(mb, x, 0, z0): arch_ring(mb, R, w-.02, h, 1., 0, C37_ST[:3], .21, -.035, .27, .13)
    else: [box(mb, R, (x+s_*(w/2+.055), -.035, z0+h/2), (.13, .13, h+.04), C37_WD[1], 2, bev=.016) for s_ in (-1, 1)]; box(mb, R, (x, -.05, z0+h+.085), (w+.46, .17, .19), C37_WD[0], 0, bev=.024)
    if sill: box(mb, R, (x, -.03, z0-.045), (w+.34, .30, .085), '#B8AA98', 0, bev=.018)
def c37_leaf(R, w=.99, h=2.62):
    """Anta della porta grande, aperta: tavole dritte, telaio, bandelle lunghe di ferro, maniglione. Cardini in x = 0, si allunga in +X."""
    mb = MB(); n = 5; [box(mb, R, (w*(i+.5)/n, 0, h/2), (w/n-.005, .050, h), C37_WD[i % 4], 2, bev=.008) for i in range(n)]
    for s_ in (-1, 1):
        [box(mb, R, (w/2, s_*.042, z), (w-.03, .035, .15), C37_WD[1], 0, bev=.010) for z in (.22, h*.5, h-.22)]; seg(mb, R, (.08, s_*.042, .32), (w-.08, s_*.042, h*.5-.10), (.11, .030), C37_WD[3], .008)
        for z in (.22, h-.22): box(mb, R, (w*.42, s_*.064, z), (w*.84, .012, .055), IRONC, 0, bev=.004); [rod(mb, (.10+.16*i, s_*.066, z), (.10+.16*i, s_*.080, z), .013, '#77757C', .008, 7) for i in range(5)]
        tube(mb, [(w-.10, s_*.055, 1.00), (w-.10, s_*.115, 1.03), (w-.10, s_*.115, 1.25), (w-.10, s_*.055, 1.28)], .012, col=IRONC, n=7, reg=PLASTER, k=3)
    [rod(mb, (-.012, 0, z-.07), (-.012, 0, z+.07), .024, '#54525A', n=10) for z in (.22, h-.22)]; return mb
def c37_board(mb, R, x0, x1, y0, y1, z, col):
    """Tavola del solaio vista da sotto: solo la faccia che si vede, coi tratti dritti della venatura."""
    r, k, u = R.choice(W_PAINT), R.uniform(.82, 1.), R.uniform(0, .3)
    with tint(mb, col): n = max(1, round((x1-x0)/2.)); [quad(mb, [(lerp(x0, x1, i/n), y1, z), (lerp(x0, x1, (i+1)/n)-.004, y1, z), (lerp(x0, x1, (i+1)/n)-.004, y0, z), (lerp(x0, x1, i/n), y0, z)], r, k*R.uniform(.92, 1.), [(u, .1), (u+.6, .1), (u+.6, .9), (u, .9)]) for i in range(n)]
def c37_post(mb, R, x, y, h, dx=0, dy=0, s=.22, L=.75):
    """Ritto di rovere su dado di pietra, con la saetta curva che va a reggere la trave dal lato (dx, dy)."""
    box(mb, R, (x, y, h/2+.10), (s, s, h-.20), C37_WD[0], 2, bev=.022); box(mb, R, (x, y, .11), (s+.10, s+.10, .22), '#A89C90', 0, bev=.022)
    if dx or dy: curve_seg(mb, R, (x+dx*.06, y+dy*.06, h-L), (x+dx*.14, y+dy*.14, h-.18), (x+dx*L, y+dy*L, h-.05), (.14, .15), C37_WD[1], 7)
# ---------- scala d'angolo
C37_WELL = (3.10, 4.20, 2.02, 4.42)                                                                 # vano nel solaio: x0, x1, y0, y1 nella sala
def c37_baluster(mb, x, y, z, h=.84): turn(mb, [(.020, 0, .7), (.030, .10*h, 1), (.015, .22*h, .85), (.031, .48*h, 1), (.015, .76*h, .85), (.024, .90*h, 1), (.018, h, .8)], C37_WD[1], (x, y, z), W_PAINT[1], 8)
def c37_newel(mb, R, x, y, z, h=1.10): box(mb, R, (x, y, z+h/2), (.12, .12, h), C37_WD[0], 2, bev=.016); box(mb, R, (x, y, z+h+.015), (.16, .16, .04), C37_WD[2], 0, bev=.010); soft(mb, (x, y, z+h+.030), (.115, .115, .115), C37_WD[1], 2, 0, 14, 9, W_PAINT[1])
def c37_flight(mb, R, L, rise, w, n, panel=None):
    """Rampa da (0, 0, 0) verso +X, larga w verso -Y: gradini col naso tondo, alzate, cosciali; ringhiera sul lato -Y."""
    r, t = rise/n, L/n
    for i in range(n):
        z = r*(i+1); box(mb, R, (t*(i+.5)-.012, -w/2, z-.022), (t+.035, w-.03, .044), C37_PL[i % 4], 1, bev=.012); box(mb, R, (t*i+.012, -w/2, z-r/2-.022), (.022, w-.06, r-.044), C37_WD[2], 1, bev=.003)
        c37_baluster(mb, t*(i+.5), -w+.055, z, .84) if i < n-1 else None
    for y in (-.03, -w+.03): seg(mb, R, (-.02, y, r*.35-.10), (L, y, rise-.12), (.055, .27), C37_WD[0], .014)
    seg(mb, R, (.02, -w+.055, r+.86), (L-.02, -w+.055, rise+.86), (.075, .065), C37_WD[1], .018)
def p_c37_stairs(R, h=4.10):
    """Scala d'angolo in coordinate della sala: prima rampa lungo il fondo, pianerottolo, seconda rampa lungo il muro di destra; sotto la prima rampa la scansia della carta."""
    mb = MB(); zl = 2.05; W = 1.05
    with put(mb, .75, 5.48, 0): c37_flight(mb, R, 2.36, zl, W, 11)
    with put(mb, 4.18, 4.42, zl, -90): c37_flight(mb, R, 2.16, h-zl, W, 11)
    [box(mb, R, (3.645, 4.42+1.06*(i+.5)/5, zl-.024), (1.10, 1.06/5-.004, .048), C37_PL[i % 4], 0, bev=.010) for i in range(5)]; box(mb, R, (3.645, 4.47, zl-.15), (1.10, .10, .20), C37_WD[0], 0, bev=.016); box(mb, R, (3.12, 4.95, zl-.15), (.10, 1.06, .20), C37_WD[0], 1, bev=.016)
    c37_newel(mb, R, .72, 4.485, 0, 1.16); c37_newel(mb, R, 3.125, 4.475, 0, zl+1.02); c37_newel(mb, R, 3.13, 2.22, h-.30, 1.30); y = 4.455                          # colonna del pianerottolo: porta la trave
    curve_seg(mb, R, (3.125, 4.47, 1.25), (3.16, 4.47, 1.72), (3.60, 4.47, 1.88), (.09, .10), C37_WD[1], 6)
    # tavolato sotto la prima rampa, con la scansia aperta
    Z = lambda x: (x-.75)/2.36*zl-.20; n = 9
    for i in range(n):
        a, b = lerp(1.20, 3.08, i/n), lerp(1.20, 3.08, (i+1)/n); op = 2.02 < (a+b)/2 < 2.95
        for z0, z1 in ((((0, .10), (1.16, 9)) if op else ((0, 9),))): z1 = min(z1, Z((a+b)/2)); z1-z0 > .04 and box(mb, R, ((a+b)/2, y, (z0+z1)/2), (b-a-.005, .035, z1-z0), C37_PL[i % 4], 2, bev=.007)
    x0, x1 = 2.035, 2.87; box(mb, R, (x0-.01, y-.012, .62), (.07, .07, 1.12), C37_WD[0], 2, bev=.010); box(mb, R, (x1+.01, y-.012, .62), (.07, .07, 1.12), C37_WD[0], 2, bev=.010); box(mb, R, ((x0+x1)/2, y-.012, 1.18), (x1-x0+.10, .08, .08), C37_WD[0], 0, bev=.012); box(mb, R, ((x0+x1)/2, y+.52, .60), (x1-x0+.1, .02, 1.2), '#3E2C20', 0, bev=.002)
    [box(mb, R, (x, y+.26, .60), (.02, .52, 1.2), '#4A3526', 1, bev=.002) for x in (x0-.03, x1+.03)]; [box(mb, R, ((x0+x1)/2, y+.25, z), (x1-x0+.04, .50, .035), C37_WD[1], 0, bev=.006) for z in (.10, .47, .83)]
    for z, S in ((.118, ((2.20, .30, .24), (2.54, .30, .16), (2.76, .12, .28))), (.488, ((2.24, .34, .22), (2.64, .34, .27))), (.848, ((2.30, .42, .17), (2.70, .26, .22)))):
        for x, w_, t_ in S: c37_ream(mb, R, x, y+.19, z, w_, .27, t_)
    return mb
def c37_ream(mb, R, x, y, z, w=.34, d=.26, t=.14, rz=0, tied=True):
    """Risma di fogli a mazzetti sfalsati, legata con lo spago."""
    k = max(2, round(t/.045))
    with put(mb, x, y, z, rz):
        for i in range(k): box(mb, R, (R.uniform(-.006, .006), R.uniform(-.006, .006), t*(i+.5)/k), (w*R.uniform(.96, 1.), d*R.uniform(.96, 1.), t/k-.002), C37_PAP[i % 3], 0, Matrix.Rotation(R.uniform(-.025, .025), 4, 'Z'), .004)
        if tied: box(mb, R, (0, 0, t/2), (.012, d+.012, t+.010), '#B08A54', 1, bev=.002); box(mb, R, (0, 0, t/2), (w+.012, .012, t+.010), '#B08A54', 0, bev=.002)
# ---------- pezzi che mancavano
def p_c37_rag_table(R, w=1.15, d=.62, h=.78):
    """Tavolo del taglio: griglia di listelli che lascia cadere la polvere nel cassone, lama fissa dritta contro cui si strappano gli stracci, mucchi divisi per colore."""
    mb = MB(); [box(mb, R, (sx*(w/2-.05), y, h/2-.02), (.09, .09, h-.04), C37_WD[0], 2, bev=.012) for sx in (-1, 1) for y in (-.06, -d+.05)]; [box(mb, R, (0, y, h-.06), (w, .06, .12), C37_WD[1], 0, bev=.012) for y in (-.03, -d+.03)]; [box(mb, R, (sx*(w/2-.03), -d/2, h-.06), (.06, d-.1, .12), C37_WD[1], 1, bev=.012) for sx in (-1, 1)]
    [box(mb, R, (-w/2+.09+(w-.18)*(i+.5)/16, -d/2, h-.02), (.040, d-.10, .030), C37_PL[i % 4], 1, bev=.005) for i in range(16)]; box(mb, R, (0, -d/2, .24), (w-.12, d-.12, .03), '#5E3E28', 0, bev=.005); [box(mb, R, (0, y, .33), (w-.12, .025, .20), C37_PL[2], 0, bev=.006) for y in (-.07, -d+.07)]
    soft(mb, (0, -d/2, .22), (w-.22, d-.2, .16), '#A8977E', 2.4, .22, 18, 7); box(mb, R, (.12, -d+.10, h+.03), (.15, .12, .08), C37_WD[2], 0, bev=.010)
    B = [(-.035, 0), (.045, 0), (.055, .14), (.046, .27), (.010, .38), (.004, .27), (-.012, .14)]                                                           # lama ricurva, dorso verso chi lavora
    with put(mb, .12, -d+.10, h+.05, 90), tint(mb, '#77757C'): k = len(B); mb.add([(x, s_*.004, z) for s_ in (-1, 1) for x, z in B], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i+k, (i+1) % k+k, (i+1) % k, i) for i in range(k)], [uv(PLASTER, .3+x, .3+z) for _ in (0, 1) for x, z in B], [1.]*2*k, smooth=False)
    for x, y, cs in ((-.36, -.24, ('#EFE8D8', '#E2D8C0', '#F4EEDF')), (-.06, -.17, ('#7E94A8', '#5E7690', '#93A6B4')), (.38, -.26, ('#B86A52', '#C98A6A', '#A8584A'))):
        for i in range(6): a = R.uniform(0, 6.28); q = R.uniform(.02, .09); c37_rag(mb, R, x+q*math.cos(a), y+q*math.sin(a), h-.004+.026*(i//2), R.uniform(.20, .28), cs[i % 3])
    return mb
def c37_rag(mb, R, x, y, z, s, col):
    """Straccio buttato: tela molle con grinze larghe, orli che ricadono, due facce."""
    k, a = R.uniform(0, 50), R.uniform(0, 6.28); g = lambda u, v: n3((u*1.5+k, v*1.5, 0), 1.); e = lambda u, v: 1-max(abs(2*u-1), abs(2*v-1))**2.2
    f = lambda u, v: (lambda p, q: Vector((x+p*math.cos(a)-q*math.sin(a), y+p*math.sin(a)+q*math.cos(a), z+.006+s*(.16+.42*max(-.3, g(u, v))+.10*math.sin(7*u+4*v+k))*e(u, v))))(s*(u-.5)*(1+.20*g(v, u)), s*(v-.5)*(1+.20*g(u+3, v)))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, col): sheet(mb, f, 9, 9, PLASTER, lambda u, v: .70+.32*min(1, max(0, .5+1.3*g(u, v)))+.06*math.sin(7*u+4*v+k), lambda u, v: (.2+.3*u, .2+.3*v)); sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .004)), 9, 9, PLASTER, .55, lambda u, v: (.2+.3*u, .2+.3*v), flip=True)
    mb.cls = o
def p_c37_aprons(R, w=1.25):
    """Pioli dell'entrata bagnata: tre grembiuli cerati, uno strofinaccio; sotto, sulla pedana a listelli, gli zoccoli di chi lavora ai tini. Muro a y = 0, z = 0 e' il pavimento."""
    mb = MB(); z = 1.72; box(mb, R, (0, -.075, z), (w, .045, .11), C37_WD[1], 0, bev=.012)
    for i in range(5): x = -w/2+.13+(w-.26)*i/4; tube(mb, [(x, -.09, z), (x, -.16, z+.01), (x, -.19, z+.045)], .012, .009, C37_WD[2], 7, W_PAINT[1])
    for x, c, L in ((-w/2+.13, '#A8804E', .98), (-w/2+.13+(w-.26)*.5, '#8E5A3C', .92)):                                                                # pettorina, laccio al collo, gonna larga a pieghe
        with put(mb, x, -.125, z-.13): drape(mb, .24, .30, c, 0, 0, .8, .016, x)
        with put(mb, x, -.125, z-.42): drape(mb, .46, L-.30, tuple_hex(c, .94), 0, 0, 1.2, .040, x+2); box(mb, R, (0, -.075, -.005), (.40, .030, .035), tuple_hex(c, .7), 0, bev=.006)
        tube(mb, [(x-.10, -.145, z-.14), (x-.03, -.16, z+.02), (x+.03, -.16, z+.02), (x+.10, -.145, z-.14)], .007, col=tuple_hex(c, .6), n=5, reg=PLASTER, k=3)
    with put(mb, w/2-.13, -.13, z-.02): drape(mb, .17, .46, '#7E94A8', 0, 0, 1., .022, 4)
    [box(mb, R, (x, -.22, .035), (.06, .40, .07), C37_WD[2], 1, bev=.008) for x in (-w/2+.08, 0, w/2-.08)]; [box(mb, R, (0, -.06-.40*(i+.5)/6, .085), (w, .052, .028), C37_PL[i % 4], 0, bev=.006) for i in range(6)]
    [c37_clog(mb, R, x+s_*.055, -.22+.02*s_, .10, a+4*s_, c) for x, a, c in ((-.44, -4, '#C99A5E'), (-.12, 8, '#A8713F')) for s_ in (-1, 1)]; return mb
def c37_clog(mb, R, x, y, z, a, col):
    """Zoccolo di legno: suola con tacco, punta rialzata, bocca scavata."""
    with put(mb, x, y, z, a):
        f = lambda u, v: (lambda t, q: Vector((.045*math.cos(q)*(math.sin(math.pi*min(1, .12+t*.88))**.45), .13-.26*t, .044+.040*math.sin(q)+.045*max(0, t-.70)**1.3+(.016 if t < .5 and math.sin(q) > 0 else 0))))(u, 6.2832*v)
        with tint(mb, col): sheet(mb, f, 9, 10, W_PAINT[1], lambda u, v: .95 if u > .42 else .85, lambda u, v: (.2+.3*u, .1+.8*tri_wave(v)), flip=True)
        soft(mb, (0, .055, .074), (.058, .115, .050), '#5E4028', 2.2, 0, 10, 6); box(mb, R, (0, .085, .010), (.055, .06, .022), tuple_hex(col, .7), 1, bev=.005)
def p_c37_display(R, w=1.95):
    """La vetrina vista da dentro: due gradoni di rovere col panno indaco, libri finiti in piedi e aperti sul leggio, rotoli di carta tinta, quaderni legati. Schiena alla finestra (y = 0)."""
    mb = MB(); d = .46; h = .90; box(mb, R, (0, -d/2, h-.025), (w, d, .05), C37_PL[1], 0, bev=.012); [box(mb, R, (x, -d/2, h/2-.02), (.08, d-.06, h-.05), C37_WD[0], 2, bev=.012) for x in (-w/2+.06, 0, w/2-.06)]; [box(mb, R, (0, -d/2, z), (w-.1, d-.05, .035), C37_PL[2], 0, bev=.008) for z in (.12, .50)]; box(mb, R, (0, -.10, h+.055), (w-.06, .19, .11), C37_WD[1], 0, bev=.010)
    with put(mb, -.42, -.235, h+.113): drape(mb, .62, .11, '#2E3E6E', .20, .0, 2, .010, 1)
    for i, (x, c, H, t) in enumerate(((-.84, '#A8362A', .25, .05), (-.60, '#2E3E6E', .30, .06), (.02, '#5E6A3E', .27, .05), (.70, '#8A5A34', .24, .06), (.88, '#A8362A', .28, .05))):
        with put(mb, x, -.10, h+.112, (12, -8, 6, -14, 10)[i], 9): box(mb, R, (0, 0, H/2), (.19, t, H), c, 2, bev=.010); box(mb, R, (.004, -.001, H/2), (.186, t-.014, H-.016), '#EADFC4', 2, bev=.002); [box(mb, R, (sx*.060, -t/2-.002, z), (.022, .006, .022), '#A9793C', 0, bev=.003) for sx in (-1, 1) for z in (.035, H-.035)]; box(mb, R, (0, -t/2-.002, H/2), (.055, .005, .075), '#D9B45E', 2, bev=.010)
    with put(mb, .37, -.13, h+.150, 0, 62):                                                                                                                 # libro aperto sul leggio
        box(mb, R, (0, 0, -.012), (.36, .24, .016), C37_WD[2], 0, bev=.004); box(mb, R, (0, 0, .004), (.33, .215, .010), '#A8362A', 0, bev=.003)
        for s_ in (-1, 1): [box(mb, R, (s_*.080, 0, .014+.004*k), (.154-.004*k, .20-.004*k, .0036), C37_PAP[k % 3], 1, bev=.001) for k in range(4)]
        [soft(mb, (-.08+.03*math.cos(a), .02+.03*math.sin(a), .0275), (.026, .026, .006), c, 2, 0, 8, 4) for a, c in ((1.2566*k, ('#A8362A', '#2E3E6E')[k % 2]) for k in range(5))]
    for i, c in enumerate(('#C9783E', '#5E8A86', '#A8362A', '#D9B45E', '#6E7AA8')): x = -.80+.085*i; rod(mb, (x, -.29, h+.036), (x+.02, -.40-.02*(i % 2), h+.036), .034, c, n=14, reg=PLASTER); rod(mb, (x+.0195, -.398-.02*(i % 2), h+.036), (x+.0205, -.404-.02*(i % 2), h+.036), .012, '#6E5A48', n=8, reg=PLASTER)
    [c37_ream(mb, R, x, -.34, h, .20, .15, .05, a) for x, a in ((-.16, 4), (.10, -8))]
    for x, z, c, H in ((-.72, .518, None, .16), (-.36, .518, None, .22), (.26, .518, '#5E6A3E', .25), (.60, .518, None, .14), (-.60, .138, None, .28), (-.22, .138, None, .20), (.44, .138, None, .24)): c37_ream(mb, R, x, -.26, z, .30, .26, H, R.uniform(-4, 4))
    return mb
def p_c37_gudgeon(R):
    """Dove l'albero della ruota esce dal muro: lastra di pietra forata, collare d'ottone, zeppe; accanto il tubo di rame dell'acqua coi suoi collari, fino al piede. Asse in z = 0, muro y = 0."""
    mb = MB(); [box(mb, R, (.30*math.cos(a), -.06, .30*math.sin(a)), (.17, .13, .255), C37_ST[i % 5], 2, Matrix.Rotation(-a, 4, 'Y'), .016) for i, a in enumerate(6.2832*(k+.5)/8 for k in range(8))]
    with put(mb, 0, 0, 0, 0, 90): turn(mb, [(.095, .0, .4), (.21, .0, .6), (.21, .070, .9), (.195, .085, 1), (.115, .090, 1.05), (.115, .125, 1), (.092, .130, .9), (.090, .03, .4)], '#54525A', reg=PLASTER, n=22); turn(mb, [(.092, .125, .7), (.106, .128, 1), (.106, .150, 1.05), (.088, .152, .9)], BRASS, reg=PLASTER, n=22)
    [rod(mb, (.165*math.cos(a), -.080, .165*math.sin(a)), (.165*math.cos(a), -.100, .165*math.sin(a)), .015, '#77757C', .010, 7) for a in (1.0472*k+.3 for k in range(6))]; return mb
def p_c37_cams(R, z=1.05):
    """Albero a camme in vista: becchi di bronzo lucidi dove alzano i manici e coda dell'albero fin dentro la bronzina del muro. Asse lungo Y."""
    mb, o = MB(), MB(); tip = [(.250+.046*math.cos(a), .046*math.sin(a)) for a in (math.radians(d) for d in range(-75, 76, 25))]
    for x, g in ((.085, 90), (-.275, 0)):
        for q in (0, 180):
            with put(o, rx=g+q): sh_B_ext(o, [(.115, -.060)]+tip+[(.115, .060)], x-.050, x+.050, '#C9963E', .006)
    sh_B_on(mb, o, 0, -.595, z); rod(mb, (0, -.06, z), (0, .10, z), .072, '#5E3E28', n=16, reg=W_PAINT[2]); return mb
def p_c37_main_pipe(R, drop=1.30):
    """Condotta dell'acqua: bocca di pietra nel muro in alto, tubo di rame con collari e volantino che scende al tubo della macchina. z = 0 e' la bocca, muro y = 0."""
    mb = MB(); [box(mb, R, (x, -.045, z), (a, .10, b), C37_ST[2], 0, bev=.014) for x, z, a, b in ((0, .16, .42, .11), (0, -.16, .42, .11), (-.16, 0, .11, .22), (.16, 0, .11, .22))]
    tube(mb, [(0, .02, 0), (0, -.10, 0), (0, -.155, -.03), (0, -.170, -.10), (0, -.170, -drop+.10), (0, -.155, -drop+.03), (0, -.09, -drop), (0, .02, -drop)], .045, col=COPPER, n=14, reg=PLASTER, k=4)
    [turn(mb, [(.045, z-.022, .6), (.062, z-.020, .9), (.062, z+.020, 1), (.045, z+.022, .8)], BRASS, (0, -.170, 0), PLASTER, 16) for z in (-.16, -drop*.52, -drop+.16)]; rod(mb, (.04, -.17, -drop*.52), (.13, -.17, -drop*.52), .012, BRASS, n=8); ring_rod(mb, (.13, -.17, -drop*.52), .070, .010, '#A8362A', 16, 'x'); [rod(mb, (.13, -.17-.07*math.cos(a), -drop*.52-.07*math.sin(a)), (.13, -.17+.07*math.cos(a), -drop*.52+.07*math.sin(a)), .007, IRONC, n=5) for a in (.3, 1.87)]
    [box(mb, R, (0, -.10, z), (.13, .19, .030), IRONC, 1, bev=.005) for z in (-.36, -drop+.34)]; return mb
def p_c37_burnish_table(R, w=1.75, d=.74, h=.80):
    """Tavolo della rifinitura: lastra di marmo dove il foglio si liscia con la pietra d'agata, pile da lisciare e gia' lisce, ciotola della cera, strisce di feltro. Lungo la parete (y = 0)."""
    mb = MB(); [box(mb, R, (0, -d*(i+.5)/4, h-.03), (w, d/4-.005, .06), C37_PL[i], 0, bev=.010) for i in range(4)]; [box(mb, R, (sx*(w/2-.12), y, h/2-.04), (.10, .10, h-.05), C37_WD[0], 2, bev=.014) for sx in (-1, 1) for y in (-.08, -d+.08)]; [box(mb, R, (sx*(w/2-.12), -d/2, .16), (.07, d-.2, .09), C37_WD[2], 1, bev=.010) for sx in (-1, 1)]; box(mb, R, (0, -d/2, .16), (w-.3, .09, .07), C37_WD[2], 0, bev=.010); box(mb, R, (0, -d+.06, h-.12), (w-.3, .04, .11), C37_WD[1], 0, bev=.010)
    box(mb, R, (0, -d+.29, h+.022), (.66, .46, .044), '#D8D2C8', 0, bev=.012); [box(mb, R, (.02+.004*k, -d+.29, h+.0475+.003*k), (.42, .31, .0028), C37_PAP[k % 3], 0, Matrix.Rotation(.03+.012*k, 4, 'Z'), .001) for k in range(3)]
    c37_ream(mb, R, -.62, -.30, h, .42, .31, .30, 3, False); c37_ream(mb, R, .62, -.34, h, .42, .31, .16, -4, False); box(mb, R, (-.62, -.30, h+.312), (.36, .13, .012), '#8E8A7E', 0, Matrix.Rotation(.2, 4, 'Z'), .003)
    turn(mb, [(0, 0, .6), (.05, 0, .7), (.085, .035, 1), (.090, .050, 1.05), (.078, .048, .7), (.05, .025, .5), (0, .022, .8)], '#7E94A8', (.20, -.13, h), PLASTER, 20); soft(mb, (.20, -.13, h+.030), (.11, .11, .030), '#E6CF94', 2, .1, 12, 6); [c37_ream(mb, R, x, -d/2, .20, .40, .30, t, a) for x, t, a in ((-.40, .22, 4), (.12, .30, -3), (.52, .14, 6))]; return mb
def p_c37_barrow(R, L=1.75, w=.58):
    """Barella a due stanghe: porta i fogli appena pressati, ancora umidi fra i feltri, dal torchio ai fili del soppalco."""
    mb = MB(); h = .34; [seg(mb, R, (-L/2, s_*w/2, h+.03), (L/2, s_*w/2, h+.03), (.055, .055), C37_WD[1], .016) for s_ in (-1, 1)]; [box(mb, R, (-.48+.12*i, 0, h+.065), (.095, w+.04, .024), C37_PL[i % 4], 1, bev=.006) for i in range(9)]
    [box(mb, R, (sx*.42, s_*(w/2-.01), h/2), (.07, .06, h), C37_WD[0], 2, bev=.012) for sx in (-1, 1) for s_ in (-1, 1)]; [box(mb, R, (sx*.42, 0, .14), (.05, w-.06, .05), C37_WD[2], 1, bev=.008) for sx in (-1, 1)]; z = h+.078
    for i in range(9): t = .030 if i % 2 else .018; box(mb, R, (R.uniform(-.015, .015)-.03, R.uniform(-.012, .012), z+t/2), (.74 if i % 2 else .82, .46 if i % 2 else .52, t-.002), C37_PAP[i % 3] if i % 2 else ('#9A8E7C', '#8A8072')[i//2 % 2], 0, Matrix.Rotation(R.uniform(-.03, .03), 4, 'Z'), .005); z += t
    f = lambda u, v: Vector((-.40+.52*u, -.24+.48*v, z+.004+.05*max(0, u-.72)**1.4)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#A8A08E'): sheet(mb, f, 8, 4, PLASTER, 1., lambda u, v: (.2+.4*u, .2+.4*v)); sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .003)), 8, 4, PLASTER, .6, lambda u, v: (.2+.4*u, .2+.4*v), flip=True)
    mb.cls = o; [tube(mb, [(x, -w/2-.03, h+.02), (x, -.27, z-.01), (x, 0, z+.012), (x, .27, z-.01), (x, w/2+.03, h+.02)], .010, col='#B08A54', n=6, reg=PLASTER, k=3) for x in (.24,)]; return mb
def p_c37_drying_frame(R, L=2.3):
    """Stendino a capra: due cavalletti di rovere, tre corde a due altezze, i fogli dell'ultima infornata. Lungo X, al centro."""
    mb = MB(); H = 2.02
    for sx in (-1, 1):
        x = sx*L/2; [seg(mb, R, (x, s_*.40, 0), (x, s_*.035, H), (.075, .055), C37_WD[(s_+sx) % 4], .012) for s_ in (-1, 1)]; [box(mb, R, (x, 0, z), (.05, d_, .06), C37_WD[2], 1, bev=.010) for z, d_ in ((.34, .72), (1.46, .84))]; soft(mb, (x, 0, H-.03), (.12, .14, .10), C37_WD[0], 3, 0, 10, 7, W_PAINT[1]); [rod(mb, (x, s_*.40, 1.40), (x, s_*.40, 1.56), .017, C37_WD[1], n=8, reg=W_PAINT[1]) for s_ in (-1, 1)]
    box(mb, R, (0, 0, .34), (L, .055, .07), C37_WD[1], 0, bev=.012)
    for y, z, n in ((0, H+.02, 5), (-.40, 1.52, 5), (.40, 1.52, 4)): merge(mb, p_sh_sheet_line(R, L, n, .52, .03), -L/2, y, z)
    return mb
def p_c37_tpoles(R):
    """Le croci: aste lunghe con la traversa tonda, per posare i fogli sui fili alti senza salire. Appoggiate al muro in una rastrelliera (muro y = 0)."""
    mb = MB(); box(mb, R, (0, -.09, 1.18), (.62, .10, .06), C37_WD[1], 0, bev=.012); box(mb, R, (0, -.18, .05), (.62, .22, .05), C37_WD[2], 0, bev=.010)
    for i, (x, L, a) in enumerate(((-.20, 2.05, 2), (.02, 2.28, -1.5), (.22, 1.90, 2.5))): p, q = Vector((x, -.18, .07)), Vector((x+L*math.sin(math.radians(a)), -.055, L)); rod(mb, p, q, .015, ('#A8713F', '#B8854E', '#96683C')[i], .013, 9, W_PAINT[1]); rod(mb, q+Vector((-.21, -.01, 0)), q+Vector((.21, -.01, 0)), .021, '#C99A5E', n=10, reg=W_PAINT[1]); [rod(mb, (x+.0, -.145, 1.18+s_*.05), (x+.0, -.150, 1.18+s_*.05), .03, IRONC, n=8) for s_ in (1,)]
    return mb
def p_c37_runner(R, w=.95, L=5.4):
    """Guida rossa e indaco a losanghe, tessuta, coi bordi e la frangia: si stende lungo Y."""
    mb = MB(); nu, nv = 24, round(L/.045); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    def c(u, v):
        x, y = abs(u-.5)*w, v*L; b = w/2-x
        if b < .035: return '#7A2A24'
        if b < .075: return '#C9A05A'
        if b < .165: return '#2E3E6E' if (y % .20) > .06 else '#B8483A'
        k = abs((y % .62)-.31)/.31+x/(w/2-.165); return '#D8B878' if .60 < k < .72 else '#2E3E6E' if k < .30 else '#C2684E' if k < .60 else '#9E342C'
    H = lambda u, v: .012+.004*n3((u*3, v*9, 0), 1.)
    with tint(mb, '#FFFFFF'):
        for i in range(nu):
            for j in range(nv): u0, u1, v0, v1 = i/nu, (i+1)/nu, j/nv, (j+1)/nv; k = hx(c((u0+u1)/2, (v0+v1)/2)); e = R.uniform(.88, 1.04); mb.t = None; mb.add([((u-.5)*w, (v-.5)*L, H(u, v)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [(0, 1, 2, 3)], [uv(PLASTER, .2+.3*u, .2+.3*v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [tuple(q*e for q in k)]*4, smooth=False)
    mb.cls = o; [rod(mb, (x, s_*L/2, .010), (x+R.uniform(-.012, .012), s_*(L/2+.055), .006), .0045, '#D9C49A', n=4, reg=PLASTER) for s_ in (-1, 1) for x in (-w/2+.02+(w-.04)*i/23 for i in range(24))]; return mb
# ---------- oggetti da toccare
def c37_mould(m, Q):
    """Forma da carta: telaio di rovere, fili d'ottone, e cucita nel mezzo la filigrana a penna che restera' in ogni foglio."""
    [box(m, Q, (0, s_*.130, .016), (.40, .028, .032), '#7E5638', 0, bev=.006) for s_ in (-1, 1)]; [box(m, Q, (s_*.186, 0, .016), (.028, .234, .032), '#6E4A30', 1, bev=.006) for s_ in (-1, 1)]; [rod(m, (-.172, -.112+.0118*i, .018), (.172, -.112+.0118*i, .018), .0020, '#A9793C', n=4) for i in range(20)]; [rod(m, (x, -.116, .015), (x, .116, .015), .0032, '#7E5638', n=5) for x in (-.11, -.04, .03, .10)]
    tube(m, [(-.09, -.06, .023), (-.02, -.015, .023), (.05, .030, .023), (.10, .075, .023)], .0040, col=BRASS, n=5, reg=PLASTER, k=3); [tube(m, [(-.05+.035*i, -.035+.0225*i, .023), (-.05+.035*i+s_*.012-.016, -.035+.0225*i+s_*.040, .023), (-.015+.035*i, -.012+.0225*i, .023)], .0028, col=BRASS, n=4, reg=PLASTER, k=3) for i in range(4) for s_ in (-1, 1)]
def c37_samples(m, Q):
    """Campionario aperto a ventaglio: un foglio per ogni tinta di stracci, legati da un nastro."""
    box(m, Q, (0, 0, .006), (.25, .17, .012), '#2E3E6E', 0, bev=.003)
    for i, c in enumerate(('#F0E6CE', '#D9C08A', '#C98A6A', '#93A6B4', '#A8B088', '#C9A0A8', '#EADFC4')):
        with put(m, -.11, -.06, .013+.0022*i, -6+11*i): box(m, Q, (.105, .035, 0), (.21, .11, .0020), c, 0, bev=.0008)
    rod(m, (-.11, -.06, .010), (-.11, -.06, .034), .008, BRASS, n=8); tube(m, [(-.11, -.06, .032), (-.15, -.09, .02), (-.17, -.14, .008)], .004, col='#A8362A', n=5, reg=PLASTER, k=3)
def c37_boat(m, Q):
    """Barchetta piegata da un foglio venuto male, con un'alberatura di stecco e una vela di carta azzurra."""
    P = [(-.13, 0, .062), (-.06, -.045, .004), (.06, -.045, .004), (.13, 0, .062), (.06, .045, .004), (-.06, .045, .004), (0, -.060, .058), (0, .060, .058)]
    with tint(m, '#F0E6CE'):
        for f, k in (((0, 1, 6), .82), ((1, 2, 6), .92), ((2, 3, 6), 1.), ((3, 4, 7), .86), ((4, 5, 7), .78), ((5, 0, 7), .92), ((0, 5, 4, 3, 2, 1), .5)): m.add([P[i] for i in f], [tuple(range(len(f)))], [uv(PLASTER, .3, .3)]*len(f), [k]*len(f), smooth=False); q = [Vector(P[i])*.97+Vector((0, 0, .003)) for i in f][::-1]; m.add(q, [tuple(range(len(f)))], [uv(PLASTER, .3, .3)]*len(f), [k*.8]*len(f), smooth=False)
        V = [(-.055, -.002, .012), (.055, -.002, .012), (0, -.002, .125)]; [m.add([(x, s_*y, z) for x, y, z in V], [(0, 1, 2) if s_ > 0 else (2, 1, 0)], [uv(PLASTER, .3, .3)]*3, [.7, 1., .9], smooth=False) for s_ in (1, -1)]
def c37_agate(m, Q):
    """Brunitoio: pietra d'agata a fasce montata in ghiera d'ottone, manico lucido dalle mani."""
    with put(m, -.09, 0, .020, 0, 0, 90): turn(m, [(0, 0, .7), (.016, .004, .9), (.021, .03, 1), (.017, .08, 1), (.014, .11, .9), (0, .112, .8)], '#8A5230', reg=W_PAINT[1], n=16); turn(m, [(.0145, .105, .8), (.0175, .108, 1), (.0175, .132, 1.05), (.015, .135, .9)], BRASS, reg=PLASTER, n=16); turn(m, [(.0145, .134, .9), (.019, .15, 1), (.018, .175, 1.1), (.010, .192, 1.1), (0, .197, 1)], '#C9805A', reg=PLASTER, n=16); turn(m, [(.0194, .150, 1), (.0196, .156, 1.1), (.0190, .162, 1)], '#F0DCC0', reg=PLASTER, n=16)
def c37_pressed(m, Q):
    """Foglio con foglie e petali affondati nella polpa: la prova di qualcuno, tenuta da parte sotto un sasso."""
    [box(m, Q, (0, 0, .003+.0022*k), (.24-.006*k, .18-.004*k, .0018), C37_PAP[k % 3], 0, Matrix.Rotation(.03*k, 4, 'Z'), .0008) for k in range(3)]
    for x, y, a, c in ((-.05, .02, .5, '#6E8A4A'), (.01, -.03, 1.9, '#8AA45E'), (.05, .03, 2.6, '#6E8A4A'), (.075, -.035, .2, '#C9683E')): leaf_to(m, Q, Vector((x, y, .0092)), Vector((x+.055*math.cos(a), y+.055*math.sin(a), .0100)), (c,))
    [soft(m, (-.005+.016*math.cos(a), .045+.016*math.sin(a), .0085), (.018, .018, .003), '#B8485A', 2, 0, 7, 4) for a in (1.2566*k for k in range(5))]; soft(m, (-.09, -.055, .006), (.050, .038, .026), '#8E8A86', 2.2, .1, 12, 8)
def c37_bird(m, Q):
    """Uccellino di carta piegata, ali aperte."""
    T = [((0, -.10, .055), (-.012, 0, .02), (0, 0, .06)), ((0, -.10, .055), (0, 0, .06), (.012, 0, .02)), ((-.012, 0, .02), (0, .11, .045), (0, 0, .06)), ((.012, 0, .02), (0, 0, .06), (0, .11, .045)), ((0, -.03, .055), (-.12, .015, .095), (0, .045, .055)), ((0, -.03, .055), (0, .045, .055), (.12, .015, .095)), ((-.012, 0, .02), (0, -.10, .055), (0, .11, .045)), ((.012, 0, .02), (0, .11, .045), (0, -.10, .055))]
    for t, c in zip(T, ('#F0E6CE', '#E2D4B4', '#EADFC4', '#F0E6CE', '#C98A6A', '#D89A7A', '#D8C8A4', '#E2D4B4')):
        with tint(m, c): m.add(list(t), [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [1.]*3, smooth=False); m.add([Vector(q)-Vector((0, 0, .0015)) for q in t[::-1]], [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [.75]*3, smooth=False)
    rod(m, (0, 0, 0), (0, 0, .03), .006, '#C99A5E', n=6); turn(m, [(0, 0, .6), (.03, 0, .8), (.03, .008, 1), (0, .009, 1)], '#7E5638', reg=W_PAINT[1], n=14)
def c37_papers(m, Q): c37_ream(m, Q, 0, 0, 0, .26, .19, .055)
def c37_wooden_spool(m, Q): turn(m, [(0, 0, .6), (.030, 0, .8), (.030, .010, 1), (.016, .014, .8), (.016, .062, .8), (.030, .066, 1), (.030, .076, 1), (0, .076, .9)], '#C99A5E', reg=W_PAINT[1], n=18); turn(m, [(.015, .013, .8), (.026, .018, 1), (.027, .038, .9), (.026, .058, 1), (.015, .063, .8)], '#E6D6AE', reg=PLASTER, n=18)
def c37_felts(m, Q): [box(m, Q, (.004*(k % 2), 0, .012+.018*k), (.34-.01*(k % 3), .25, .015), ('#A8A08E', '#968E7E', '#B4AA94')[k % 3], 0, Matrix.Rotation(.03*(k % 3-1), 4, 'Z'), .005) for k in range(5)]
def c37_mug(col): return lambda m, Q: mug(m, 0, 0, 0, col, 1.15)
def c37_props(rm, Q):
    """Posa gli oggetti: (genere, chiave, modello, x, y, z circa, giro, raggio d'appoggio). La quota giusta la trova un raggio: ogni cosa tocca davvero il suo piano."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for g in GROUPS:
        if g != 'Props': k = len(vs); m = rm.g[g]; vs += m.v; fs += [[k+i for i in f] for f in m.f]
    T = BVHTree.FromPolygons(vs, fs)
    def flat(x, y, z, r): Z = [q.z if q else 99. for q in (T.ray_cast(Vector((x+r*k*math.cos(a), y+r*k*math.sin(a), z+.12)), Vector((0, 0, -1)), .30)[0] for k in (0, .5, 1) for a in (.785*i for i in range(8 if k else 1)))]; return (99., z) if 99. in Z else (max(Z)-min(Z), max(Z))
    for kind, key, fn, x, y, z, rz, r in Q:
        best = min(((d if d > .010 else 0)*50+q, x+q*math.cos(a), y+q*math.sin(a), d, t) for q in (0, .03, .06, .10, .14, .19, .25) for a in (.5236*i for i in range(12 if q else 1)) for d, t in (flat(x+q*math.cos(a), y+q*math.sin(a), z, r),))
        if best[3] > .010: print('ATTENZIONE oggetto senza un piano libero', key, [round(q, 3) for q in best])
        prop(rm.g['Base'], kind, 'c37_'+key, fn, best[1], best[2], best[4]+.001, rz)
# ---------- sala a terra
C37_SHAFT = (-2.0, 5.5)                                                                              # dove la macchina tocca il muro di fondo
def paper_shop(R):
    """Bottega dei cartai: a sinistra la pietra bagnata (stracci, magli, tini, telai, torchio), a destra l'assito asciutto (banco del rilegatore, bancone, stufa); in fondo a destra la scala che porta i fogli a stendere."""
    rm = Room('paper_shop'); X, Y, h, K = 4.2, 5.5, 4.10, -.25; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); bx = C37_SHAFT[0]
    fl_slabs(b, R, rect_poly(-X, K, -Y, Y), .56, ('#8E8680', '#7E787A', '#9C928A', '#847C7C', '#968A80'), .30, .014); under(b, rect_poly(-X, K, -Y, Y), '#4A423E', -.04); fl_planks(b, R, rect_poly(K, X, -Y, Y), .24, C37_PL, 'y'); rim(rm, R, B, None, '#8E867E')
    box(b, R, (K, 0, .004), (.17, 2*Y, .055), C37_WD[2], 1, bev=.016); [box(b, R, (K, -Y+.7+1.65*i, .0325), (.19, .05, .006), IRONC, 1, bev=.002) for i in range(7)]                          # soglia fra bagnato e asciutto
    # muri: conci, aperture vere
    big, side, side2 = (bx+X, 1.72, 2.30, 1.95, True), (Y+2.88, 1.42, 1.30, 1.55, False), (Y+1.08, 1.42, .90, 1.55, False); door, shop, serv = (X+1.9, 0, 2.0, 2.70, False), (X-1.45, .95, 1.9, 1.60, False), (X-3.2, 0, 1.0, 2.40, False)
    for g, H, wet in (('WallBack', [big], ((1.0, 4.4),)), ('WallLeft', [side2, side], ((3.4, 9.6),)), ('WallRight', [], ()), ('WallFront', [door, shop, serv], ())):
        x, y, rz, W = F[g]; m = rm.g[g]
        with put(m, x, y, 0, rz):
            c37_wall(m, R, W, h, H, wear=wet)
            if g == 'WallBack': c37_window(m, R, big, 8)
            if g == 'WallLeft': c37_window(m, R, side, 5); c37_window(m, R, side2, 3)
            if g == 'WallFront':
                c37_window(m, R, shop, 6); c37_reveal(m, R, door, .30); door_in(m, R, serv[0], 1.0, 2.30, C37_WD[1], False, C37_WD[0]); d0 = door[0]
                for s_ in (-1, 1): box(m, R, (d0+s_*1.09, -.04, 1.36), (.20, .20, 2.72), C37_WD[0], 2, bev=.022)
                box(m, R, (d0, -.05, 2.83), (2.75, .24, .26), C37_WD[0], 0, bev=.030); box(m, R, (d0, .15, -.005), (2.0, .34, .05), '#B0A496', 0, bev=.014)                      # architrave e soglia consumata
                with put(m, d0, 0, 0):                                                                                                       # cortile: selciato, muretto, cielo
                    fl = MB(); fl_slabs(fl, R, rect_poly(-1.7, 1.7, .32, 1.15), .30, ('#8E8680', '#7A7478', '#9A9088'), .30, .012); merge(m, fl, 0, 0, -.012); box(m, R, (0, .74, -.065), (3.4, .88, .05), '#4A423E', 0); [box(m, R, (-1.55+.44*i, 1.16, z), (.43, .16, .24), C37_ST[(i+j) % 6], 0, bev=.020) for j, z in enumerate((.12, .37)) for i in range(8)]; box(m, R, (0, 1.14, .54), (3.6, .26, .08), '#B8AA98', 0, bev=.016)
                    with put(m, 0, 1.30, .30): view(m, 3.6, 3.2, .62)
    for s_, hx_ in ((-1, 91), (1, 89)): rm.put(c37_leaf(R), -1.9+s_*1.02, -Y+.10, hx_+s_*7, .02, 'Base')
    # solaio: travi maestre su ritti, travetti, tavole; aperto sopra la seconda rampa
    mc = rm.g['Ceiling']; w0, w1, w2, w3 = C37_WELL; YB = (-3.45, -.75, 1.90)
    for i in range(round(2*Y/.25)):
        y0, y1 = -Y+i*.25, -Y+(i+1)*.25; x1 = w0 if y1 > w2+.02 and y0 < w3-.02 else X; c37_board(mc, R, -X, x1, y0+.004, y1-.004, h+.04, C37_PL[(i*3) % 4])
    with tint(mc, '#2E221A'): quad(mc, [(-X, Y, h+.10), (w0, Y, h+.10), (w0, -Y, h+.10), (-X, -Y, h+.10)], PLASTER, .5); quad(mc, [(w0, w2, h+.10), (X, w2, h+.10), (X, -Y, h+.10), (w0, -Y, h+.10)], PLASTER, .5); quad(mc, [(w0, Y, h+.10), (X, Y, h+.10), (X, w3, h+.10), (w0, w3, h+.10)], PLASTER, .5)
    for i in range(13):
        x = -X+.18+i*(2*X-.36)/12
        for a, c in zip((-Y, *YB), (*YB, Y)):
            if x > w0-.05 and a == YB[2]: continue
            box(mc, R, (x, (a+c)/2, h-.045), (.115, c-a, .17), C37_WD[i % 4], 1, bev=.014)
    for y in YB: box(mc, R, (0, y, h-.23), (2*X, .25, .30), C37_WD[0], 0, bev=.034)
    box(mc, R, (w0-.02, (YB[2]+Y)/2, h-.07), (.14, Y-YB[2], .26), C37_WD[0], 1, bev=.018); box(mc, R, ((w0+X)/2, w3+.03, h-.02), (X-w0, .12, .22), C37_WD[1], 0, bev=.014)
    z1 = h+1.35                                                                                       # il vano sale oltre il solaio: tavole, una falda e i primi fogli del soppalco
    for (p, q) in (((w0, w2), (w0, w3)), ((w0, w3), (X, w3)), ((X, w3), (X, w2)), ((X, w2), (w0, w2))):
        for j in range(5): z = h+.08+(z1-h)*(j+.5)/5; L = math.dist(p, q); box(mc, R, ((p[0]+q[0])/2, (p[1]+q[1])/2, z), (L, .03, (z1-h)/5-.004), C37_PL[(j+int(L*3)) % 4], 0, Matrix.Rotation(math.atan2(q[1]-p[1], q[0]-p[0]), 4, 'Z'), .005)
    box(mc, R, ((w0+X)/2, (w2+w3)/2, z1+.09), (X-w0+.1, w3-w2+.1, .05), C37_WD[2], 1, bev=.005); [rm.put(p_sh_sheet_line(R, .98, 3, .50, .04), w0+.06, y, 0, h+1.22, 'Ceiling', False) for y in (3.0, 3.5, 4.0)]
    ms = {-1: rm.g['WallLeft'], 1: rm.g['WallRight']}
    for y in YB:
        for s_ in (-1, 1):
            if y == YB[2] and s_ > 0: continue
            box(ms[s_], R, (s_*(X-.11), y, 3.30), (.22, .22, .84), C37_WD[0], 2, bev=.022); box(ms[s_], R, (s_*(X-.13), y, 2.84), (.26, .30, .15), '#B8AA98', 0, bev=.024); curve_seg(ms[s_], R, (s_*(X-.22), y, 2.98), (s_*(X-.30), y, 3.50), (s_*(X-1.0), y, 3.69), (.14, .15), C37_WD[1], 7)
    for g in ('WallBack', 'WallFront'): m = rm.g[g]; y = Y-.09 if g == 'WallBack' else -Y+.09; box(m, R, (0, y, h-.14), (2*X, .18, .24), C37_WD[0], 0, bev=.024); [box(m, R, (x, y, h/2-.1), (.22, .20, h-.2), C37_WD[0], 2, bev=.022) for x in ((-X+.12, .50) if g == 'WallBack' else (-X+.12, X-.12))]
    # scala
    rm.put(p_c37_stairs(R, h), 0, 0, 0, 0, 'Base', False); rm.info['ramp'] = [[.75, 4.95, 0], [3.10, 4.95, 2.05], .92]; rm.info['stair'] = [[3.65, 4.42, 2.05], [3.65, 2.26, h], .92]; rm.box((3.10, 4.45, 0), (X, Y, 2.05)); [rm.box((x0, 4.46, 0), (x1, Y, z)) for x0, x1, z in ((1.5, 2.0, .60), (2.0, 2.5, 1.05), (2.5, 3.1, 1.45))]
    # bagnato: stracci, magli, tini, telai, torchio
    rm.put(c37_lite(p_sh_beater, R), bx, Y-.10, 0); on_wall(rm, F, 'WallBack', p_c37_gudgeon(R), bx-.50+X, 1.05, 0, False); rm.put(p_c37_cams(R), bx+.30, Y-.10, 0, solid=False); on_wall(rm, F, 'WallBack', p_c37_gudgeon(R), bx+.30+X, 1.05, 0, False); on_wall(rm, F, 'WallBack', p_c37_main_pipe(R, 1.30), bx+1.55+X, 2.60, 0, False)
    with put(b, bx, Y-.10, 0): tube(b, [(1.55, -.07, 1.30), (1.55, -.17, 1.22), (1.44, -.17, 1.10), (1.20, -.12, 1.06), (.87, -.09, 1.06)], .036, col=COPPER, n=12, reg=PLASTER, k=4)
    on_wall(rm, F, 'WallLeft', p_c37_rag_table(R), Y+4.55, out=.10); rm.put(c37_lite(p_sh_scrap_basket, R, .30), -3.42, 3.62, 40, solid=.8)
    for y, pd, dr in ((2.62, (205, 318), None), (1.22, (150, 262, 20), ((-1.32, .012, .034), (-1.9, .47, .020), (-.5, .60, .017)))): rm.put(c37_lite(p_sh_pulp_vat, R, 1., pd, *([dr] if dr else [])), -X+.82, y, 78, solid=.9)
    rm.put(c37_lite(p_sh_vat_drain, R, 2.75), -X+1.62, 1.92, 90, .006, solid=False)
    on_wall(rm, F, 'WallLeft', c37_lite(p_sh_mould_rack, R), Y-.02, out=.50); on_wall(rm, F, 'WallLeft', c37_lite(p_sh_screw_press, R), Y-2.05, out=.60); on_wall(rm, F, 'WallLeft', c37_lite(p_sh_wall_tools, R, 1.10), Y-.12, 3.30, .05, False)
    rm.put(p_c37_barrow(R), -1.02, 2.55, 84); on_wall(rm, F, 'WallRight', c37_lite(p_sh_canal_map, R, 1.02, .76), Y+.62, 2.0, .06, False); rm.put(p_mat(R, 1.55, .85, '#A8874E', '#7E6238'), -1.9, -4.35, 0, .012, solid=False)
    on_wall(rm, F, 'WallLeft', p_c37_aprons(R), Y-4.10, 0, .05); m = MB(); merge(m, c37_lite(p_sh_paper_bale, R, .72, .50, .42, '#B8A88C'), 0, 0, 0, 4); merge(m, c37_lite(p_sh_paper_bale, R, .60, .42, .34, '#93A0A8'), .02, .02, .43, -8); rm.put(m, -3.62, -5.12, 0)
    rm.put(c37_lite(p_sh_water_barrel, R, .33, .80), -.62, Y-.52, 200, solid=.9)
    [rm.put(p_sh_sheet_line(R, L, n), -X+.12, y, a, z, 'Ceiling', False) for L, n, y, a, z in ((3.1, 8, -.42, 0, 3.50), (3.1, 8, .28, 0, 3.42))]
    # asciutto: banco, bancone, vetrina, stufa e panca sotto la scala
    rm.put(p_c37_runner(R, .92, 5.6), .42, -1.35, 0, .003, solid=False); rm.put(c37_lite(p_sh_binder_bench, R), 1.72, -1.75, 90); m = c37_lite(p_sh_brass_lamp, R); rm.put(m, 1.98, -.42, 60, .86, solid=False); [rm.put(p_stool(R, .19, .47, c), x, y, a) for x, y, a, c in ((2.62, -1.25, 20, '#8A5A36'), (2.60, -2.45, 70, '#7E5232'), (.90, -2.75, 10, '#8A5A36'))]
    on_wall(rm, F, 'WallRight', c37_lite(p_sh_ink_counter, R), Y+2.62, out=.05); on_wall(rm, F, 'WallRight', c37_lite(p_sh_ink_shelves, R), Y+2.42, 2.72, .05, False); on_wall(rm, F, 'WallRight', c37_lite(p_sh_hide_rack, R, 1.05), Y-2.95, 2.42, .05, False); on_wall(rm, F, 'WallRight', c37_lite(p_sh_iron_chest, R), Y+.60, out=.32)
    on_wall(rm, F, 'WallFront', p_c37_display(R), X-1.45, out=.06); on_wall(rm, F, 'WallFront', c37_lite(p_sh_feather_banner, R, .5, 1.3), X+.22, 3.02, .06, False); on_wall(rm, F, 'WallRight', c37_lite(p_sh_feather_banner, R, .46, 1.15, 'flame', 'point'), Y+4.35, 3.10, .06, False)
    on_wall(rm, F, 'WallRight', c37_lite(p_sh_tile_stove, R, 4.2), Y-.55, out=.04); on_wall(rm, F, 'WallRight', c37_lite(p_sh_padded_bench, R, 2.3), Y-3.12, out=.05); rm.put(c37_lite(p_sh_cat_basket, R), 2.62, 2.22, 30, solid=.8)
    rm.put(c37_lite(p_sh_ivy, R, 3.4), -X+.05, 4.0-.32, 90, 0, 'WallLeft', False); [rm.put(p_sh_scrap_floor(R, w_, d_, n), x, y, a, .006, solid=False) for x, y, a, w_, d_, n in ((-2.9, -.75, 80, 1.2, .9, 4), (2.75, -3.75, 20, 1.0, .7, 3))]
    # luci: fiamma o finestra, mai nel vuoto
    L = rm.light; L('omni', (2.72, .55, .70), '#FF8A3A', .95, 4.4, True)
    for x, y, d, e in ((.30, -2.60, .62, 1.45), (-1.70, 1.05, .55, 1.35), (1.55, 1.55, .60, 1.1)): rm.put(c37_lite(p_sh_pendant_lamp, R, d), x, y, 0, h-.12, 'Ceiling', False); L('omni', (x, y, h-.12-d-.34), C37_GOLD, e, 5.4)
    for g, t, z, e in (('WallRight', Y+4.72, 2.42, .95), ('WallLeft', Y-3.02, 2.50, .95), ('WallBack', X-.02, 2.75, 1.05)):
        on_wall(rm, F, g, c37_lite(p_sh_iron_lantern, R), t, z, .05, False); x, y, rz, _ = F[g]; a = math.radians(rz); L('omni', (x+math.cos(a)*t+math.sin(a)*.50, y+math.sin(a)*t-math.cos(a)*.50, z-.24), C37_GOLD, e, 4.2)
    L('omni', (1.98, -.42, 1.22), C37_GOLD, .60, 2.4)
    # cose da toccare
    c37_props(rm, C37_SHOP_THINGS); rm.within = 0; rm.ampia = True
    rm.exits += [dict(to='outside', at=[-1.9, 0, Y-.14]), dict(to='paper_loft', at=[3.65, h, -2.30])]; rm.info.update(size=[2*X, 2*Y, h], spawn=[-1.9, .05, Y-.95], cam='corner', sky=2.2); return rm
# ognuno dove l'ha lasciato chi lo usava
C37_SHOP_THINGS = [('papers', 'ream', c37_papers, 1.42, -3.02, .87, 12, .10), ('spool', 'thread', c37_wooden_spool, 2.12, -2.02, .87, 0, .03), ('book', 'samples', c37_samples, 3.66, -3.86, .925, -80, .13), ('toy', 'paper_boat', c37_boat, .62, -5.12, .91, 30, .06), ('instrument', 'mould', c37_mould, -3.60, -1.20, .80, 88, .14),
    ('folded', 'felts', c37_felts, -3.62, -5.12, .78, 80, .12), ('mallet', 'beech', lambda m, Q: mallet(m, Q, 0, 0, 0, 0), 2.02, -2.86, .87, 70, .06), ('tankard', 'mug_blue', c37_mug('#5E7690'), 1.38, -.36, .87, 40, .04), ('tankard', 'mug_red', c37_mug('#A8584A'), 3.44, .22, 1.02, 200, .04)]
# ---------- soppalco
def paper_loft(R):
    """Soppalco stenditoio: file di fogli sotto le capriate, finestre a lamelle per l'aria, stufa di ghisa, porta di carico col paranco, tavolo della lisciatura."""
    rm = Room('paper_loft'); rm.cool = True; X, Y, h, zr = 4.2, 4.25, 2.50, 5.40; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); w0, w1 = C37_WELL[:2]; w2, w3 = C37_WELL[2]-1.25, C37_WELL[3]-1.25
    for f in (rect_poly(-X, w0, -Y, Y), rect_poly(w0, X, -Y, w2), rect_poly(w0, X, w3, Y)): fl_planks(b, R, f, .25, ('#8A6040', '#7E5638', '#96683F', '#84583A'), 'y')
    c37_open_rim(rm, R, B, w0, w2, w3); vent = (X, 2.80, 1.10, 1.45, True); lv = (-2.75, 0., 2.72)
    for g, H, tp in (('WallBack', [(X, 1.12, 1.16, 1.36, False)], zr), ('WallLeft', [(Y+y, .82, 1.2, 1.35, False) for y in lv], None), ('WallRight', [], None), ('WallFront', [vent], zr)):
        x, y, rz, W = F[g]; m = rm.g[g]
        with put(m, x, y, 0, rz):
            c37_wall(m, R, W, h, H, tp)
            if g == 'WallFront': c37_window(m, R, vent, 4)
            if tp: [seg(m, R, (X+s_*X*.985, -.07, h+.04), (X+s_*.02, -.07, zr-.14), (.17, .19), C37_WD[0], .02) for s_ in (-1, 1)]; box(m, R, (X, -.06, h+.0), (W, .17, .20), C37_WD[1], 0, bev=.022)
            else: box(m, R, (W/2, -.07, h-.06), (W, .20, .20), C37_WD[0], 0, bev=.022)
            for t in ((.12, W-.12) if tp else (.12, Y-1.36, Y+1.36, W-.12)): box(m, R, (t, -.06, h/2), (.20, .17, h), C37_WD[0], 2, bev=.020)
    c37_roof(rm, R, X, Y, h, zr)
    for y in lv: on_wall(rm, F, 'WallLeft', c37_lite(p_sh_louvre_window, R, 1.3, 1.5), Y+y, .75, .04, False)
    # sbocco della scala
    m = MB(); L_ = w3-w2
    with put(m, (w0+w1)/2, w2, 0, 90):
        for i in range(11): z = -.186*(i+1); box(m, R, (.196*(i+.5), 0, z+.0), (.225, w1-w0-.05, .044), C37_PL[i % 4], 1, bev=.010); box(m, R, (.196*i+.01, 0, z+.09), (.022, w1-w0-.05, .15), C37_WD[2], 1, bev=.003)
    for p, q in (((w0, w2), (w0, w3)), ((w0, w3), (w1, w3)), ((w1, w3), (w1, w2)), ((w1, w2), (w0, w2))):
        L = math.dist(p, q); [box(m, R, ((p[0]+q[0])/2, (p[1]+q[1])/2, -.03-.21*(j+.5)), (L, .035, .205), C37_WD[j % 4], 0, Matrix.Rotation(math.atan2(q[1]-p[1], q[0]-p[0]), 4, 'Z'), .006) for j in range(10)]
    box(m, R, ((w0+w1)/2, (w2+w3)/2, -2.14), (w1-w0, L_, .05), C37_PL[0], 0, bev=.005); rm.put(m, 0, 0, 0, 0, 'Base', False); m = MB(); e = w0-.03
    c37_newel(m, R, e, w2+.02, 0); c37_newel(m, R, e, w3+.04, 0); c37_newel(m, R, X-.09, w3+.04, 0)
    for p, q in (((e, w2+.02), (e, w3+.04)), ((e, w3+.04), (X-.09, w3+.04))): p, q = Vector((*p, 0)), Vector((*q, 0)); n = round((q-p).length/.17); [seg(m, R, p+Vector((0, 0, z)), q+Vector((0, 0, z)), s, C37_WD[1], .012) for z, s in ((.94, (.085, .065)), (.07, (.07, .06)))]; [c37_baluster(m, *p.lerp(q, (i+.5)/n).xy, .10, .81) for i in range(n)]
    rm.put(m, 0, 0, 0, 0, 'Base', False); rm.box((w0-.09, w2+.02, 0), (X, w3+.1, 1.))
    # fogli: cinque campate di fili, ognuna segue la sua falda; niente sopra la stufa
    for s_, y in ((-1, -2.75), (-1, 0.), (-1, 2.72), (1, -2.85), (1, 2.72)): m = p_sh_sheet_canopy(R, 2.45, 2.4, 6, .55, 1.15); m.hung = False; rm.put(m, s_*2.06, y, 90*s_, 3.98, 'Ceiling', False)
    [rm.put(p_c37_drying_frame(R), x, y, a, solid=.72) for x, y, a in ((-2.30, -2.25, 90), (-2.30, .62, 90), (1.72, -2.70, 90))]
    # carico: porta nel timpano, paranco al colmo, balle in partenza
    on_wall(rm, F, 'WallBack', c37_lite(p_sh_hoist_door, R), X, 1.12, .04, True); m = MB(); box(m, R, (0, 0, .11), (2.05, .17, .20), C37_WD[0], 0, bev=.022); merge(m, c37_lite(p_sh_hoist, R, 2.55), 0, 0, 0); rm.put(m, 0, 2.98, 0, 4.50, 'Ceiling', False)
    on_wall(rm, F, 'WallBack', c37_lite(p_sh_bale_stack, R), X+2.10, out=.10); on_wall(rm, F, 'WallBack', p_c37_burnish_table(R), X-2.75, out=.12); rm.put(p_stool(R, .19, .47, '#8A5A36'), -2.55, 2.72, 25)
    # stufa e canne: quella di sotto sale e scalda anche qui
    on_wall(rm, F, 'WallRight', c37_lite(p_sh_iron_stove, R, 3.6), Y+1.45, out=.10); rm.put(c37_flue(R, 3.6), *C37_FLUE, 0, 0, 'Base', False); rm.box((C37_FLUE[0]-.10, C37_FLUE[1]-.10, 0), (X, C37_FLUE[1]+.10, 2.2)); on_wall(rm, F, 'WallRight', c37_lite(p_sh_iron_chest, R), Y+3.55, out=.32); on_wall(rm, F, 'WallRight', p_c37_tpoles(R), Y+2.62, 0, .05)
    rm.put(c37_lite(p_sh_plaid_stool, R), 2.72, -2.05, 200); on_wall(rm, F, 'WallFront', c37_lite(p_sh_feather_banner, R, .5, 1.3), X, 2.62, .10, False)
    rm.put(p_c37_drying_frame(R, 1.9), .05, .0, 0, solid=.72); m = MB(); merge(m, c37_lite(p_sh_paper_bale, R), -.32, -.30, 0, 6); merge(m, c37_lite(p_sh_paper_bale, R, .62, .44, .34), .40, -.30, 0, -5); merge(m, c37_lite(p_sh_paper_bale, R, .60, .44, .32), .02, -.30, .43, 3); on_wall(rm, F, 'WallFront', m, X+2.75, out=.10)
    rm.put(c37_lite(p_sh_scrap_basket, R, .30), -3.72, -1.35, 0, solid=.8); [rm.put(p_sh_scrap_floor(R, w_, d_, n), x, y, a, .006, solid=False) for x, y, a, w_, d_, n in ((-1.35, 2.35, 20, 1.3, .9, 9),)]
    L = rm.light; L('omni', (3.05, -1.45, .62), '#FF8A3A', 1.55, 4.8, True); [L('omni', p_, '#D6E4F2', 3.0, 5.4) for p_ in ((-3.72, 1.36, 2.05), (-3.72, -1.36, 2.05))]          # giorno che entra dalle lamelle: rischiara il rovescio dei fogli
    for x, y, z, d, e in ((0, -1.36, 3.05, .30, 1.6), (0, 1.36, 3.05, .30, 1.5)): rm.put(p_sh_pendant_lamp(R, d), x, y, 0, h+.02, 'Ceiling', False); L('omni', (x, y, h+.02-d-.30), C37_GOLD, e, 5.2)
    for g, t, z in (('WallBack', X-1.45, 2.02), ('WallFront', X-2.10, 2.02), ('WallRight', Y-3.75, 2.05)):
        on_wall(rm, F, g, c37_lite(p_sh_iron_lantern, R), t, z, .06, False); x, y, rz, _ = F[g]; a = math.radians(rz); L('omni', (x+math.cos(a)*t+math.sin(a)*.50, y+math.sin(a)*t-math.cos(a)*.50, z-.24), C37_GOLD, .95, 4.0)
    c37_props(rm, C37_LOFT_THINGS); rm.within = 0; rm.ampia = True
    rm.exits += [dict(to='paper_shop', at=[(w0+w1)/2, 0, -(w2-.12)])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[(w0+w1)/2-.10, .05, -(w2-.62)], cam='corner', sky=2.4); return rm
C37_FLUE = (3.90, -.64)                                                                               # canna della stufa di sotto, riportata al soppalco
def c37_open_rim(rm, R, B, w0, w2, w3):
    """Bordo di pietra come nelle altre stanze, ma il fondo scuro lascia libero il vano della scala."""
    G = globals(); u = G['under']; G['under'] = lambda *a, **k: None
    try: rim(rm, R, B, None, '#8E867E')
    finally: G['under'] = u
    X, Y = B[2]; [u(rm.g['Base'], q, '#3A2E26', -.045) for q in (rect_poly(-X-.1, w0, -Y-.1, Y+.1), rect_poly(w0, X+.1, -Y-.1, w2), rect_poly(w0, X+.1, w3, Y+.1))]
def c37_flue(R, H):
    """Canna della stufa di maiolica di sotto: buca il tavolato dentro una flangia di ferro avvitata, collare a cono, anelli, due staffe al muro. Origine al centro della canna."""
    mb = MB(); q = .23; [box(mb, R, (x, y, .012), (a, b, .034), C37_WD[2], 0 if a > b else 1, bev=.008) for x, y, a, b in ((0, -q, 2*q+.07, .07), (0, q, 2*q+.07, .07), (-q, 0, .07, 2*q-.07), (q, 0, .07, 2*q-.07))]; box(mb, R, (0, 0, .006), (2*q-.07, 2*q-.07, .024), '#3E3A3C', 0, bev=.004)
    turn(mb, [(.185, .016, .6), (.187, .032, 1), (.135, .038, .9), (.128, .060, 1), (.104, .150, 1), (.086, .185, .9), (.082, .186, .7), (.082, H, 1)], '#54525A', reg=PLASTER, n=24); [soft(mb, (.160*math.cos(a), .160*math.sin(a), .028), (.030, .030, .018), '#77757C', 2, 0, 7, 4) for a in (1.0472*k+.5 for k in range(6))]
    [turn(mb, [(.082, z-.02, .6), (.097, z-.016, .9), (.097, z+.016, 1), (.082, z+.02, .8)], '#5E5854', reg=PLASTER, n=22) for z in (.9, 1.9, 2.9)]; [box(mb, R, (.19, 0, z), (.24, .05, .035), IRONC, 0, bev=.006) for z in (.9, 1.9)]; return mb
def c37_roof(rm, R, X, Y, h, zr):
    """Tetto a due falde col colmo lungo Y: tavolato, arcarecci, puntoni e quattro capriate con catena, monaco e saette curve."""
    mc = rm.g['Ceiling']; an = math.atan2(zr-h, X); S = math.hypot(X, zr-h); n = 14
    for s_ in (-1, 1):
        T = lambda q, off=0.: Vector((s_*(X*(1-q)+off*math.sin(an)), 0, lerp(h, zr, q)+off*math.cos(an))); rot = Matrix.Rotation(s_*an, 4, 'Y')
        for i in range(n+1): p = T((i-.5)/n, .13); box(mc, R, (p.x, 0, p.z), (S/n-.005, 2*Y+.1, .035), C37_PL[(i*3+(s_ > 0)) % 4], 1, rot, .006)
        a, c = T(-.08, .17), T(1.02, .17)
        with tint(mc, '#241A14'): P = [(a.x, -Y-.1, a.z), (a.x, Y+.1, a.z), (c.x, Y+.1, c.z), (c.x, -Y-.1, c.z)]; quad(mc, P if s_ > 0 else P[::-1], PLASTER, .5)
        for q in (.34, .68): p = T(q, .035); box(mc, R, (p.x, 0, p.z), (.13, 2*Y, .13), C37_WD[1], 1, rot, .018)
        for y in (-3.55, -2.72, -1.95, -.68, 0., .68, 1.95, 2.72, 3.55): seg(mc, R, T(.0, .055)+Vector((0, y, 0)), T(1., .055)+Vector((0, y, 0)), (.10, .11), C37_WD[3], .012)
        for y in (-Y+.13, -1.36, 1.36, Y-.13):
            if abs(y) > 3: continue
            seg(mc, R, T(0, -.04)+Vector((0, y, 0)), T(.99, -.04)+Vector((0, y, 0)), (.18, .19), C37_WD[0], .022); curve_seg(mc, R, (s_*X*.60, y, h+.12), (s_*X*.52, y, h+.55), tuple(T(.50, -.10)+Vector((0, y, 0))), (.13, .14), C37_WD[1], 6); curve_seg(mc, R, (s_*.05, y, h+1.15), (s_*.16, y, h+1.65), tuple(T(.74, -.10)+Vector((0, y, 0))), (.12, .12), C37_WD[1], 6)
            curve_seg(rm.g['WallLeft' if s_ < 0 else 'WallRight'], R, (s_*(X-.12), y, h-.75), (s_*(X-.20), y, h-.18), (s_*(X-.85), y, h-.04), (.13, .14), C37_WD[1], 6)
    for y in (-1.36, 1.36): box(mc, R, (0, y, h+.06), (2*X, .20, .23), C37_WD[0], 0, bev=.028); box(mc, R, (0, y, (h+zr)/2), (.18, .18, zr-h-.1), C37_WD[0], 2, bev=.022); box(mc, R, (0, y-.10, h+.10), (.10, .014, .34), IRONC, 2, bev=.004); box(mc, R, (0, y+.10, h+.10), (.10, .014, .34), IRONC, 2, bev=.004)
    box(mc, R, (0, 0, zr-.03), (.18, 2*Y, .24), C37_WD[0], 1, bev=.026)
C37_LOFT_THINGS = [('keepsake', 'agate', c37_agate, -2.50, 3.62, .85, 25, .05), ('papers', 'smooth', c37_papers, -2.02, 3.50, .81, 4, .10), ('picture', 'pressed', c37_pressed, -2.13, 3.79, .97, 8, .13), ('toy', 'paper_bird', c37_bird, -4.03, .30, .86, 60, .03), ('tankard', 'mug_green', c37_mug('#6E8A5E'), -2.02, 4.02, .82, 10, .04),
    ('coil', 'hoist', lambda m, Q: coil(m, Q, 0, 0, 0), 1.05, 3.35, .0, 0, .10), ('folded', 'felts', c37_felts, -2.77, -3.85, .78, 4, .12)]
ROOMS.update(paper_shop=paper_shop, paper_loft=paper_loft)
