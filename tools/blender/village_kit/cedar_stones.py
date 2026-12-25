import bmesh
from mathutils.bvhtree import BVHTree
# ---------- Cedar Deep: rocce, rovine e sentieri (tavole concept 100, 104 e 105 del cedar del 23/12).
# Roccia = poliedri convessi tagliati a piani (facce vive, spigoli smussati e schiariti, texture di pietra per faccia),
# muschio = calotte irregolari sulle facce che guardano in su, radici e legno di cedro rosso. Fronte -Y, origine a terra.
# Ogni elemento prende un seme proprio da R: i tre LOD hanno la stessa sagoma.
ST_ROCK = ('#747A6E', '#7E8276', '#6A7268', '#848678', '#727468')
ST_SHADE, ST_WOOD, ST_RED, ST_DARK, ST_PALE = '#5A5878', '#8A4A30', '#733522', '#5C3828', '#D89A5E'
ST_MOSS = ('#253B15', '#4A661A', '#93982C'); ST_LICHEN = ('#8C9C84', '#B7C4A4', '#D6DDBA')
ST_EDGE = ('#A6A896', '#B8B29C', '#8E9284')
ST_CFG = {'crag': False, 'dens': 10., 'hi': True}                                                  # scelti da st_piece per ogni elemento
def st_sub(R): return random.Random(R.randrange(1 << 30))
def st_clip(faces, n, d):
    """Taglia un poliedro convesso (lista di poligoni) col piano n.p <= d e richiude il buco."""
    out, cut = [], []
    for f in faces:
        g = []
        for i, a in enumerate(f):
            b = f[(i+1) % len(f)]; da, db = n.dot(a)-d, n.dot(b)-d
            if da <= 0: g.append(a)
            if (da < 0) != (db < 0) and abs(da-db) > 1e-9: p = a.lerp(b, da/(da-db)); g.append(p); cut.append(p)
        h = []
        for p in g:
            if not h or (p-h[-1]).length > 1e-4: h.append(p)
        if len(h) > 2 and (h[0]-h[-1]).length < 1e-4: h.pop()
        if len(h) > 2: out.append(h)
    U = []
    for p in cut:
        if all((p-q).length > 1e-4 for q in U): U.append(p)
    if len(U) > 2:
        c = sum(U, Vector())/len(U); x = (U[0]-c).normalized(); y = n.cross(x); U.sort(key=lambda p: math.atan2((p-c).dot(y), (p-c).dot(x))); out.append(U)
    return out
ST_QUADS = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
def st_hex(x, y, z):
    """Gli otto vertici di una scatola centrata in (0,0) con la base a z = 0."""
    return [Vector((sx*x/2, sy*y/2, h)) for h in (0, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def st_poly(R, corners, cuts=8, depth=(.06, .22), keep_base=True):
    faces = [[Vector(corners[i]) for i in q] for q in ST_QUADS]; V = [Vector(p) for p in corners]; c = sum(V, Vector())/8
    ext = Vector([max(.05, max(p[k] for p in V)-min(p[k] for p in V))/2 for k in range(3)]); k = 0; tries = 0
    while k < cuts and tries < cuts*4:
        tries += 1
        d = Vector((R.choice((-1, 1))*R.uniform(.2, 1), R.choice((-1, 1))*R.uniform(.2, 1), R.uniform(-.25 if keep_base else -1, 1))).normalized()
        n = Vector((d.x/ext.x, d.y/ext.y, d.z/ext.z)).normalized(); top = max(n.dot(p) for p in V); span = top-n.dot(c)
        faces = st_clip(faces, n, top-span*R.uniform(*depth)); k += 1
    return faces
def st_nrm(f):
    n = Vector()
    for i, a in enumerate(f): n += a.cross(f[(i+1) % len(f)])
    return n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
def st_face(mb, R, pts, n, col, tile, scale=1.7, rough=0., shade=1.):
    """Una faccia piana della roccia: UV in proiezione sulla faccia, al centro un anello mosso che la spezza in piani minori."""
    c = sum(pts, Vector())/len(pts); x = (pts[1]-pts[0]); x = (x-n*x.dot(n)).normalized(); y = n.cross(x)
    ang = R.uniform(0, 6.28); x, y = x*math.cos(ang)+y*math.sin(ang), y*math.cos(ang)-x*math.sin(ang)
    V = list(pts); F = []; m = len(pts); size = max((p-c).length for p in pts)
    if rough and C.lod == 0 and size > .28:
        for i, p in enumerate(pts):
            q = c.lerp((p+pts[(i+1) % m])/2, R.uniform(.45, .72)); V.append(q+n*R.uniform(-.5, 1.)*rough*min(size, .9))
        V.append(c+n*R.uniform(0, 1.)*rough*min(size, .9)); e = 2*m
        for i in range(m): F += [(i, (i+1) % m, m+i), (i, m+i, m+(i-1) % m), (m+(i-1) % m, m+i, e)]
    else: F = [tuple(range(m))]
    ex = max(1e-3, max(abs((p-c).dot(x)) for p in V)*2, max(abs((p-c).dot(y)) for p in V)*2); s = max(scale, ex); u0 = R.uniform(0, max(0, 1-ex/s)); v0 = R.uniform(0, max(0, 1-ex/s))
    U = [uv(tile, u0+((p-c).dot(x)+ex/2)/s, v0+((p-c).dot(y)+ex/2)/s) for p in V]
    base = hx(col, sat=.85); cs = []
    for i, p in enumerate(V):
        k = shade*(1+.20*n3((p.x*1.3, p.y*1.3, p.z*1.3), 1.))
        cs.append(tuple(min(1, q*k) for q in base))
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, U, cs, smooth=False); mb.t = o
def st_faces_bm(faces):
    bm = bmesh.new(); I = {}
    for f in faces:
        g = []
        for p in f:
            k = (round(p.x, 3), round(p.y, 3), round(p.z, 3))
            if k not in I: I[k] = bm.verts.new(p)
            if I[k] not in g: g.append(I[k])
        if len(g) > 2:
            try: bm.faces.new(g)
            except ValueError: pass
    return bm
def st_bvh(mb, faces):
    """Albero di ricerca (coordinate del mondo) sulla roccia gia' disegnata: muschio e radici ci si appoggiano."""
    if not hasattr(mb, 'rk'): mb.rk = ([], [])
    V, F = mb.rk
    for f in faces:
        k = len(V); V.extend(mb.M @ p for p in f); F.extend((k, k+i, k+i+1) for i in range(1, len(f)-1))
    mb.rk_tree = None
def st_tree(mb):
    if not getattr(mb, 'rk', None) or not mb.rk[0]: return None
    if mb.rk_tree is None: mb.rk_tree = BVHTree.FromPolygons(mb.rk[0], mb.rk[1])
    return mb.rk_tree
def st_crag_faces(R, faces, amp):
    """Scolpisce il poliedro: lastre a piani spezzati (celle allungate in verticale), mensole orizzontali e fessure; poi fonde le facce complanari."""
    bm = st_faces_bm(faces); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    pts = [v.co for v in bm.verts]; lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); d = hi-lo
    big = max(d); e = min(.55, max(.15, big/ST_CFG.get('grid', 7.5)))
    for _ in range(6):
        long = [ed for ed in bm.edges if ed.calc_length() > e]
        if not long: break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    cell = min(1.35, max(.45, big*.36)); met = lambda v: Vector((v.x, v.y, v.z*.55))
    order = list(bm.verts); R.shuffle(order); seeds = []
    for v in order:
        if all((met(v.co)-s_).length > cell*.8 for s_, *_ in seeds):
            seeds.append((met(v.co), R.uniform(-1.15, .85)*amp, Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, .8)))*(amp*.75/cell), (v.normal+Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(-.1, .2)))).normalized()))
    ledges = [(lo.z+d.z*R.uniform(.18, .85), R.choice((-1, 1))*R.uniform(.35, .8)*amp) for _ in range(2 if d.z > 1. else 1)]
    move = []
    for v in bm.verts:
        q = met(v.co); near = sorted(seeds, key=lambda s_: (q-s_[0]).length_squared*(1.6-.6*max(0., v.normal.dot(s_[3]))))[:2]; s0 = near[0]
        off = s0[1]+s0[2].dot(q-s0[0])
        for z, st in ledges:
            if v.co.z > z+.12*n3((v.co.x*1.7, v.co.y*1.7, z), 1.): off += st*.6
        if len(near) > 1 and (q-near[1][0]).length-(q-s0[0]).length < e*.6: off -= amp*.6
        k = 1.
        if v.normal.z > .7: k = .25                                                                # i piani calpestabili restano piani
        foot = min(1., max(0., (v.co.z-lo.z)/.2))
        move.append(v.normal.lerp(s0[3], .75)*max(-amp*1.6, min(amp*1.25, off))*k*(.35+.65*foot))
    for v, m in zip(bm.verts, move): v.co += m
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ST_CFG.get('angle', 24.)), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update()
    out = [[v.co.copy() for v in f.verts] for f in bm.faces if f.calc_area() > 1e-6]
    sharp = []
    for ed in bm.edges:
        if len(ed.link_faces) != 2: continue
        a, b = ed.link_faces
        if a.normal.angle(b.normal, 0) > math.radians(34) and ed.is_convex: sharp.append((ed.verts[0].co.copy(), ed.verts[1].co.copy(), a.normal.copy(), b.normal.copy(), a.calc_center_median(), b.calc_center_median()))
    bm.free(); return out, sharp
def st_strip(mb, a, b, c, col, tile, n):
    """Pennellata: triangolo sottile appoggiato alla roccia (spigolo in luce o crepa)."""
    if (b-a).cross(c-a).dot(n) < 0: b, c = c, b
    o = getattr(mb, 't', None); mb.t = None; mb.add([a, b, c], [(0, 1, 2)], [uv(tile, .4, .4), uv(tile, .5, .5), uv(tile, .45, .6)], [col]*3, smooth=False); mb.t = o
def st_cracks(mb, R, faces, tile, k):
    """Crepe disegnate sulle facce ripide: spezzata scura che scende, con un filo chiaro accanto."""
    V, F = [], []
    for f in faces:
        i = len(V); V.extend(f); F.extend((i, i+j, i+j+1) for j in range(1, len(f)-1))
    tree = BVHTree.FromPolygons(V, F); M3 = mb.M.to_3x3()
    side = [(f, st_nrm(f), st_nrm_area(f)) for f in faces]; side = [q for q in side if abs((M3 @ q[1]).z) < .75 and q[2] > .03]
    if not side: return
    w_ = [q[2] for q in side]; up = M3.inverted() @ Vector((0, 0, 1))
    dark = hx('#22261F'); lit = hx('#A2A492')
    for _ in range(k):
        f, n, _a = R.choices(side, weights=w_)[0]; a_, b_ = R.random(), R.random(); p = sum(f, Vector())/len(f); p = p.lerp(f[R.randrange(len(f))], R.random()*.8)
        d = -up+Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(-.3, .3))); wid = R.uniform(.02, .042); seg = R.randint(3, 5)
        for i in range(seg):
            d2 = (d+Vector((R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(-.6, .4)))*.6); d2 -= n*d2.dot(n)
            if d2.length < .1: break
            q = p+d2.normalized()*R.uniform(.09, .2); hit = tree.find_nearest(q)
            if hit[0] is None: break
            q, n2 = hit[0], hit[1]
            if (q-p).length < .03: break
            sx = n.cross(q-p).normalized(); w0 = wid*(1-i/seg); o0, o1 = p+n*.008, q+n2*.008
            st_strip(mb, o0-sx*w0, o0+sx*w0, o1, dark, tile, n)
            st_strip(mb, o0+sx*w0, o0+sx*w0*2.1, o1, lit, tile, n)
            p, n = q, n2
def st_solid(mb, R, faces, bev=.05, tone=None, moss=0., lichen=0., rough=.07, base_dark=True, hang=.5):
    """Disegna la roccia: facce piane scolpite, spigoli in luce, crepe, muschio e licheni sulle facce in su."""
    tone = tone or R.choice(ST_ROCK); tile = S_PAINT[R.randrange(len(S_PAINT))]
    M3 = mb.M.to_3x3(); W3 = M3.inverted()
    pts = [p for f in faces for p in f]; lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); d = hi-lo; z0 = lo.z
    crag = C.lod == 0 and ST_CFG['crag'] and max(d) > .5
    shown, sharp = faces, []
    if crag:
        amp = min(.11, max(.02, min(d)*.11), max(.025, max(d)*.045)); shown, sharp = st_crag_faces(R, faces, amp)
    elif C.lod == 0 and ST_CFG['hi']:
        E = {}
        for f in faces:
            n = st_nrm(f)
            for i, a in enumerate(f):
                b = f[(i+1) % len(f)]; k = frozenset(((round(a.x, 3), round(a.y, 3), round(a.z, 3)), (round(b.x, 3), round(b.y, 3), round(b.z, 3)))); E.setdefault(k, []).append((a, b, n, sum(f, Vector())/len(f)))
        sharp = [(l[0][0], l[0][1], l[0][2], l[1][2], l[0][3], l[1][3]) for l in E.values() if len(l) == 2]
    st_bvh(mb, shown)
    if C.lod == 0 and max(d) > .5:                                                                # per togliere dopo le facce sepolte
        cc = sum(pts, Vector())/len(pts); pl = []
        for f in faces:
            n = (M3 @ st_nrm(f)).normalized(); q = mb.M @ f[0]
            if n.dot(q-mb.M @ cc) < 0: n = -n
            pl.append((n, n.dot(q)))
        mb.solids = getattr(mb, 'solids', [])+[pl]
    base = {}
    for f in shown:
        n = st_nrm(f); wn = (M3 @ n).normalized(); w = wn.z; c = sum(f, Vector())/len(f)
        if w < -.5: col, sh = ST_SHADE, .95
        else:
            col = tone; sh = .84+.36*max(0, w)+.15*n3((c.x*2.3, c.y*2.3, c.z*2.3), 1.)+.07*R.uniform(-1, 1)
        x = (W3 @ Vector((0, 0, 1))).cross(n)
        x = x.normalized() if x.length > .05 else n.orthogonal().normalized(); y = n.cross(x)
        s_ = 1.9; u0 = (c.x*.31+c.y*.17) % .35; v0 = (c.z*.29+c.y*.13) % .35
        U = [uv(tile, u0+.3+(p-c).dot(x)/s_, v0+.3+(p-c).dot(y)/s_) for p in f]
        b = hx(col, sat=.9); cs = []
        for p in f:
            k = sh*(.78+.22*min(1., max(0., (p.z-z0)/max(.3, d.z*.6))))*(1+.28*n3((p.x*1.6, p.y*1.6, p.z*1.6), 1.))
            cs.append(tuple(min(1, q*k) for q in b))
        o = getattr(mb, 't', None); mb.t = None; mb.add(f, [tuple(range(len(f)))], U, cs, smooth=False); mb.t = o
    lit = [hx(q) for q in ST_EDGE]; sun = Vector((.45, -.6, .66)).normalized()
    for a, b, n1, n2, c1, c2 in sharp:
        L = (b-a).length
        if L < .2: continue
        w1, w2 = (M3 @ n1).normalized(), (M3 @ n2).normalized()
        if max(w1.z, w2.z) < -.1: continue
        n, c = (n1, c1) if w1.dot(sun) >= w2.dot(sun) else (n2, c2)
        up = max(w1.z, w2.z)
        if not crag and up < .3: continue
        if crag and R.random() < (.55 if up < .3 else .25): continue
        e = (b-a).normalized(); v = c-a; v -= e*v.dot(e)
        if v.length < .02: continue
        v.normalize(); wid = min(.052 if crag else .026, L*.13)*R.uniform(.6, 1.2)
        col = lit[0 if up > .5 else 2]
        if R.random() < .3: col = lit[1]
        k = 1.0 if up > .5 else .72; col = tuple(min(1, q*k) for q in col)
        o_ = n*.006
        st_strip(mb, a+e*L*R.uniform(0, .12)+o_, b-e*L*R.uniform(0, .12)+o_, a.lerp(b, R.uniform(.3, .7))+v*wid+o_, col, tile, n)
    if crag:
        area = sum(st_nrm_area(f) for f in shown); st_cracks(mb, st_sub(R), shown, tile, min(18, int(area*ST_CFG.get('cracks', .35))+1))
    tops = [(f, st_nrm(f)) for f in faces if (M3 @ st_nrm(f)).normalized().z > (.4 if moss else .55)]
    if moss: moss = max(moss, .72)
    for f, n in tops:
        area = st_nrm_area(f)
        if moss and R.random() < moss and area > .03: st_moss(mb, st_sub(R), f, n, hang=hang)
        elif lichen and R.random() < lichen and area > .1: st_moss(mb, st_sub(R), f, n, T=.018, cols=ST_LICHEN, k=.55, hang=0, tuft=False)
    return tops
def st_nrm_area(f): return sum(((f[i]-f[0]).cross(f[i+1]-f[0]) for i in range(1, len(f)-1)), Vector()).length/2
def st_pad(mb, R, p, r, col):
    """Ciuffo di muschio a cupola, 18 triangoli."""
    n = 6; a0 = R.uniform(0, 6.3); h = r*R.uniform(.55, .85); b = hx(col); V = [p+Vector((0, 0, h))]; cs = [tuple(min(1, q*1.18) for q in b)]; rs = S_PAINT[R.choice((0, 3, 4, 7))]
    for t, z, k in ((.66, .66, .98), (1., -.12, .55)):
        for i in range(n):
            a = a0+6.283*(i+.5*(t > .8))/n; q = r*t*R.uniform(.75, 1.3); V.append(p+Vector((math.cos(a)*q, math.sin(a)*q, h*z))); cs.append(tuple(z_*k*R.uniform(.85, 1.15) for z_ in b))
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+(i+1) % n) for i in range(n)]+[(1+(i+1) % n, 1+n+i, 1+n+(i+1) % n) for i in range(n)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, [uv(rs, .5+.45*math.cos(i), .5+.45*math.sin(i*1.7)) for i in range(len(V))], cs); mb.t = o
def st_rope(mb, pts, r=.03):
    """Canapo: tubo a cinque lati, fasce chiare e scure come i trefoli."""
    P_ = [Vector(p) for p in pts]; n = L3(4, 3, 3); V, cs = [], []; q = []
    for a, b in zip(P_, P_[1:]):
        m = max(1, min(L3(3, 2, 1), round((b-a).length/.24))); q += [a.lerp(b, i/m) for i in range(m)]
    q.append(P_[-1]); base = hx(ROPE); m = len(q)-1
    for i, p in enumerate(q):
        d = (q[min(i+1, m)]-q[max(i-1, 0)]).normalized(); x = d.cross(Vector((0, 0, 1))); x = x.normalized() if x.length > .05 else Vector((1, 0, 0)); y = x.cross(d)
        for k in range(n): a = 6.283*k/n+i*.7; V.append(p+(x*math.cos(a)+y*math.sin(a))*r*(1.12 if i % 2 else .88)); cs.append(tuple(z*(1.05 if (i+k) % 2 else .6) for z in base))
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m) for k in range(n)], [uv(PLASTER, .5, .5)]*len(V), cs); mb.t = o
def st_lash(mb, x, y, z, r, k=3):
    if C.lod == 2: return
    for i in range(min(k, L3(2, 1, 0))): st_rope(mb, [Vector((x+math.cos(a)*r, y+math.sin(a)*r, z+(i-.5)*.065+.035*a/6.28)) for a in (6.283*j/7 for j in range(8))], .034)
@contextmanager
def st_lod(k):
    """Pezzi minuti con il dettaglio di un LOD piu' basso."""
    global C
    o = C; C = LodCfg(max(k, o.lod))
    try: yield
    finally: C = o
def st_clump(mb, R, p, n, r, col, h=.8):
    """Zolla di muschio: cupola bitorzoluta di 15 triangoli, chiara in cima e scura al bordo."""
    x = n.orthogonal().normalized(); y = n.cross(x); k = 5 if r > .095 and not ST_CFG.get('lean') else 4; a0 = R.uniform(0, 6.3); b = hx(col); H = r*h*R.uniform(.85, 1.4)
    V = [p+n*H+x*R.uniform(-.2, .2)*r+y*R.uniform(-.2, .2)*r]; cs = [tuple(min(1, q*1.14) for q in b)]
    for t, z, sh in ((.7, .66, .92), (1.08, -.12, .5)):
        for i in range(k):
            a = a0+6.283*(i+.5*(t > .9))/k; q = r*t*R.uniform(.68, 1.35); V.append(p+(x*math.cos(a)+y*math.sin(a))*q+n*H*z*R.uniform(.75, 1.25)); cs.append(tuple(min(1, z_*sh*R.uniform(.8, 1.25)) for z_ in b))
    F = [(0, 1+i, 1+(i+1) % k) for i in range(k)]+[(1+i, 1+k+i, 1+(i+1) % k) for i in range(k)]+[(1+(i+1) % k, 1+k+i, 1+k+(i+1) % k) for i in range(k)]
    u0, v0 = R.uniform(.05, .8), R.uniform(.05, .6); uu = [uv(S_PAINT[4], u0+(v-p).dot(x)*.6+.08, v0+(v-p).dot(y)*.6+.15) for v in V]
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, uu, cs, smooth=True); mb.t = o
def st_leaflet(mb, R, p, d, L, col, n):
    """Ciuffo a punta (doppia faccia): da' al muschio l'orlo frastagliato."""
    side = d.cross(n); side = side.normalized() if side.length > .02 else d.orthogonal().normalized(); w = L*R.uniform(.28, .45)
    b = hx(col); o = getattr(mb, 't', None); mb.t = None; r = BLADES[R.choice((0, 2))]
    mb.add([p-side*w, p+side*w, p+d*L], [(0, 1, 2)], [uv(r, .2, .3), uv(r, .8, .3), uv(r, .5, .7)], [tuple(min(1, q*.75) for q in b)]*2+[tuple(min(1, q*1.15) for q in b)], mat=1); mb.t = o
def st_moss(mb, R, f, n, T=.07, cols=ST_MOSS, k=1.02, hang=.5, tuft=True, shift=None):
    """Cuscino di muschio su un poligono piano: pelle di base, zolle a tre verdi, orlo frastagliato e ricadute oltre il ciglio."""
    c = sum(f, Vector())/len(f)
    if shift is not None: c = c+shift
    size = sum((p-c).length for p in f)/len(f)
    if size < .08: return
    lich = cols == ST_LICHEN
    L = [(f[(i+1) % len(f)]-p).length for i, p in enumerate(f)]; P = sum(L); m = max(6, min(L3(20, 9, 6), round(P/L3(.2, .5, .9)))); B = []
    for j in range(m):
        s = P*j/m; i = 0
        while s > L[i]: s -= L[i]; i += 1
        B.append(f[i].lerp(f[(i+1) % len(f)], s/L[i]))
    sd = R.uniform(0, 90); rings = L3((0, .55, 1.), (0, .65, 1.), (0, 1.)); a, b_, d_ = (hx(q) for q in cols)
    tree = st_tree(mb) if C.lod == 0 else None; Mi = mb.M.inverted(); wn = (mb.M.to_3x3() @ n).normalized()
    def snap(p):
        """Appoggia il punto sulla roccia scolpita."""
        if tree is None: return p
        q = mb.M @ p; hit = tree.ray_cast(q+wn*.35, -wn, .7)
        return Mi @ hit[0] if hit[0] is not None else p
    Tm = min(T*L3(1.1, 1.1, 1.), size*.3)
    V, cs = [], []
    reach = [k*(1+.42*n3((math.cos(6.283*j/m)*2.2, math.sin(6.283*j/m)*2.2, sd), 1.)+R.uniform(-.2, .12)) for j in range(m)]
    def col(p, t):
        g = min(1, max(0, .5+1.1*n3((p.x*1.9, p.y*1.9, p.z*1.9), 1., sd)+R.uniform(-.14, .2)-.25*t))
        return mix3(a, b_, g*2) if g < .5 else mix3(b_, d_, g*2-1)
    V.append(snap(c)+n*Tm*1.1); cs.append(col(V[0], 0))
    for t in rings[1:]:
        for j in range(m):
            r = t*reach[j]; p = c.lerp(B[j], r); h = Tm*(1-.75*t**3)*(1+.9*n3((p.x*6, p.y*6, p.z*6), 1., sd))
            p = snap(p)+n*(h if t < 1 else .012)
            if r > 1. and hang: p -= Vector((0, 0, (r-1)*size*hang*1.2))
            V.append(p); cs.append(col(p, t))
    F = [(0, 1+j, 1+(j+1) % m) for j in range(m)]
    for q in range(len(rings)-2): F += [(1+q*m+j, 1+(q+1)*m+j, 1+(q+1)*m+(j+1) % m, 1+q*m+(j+1) % m) for j in range(m)]
    if C.lod == 0 and not lich: cs = [tuple(z*.82 for z in q) for q in cs]
    o = getattr(mb, 't', None); mb.t = None
    if st_nrm([V[0], V[1], V[2]]).dot(n) < 0: F = [g[::-1] for g in F]
    mb.add(V, F, [uv(S_PAINT[0], tri_wave(p.x*.9+p.z*.4), tri_wave(p.y*.9+p.z*.6)) for p in V], cs); mb.t = o
    ar = st_nrm_area(f)
    if lich:
        if C.lod == 0:
            for _ in range(min(30, max(3, round(ar*30)))):
                j = R.randrange(m); p = snap(c.lerp(B[j], R.random()**.35*reach[j]*1.12))
                st_clump(mb, R, p-n*.002, n, R.uniform(.05, .11), R.choice(cols), h=.22)
        return
    if not tuft or C.lod == 2: return
    pick = lambda p: cols[0] if (g := n3((p.x*2.1, p.y*2.1, p.z*2.1), 1., sd)+R.uniform(-.25, .25)) < -.18 else cols[2] if g > .22 else cols[1]
    dens = ST_CFG['dens']*(1 if wn.z > .55 else .6)
    N = min(L3(ST_CFG.get('cap', 70), 7, 0), max((2 if ST_CFG.get('lean') else 3) if ar > .08 else 1, round(ar*L3(dens, 2., 0))))
    for i in range(N):
        j = R.randrange(m); u = R.random()**.5 if i % 3 else R.uniform(.82, 1.0); p = snap(c.lerp(B[j], u*min(1.04, reach[j])))
        r = R.uniform(.07, .15)*(1.2-.4*u)*min(1.25, .72+size*.45)*L3(1, 1.6, 2)
        cl = pick(p); st_clump(mb, R, p+n*(Tm*(1.-.7*u*u)), n, r, cl, h=.62)
        if C.lod == 0:
            for _ in range(max(1, round((4 if u > .7 else 2)*ST_CFG.get('leaf', 1.)))):
                a = R.uniform(0, 6.28); x = n.orthogonal().normalized(); dd = x*math.cos(a)+n.cross(x)*math.sin(a)
                if u > .7: e = p-c; e -= n*e.dot(n); dd = (e.normalized()+dd*.6).normalized() if e.length > .05 else dd
                st_leaflet(mb, R, p+dd*r*R.uniform(.35, .85)+n*(Tm*.6*(1-u*u)+r*.3), (dd+n*R.uniform(.1, 1.1)).normalized(), R.uniform(.05, .13), cols[2] if R.random() < .35 else cl, n)
    if C.lod or not hang or wn.z < .55: return
    if ar > .5 and R.random() < .3:
        p = snap(c.lerp(B[R.randrange(m)], .6)); st_fern(mb, R, p+n*Tm*.5, n, R.uniform(.16, .28))
    down = mb.M.to_3x3().inverted() @ Vector((0, 0, -1)); hn = min(L3(ST_CFG.get('drapes', 10), 0, 0), max(2, round(P*1.5*min(1., hang*1.7))))
    for _ in range(hn):
        j = R.randrange(m); e = B[j]-c; e -= n*e.dot(n)
        if e.length < .05: continue
        e.normalize(); p = c.lerp(B[j], min(1.06, reach[j]))+e*.02; r = R.uniform(.06, .11); drop = R.uniform(.14, .28+.55*hang)
        prev = p; steps = max(2, round(drop/.085))
        for q in range(steps):
            t = (q+1)/steps; qp = p+down*drop*t+e*(.04*math.sin(t*3))+e.cross(down)*R.uniform(-.04, .04)
            if tree is not None:
                w = mb.M @ qp; hit = tree.find_nearest(w)
                if hit[0] is None or (hit[0]-w).length > .28: break                              # oltre lo spigolo non c'e' piu' roccia
                nn = Mi.to_3x3() @ hit[1]; qp = Mi @ hit[0]; qp += nn.normalized()*r*.04; fn = nn.normalized()
            else: fn = e
            cl = pick(qp); st_clump(mb, R, qp, fn, r*(1.15-.6*t), cl, h=.34)
            st_leaflet(mb, R, qp+fn*r*.2, (down+e*R.uniform(-.2, .5)+e.cross(down)*R.uniform(-.7, .7)).normalized(), R.uniform(.08, .17), cl, fn)
            st_leaflet(mb, R, qp+fn*r*.3, (down*.5+e.cross(down)*R.choice((-1, 1))+fn*.3).normalized(), R.uniform(.06, .12), cl, fn)
            prev = qp
def st_fern(mb, R, p, n, s):
    """Felce piccola su una mensola: cinque fronde ad arco, seghettate."""
    if C.lod: return
    x = n.orthogonal().normalized(); y = n.cross(x); a0 = R.uniform(0, 6.3)
    for i in range(6):
        a = a0+6.283*i/6+R.uniform(-.3, .3); d = x*math.cos(a)+y*math.sin(a); w = n.cross(d); l = s*R.uniform(.8, 1.25)
        P_ = [p+d*l*t+n*l*(1.25*t-1.1*t*t) for t in (0, .28, .52, .76, 1.)]; col = R.choice(('#4E6E24', '#6E8A2C', '#3A5620'))
        o = getattr(mb, 't', None); mb.t = None; r = BLADES[0]
        for j in range(4):
            q = l*.2*(1-j*.2); e = P_[j].lerp(P_[j+1], .9)
            for sg in (-1, 1): mb.add([P_[j], P_[j+1], e+w*sg*q-n*q*.3][::sg], [(0, 1, 2)], [uv(r, .3, .4), uv(r, .6, .6), uv(r, .5, .5)], [hx(col)]*3, mat=1)
        mb.t = o
def st_lip(mb, R, x0, x1, y, z, d, T=.06):
    """Orlo di muschio lungo il ciglio anteriore di un gradino, che ricade sull'alzata."""
    S = st_sub(R)
    if x1-x0 > .5 and S.random() < .5: x0, x1 = (x0, x0+(x1-x0)*S.uniform(.55, .8)) if S.random() < .5 else (x1-(x1-x0)*S.uniform(.55, .8), x1)
    st_moss(mb, S, [Vector((x0, y, z)), Vector((x1, y, z)), Vector((x1, y+d, z)), Vector((x0, y+d*S.uniform(.6, 1.2), z))], Vector((0, 0, 1)), T=T, k=1.05, hang=.9)
def st_world(mb, faces):
    """Collisione fedele: il poliedro nella posizione corrente."""
    V, F, I = [], [], {}
    for f in faces:
        g = []
        for p in f:
            q = mb.M @ p; k = (round(q.x, 3), round(q.y, 3), round(q.z, 3))
            if k not in I: I[k] = len(V); V.append(tuple(q))
            g.append(I[k])
        F.append(tuple(g))
    return ('mesh', V, F)
def st_rock(mb, R, pos, size, rz=0, tilt=(0, 0), cuts=8, depth=(.05, .24), col=None, **k):
    """Masso sfaccettato: pos = centro della base, size = (x, y, z). Restituisce la collisione."""
    S = st_sub(R)
    with put(mb, *pos, rz, *tilt):
        x, y, z = size; V = st_hex(x, y, z); j = st_sub(S); V = [p+Vector((j.uniform(-.09, .09)*x, j.uniform(-.09, .09)*y, j.uniform(-.06, .06)*z if i > 3 else 0)) for i, p in enumerate(V)]
        V[4:] = [Vector((p.x, p.y, V[4+i].z)) for i, p in enumerate(V[4:])]
        faces = st_poly(S, V, cuts, depth); st_solid(mb, S, faces, k.pop('bev', min(.07, min(size)*.07)), col, **k); return st_world(mb, faces)
def st_gem(mb, R, c, r, rz=0, **k):
    """Masso tondeggiante a grandi facce: icosaedro suddiviso e mosso, centro c, semiassi r."""
    S = st_sub(R)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.)
    for v in bm.verts:
        q = v.co.normalized(); w = S.uniform(.84, 1.12)
        v.co = Vector((q.x*r[0]*w, q.y*r[1]*w, max(-r[2]*.96, min(r[2]*.96, q.z*r[2]*w*1.06))))
    faces = [[v.co.copy() for v in f.verts] for f in bm.faces]; bm.free()
    with put(mb, *c, rz): st_solid(mb, S, faces, **k); return st_world(mb, faces)
def st_block(mb, R, pos, size, rz=0, moss=0., col=None, tilt=(0, 0), **k):
    """Concio squadrato e consumato (muri, gradini, cordoli)."""
    return st_rock(mb, R, pos, size, rz, tilt, cuts=2 if C.lod < 2 else 0, depth=(.03, .09), col=col, moss=moss, rough=k.pop('rough', .025), bev=k.pop('bev', .035), **k)
def st_grass(mb, R, pts, s=1.):
    S = st_sub(R)
    for x, y, *z in pts:
        z = z[0] if z else 0.
        for _ in range(L3(14, 5, 2)): blade(mb, S, (x+S.gauss(0, .08*s), y+S.gauss(0, .08*s), z-.03), S.uniform(.12, .38)*s, L3(.03, .055, .12), S.uniform(.25, .9), S.uniform(0, 6.28), S.choice((0, 1, 1, 2)), .55)
def st_ferns(mb, R, pts):
    S = st_sub(R)
    for x, y, z, s in pts: fern(mb, S, x, y, z, s, L3(7, 5, 0))
def st_leaves(mb, R, x0, x1, y0, y1, k, z=.012, cols=('#B4542A', '#C98A2E', '#8E3A22', '#D8A640', '#7A5A28'), zf=None):
    """Foglie secche cadute."""
    S = st_sub(R)
    for _ in range(L3(k, k//3, 0)):
        x, y = S.uniform(x0, x1), S.uniform(y0, y1); zz = zf(x, y) if zf else z; a = S.uniform(0, 6.28); l = S.uniform(.05, .11)
        d = Vector((math.cos(a), math.sin(a), 0))*l; w = Vector((-d.y, d.x, 0))*.45; p = Vector((x, y, zz))
        with tint(mb, S.choice(cols)): mb.add([p-d, p-w, p+d+Vector((0, 0, S.uniform(0, .04))), p+w+Vector((0, 0, .02))], [(0, 1, 2, 3)], [uv(W_PAINT[0], .3, .5)]*4, [1.]*4, smooth=False)
def st_path(P_, m):
    out = []
    for i in range(m+1):
        t = i/m*(len(P_)-1); a = min(int(t), len(P_)-2); u = t-a; p0, p1, p2, p3 = P_[max(0, a-1)], P_[a], P_[a+1], P_[min(len(P_)-1, a+2)]
        out.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    return out
def st_tube(mb, R, Q, r0, r1, col, n=10, knots=True):
    """Radice: sezione a coste di corteccia che si attorcigliano, solchi scuri, dorsi chiari, punta sottile."""
    m = len(Q)-1; prof = (1.17, .8, 1.06, .95, 1.19, .8, 1.01, .85, 1.11, .88)[:n] if n >= 8 else (1.1, .9)*4
    prof = prof[:n]; c = hx(col); vs, cs, us = [], [], []; s_ = None; sd = R.uniform(0, 90); tw = R.uniform(-.28, .28)
    o = getattr(mb, 't', None); mb.t = None; dist = 0.
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_)
        if i: dist += (p-Q[i-1]).length
        rr = lerp(r0, r1, (i/m)**.75)*(1+(.36*n3((dist*2.4, sd, 1), 1.)+.22*max(0, 1-i/max(1, m*.16)) if knots else 0))
        for k in range(n+1):
            kk = k % n; a = 6.283*kk/n+dist*tw*2.6+.25*n3((dist*1.7, kk, sd), 1.); g = prof[kk]*(1+.14*n3((dist*4, kk*1.3, sd), 1.))
            vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr*g)
            sh = max(.22, .8+(g-1)*2.6+.14*n3((dist*6, kk*2.1, sd), 1.))
            warm = 1.+max(0, g-1.05)*1.6
            cs.append((min(1, c[0]*sh*warm), min(1, c[1]*sh*(1+max(0, g-1.05)*1.3)), min(1, c[2]*sh)))
            us.append(uv(CLEAN, tri_wave(dist*.35), .08+.84*k/n))
    F = [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(m) for k in range(n)]
    vs += [Q[0], Q[-1]+(Q[-1]-Q[-2]).normalized()*r1*2]; us += [us[0]]*2; cs += [cs[0]]*2; e = m*(n+1)
    mb.add(vs, F+[(k+1, k, len(vs)-2) for k in range(n)]+[(e+k, e+k+1, len(vs)-1) for k in range(n)], us, cs, smooth=False); mb.t = o
def st_root(mb, P_, r0, r1, col=ST_RED, w=.8, hug=True, full=False):
    """Radice di cedro nodosa che si stringe alla roccia, con le radichette laterali."""
    R = random.Random(int(abs(P_[0][0]*977+P_[0][1]*131+P_[-1][2]*71+P_[-1][0]*53)*10)+5)
    P_ = [Vector(p) for p in P_]; length = sum((b-a).length for a, b in zip(P_, P_[1:]))
    m = max(len(P_)-1, min(L3(44, 12, 4), round(length/L3(ST_CFG.get('step', .22), .6, 1.6))))
    Q = st_path(P_, m); wob = r0*w*.6
    Q = [p+Vector([n3((i*.55, h*7, r0*31), 1.)*wob*(0 < i < m) for h in range(3)]) for i, p in enumerate(Q)]
    tree = st_tree(mb) if hug else None; Mi = mb.M.inverted(); N = [None]*len(Q)
    if tree is not None:
        rad = [lerp(r0, r1, (i/m)**.75) for i in range(len(Q))]
        def lay_():
            for i, p in enumerate(Q):
                q = mb.M @ p; hit = tree.find_nearest(q)
                if hit[0] is None: continue
                h, nn = hit[0], hit[1]; side = (q-h).dot(nn); gap = (q-h).length
                if full and q.z > .35: Q[i] = Mi @ (h+((q-h).normalized() if side > 0 and gap > .01 else nn)*rad[i]*.7); continue
                if side < 0 and gap < 1.2: Q[i] = Mi @ (h+nn*rad[i]*.85); N[i] = nn
                elif side >= 0 and gap < max(.75, rad[i]*2.5): Q[i] = Mi @ (h+(q-h).normalized()*(rad[i]*.85+(gap-rad[i]*.85)*.2 if gap > rad[i]*.85 else rad[i]*.85)); N[i] = nn
        lay_()
        for k_ in range(6):
            Q[1:-1] = [Q[i]*.5+(Q[i-1]+Q[i+1])*.25 for i in range(1, len(Q)-1)]
            if k_ == 2: lay_()
    st_tube(mb, R, Q, r0, r1, col, n=L3(ST_CFG.get('sides', 10) if r0 > .15 else 7, 5, 3))
    if C.lod == 0 and r0 > .1:
        for j in range(1 if r0 < .3 else 3):                                                      # radichette che si staccano e si aggrappano
            i = R.randrange(max(1, m//5), max(2, m-1)); p = Q[i]; d = (Q[min(i+1, m)]-Q[i-1]).normalized(); side = d.orthogonal().normalized()
            side = Matrix.Rotation(R.uniform(0, 6.28), 3, d) @ side
            rr = lerp(r0, r1, (i/m)**.75)*R.uniform(.28, .46); ln = R.uniform(.35, 1.0)*min(1.6, .5+r0*3)
            pts = [p, p+(side*.55+d*.45)*ln*.45+Vector((0, 0, -ln*.12)), p+(side*.7+d*.9)*ln*.62+Vector((0, 0, -ln*.5)), p+(side*.75+d*1.15)*ln*.7+Vector((0, 0, -ln*.8))]
            S = st_path(pts, 9)
            if tree is not None:
                for q_ in range(1, len(S)):
                    q = mb.M @ S[q_]; hit = tree.find_nearest(q)
                    if hit[0] is not None and (hit[0]-q).length < .8: S[q_] = Mi @ (hit[0]+hit[1]*rr*(1-q_/10)*.6)
            st_tube(mb, R, S, rr, rr*.12, col, n=6, knots=False)
def st_splinters(mb, R, p, r, h, col=ST_PALE, k=6):
    """Testa spezzata di un palo o di un trave: schegge a punta."""
    S = st_sub(R); p = Vector(p)
    for i in range(L3(k, k//2, 2)):
        a = 6.283*i/L3(k, k//2, 2)+S.uniform(-.3, .3); b = p+Vector((math.cos(a)*r*.55, math.sin(a)*r*.55, -.03))
        with tint(mb, S.choice((col, '#B8683C', '#C98A52'))): log(mb, S, b, b+Vector((math.cos(a)*r*.15, math.sin(a)*r*.15, h*S.uniform(.35, 1.))), r*.45, .006, wob=.2, seg=1, ends=(0, 0))
def st_post(mb, R, x, y, h, r=.11, z=-.25, col=ST_WOOD, broken=False, rope=True, lean=.02):
    S = st_sub(R); top = Vector((x+S.gauss(0, lean), y+S.gauss(0, lean), h))
    with tint(mb, col): log(mb, S, (x, y, z), top, r*1.08, r*.95, wob=.14, ends=(0, not broken))
    if broken: st_splinters(mb, S, top, r, r*3.2)
    else:
        with tint(mb, ST_PALE): log(mb, S, top, top+Vector((0, 0, .05)), r*.9, r*.62, wob=.08, seg=1)
    if rope: st_lash(mb, top.x, top.y, h-r*2.2, r*1.12, 3)
    return top
# ===================== tavola 100: rocce e pareti
def forest_rock_root_cliff(R):
    """Sperone di scisto coperto di muschio, con le radici di un cedro tagliato e i gradoni di roccia sulla destra."""
    mb = MB(); B = []
    def rk(pos, size, **k): k.setdefault('moss', .7); pos[1] > 1.25 and k.update(bev=0, rough=0); B.append(st_rock(mb, R, pos, size, **k))
    # corpo: blocchi accatastati, quello di sinistra aggetta
    rk((-2.6, .6, 0), (3.4, 4.0, 2.4), rz=8, cuts=9, moss=0)
    rk((.1, .9, 0), (3.2, 3.8, 3.0), rz=-6, cuts=8)
    rk((-3.0, .5, 2.0), (4.6, 4.2, 3.2), rz=-4, tilt=(0, -5), cuts=12)
    rk((-.4, .9, 2.7), (3.0, 3.6, 2.6), rz=12, cuts=9)
    rk((-2.1, .9, 4.9), (4.4, 3.6, 2.0), rz=5, cuts=10)
    rk((.9, 1.3, 4.4), (1.9, 2.8, 2.5), rz=-9, cuts=6)
    for x, y, z, sx, sy, sz, rz in ((-3.9, -1.4, -.1, 1.3, 1.1, 1.5, 24), (-1.9, -1.5, -.1, 1.5, 1.0, 2.3, -14), (-.4, -1.2, -.1, 1.2, 1.1, 1.2, 31), (-4.6, .9, -.1, 1.2, 1.8, 1.3, -20), (-.9, -1.0, 2.4, 1.0, .9, 1.5, 17), (-4.6, -.2, 3.3, 1.1, 1.8, 1.6, 6)): rk((x, y, z), (sx, sy, sz), rz=rz, cuts=6, moss=.6)
    # pilastri a gradoni sul fianco destro e scala
    for x, y, h, sx in ((1.9, 1.9, 4.1, 1.3), (2.9, 1.8, 3.0, 1.2), (3.9, 1.6, 2.25, 1.15), (1.2, 2.3, 5.2, 1.2)): rk((x, y, -.1), (sx, 1.5, h), rz=st_sub(R).uniform(-7, 7), cuts=3, depth=(.03, .11), rough=0)
    for i in range(7):                                                                            # gradoni: salgono verso -X
        x = 4.75-i*.55; h = .24*(i+1)
        for y, w in ((-1.05, 1.25), (.2, 1.3)): st_block(mb, R, (x+st_sub(R).uniform(-.08, .08), y+st_sub(R).uniform(-.08, .08), -.12), (.72, w, h+.12), rz=st_sub(R).uniform(-4, 4), moss=.3, hang=.35, rough=0)
    st_block(mb, R, (5.45, -.6, -.1), (.9, 1.8, .3), rz=9, moss=.7); st_block(mb, R, (4.6, -2.0, -.1), (1.1, .8, .42), rz=-12, moss=.8)
    # ceppo del cedro e radici
    bark_log(mb, st_sub(R), (-2.3, 1.2, 6.5), (-2.75, 1.35, 8.3), 1.25, .95, col='#A0502E', caps=(0, 0), seg=L3(4, 2, 1))
    bark_log(mb, st_sub(R), (-2.75, 1.35, 8.25), (-3.0, 1.45, 9.6), .95, .85, col='#A85630', caps=(0, 0), seg=L3(3, 1, 1))
    st_splinters(mb, R, (-3.0, 1.45, 9.5), .85, 1.5, k=14)
    for P_, r0 in (([(-2.4, .8, 7.6), (-2.7, -.6, 6.8), (-3.4, -1.45, 5.6), (-4.6, -1.75, 4.2), (-4.75, -1.9, 2.4), (-4.5, -2.2, .9), (-5.1, -2.6, -.15)], .46),
                   ([(-1.9, .6, 7.8), (-1.2, -.5, 7.0), (-.7, -1.25, 5.6), (-.85, -1.75, 4.0), (-1.05, -2.15, 2.2), (-.7, -2.45, .8), (-.2, -2.9, -.15)], .50),
                   ([(-1.6, 1.0, 7.5), (-.4, .2, 6.9), (.7, -.2, 6.6), (1.55, -.1, 5.6), (1.9, .4, 4.2), (2.3, .7, 3.0)], .36),
                   ([(-3.2, 1.0, 7.6), (-4.2, .2, 6.6), (-5.2, -.2, 5.0), (-5.45, -.3, 3.0), (-5.2, -.6, 1.2), (-5.8, -.9, -.15)], .38),
                   ([(-2.0, 2.0, 7.4), (-.9, 2.9, 6.2), (-.1, 3.4, 4.0), (.3, 3.6, 2.0), (.9, 3.9, -.15)], .40),
                   ([(-1.0, -1.6, 4.6), (-2.1, -2.05, 3.6), (-2.5, -2.3, 2.0), (-2.9, -2.35, .9), (-3.2, -2.7, -.1)], .17),
                   ([(-3.9, -1.7, 4.8), (-3.3, -1.9, 3.7), (-3.45, -1.75, 2.6), (-3.1, -1.9, 1.6)], .11)):
        st_root(mb, P_, r0*(1.4 if r0 > .3 else 1.15), r0*.2)
    st_ferns(mb, R, [(-3.7, -2.55, 0, .8), (.4, -2.3, 0, .6), (5.5, -1.9, 0, .5)])
    st_grass(mb, R, [(-4.2, -2.5), (-2.6, -2.5), (-1.2, -2.4), (.3, -2.0), (2.6, -1.9), (3.8, -1.95), (-5.4, -1.2), (-3.8, .1, 7.0), (1.1, 1.2, 6.9), (-1.9, -.6, 6.9)], 1.3)
    st_leaves(mb, R, -5.5, 5.5, -3.0, -1.8, 60); st_leaves(mb, R, -3.6, -.4, -.9, 1.6, 30, zf=lambda x, y: 6.98)
    B.append(((1.5, -1.65, -.3), (5.3, .85, 0), 1.72, .06, 'x'))                                  # rampa sopra i gradoni
    return mb, B
def forest_rock_rooted_boulder(R):
    """Masso di scisto stretto da radici rosse."""
    mb = MB(); B = [st_gem(mb, R, (0, 0, 1.4), (1.62, 1.42, 1.85), rz=14, moss=.8, hang=.35)]
    B.append(st_rock(mb, R, (.75, .25, -.1), (1.3, 1.4, 1.5), rz=-25, cuts=9, moss=.8)); st_rock(mb, R, (-1.1, -.55, -.1), (.8, .8, .7), rz=40, cuts=7, moss=.9)
    for P_, r0 in (([(-.1, -.2, 3.2), (-.55, -1.0, 2.75), (-.15, -1.3, 1.95), (.5, -1.32, 1.25), (.75, -1.35, .6), (1.4, -1.5, .12), (2.35, -1.7, -.1)], .25),
                   ([(.3, .1, 3.15), (-.6, -.65, 2.85), (-1.25, -.65, 2.0), (-1.3, -.9, 1.1), (-1.45, -1.05, .3), (-2.1, -1.35, -.1)], .21),
                                      ([(.2, .5, 3.1), (1.0, .9, 2.4), (1.5, .8, 1.2), (2.0, 1.1, -.1)], .18), ([(-.3, .4, 3.1), (-1.2, .8, 2.0), (-1.5, .7, .8), (-1.9, 1.0, -.1)], .16),
                   ([(.75, -1.33, .65), (.2, -1.6, .2), (.35, -2.05, -.08)], .09),
                   ([(-.3, -.6, 3.1), (-1.0, -1.1, 2.6), (-.5, -1.4, 2.1), (.3, -1.45, 2.05), (1.15, -1.1, 1.75), (1.7, -.4, 1.3), (1.75, .5, .6), (2.1, .7, -.1)], .15),
                   ([(1.0, -.6, 3.0), (1.45, -.7, 2.3), (.8, -1.35, 1.6), (-.2, -1.45, 1.05), (-1.0, -1.25, .7), (-1.7, -.7, .2), (-2.3, -.8, -.1)], .12)):
        st_root(mb, P_, r0*1.2, r0*.25, full=True)
    st_grass(mb, R, [(-1.5, -1.0), (-.6, -1.5), (.6, -1.55), (1.3, -.9), (-1.6, .3), (1.6, .5)], 1.1); st_ferns(mb, R, [(-1.55, -.7, 0, .55), (1.2, -1.3, 0, .4)])
    st_leaves(mb, R, -2.0, 2.2, -2.0, -1.1, 30)
    return mb, B
def forest_rock_stairs(R):
    """Gradinata di lastre di scisto con fianco a blocchi: cinque alzate da 0,28 m, larghezza 2,4 m."""
    mb = MB()
    for i in range(5):
        y = -1.5+i*.6; h = .28*(i+1)
        x = -1.2
        for w in ((1.0, 1.4) if i % 2 else (1.45, .95)):
            S = st_sub(R); st_block(mb, R, (x+w/2, y+.34, h-.3), (w+.03, .76, .30), rz=S.uniform(-2.5, 2.5), moss=0, rough=.012)
            st_lip(mb, S, x+.04, x+w-.04, y-.05, h, .2+S.uniform(-.05, .12))
            st_block(mb, R, (x+w/2+S.uniform(-.06, .06), y+.46, -.15), (w-.02, .6, h-.12), rz=S.uniform(-3, 3)); x += w
    for y, h, d, sx in ((1.25, 1.62, 1.2, .75), (.25, 1.05, .9, .62), (-.6, .62, .8, .55)): st_block(mb, R, (1.45, y, -.15), (sx, d, h+.15), rz=st_sub(R).uniform(-4, 4), moss=.9)
    for y, h in ((1.2, .9), (.1, .55)): st_block(mb, R, (-1.42, y, -.15), (.5, .9, h+.15), rz=st_sub(R).uniform(-6, 6), moss=.9)
    st_block(mb, R, (1.5, 1.3, 1.45), (.7, .9, .42), rz=7, moss=1.)
    with tint(mb, ST_WOOD): log(mb, st_sub(R), (1.05, .95, 1.12), (1.14, 1.15, 1.85), .11, .09, wob=.1, flat=.8)
    st_grass(mb, R, [(-1.55, -1.2), (-1.5, -.3), (1.55, -1.25), (1.85, .3), (-1.55, .7, .7), (1.5, 1.4, 1.85)]); st_ferns(mb, R, [(-1.6, .5, .5, .5), (-1.55, 1.3, 1.0, .45), (1.85, 1.0, 0, .5)])
    st_leaves(mb, R, -1.1, 1.1, -1.9, -1.5, 14)
    return mb, [((-1.2, -1.75, -.3), (1.15, 1.2, 0), .08, 1.4), ((-1.2, 1.2, -.3), (1.15, 1.8, 1.4)), ((1.15, -1.0, -.1), (1.85, 1.9, 1.0))]
def st_slab(mb, R, bot, top, moss=.8, cuts=4, **k):
    """Lastrone ritto definito dal rettangolo di base e da quello di cima: ((x0, x1, y0, y1, z), ...)."""
    V = []
    for x0, x1, y0, y1, z in (bot, top): V += [Vector((x0, y0, z)), Vector((x1, y0, z)), Vector((x1, y1, z)), Vector((x0, y1, z))]
    S = st_sub(R); faces = st_poly(S, V, cuts, (.02, .08)); st_solid(mb, S, faces, .07, k.pop('col', None), moss=moss, **k); return st_world(mb, faces)
def forest_slab_arch(R):
    """Arco di due lastroni di scisto inclinati uno contro l'altro: passaggio 1,6 m, alto 3 m; palo legato alla base."""
    mb = MB(); B = []
    for sg in (-1, 1):
        X = lambda a, b: (min(sg*a, sg*b), max(sg*a, sg*b))
        B.append(st_slab(mb, R, (*X(1.05, 2.45), -1.15, -.25, -.2), (*X(.10, 1.05), -.95, -.3, 4.25 if sg < 0 else 4.1), cuts=4, rough=.05))
        B.append(st_slab(mb, R, (*X(.9, 2.2), -.3, .75, -.2), (*X(.02, .95), -.35, .6, 3.75), cuts=5, rough=.07))
        B.append(st_slab(mb, R, (*X(1.0, 2.0), .7, 1.55, -.2), (*X(.45, 1.35), .6, 1.2, 2.9), cuts=6, rough=.08))
        B.append(st_rock(mb, R, (sg*2.35, -1.0, -.1), (1.15, .95, 1.25 if sg < 0 else 1.0), rz=sg*14, cuts=4, moss=1.))
        st_rock(mb, R, (sg*2.55, .3, -.1), (.9, 1.0, .8), rz=sg*31, cuts=7, moss=1.)
    for x, y, z, s in ((-1.75, -1.15, 1.2, .5), (1.6, -1.1, 1.7, .55), (1.0, -.95, 2.9, .45), (-2.3, -1.45, 0, .65), (2.35, -1.45, 0, .7), (-1.0, -1.25, 0, .4), (1.0, -1.25, 0, .4)): st_ferns(mb, R, [(x, y, z, s)])
    for x, y, z, rx in ((-1.55, -.9, 1.75, .3), (1.5, -.85, 2.25, .32), (.55, -.75, 3.55, .24), (-1.95, -.2, 2.5, .35), (1.75, .1, 1.5, .4)):
        S = st_sub(R); hit = st_tree(mb).find_nearest(Vector((x, y, z))) if C.lod == 0 else (None,)
        if hit[0] is not None:
            q = hit[0]; st_moss(mb, S, [Vector((q.x+math.cos(a)*rx, q.y-.02+math.sin(a)*.2, q.z+.05)) for a in (6.283*i/8 for i in range(8))], Vector((0, 0, 1)), T=.1, hang=.9)
    st_root(mb, [(-.75, .2, 3.9), (-1.6, -.1, 3.5), (-1.9, -.7, 2.6), (-2.25, -.6, 1.6), (-2.45, -.4, .5)], .17, .05)
    st_root(mb, [(-.8, .5, 3.7), (-1.3, 1.1, 2.9), (-1.9, 1.3, 1.2), (-2.3, 1.6, -.1)], .14, .05)
    bark_log(mb, st_sub(R), (-.95, .25, 3.5), (-1.3, .3, 4.65), .34, .24, col=ST_RED, caps=(0, 0), seg=2); st_splinters(mb, R, (-1.3, .3, 4.6), .25, .6)
    top = st_post(mb, R, -2.05, -1.65, .98, .10, col=ST_RED, rope=True, lean=.07)
    with tint(mb, ST_WOOD): plank(mb, st_sub(R), (-2.3, -1.95, .06), (.85, .22, .10), Matrix.Rotation(.35, 4, 'Z'))
    st_rope(mb, sag((top.x, top.y, .72), (-2.55, -2.0, .12), .06), .035)
    S = st_sub(R)
    for i in range(16):                                                                           # ciottoli nel passaggio
        x, y = S.uniform(-.75, .75), -1.9+i*.23; st_rock(mb, S, (x, y, -.06), (S.uniform(.2, .42), S.uniform(.18, .34), .09), rz=S.uniform(0, 90), cuts=3, col='#6A6660', rough=0, bev=.02)
    st_grass(mb, R, [(-1.2, -1.4), (1.2, -1.4), (-1.0, .9), (1.0, 1.0), (-2.9, -.5), (2.95, -.4), (-1.6, -.9, 1.9), (1.9, -.9, 1.3)])
    st_leaves(mb, R, -1.0, 1.0, -2.1, 1.6, 30)
    return mb, B
def forest_rock_flat_slab(R):
    """Lastrone piatto coperto di licheni pallidi e muschio: 3,4 x 2,5 m, piano a 0,6 m."""
    mb = MB(); S = st_sub(R)
    out = [(-1.75, -.5), (-1.25, -1.15), (-.1, -1.3), (1.15, -1.05), (1.75, -.3), (1.6, .75), (.55, 1.25), (-.8, 1.15), (-1.65, .55)]
    def ring(k, z, j): return [Vector((x*k+S.uniform(-j, j), y*k+S.uniform(-j, j), z+S.uniform(-.015, .015))) for x, y in out]
    levels = [ring(.90, -.12, .03), ring(.99, .16, .07), ring(.90, .30, .05), ring(1.0, .38, .05), ring(1.01, .55, .04), ring(.93, .62, .03)]; n = len(out); tile = S_PAINT[3]; T = st_sub(R)
    for a, b in zip(levels, levels[1:]):
        for i in range(n):
            j = (i+1) % n; m = (a[i]+a[j]+b[i]+b[j])/4+Vector((out[i][0]+out[j][0], out[i][1]+out[j][1], 0)).normalized()*T.uniform(-.04, .08)
            for f in ([a[i], a[j], m], [a[j], b[j], m], [b[j], b[i], m], [b[i], a[i], m]): st_face(mb, T, f, st_nrm(f), T.choice(ST_ROCK), tile, shade=T.uniform(.8, 1.0))
    top = levels[-1]; c = Vector((0, 0, .66)); inner = [p.lerp(c, .5)+Vector((0, 0, T.uniform(-.01, .025))) for p in top]
    for i in range(n):
        j = (i+1) % n
        for f in ([top[i], top[j], inner[j], inner[i]], [inner[i], inner[j], c]): st_face(mb, T, f, st_nrm(f), '#787C70', tile, shade=T.uniform(1.0, 1.2))
    up = Vector((0, 0, 1))
    for x, y, r in ((-.95, .1, .62), (.15, .65, .55), (.55, -.35, .6), (1.15, .35, .42), (-.35, -.75, .4)):                      # licheni
        q = [Vector((x+math.cos(a)*r*(k_ := T.uniform(.45, 1.3)), y+math.sin(a)*r*.75*k_, .668)) for a in (6.283*i/15 for i in range(15))]
        st_moss(mb, st_sub(R), q, up, T=.022, cols=ST_LICHEN, k=1., hang=0, tuft=False)
    for i in range(n):                                                                            # muschio a cavallo del ciglio
        if i % 3 == 1: continue
        a, b = top[i], top[(i+1) % n]; q = [a*.99, b*.99, b*.78+c*.22, a*.78+c*.22]
        st_moss(mb, st_sub(R), [Vector((p.x, p.y, .63)) for p in q], up, T=.055, k=1.05, hang=.8)
    st_grass(mb, R, [(x*1.02, y*1.04) for x, y in out]+[(-1.5, -.9), (1.6, .3, .6), (-1.6, .1, .6)])
    st_leaves(mb, R, -1.4, 1.4, -.9, .9, 10, zf=lambda x, y: .70)
    V = [tuple(p) for p in levels[0]]+[tuple(p) for p in levels[-2]]+[tuple(p) for p in levels[-1]]
    return mb, [('mesh', V, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(2) for i in range(n)]+[tuple(range(2*n, 3*n))])]
def forest_rock_shards(R):
    """Cumulo di schegge di scisto a punta, con muschio e foglie."""
    mb = MB(); B = []
    def shard(x, y, z, L, w, t, rz, rx, ry, tip=.35, moss=.25):
        S = st_sub(R)
        with put(mb, x, y, z, rz, rx, ry):
            V = st_hex(w, t, 1); sk = S.uniform(-.35, .35)*w
            V = V[:4]+[Vector((p.x*tip+sk+(w*.3 if p.x > 0 else 0), p.y*.6, L*(1.0 if p.x > 0 else .78))) for p in V[4:]]
            V[4:] = [Vector((p.x, p.y, L*(1.0 if i in (1, 2) else .74))) for i, p in enumerate(V[4:])]
            faces = st_poly(S, V, 4, (.03, .12)); st_solid(mb, S, faces, .045, None, moss=moss, rough=.05, hang=.3); B.append(st_world(mb, faces))
    shard(-.55, .2, -.15, 1.55, .62, .42, 8, 2, -16); shard(.15, .35, -.15, 1.25, .66, .4, -10, -4, 6); shard(.75, .3, -.1, .95, .55, .36, 14, 6, 24); shard(-1.05, .1, -.12, .9, .48, .34, -18, 4, -30)
    shard(.55, -.35, .05, 1.35, .58, .26, 20, -8, -46, .5); shard(-.1, -.55, -.08, .78, .72, .42, 34, 20, 58, .5, .1); shard(1.15, -.05, -.1, .8, .42, .3, -30, 0, 48); shard(-.6, -.45, -.1, .65, .55, .4, 55, 10, -55, .55, .5)
    shard(.1, .8, -.1, .8, .55, .35, 40, -30, 5)
    S = st_sub(R)
    for i in range(20):
        a = 6.283*i/20+S.uniform(-.2, .2); r = S.uniform(.75, 1.65); s = S.uniform(.14, .40); st_rock(mb, S, (math.cos(a)*r, math.sin(a)*r*.65, -.06), (s*1.3, s, s*.75), rz=S.uniform(0, 180), tilt=(S.uniform(-20, 20), S.uniform(-20, 20)), cuts=4, moss=.45, rough=0)
    for x, y, r in ((-.5, -.25, .55), (.2, 0, .6), (.8, -.25, .4), (-1.0, -.2, .35)):
        st_moss(mb, st_sub(R), [Vector((x+math.cos(a)*r, y+math.sin(a)*r*.75, .12)) for a in (6.283*i/7 for i in range(7))], Vector((0, 0, 1)), T=.24, hang=.2)
    st_grass(mb, R, [(-1.5, .1), (-.9, -.65), (.0, -.3, .3), (.5, -.7), (1.4, .35), (-.3, .1, .45)]); st_ferns(mb, R, [(-.45, -.35, .25, .35), (.55, .05, .3, .3)])
    st_leaves(mb, R, -1.8, 1.8, -1.2, .8, 40)
    return mb, B
# ===================== tavola 104: rovine e resti
def st_rope_end(mb, R, a, drop, loop=.24):
    """Capo di corda che pende e finisce a cappio a terra o in aria."""
    a = Vector(a); b = a+Vector((0, 0, -drop))
    st_rope(mb, [a, a.lerp(b, .5)+Vector((.08, -.05, 0)), b], .032)
    if loop: st_rope(mb, [b+Vector((math.sin(t)*loop*.7, 0, -loop+math.cos(t)*loop)) for t in (6.283*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], .032)
def st_board(mb, R, a, b, w, t=.07, col=None, side=None):
    S = st_sub(R); a, b = Vector(a), Vector(b); d = (b-a).normalized(); side = Vector(side) if side else Vector((-d.y, d.x, 0))
    if side.length < .1: side = Vector((1, 0, 0))
    with st_lod(1), tint(mb, col or S.choice(('#9A4A2A', '#8A4228', '#A8582E', '#6E4A30', '#5E5A34'))): lay(mb, S, a, b, w, t, side)
def forest_ruin_tree_platform(R):
    """Piattaforma crollata attorno a un grande cedro: impalcato a 4,2 m, tetto di assi sfondato, ponte di corda rotto fra due pilastri di conci."""
    mb = MB(); B = []; S = st_sub(R); tx, ty = -2.2, 1.4; H = 4.2
    bark_log(mb, st_sub(R), (tx, ty, -.3), (tx+.05, ty, 3.2), 2.0, 1.55, col='#9A4A2C', caps=(0, 0), seg=L3(2, 2, 1))
    bark_log(mb, st_sub(R), (tx+.05, ty, 3.15), (tx-.1, ty+.1, 10.2), 1.55, 1.15, col='#A4522E', caps=(0, 0), seg=L3(3, 2, 1))
    st_splinters(mb, R, (tx-.1, ty+.1, 10.1), 1.6, 2.3, col='#A4522E', k=10)
    for i in range(9):
        a = 6.283*i/9+.35; c, s = math.cos(a), math.sin(a); l = S.uniform(1.0, 1.6)
        with st_lod(1): st_root(mb, [(tx+c*1.45, ty+s*1.45, 2.6), (tx+c*1.9, ty+s*1.9, 1.0), (tx+c*2.4, ty+s*2.4, .3), (tx+c*(2.4+l), ty+s*(2.4+l), -.2)], .42, .08, S.choice(('#8E4428', '#9C4E2E', '#7C3C26')), .4)
    with tint(mb, '#241810'): mb.add([(tx+.45, ty-1.52, 4.3), (tx+1.25, ty-1.25, 4.3), (tx+1.05, ty-1.3, 5.9), (tx+.75, ty-1.45, 6.35), (tx+.5, ty-1.52, 5.8)], [(0, 1, 2, 3, 4)], [uv(PLASTER, .5, .5)]*5, [.5]*5, smooth=False)
    # travi e tavolato
    def beam_(a, b, r=.14, col=ST_WOOD, br=False):
        with tint(mb, col), st_lod(1): log(mb, st_sub(R), a, b, r, r*.92, wob=.09, seg=2)
        if br:
            d = (Vector(b)-Vector(a)).normalized(); p = Vector(b); Q = st_sub(R)
            for _ in range(L3(3, 2, 1)):
                with tint(mb, ST_PALE), st_lod(1): log(mb, Q, p+Vector((Q.gauss(0, .06), Q.gauss(0, .06), Q.gauss(0, .06))), p+d*Q.uniform(.2, .55)+Vector((0, 0, Q.gauss(0, .08))), r*.45, .006, seg=1, ends=(0, 0))
    beam_((-6.3, -.9, H-.22), (.6, -1.05, H-.22), .17); beam_((.5, -1.05, H-.24), (3.9, -1.1, H-.62), .15, br=True)
    beam_((-6.0, .6, H-.22), (-3.6, .6, H-.22)); beam_((-.7, .6, H-.22), (4.3, .7, H-.3), .15, br=True)
    beam_((-5.6, 2.4, H-.22), (-3.6, 2.4, H-.22)); beam_((-.7, 2.4, H-.22), (2.2, 2.5, H-.4), br=True)
    for x in (-6.0, -4.55, -.2, 1.3): beam_((x, -1.5, H-.42), (x, 2.7, H-.42), .11)
    x = -6.25; i = 0
    while x < 2.7:
        w = S.uniform(.27, .38); i += 1
        y0, y1 = -1.35+S.uniform(-.18, .12), 2.6+S.uniform(-.2, .2)
        if -3.95 < x < -.6: y1 = ty-1.7+S.uniform(-.1, .15)
        sag_ = max(0, x-1.0)*.2
        if x > 1.2: y0 = -1.0+(x-1.2)*.9+S.uniform(-.3, .3)
        if i not in (6, 13) and y1-y0 > .3:
            st_board(mb, R, (x+w/2, y0, H-.03-sag_+S.uniform(-.02, .02)), (x+w/2+S.uniform(-.06, .06), y1, H-.03-sag_*(1.3 if x > 1.2 else 1)), w-.035)
        x += w
    for x, y0, x1, y1, z1 in ((1.9, -.6, 3.6, -1.5, H-1.25), (2.3, .1, 3.9, -.3, H-1.4), (2.6, .9, 4.4, .8, H-.95), (1.6, -1.0, 2.5, -1.8, H-1.0), (2.9, .5, 3.7, .1, H-1.7)): st_board(mb, R, (x, y0, H-.3), (x1, y1, z1), .28)
    # pali, puntoni, ringhiera di corda
    for x, y in ((-6.0, -.9), (-5.7, 2.4), (-2.9, -1.2), (.2, 2.45)):
        beam_((x, y, -.2), (x, y, H-.25), .17, ST_DARK)
        beam_((x, y, H-1.5), (x+.9, y, H-.3), .09); st_lash(mb, x, y, H-.5, .19, 4)
    tops = [st_post(mb, R, x, y, H+1.15, .10, z=H-.3) for x, y in ((-6.0, -1.0), (-4.4, -1.15), (-6.05, .9))]
    for a, b in ((0, 1), (0, 2)):
        for dz in (-.12, -.6): st_rope(mb, sag(tuple(tops[a]+Vector((0, 0, dz))), tuple(tops[b]+Vector((0, 0, dz))), .14), .028)
    st_post(mb, R, -.95, -1.2, H+1.5, .16, z=1.9, broken=True); st_post(mb, R, 2.45, -.5, H+1.9, .15, z=H-.6, broken=True, rope=False, lean=.35)
    for p, d, lp in (((-.3, -1.2, H-.3), 1.6, .24), ((1.5, -1.2, H-.45), 1.0, .2), ((-3.6, -1.15, H-.3), 1.3, 0), ((3.6, -1.15, H-.7), .9, 0)): st_rope_end(mb, R, p, d, lp)
    for x in (-2.9, .2): st_lash(mb, x, -1.05, H-.22, .21, 5)
    # tetto sfondato: falda inclinata di assi e scandole dal tronco verso destra
    for x, y in ((-1.3, -.55), (-1.6, 2.0)): beam_((x, y, H), (x, y, 7.1), .12)
    beam_((-2.0, -.6, 6.9), (.5, -.65, 6.9), .12, br=False); beam_((-1.9, 2.0, 7.0), (.2, 2.0, 7.0), .1)
    for y, x1, z1 in ((-.75, 3.2, 4.3), (.55, 2.9, 4.5), (1.95, 2.0, 5.1)): beam_((-1.6, y, 7.15), (x1, y, z1), .09, br=True)
    Q = st_sub(R)
    for row in range(9):
        t0, t1 = row/9, (row+1.6)/9; y = -.95+Q.uniform(-.1, .1)
        while y < 2.05:
            w = Q.uniform(.28, .42)
            f = lambda t: (-1.7+4.7*t, y+w/2, 7.35-2.75*t)
            if not (row in (4, 5) and .45 < y < 1.15) and not (row > 6 and y > .8) and Q.random() > .04:
                a, b = f(t0), f(min(1.08, t1+Q.uniform(-.04, .06)))
                st_board(mb, R, (a[0], a[1], a[2]+.03), (b[0], b[1], b[2]+.10), w-.03, .045, col=Q.choice(('#9A4A2A', '#8A3E26', '#A8582E', '#4E5434', '#5A5E38')), side=(0, 1, 0))
            y += w
    for y in (-.6, 1.6): beam_((-2.0, y, 7.35), (-1.2, y, 7.6), .07)
    for t, y in ((.95, -.2), (.9, 1.2), (.35, -.9)):
        p = (-1.7+4.7*t, y, 7.35-2.75*t); st_board(mb, R, p, (p[0]+.5, y+.1, p[2]-.95), .25, .05)
    # fronde di cedro sul tronco
    Q = st_sub(R)
    for px, py, pz, az in ((-3.7, .6, 7.6, 3.6), (-.9, .5, 9.2, -.4), (-3.4, .9, 9.6, 3.0), (-1.0, .2, 8.2, .1)):
        d = Vector((math.cos(az), math.sin(az)*.6, -.15)).normalized(); a = Vector((px, py, pz)); b = a+d*1.5
        with tint(mb, ST_DARK): log(mb, Q, a, b, .07, .02, wob=.1, seg=2, ends=(0, 0))
        for i in range(L3(5, 3, 2)): st_sprig(mb, Q, a.lerp(b, .1+.9*i/L3(5, 3, 2)), az+(i % 2*2-1)*.85, 1.2-.1*i)
    # ponte di corda rotto e pilastri di conci
    for px, py, h in ((-1.9, -3.3, 1.25), (4.6, -2.2, 1.05)):
        Q = st_sub(R); z = -.12; lv = 0
        while z < h-.05:
            hh = min(.36, h-z); wd = 1.35-.06*lv
            for k in (-1, 1):
                for l in (-1, 1):
                    if lv % 2 == 0 or True: st_block(mb, Q, (px+k*wd*.25+Q.uniform(-.04, .04), py+l*wd*.25+Q.uniform(-.04, .04), z), (wd*.52, wd*.5, hh+.02), rz=Q.uniform(-5, 5), moss=1. if z+hh >= h-.02 else 0, bev=0, rough=0)
            z += hh; lv += 1
        B.append(((px-.7, py-.7, -.2), (px+.7, py+.7, h), 'rot', 0))
    for x, y, h, br in ((-2.15, -3.75, 2.85, False), (-2.6, -2.85, 2.6, True), (4.3, -2.7, 2.35, False), (4.95, -1.85, 2.6, True)): st_post(mb, R, x, y, h, .14, z=.6, broken=br)
    bark_log(mb, st_sub(R), (-3.45, -3.25, -.2), (-3.5, -3.2, 2.6), .62, .42, col='#A0502E', caps=(0, 0), seg=2); st_splinters(mb, R, (-3.5, -3.2, 2.55), .45, .9, k=9); st_lash(mb, -3.49, -3.21, 1.65, .5, 3)
    for i in range(6): a = i*1.05; st_root(mb, [(-3.47+math.cos(a)*.4, -3.23+math.sin(a)*.4, .9), (-3.47+math.cos(a)*.85, -3.23+math.sin(a)*.85, .2), (-3.47+math.cos(a)*1.5, -3.23+math.sin(a)*1.5, -.15)], .2, .05)
    Q = st_sub(R)
    zb = lambda x: 1.22-.55*math.sin(math.pi*min(1, max(0, (x+1.3)/5.3)))
    for x in [-1.15+.33*i for i in range(16)]:
        if 1.0 < x < 2.35: continue
        yy = -3.05+(x+1.9)/6.5*.8; z = zb(x)-(.35*max(0, x-.3) if x < 1.2 else .3*max(0, 2.9-x))
        st_board(mb, R, (x, yy-.65+Q.uniform(-.08, .08), z+Q.uniform(-.04, .04)), (x+Q.uniform(-.1, .1), yy+.6+Q.uniform(-.08, .08), z+Q.uniform(-.06, .06)), .27, .06)
    for x, y, z in ((1.15, -3.1, .25), (1.6, -2.6, .07)): st_board(mb, R, (x, y, z), (x+.7, y-.25, .03), .2, .05)
    for y0, y1 in ((-3.75, -2.85), (-2.45, -1.95)):
        P_ = sag((-2.1 if y0 < -3 else -2.5, y0, 2.55), (4.4 if y0 < -3 else 4.95, y1, 2.2), .85); st_rope(mb, P_, .035)
        for i in range(2, len(P_)-1, max(1, len(P_)//7)): st_rope(mb, [P_[i], Vector((P_[i].x, P_[i].y+.03, max(.15, zb(P_[i].x)-.2)))], .02)
    st_rope_end(mb, R, (.6, -3.45, .85), .65, .3); st_rope_end(mb, R, (3.3, -3.2, 1.0), .8, .3)
    # suolo: muschio, conci caduti, tronchetto
    up = Vector((0, 0, 1))
    for x, y, r in ((-4.9, -1.2, 1.4), (-4.0, -3.3, 1.2), (-.6, -3.6, .8), (4.7, -2.3, 1.3), (-2.6, -.8, 1.3), (-5.2, 2.2, 1.0), (.3, 2.9, 1.1)):
        st_moss(mb, st_sub(R), [Vector((x+math.cos(a)*r, y+math.sin(a)*r*.7, .01)) for a in (6.283*i/9 for i in range(9))], up, T=.05, k=1.05, hang=0, tuft=C.lod > 0 or r < 1.1)
    Q = st_sub(R)
    for x, y in ((-1.0, -4.0), (-4.9, -2.6), (-.7, -2.9), (5.6, -2.9), (3.6, -1.6), (-5.6, -.2)): st_rock(mb, Q, (x, y, -.08), (Q.uniform(.4, .7), Q.uniform(.35, .55), .35), rz=Q.uniform(0, 180), tilt=(Q.uniform(-12, 12), 0), cuts=4, moss=.8, rough=0, bev=0)
    for k in range(3):
        with tint(mb, ST_WOOD): log(mb, Q, (-.3+.06*k, -4.55+.2*k, .1), (1.2, -4.25+.17*k, .11), .12, .11, wob=.12, seg=2)
    st_ferns(mb, R, [(-5.6, -1.8, 0, .9), (-4.9, 2.6, 0, .7), (.9, -3.9, 0, .5), (5.6, -1.6, 0, .6), (-6.0, -.2, 0, .6)])
    st_grass(mb, R, [(-5.0, -2.3), (-4.2, -3.9), (-2.7, -4.1), (.2, -3.3), (4.0, -3.1), (5.4, -2.6), (.5, -.2), (-5.9, 1.3), (1.4, 2.0)], 1.2)
    st_leaves(mb, R, -5.5, 5.0, -4.4, -.5, 45, zf=lambda x, y: .07)
    B += [((tx-1.6, ty-1.6, -.2), (tx+1.6, ty+1.6, 6.), 'rot', 0), ((-6.3, -1.3, H-.25), (1.6, -.3, H), 'rot', 0), ((-6.3, -.3, H-.25), (-4.0, 2.6, H), 'rot', 0), ((-.5, -.3, H-.25), (1.6, 2.6, H), 'rot', 0), ((-4.0, -3.75, -.2), (-3.0, -2.75, 2.5), 'rot', 0),
          ((-1.3, -3.6, .25), (1.0, -2.5, .95), 'rot', 0), ((2.35, -3.1, .25), (3.95, -1.9, .95), 'rot', 0)]
    B += [((x-.18, y-.18, -.2), (x+.18, y+.18, H-.25), 'rot', 0) for x, y in ((-6.0, -.9), (-5.7, 2.4), (-2.9, -1.2), (.2, 2.45))]
    return mb, B
def forest_ruin_saw_pit(R):
    """Fossa da sega abbandonata: argine di terra muschiata con palizzata, tronco sui traversi, telaio con la sega a due mani, assi accatastate."""
    mb = MB(); B = []; S = st_sub(R); X, Y = 3.3, 1.75; up = Vector((0, 0, 1))
    with put(mb, 0, 0, .012): mound(mb, st_sub(R), 0, 0, 3.2, 1.7, .06, '#C8854A')
    chips(mb, st_sub(R), 0, -.1, 2.0, 70, .05)
    def bank(x0, x1, yc, h, along=0):
        """Argine: cordolo di terra alto h lungo X (o Y)."""
        Q = st_sub(R); n = max(2, round((x1-x0)/.62))
        for i in range(n):
            a = x0+(x1-x0)*(i+.5)/n; w = (x1-x0)/n
            with put(mb, *((a, yc, 0) if not along else (yc, a, 0)), 90*along):
                st_rock(mb, Q, (0, 0, -.15), (w*1.15, .62, h*Q.uniform(.85, 1.1)+.15), rz=Q.uniform(-6, 6), cuts=4, col=Q.choice(('#4A3626', '#3E3022', '#54402C')), moss=0, rough=.06, bev=0)
                st_moss(mb, st_sub(Q), [Vector((x, y, h*.98)) for x, y in ((-w*.6, -.3), (w*.6, -.3), (w*.6, .32), (-w*.6, .32))], up, T=.11, k=1.08, hang=.55)
        B.append((((x0, yc-.3, -.2), (x1, yc+.3, h)) if not along else ((yc-.3, x0, -.2), (yc+.3, x1, h)))+('rot', 0))
    bank(-X, X, Y+.05, .85); bank(-X, -1.2, -Y, .38); bank(1.0, X, -Y, .38); bank(-Y, Y, -X-.1, .55, 1); bank(-Y, Y, X+.1, .7, 1)
    Q = st_sub(R)                                                                                 # palizzata interna di mezzi tronchi
    def stakes(a, b, h):
        a, b = Vector(a), Vector(b); n = round((b-a).length/.25)
        for i in range(n):
            p = a.lerp(b, (i+.5)/n); hh = h*Q.uniform(.82, 1.12)
            with tint(mb, Q.choice(('#7E3E26', '#8E4A2C', '#6A3624'))), st_lod(1): log(mb, Q, (p.x, p.y, -.1), (p.x+Q.gauss(0, .02), p.y+Q.gauss(0, .02), hh), .125, .115, wob=.15, seg=1, flat=.75)
    stakes((-X+.15, Y-.3, 0), (X-.15, Y-.3, 0), .92); stakes((-X+.22, -Y+.3, 0), (-X+.22, Y-.4, 0), .62); stakes((X-.22, -Y+.3, 0), (X-.22, Y-.4, 0), .75)
    # traversi e tronco segato a meta'
    for x in (-1.3, 1.7):
        sawlogs(mb, st_sub(R), x, -.75, .75, .15, .16)
    bark_log(mb, st_sub(R), (-2.3, -.25, .68), (2.55, .22, .72), .40, .36, col='#A8502C', seg=L3(5, 2, 1)); B.append(((-2.3, -.6, .1), (2.55, .6, 1.08), 'rot', 0))
    bark_log(mb, st_sub(R), (1.95, -.9, .17), (2.45, .95, .2), .19, .18, col='#96482C', seg=2)
    # telaio e sega
    for y in (-1.05, 1.05):
        st_post(mb, R, .55+y*.09, y, 2.15, .10, z=-.1, rope=False, lean=0)
        with tint(mb, ST_RED): log(mb, st_sub(R), (1.35+y*.09, y, -.05), (.6+y*.09, y, 1.55), .07, .065, seg=2)
        st_lash(mb, .55+y*.09, y, 1.5, .12, 3); st_lash(mb, .55+y*.09, y, 2.0, .12, 3)
        B.append(((.4+y*.09, y-.15, -.2), (.7+y*.09, y+.15, 2.2), 'rot', 0))
    with tint(mb, ST_RED): log(mb, st_sub(R), (.40, -1.3, 2.12), (.66, 1.3, 2.12), .095, .09, seg=3)
    Q = st_sub(R); n = L3(22, 12, 6); P0, P1 = Vector((.50, -.95, 1.28)), Vector((.60, .95, 1.42)); o = getattr(mb, 't', None); mb.t = None
    V = [P0.lerp(P1, i/n)+Vector((0, 0, .15+.05*math.sin(math.pi*i/n))) for i in range(n+1)]+[P0.lerp(P1, i/n)+Vector((0, 0, -.12-.10*math.sin(math.pi*i/n))) for i in range(n+1)]
    for i in range(n):
        q = [V[n+1+i], V[n+2+i], V[i+1], V[i]]; col = hx('#8A8A88' if i % 3 else '#96806A')
        for g in (q, q[::-1]): mb.add([p+Vector((.008 if g is q else -.008, 0, 0)) for p in g], [(0, 1, 2, 3)], [uv(IRON, .1+.02*i, .2), uv(IRON, .14+.02*i, .2), uv(IRON, .14, .8), uv(IRON, .1, .8)], [col]*4, smooth=False)
        a, b = V[n+1+i], V[n+2+i]; t = [a, (a+b)/2+Vector((0, 0, -.11)), b]; mb.add(t, [(0, 1, 2)], [uv(IRON, .3, .3)]*3, [hx('#B0ACA4')]*3, smooth=False); mb.add(t[::-1], [(0, 1, 2)], [uv(IRON, .3, .3)]*3, [hx('#B0ACA4')]*3, smooth=False)
    mb.t = o
    for p in (P0, P1):
        with tint(mb, ST_WOOD): log(mb, Q, p+Vector((0, 0, -.32)), p+Vector((0, 0, .42)), .045, .04, seg=1)
        st_rope(mb, [p+Vector((0, 0, .38)), Vector((p.x, p.y*.6, 2.1))], .024)
    # assi accatastate, pedane, tavole cadute
    Q = st_sub(R)
    for row in range(3):
        for i in range(4-row//2): st_board(mb, R, (-3.55+i*.34+row*.05, .15+Q.uniform(-.1, .1), .66+row*.11), (-3.35+i*.34+row*.05, 1.75+Q.uniform(-.1, .1), .66+row*.11), .30, .09, col=Q.choice((ST_PALE, '#B8743E', '#A0602E')), side=(1, 0, 0))
    for i in range(7): st_board(mb, R, (-3.3+i*.34, -2.6, .07), (-3.12+i*.34, -1.55, .09), .30, .08)
    st_board(mb, R, (2.75, -1.2, .74), (3.95, -2.45, .06), .34, .09); st_board(mb, R, (3.0, -1.0, .76), (4.15, -2.1, .08), .2, .07)
    Q = st_sub(R)
    for i in range(30):
        a = 6.283*i/30; x, y = math.cos(a)*3.85*Q.uniform(.95, 1.08), math.sin(a)*2.25*Q.uniform(.95, 1.08)
        if -3.4 < x < -1.0 and y < 0: continue
        st_rock(mb, Q, (x, y, -.1), (Q.uniform(.3, .55), Q.uniform(.25, .4), .24+Q.uniform(0, .1)), rz=math.degrees(a)+90, cuts=3, moss=.4, rough=0, bev=0)
    st_grass(mb, R, [(-3.4, 1.9, .8), (-1.8, 1.85, .85), (.4, 1.8, .85), (2.6, 1.85, .85), (3.4, 1.2, .7), (3.5, -.8, .7), (-3.4, -1.0, .55), (2.2, -1.75, .38), (-1.6, -1.75, .38)], 1.1)
    st_ferns(mb, R, [(-3.85, .0, .1, .65), (2.9, 2.1, .4, .6), (3.9, -1.0, 0, .55), (.9, 2.3, 0, .5)])
    st_root(mb, [(4.4, 1.9, -.1), (3.7, 1.75, .6), (3.2, 1.4, .9), (2.7, 1.45, .5)], .16, .05)
    st_leaves(mb, R, -3.5, 3.5, -2.4, -1.4, 25)
    return mb, B
def forest_ruin_shrine_plinth(R):
    """Basamento di santuario: tre gradoni di scisto, ara al centro, pilastrino dietro e due monconi ai lati."""
    mb = MB(); B = []; up = Vector((0, 0, 1))
    for lv, (w, z, h) in enumerate(((4.6, -.1, .34), (3.85, .24, .24), (3.1, .48, .24))):
        Q = st_sub(R); d = .55; n = round(w/.85)
        for side in range(4):
            with put(mb, 0, 0, 0, 90*side):
                x = -w/2
                for i in range(n):
                    ww = (w-d)/n*1.0; xx = -w/2+(w-d)*(i+.5)/n
                    st_block(mb, Q, (xx, -w/2+d/2, z), (ww+.02, d, h+(.1 if lv else 0)*0), rz=Q.uniform(-1.5, 1.5), moss=.3, hang=.3, rough=0)
    Q = st_sub(R)
    for i in range(4):
        for j in range(4):
            st_block(mb, Q, (-1.0+.66*i+Q.uniform(-.02, .02), -1.0+.66*j, .42), (.66, .66, .30+Q.uniform(-.012, .012)), rz=Q.uniform(-2, 2), moss=.2, bev=.03 if (i in (0, 3) or j in (0, 3)) else 0, rough=0)
    for x in (-1.0, -.33, .33, 1.0):                                                               # nucleo nascosto
        st_block(mb, Q, (x, 0, -.1), (.66, 2.0, .55), bev=0, rough=0)
    V = [(sx*a, sy*a, z) for a, z in ((2.75, -.1), (1.55, .72)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    B.append(('mesh', V, [ST_QUADS[k] for k in range(6)]))                                         # tronco di piramide: si sale da ogni lato
    st_block(mb, R, (0, .15, .70), (1.15, 1.0, .18), moss=.3); st_slab(mb, R, (-.46, .46, -.26, .56, .86), (-.33, .33, -.13, .43, 1.14), moss=0, cuts=2); st_block(mb, R, (0, .15, 1.12), (1.0, .88, .26), moss=.9, hang=.4)
    B.append(((-.55, -.3, .7), (.55, .6, 1.4), 'rot', 0))
    def pill(x, y, z, h, w, broken):
        st_block(mb, R, (x, y, z), (w*1.35, w*1.35, .26), moss=.6)
        st_slab(mb, R, (x-w/2, x+w/2, y-w/2, y+w/2, z+.24), (x-w*.42, x+w*.42, y-w*.42, y+w*.42, z+h), moss=0, cuts=2)
        if broken:
            Q = st_sub(R)
            for i in range(4):
                a = i*1.57+.5; st_slab(mb, Q, (x+math.cos(a)*.08-.09, x+math.cos(a)*.08+.09, y+math.sin(a)*.08-.09, y+math.sin(a)*.08+.09, z+h-.08), (x+math.cos(a)*.1-.01, x+math.cos(a)*.1+.01, y+math.sin(a)*.1-.01, y+math.sin(a)*.1+.01, z+h+Q.uniform(.02, .2)), moss=0, cuts=0, col='#6A6A78')
        else: st_block(mb, R, (x, y, z+h), (w*1.5, w*1.5, .2), moss=.5); st_block(mb, R, (x, y, z+h+.2), (w*1.1, w*1.1, .14), moss=.8)
        B.append(((x-w*.7, y-w*.7, z), (x+w*.7, y+w*.7, z+h), 'rot', 0))
    pill(0, 1.35, .68, 1.75, .40, False); pill(-1.55, .15, .46, 1.35, .36, True); pill(1.55, .15, .46, 1.2, .36, True)
    Q = st_sub(R)
    for sg in (-1, 1):
        for sy in (-1, 1):
            st_slab(mb, Q, (sg*2.3-.22, sg*2.3+.22, sy*2.3-.22, sy*2.3+.22, -.12), (sg*1.85-.14, sg*1.85+.14, sy*1.85-.14, sy*1.85+.14, .62), moss=.7, cuts=2)
    for P_, r in (([(1.3, 1.6, .75), (2.1, 1.4, .55), (2.45, .9, .2), (3.0, .8, -.15)], .22), ([(2.2, 1.9, .4), (2.3, 2.45, .15), (2.0, 3.0, -.1)], .14), ([(-1.4, 1.7, .72), (-2.2, 1.6, .4), (-2.6, 1.9, -.1)], .17),
                  ([(-2.4, -.4, .2), (-2.3, -1.1, .35), (-2.7, -1.5, -.1)], .12), ([(2.45, -.9, .1), (2.2, -1.4, .4), (2.6, -2.0, -.1)], .11)):
        st_root(mb, P_, r, r*.3)
    Q = st_sub(R)
    for x, y in ((-1.9, -2.75), (1.4, -2.8), (2.4, -2.5), (-2.85, -.6), (2.9, -.2), (.3, -2.9)): st_block(mb, Q, (x, y, -.07), (Q.uniform(.35, .55), Q.uniform(.25, .4), .16), rz=Q.uniform(0, 90), moss=.3)
    for x, y, r in ((-2.3, -1.9, .7), (2.2, 1.9, .9), (-2.0, 2.1, .9), (2.4, -1.6, .6)):
        st_moss(mb, st_sub(R), [Vector((x+math.cos(a)*r, y+math.sin(a)*r, .03)) for a in (6.283*i/8 for i in range(8))], up, T=.07, hang=0)
    st_grass(mb, R, [(-2.5, -2.4), (-.6, -2.5), (2.5, -2.3), (-2.55, 1.0), (2.6, .2), (0, 2.5), (-1.2, -1.45, .5), (1.2, 1.2, .74)])
    st_ferns(mb, R, [(-2.6, 2.2, 0, .6), (2.7, 1.4, 0, .55), (1.0, 2.5, 0, .5)]); st_leaves(mb, R, -2.8, 2.8, -2.9, -2.35, 24); st_leaves(mb, R, -1.2, 1.2, -1.2, .0, 16, zf=lambda x, y: .75)
    return mb, B
def forest_ruin_wall_roots(R):
    """Muro diroccato di conci scuri stretto dalle radici di un ceppo di cedro spezzato."""
    mb = MB(); B = []; S = st_sub(R)
    path = [(-3.6, .9), (-2.2, .35), (-.6, .0), (1.0, .0), (2.4, .2)]
    hs = [2.35, 1.95, 1.3, 1.05, 1.5]; D = [0.]
    for a, b in zip(path, path[1:]): D.append(D[-1]+math.dist(a, b))
    def at(s):
        for i in range(len(path)-1):
            if s <= D[i+1] or i == len(path)-2:
                t = (s-D[i])/(D[i+1]-D[i]); a, b = path[i], path[i+1]; return lerp(a[0], b[0], t), lerp(a[1], b[1], t), math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), lerp(hs[i], hs[i+1], t)
    z = -.12; row = 0
    while z < 2.3:
        h = .34+S.uniform(-.03, .04); s = .0 if row % 2 else .28
        while s < D[-1]-.1:
            w = S.uniform(.46, .78); w = min(w, D[-1]-s); x, y, a, hm = at(s+w/2)
            if z+h*.5 < hm+S.uniform(-.22, .18):
                top = z+h*1.6 > hm
                if top or C.lod < 2 or row % 2 == 0: st_block(mb, R, (x+S.uniform(-.025, .025), y+S.uniform(-.04, .04), z), (w-.015, .62, h-.008), rz=a+S.uniform(-3, 3), moss=.95 if top else .07, bev=.03, rough=0, hang=.45)
                else: S.random()
            s += w
        z += h; row += 1
    for i in range(len(path)-1):
        a, b = path[i], path[i+1]; m = ((a[0]+b[0])/2, (a[1]+b[1])/2); ang = math.atan2(b[1]-a[1], b[0]-a[0]); L = math.dist(a, b); hm = (hs[i]+hs[i+1])/2-.1
        c, s = math.cos(ang), math.sin(ang); V = [(m[0]+c*u-s*v, m[1]+s*u+c*v, zz) for zz in (-.2, hm) for u, v in ((-L/2, -.33), (L/2, -.33), (L/2, .33), (-L/2, .33))]
        B.append(('mesh', V, [ST_QUADS[k] for k in range(6)]))
    # ceppo e radici a destra
    bark_log(mb, st_sub(R), (3.05, .35, -.2), (3.15, .4, 1.7), 1.0, .72, col='#9A4A2C', caps=(0, 0), seg=L3(3, 2, 1))
    Q = st_sub(R)
    for i in range(L3(13, 8, 5)):
        a = 6.283*i/L3(13, 8, 5); p = Vector((3.15+math.cos(a)*.58, .4+math.sin(a)*.58, 1.55)); h = Q.uniform(.15, .55)*(1.0+Q.random()*1.4*(math.sin(a) > .2))
        with tint(mb, Q.choice(('#9A4A2C', '#B8683C', '#7E3C26'))): log(mb, Q, p, p+Vector((math.cos(a)*.08, math.sin(a)*.08, h)), .2, .012, wob=.25, seg=1, ends=(0, 0))
    with tint(mb, ST_PALE): lathe(mb, [(.7, 1.68, .6), (.35, 1.85, .8), (0, 1.75, .5)], ENDS[0], (3.15, .4, 0), n=L3(12, 8, 5), wob=.25)
    B.append(((2.35, -.35, -.2), (3.85, 1.1, 2.4), 'rot', 0))
    for i, (P_, r) in enumerate((
            ([(2.6, -.2, 1.6), (1.9, -.55, 1.25), (1.0, -.5, 1.15), (.3, -.45, .6), (.1, -.7, .15), (-.4, -1.05, -.12)], .24),
            ([(2.8, -.45, 1.3), (2.55, -.95, .55), (2.0, -1.2, .12), (1.3, -1.6, -.12)], .27),
            ([(3.4, -.4, 1.4), (3.7, -1.0, .5), (3.6, -1.55, .1), (3.9, -2.0, -.12)], .28),
            ([(3.9, .2, 1.3), (4.5, -.1, .45), (5.3, -.35, -.12)], .28), ([(3.8, .9, 1.2), (4.3, 1.5, .4), (4.8, 2.0, -.12)], .25), ([(2.8, 1.2, 1.2), (2.4, 1.7, .3), (1.8, 2.3, -.12)], .23),
            ([(2.4, .05, 1.75), (1.4, .1, 1.5), (.5, .15, 1.35), (-.3, -.35, 1.0), (-1.0, -.45, .35), (-1.5, -.9, -.12)], .16),
            ([(-3.0, .65, 2.35), (-2.65, .2, 2.0), (-2.6, -.05, 1.0), (-2.95, -.25, .35), (-3.4, -.55, -.12)], .17), ([(-2.6, .1, 1.6), (-1.95, -.15, .9), (-2.0, -.35, .2), (-1.7, -.7, -.12)], .09),
            ([(1.6, -.4, 1.2), (1.45, -.45, .65), (1.8, -.75, .2)], .09))):
        st_root(mb, P_, r, r*.28)
    Q = st_sub(R)
    for i in range(16):
        x = Q.uniform(-3.8, 2.0); y = Q.uniform(-1.5, -.55)
        st_block(mb, Q, (x, y, -.08), (Q.uniform(.28, .62), Q.uniform(.25, .45), Q.uniform(.18, .32)), rz=Q.uniform(0, 180), tilt=(Q.uniform(-18, 18), Q.uniform(-12, 12)), moss=.35, bev=.03, rough=0)
    up = Vector((0, 0, 1))
    for x, y, r in ((-3.3, -.2, .8), (-1.4, -.8, .9), (.8, -1.0, .8), (3.2, -1.3, .9), (4.2, 1.0, .8), (-.5, .7, .8)):
        st_moss(mb, st_sub(R), [Vector((x+math.cos(a)*r, y+math.sin(a)*r*.7, .02)) for a in (6.283*i/8 for i in range(8))], up, T=.06, hang=0)
    st_ferns(mb, R, [(-3.9, .1, 0, .7), (-.9, -1.3, 0, .45), (.5, .6, 0, .55), (4.4, -1.1, 0, .6), (1.6, -.9, 0, .4)])
    st_grass(mb, R, [(-3.6, -.6), (-2.2, -1.0), (-.2, -1.2), (.9, -1.5), (2.9, -1.9), (4.6, .4), (-1.6, .6, 1.5), (-3.2, 1.1)]); st_leaves(mb, R, -3.6, 4.4, -2.1, -.9, 36)
    return mb, B
# ===================== tavola 105: terreno e sentieri
def st_needles(mb, R, x, y, rx, ry, k, z=.02, l=.13, cols=('#2E4A2A', '#42602E', '#55702C', '#8A6A2E', '#A0622C'), zf=None):
    """Aghi secchi e verdi sparsi: ognuno un triangolo sottile."""
    S = st_sub(R)
    for _ in range(L3(k, k//5, k//25)):
        a = S.uniform(0, 6.28); d = math.sqrt(S.random()); px, py = x+math.cos(a)*rx*d, y+math.sin(a)*ry*d; b = S.uniform(0, 6.28); L = l*S.uniform(.6, 1.4)*L3(1, 1.4, 2.4)
        p = Vector((px, py, (zf(px, py) if zf else z)+S.uniform(0, .018))); v = Vector((math.cos(b), math.sin(b), 0))*L/2; w = Vector((-v.y, v.x, 0))*.11*L3(1, 2, 3)
        with tint(mb, S.choice(cols)): mb.add([p-v-w, p-v+w, p+v+Vector((0, 0, S.uniform(0, .035)))], [(0, 2, 1)], [uv(W_PAINT[0], .4, .5)]*3, [1.]*3, smooth=False)
def st_rope_wood(mb, a, b, r):
    """Stelo sottile a tre lati."""
    d = (b-a).normalized(); x = d.orthogonal().normalized()*r; y = d.cross(x)
    mb.add([p+q for p in (a, b) for q in (x, -x*.5+y*.87, -x*.5-y*.87)], [(i, (i+1) % 3, 3+(i+1) % 3, 3+i) for i in range(3)], [uv(W_PAINT[0], .4, .5)]*6, [1.]*6)
def st_sprig(mb, R, p, az, L, col='#2F4B2A'):
    """Rametto di cedro: nervatura e aghi a pettine."""
    S = st_sub(R); p = Vector(p); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); P_ = [p+d*L*t+Vector((0, 0, L*(.18*t-.22*t*t))) for t in (i/4 for i in range(5))]
    if C.lod < 2:
        with tint(mb, '#6A4428'): [st_rope_wood(mb, a, b, .011) for a, b in zip(P_, P_[1:])]
    n = L3(18, 7, 3)
    for i in range(n):
        t = (i+.5)/n*3.999; a = P_[int(t)].lerp(P_[int(t)+1], t % 1); ln = L*.24*(1-.55*(i/n))
        for s in (-1, 1):
            tip = a+d*ln*.75+w*s*ln*.8+Vector((0, 0, S.uniform(-.02, .03))); e = d*L*.022*L3(1, 2, 3.5)
            q = [a-e, a+e, tip]
            with tint(mb, S.choice((col, '#3C5C30', '#26402A', '#4E6A2E'))):
                mb.add(q if s < 0 else q[::-1], [(0, 1, 2)], [uv(W_PAINT[0], .4, .5)]*3, [1.]*3, smooth=False)
                if C.lod == 0: mb.add([v-Vector((0, 0, .006)) for v in (q[::-1] if s < 0 else q)], [(0, 1, 2)], [uv(W_PAINT[0], .4, .5)]*3, [.6]*3, smooth=False)
def st_cone(mb, R, p, az, L, r, pitch=.12):
    """Pigna: fuso di squame legnose sovrapposte."""
    S = st_sub(R); p = Vector(p); d = Vector((math.cos(az), math.sin(az), pitch)).normalized(); x = Vector((-math.sin(az), math.cos(az), 0)); y = d.cross(x)
    rows, n = L3((7, 8), (5, 6), (3, 4)); rad = lambda t: r*math.sin(math.pi*(.12+.83*t))**.8
    with tint(mb, '#5A2E1C'), st_lod(1): log(mb, S, p, p+d*L*.94, r*.45, r*.12, seg=2, ends=(0, 0))
    for j in range(rows):
        t = j/rows
        for i in range(n):
            a = 6.283*(i+.5*(j % 2))/n; o = x*math.cos(a)+y*math.sin(a); s = x*(-math.sin(a))+y*math.cos(a); c = p+d*L*t; w = rad(t)*6.28/n*.62
            q = [c+o*rad(t)*.35-s*w*.5, c+o*rad(t)*.35+s*w*.5, c+d*L*.09+o*rad(t)*1.02+s*w*.55, c+d*L*.14+o*rad(t)*1.12, c+d*L*.09+o*rad(t)*1.02-s*w*.55]
            if (q[1]-q[0]).cross(q[3]-q[0]).dot(o+d*.2) < 0: q = q[::-1]
            with tint(mb, S.choice(('#8E4A28', '#A0582E', '#7A3E22'))): mb.add(q, [(0, 1, 2, 3, 4)], [uv(W_PAINT[0], .2+.1*k, .5) for k in range(5)], [.55, .55, 1., 1.15, 1.], smooth=False)
def st_bark_strip(mb, R, p, az, L, w, curl=.3, lift=.0, tilt=0., col=None):
    """Strappo di corteccia: nastro sfrangiato, rosso fuori e chiaro sotto."""
    S = st_sub(R); col = col or S.choice(('#9A4428', '#A85030', '#7E3822', '#B4683C', '#D8A468')); p = Vector(p); d = Vector((math.cos(az), math.sin(az), math.sin(tilt))).normalized(); x = Vector((-math.sin(az), math.cos(az), 0))
    n = L3(7, 4, 2); A, Bq = [], []; sd = S.uniform(0, 90); bow = S.uniform(-.2, .2)
    for i in range(n+1):
        t = i/n; ww = w*(.12+.9*math.sin(math.pi*(.1+.82*t))**.7)*(1+.45*n3((t*5, sd, 0), 1.)); c = p+d*L*(t-.5)+x*L*bow*math.sin(math.pi*t)+Vector((0, 0, lift+curl*L*.25*math.sin(math.pi*t)**2*S.uniform(.6, 1.1)))
        A.append(c-x*ww/2+Vector((0, 0, curl*ww*.5))); Bq.append(c+x*ww/2+Vector((0, 0, curl*ww*.25)))
    V = A+Bq; m = n+1; F = [(i, i+1, m+i+1, m+i) for i in range(n)]
    with tint(mb, col):
        for g, o, k in ((False, .012, 1.05), (True, 0, .62)):
            FF = [f[::-1] for f in F] if st_nrm([V[0], V[1], V[m+1], V[m]]).z < 0 else F
            mb.add([v+Vector((0, 0, o)) for v in V], [f[::-1] for f in FF] if g else FF, [uv(W_PAINT[1], .1+.8*(i % m)/n, .2+.5*(i//m)) for i in range(2*m)], [k*(1.+.18*(i//m)) for i in range(2*m)], smooth=False)
def st_twig(mb, R, p, az, L, r=.022, col='#6A4228'):
    S = st_sub(R); p = Vector(p); d = Vector((math.cos(az), math.sin(az), 0)); w = Vector((-d.y, d.x, 0)); P_ = [p+d*L*(t-.5)+w*S.gauss(0, L*.05) for t in (0, .34, .68, 1.)]
    with tint(mb, col), st_lod(1):
        for a, b in zip(P_, P_[1:]): log(mb, S, a, b, r, r*.82, wob=.18, seg=1, ends=(0, r > .02))
        for i in (1, 2): log(mb, S, P_[i], P_[i]+(d*.6+w*S.choice((-1, 1))).normalized()*L*S.uniform(.16, .3)+Vector((0, 0, .02)), r*.65, r*.25, seg=1, ends=(0, 0))
def st_pebbles(mb, R, x, y, rx, ry, k, s=.10, col=None):
    S = st_sub(R)
    for _ in range(L3(k, k//2, k//5)):
        q = st_sub(S); sz = s*q.uniform(.5, 1.4); st_rock(mb, q, (x+q.uniform(-rx, rx), y+q.uniform(-ry, ry), -.02), (sz*1.3, sz, sz*.6), rz=q.uniform(0, 180), cuts=3, col=col or q.choice(('#4E5A56', '#5C6660', '#48525E')), rough=0, bev=0)
def st_log_plank(mb, R, x, y0, y1, z, w, t=.16, col=None):
    """Traversa di mezzo tronco squadrato lungo Y, con le teste ad anelli."""
    S = st_sub(R); col = col or S.choice(('#A4502A', '#96482A', '#B05E30', '#8A4026'))
    with tint(mb, col): plank(mb, S, (x, (y0+y1)/2, z-t/2), (w, y1-y0, t), Matrix.Rotation(S.gauss(0, .012), 4, 'Z'), long=1, bev=.04)
    for y, sg in ((y0, -1), (y1, 1)):
        n = 7; hw, ht = w*.47, t*.47; q = [Vector((x+math.cos(6.283*i/n)*hw, y+sg*.012, z-t/2+math.sin(6.283*i/n)*ht*1.05)) for i in range(n)]
        if sg > 0: q = q[::-1]
        with tint(mb, '#9E6440'): mb.add(q, [tuple(range(n))], [uv(ENDS[0], .5+.45*math.cos(6.283*i/n), .5+.45*math.sin(6.283*i/n)) for i in range(n)], [.95]*n, smooth=False)
def st_walk(mb, R, x0, x1, wide, z, pegs=True):
    """Passerella: traverse di tronco accostate su due longheroni."""
    S = st_sub(R)
    for y in (-wide*.32, wide*.32):
        with tint(mb, ST_DARK): log(mb, st_sub(R), (x0-.12, y, z-.26), (x1+.12, y, z-.26), .11, .11, wob=.06, seg=2)
    x = x0;
    while x < x1-.1:
        w = S.uniform(.27, .37); w = x1-x if x1-x-w < .2 else w
        st_log_plank(mb, R, x+w/2, -wide/2+S.uniform(-.09, .05), wide/2+S.uniform(-.05, .09), z+S.uniform(-.015, .01), w-.018)
        x += w
    if pegs:
        for x in (x0+.18, x1-.18):
            for y in (-wide*.4, wide*.4):
                with tint(mb, ST_WOOD): log(mb, st_sub(R), (x, y, z-.05), (x, y, z+.17), .06, .052, wob=.1, seg=1)
def forest_trail_plank_walk(R):
    """Modulo di passerella di 4 x 2 m, piano a 0,30 m: ripetibile lungo X."""
    mb = MB(); st_walk(mb, R, -2, 2, 2.0, .30)
    for x, sg in ((1.82, -1), (1.82, 1)): st_lash(mb, x, sg*.8, .33, .075, 3); st_rope(mb, [Vector((x-.07, sg*.8, .33)), Vector((x+.02, sg*1.06, .26)), Vector((x+.05, sg*1.08, .02))], .028)
    for x, y in ((-2.05, -.95), (2.1, .9), (-1.9, 1.05)): st_rock(mb, R, (x, y, -.08), (.45, .4, .26), rz=x*30, cuts=5, moss=.9, rough=0)
    st_grass(mb, R, [(-2.1, -1.1), (-.9, -1.15), (.6, 1.12), (2.15, -.95), (2.1, 1.1), (-2.1, .3)], .8); st_needles(mb, R, 0, 0, 1.9, .9, 130, z=.315)
    return mb, [((-2, -1, -.2), (2, 1, .30), 'rot', 0)]
def forest_trail_beam_walk(R):
    """Passerella stretta: grosso trave di cedro a terra con traversine corte sopra. 4 x 0,85 m."""
    mb = MB(); S = st_sub(R)
    with tint(mb, '#8A4428'): plank(mb, S, (0, 0, .18), (3.9, .62, .40), long=0, bev=.11)
    for sg in (-1, 1):
        q = [Vector((sg*1.962, math.cos(6.283*i/10)*.26, .18+math.sin(6.283*i/10)*.17)) for i in range(10)]
        with tint(mb, '#9E6440'): mb.add(q if sg > 0 else q[::-1], [tuple(range(10))], [uv(ENDS[0], .5+.45*math.cos(6.283*i/10), .5+.45*math.sin(6.283*i/10)) for i in range(10)], [.95]*10, smooth=False)
    x = -1.92
    while x < 1.85:
        w = S.uniform(.26, .34)
        with tint(mb, S.choice(('#A4502A', '#96482A', '#B05E30'))): plank(mb, S, (x+w/2, S.uniform(-.03, .03), .43+S.uniform(-.008, .008)), (w-.025, .86+S.uniform(-.05, .05), .09), Matrix.Rotation(S.gauss(0, .025), 4, 'Z'), long=1, bev=.02)
        x += w
    for x in (-1.6, 1.65):
        with tint(mb, ST_WOOD): log(mb, S, (x, .1, .42), (x, .1, .60), .055, .048, seg=1)
    for x in (-1.3, .9):
        with tint(mb, ST_DARK): log(mb, st_sub(R), (x, -.30, .16), (x, -.36, .16), .07, .06, seg=1, ends=(0, 1))
    st_grass(mb, R, [(-1.9, -.42), (.3, -.45), (1.9, .42), (-.8, .45)], .6); st_needles(mb, R, 0, 0, 2.2, .7, 90)
    return mb, [((-1.97, -.43, -.1), (1.97, .43, .475), 'rot', 0)]
def forest_trail_bridgehead(R):
    """Testa di passerella della tavola: assito di 3,6 x 2 m, due pali con la corda e un cordolo di conci che gira attorno."""
    mb = MB(); st_walk(mb, R, -1.6, 2.0, 2.0, .30, pegs=False)
    a = st_post(mb, R, -1.72, -.72, 1.32, .14, col='#8A4A2C'); b = st_post(mb, R, -1.72, .82, 1.32, .14, col='#8A4A2C')
    st_rope(mb, sag((a.x, a.y, 1.03), (b.x, b.y, 1.03), .2), .042)
    for x, y in ((1.75, -.82), (1.75, .82)):
        with tint(mb, ST_WOOD): log(mb, st_sub(R), (x, y, .2), (x, y, .52), .07, .06, seg=1)
        st_lash(mb, x, y, .34, .082, 3)
    st_rope(mb, [Vector((-1.6, -.8, 1.0)), Vector((-1.2, -.95, .36)), Vector((-.4, -.9, .34)), Vector((.3, -.7, .34))], .032)
    S = st_sub(R)
    for i, (x, y, rz) in enumerate(((-2.1, -.95, 90), (-2.12, -.3, 90), (-2.12, .35, 90), (-2.1, 1.0, 90), (-1.65, -1.3, 0), (-1.0, -1.3, 0), (-.35, -1.3, 2), (-1.7, 1.32, 0), (-1.05, 1.33, 0))):
        st_block(mb, R, (x, y, -.1), (.66, .42, .56), rz=rz+S.uniform(-4, 4), moss=.85, col=S.choice(('#3E5050', '#475656')), hang=.6)
    st_grass(mb, R, [(-2.45, -1.0), (-.1, -1.45), (.8, 1.2), (2.1, -1.05), (-2.4, 1.2), (1.6, 1.15)], .8); st_needles(mb, R, .2, 0, 1.7, .9, 120, z=.315)
    st_ferns(mb, R, [(.0, -1.5, 0, .4)])
    return mb, [((-1.6, -1, -.2), (2.0, 1, .30), 'rot', 0), ((-2.35, -1.2, -.2), (-1.9, 1.2, .46), 'rot', 0), ((-2.0, -1.5, -.2), (-.05, -1.1, .46), 'rot', 0), ((-2.0, 1.12, -.2), (-.7, 1.55, .46), 'rot', 0)]
def forest_trail_log_steps(R):
    """Gradini di tronco fra le radici: tre alzate da 0,24 m, largo 2,2 m, lungo 4,4 m (sale verso +Y)."""
    mb = MB(); up = Vector((0, 0, 1)); run = .85; rise = .24
    def zf(x, y): return .02 if y < -.4 else min(3, int((y+.4)/run)+1)*rise+.005
    for i in range(3):
        y = -.4+i*run; z = (i+1)*rise
        bark_log(mb, st_sub(R), (-1.25, y+.13, z-.155), (1.25, y+.13, z-.135), .165, .155, col=('#8E4428', '#9A4C2C', '#86402A')[i], seg=2)
        S = st_sub(R); y2 = y+run+.1 if i < 2 else 2.2
        pts = [(-1.1, y+.2), (-.4, y+.18), (.4, y+.22), (1.1, y+.2), (1.1, y2), (.2, y2+.04), (-1.1, y2)]
        V = [Vector((x, yy, z-.012+S.uniform(-.008, .008))) for x, yy in pts]
        with tint(mb, '#3E3424'):
            mb.add(V, [tuple(range(len(V)))], [uv(PLASTER, tri_wave(v.x/1.4), tri_wave(v.y/1.1)) for v in V], [.95]*len(V), smooth=False)
            mb.add([V[0], V[3], Vector((1.1, y+.2, -.05)), Vector((-1.1, y+.2, -.05))], [(3, 2, 1, 0)], [uv(PLASTER, .1, .1), uv(PLASTER, .9, .1), uv(PLASTER, .9, .4), uv(PLASTER, .1, .4)], [.6]*4, smooth=False)
        for sg in (-1, 1):
            with tint(mb, '#342C20'): mb.add([(sg*1.1, y+.2, -.05), (sg*1.1, y2, -.05), (sg*1.1, y2, z-.012), (sg*1.1, y+.2, z-.012)], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], [uv(PLASTER, .1, .1), uv(PLASTER, .9, .1), uv(PLASTER, .9, .4), uv(PLASTER, .1, .4)], [.7]*4, smooth=False)
    for sg in (-1, 1):
        st_root(mb, [(sg*1.5, 2.45, .92), (sg*1.2, 1.7, .78), (sg*1.38, .85, .52), (sg*1.15, .1, .28), (sg*1.45, -.65, .04), (sg*1.3, -1.15, -.12)], .19, .05, '#76402A')
        st_root(mb, [(sg*1.3, 1.0, .6), (sg*1.75, .5, .22), (sg*2.1, .55, -.1)], .11, .035, '#76402A')
        for x, y, z in ((1.42, 2.1, 1.02), (1.27, 1.25, .84), (1.3, .5, .55), (1.3, -.3, .28)):
            st_moss(mb, st_sub(R), [Vector((sg*x+dx, y+dy, z)) for dx, dy in ((-.14, -.3), (.14, -.3), (.14, .3), (-.14, .3))], up, T=.06, hang=.6)
        for y, z, s in ((2.0, .75, .75), (1.0, .42, .55), (.0, .1, .42)):
            st_rock(mb, R, (sg*1.55, y, -.1), (s, s*1.1, z+.1), rz=sg*20+y*40, cuts=6, moss=1., col='#3E5050')
    st_needles(mb, R, 0, 1.0, 1.1, 1.2, 520, zf=zf)
    st_needles(mb, R, 0, -1.3, 1.1, .9, 380)
    with put(mb, 0, -1.35, 0): st_patch(mb, R, 1.15, .95, .025, lambda x, y: .012*n3((x*4, y*4, 5), 1.), '#35321F')
    for k in range(3): st_cone(mb, R, ((-.7, .5, .9)[k], (-1.4, .1, 1.6)[k], ((.06, .28, .76)[k])), k*2.1, .14, .045)
    st_ferns(mb, R, [(-1.85, 1.9, 0, .65), (1.9, 1.5, 0, .6), (1.75, -.3, 0, .42)]); st_grass(mb, R, [(-1.7, -.2), (1.7, .2), (-1.5, 2.3, 1.0), (1.5, 2.3, 1.0), (-1.25, -1.6)], .7)
    return mb, [((-1.2, -.55, -.2), (1.2, 1.75, .02), .03, .74), ((-1.2, 1.75, -.2), (1.2, 2.2, .72), 'rot', 0), ((-1.8, -.5, -.2), (-1.15, 2.4, .5), 'rot', 0), ((1.15, -.5, -.2), (1.8, 2.4, .5), 'rot', 0)]
def forest_trail_kerb_dressed(R):
    """Cordolo di conci squadrati muschiati, 2,4 x 0,45 x 0,55 m: ripetibile lungo X."""
    mb = MB(); S = st_sub(R)
    for row, (z, h, x) in enumerate(((-.08, .34, -1.2), (.26, .28, -1.2))):
        ws = (.62, .55, .68, .55) if row == 0 else (.4, .66, .58, .5, .26)
        for w in ws:
            st_block(mb, R, (x+w/2, S.uniform(-.02, .02), z), (w-.012, .44-.04*row, h), rz=S.uniform(-2, 2), moss=.9 if row else .1, col=S.choice(('#364A4A', '#3E5252', '#44524E')), rough=.008, hang=.55); x += w
    st_grass(mb, R, [(-1.1, -.26), (-.2, -.28), (.9, .27), (.4, -.27)], .5); st_pebbles(mb, R, 0, -.34, 1.1, .07, 9, .07)
    return mb, [((-1.2, -.23, -.2), (1.2, .23, .54), 'rot', 0)]
def forest_trail_kerb_rough(R):
    """Cordolo di massi grezzi muschiati, 2,4 x 0,7 x 0,7 m, con sassi caduti."""
    mb = MB(); B = []; S = st_sub(R)
    for x, w, h in ((-.92, .72, .62), (-.25, .7, .74), (.4, .62, .55), (.95, .55, .46)):
        B.append(st_rock(mb, R, (x, S.uniform(-.04, .04), -.1), (w, .55, h), rz=S.uniform(-12, 12), cuts=4, depth=(.05, .16), moss=1., col=S.choice(('#3A4A4C', '#425252', '#4A5458')), hang=.7))
    for x, y, s in ((-1.25, -.22, .34), (.1, -.42, .3), (1.25, -.18, .38), (.75, -.4, .22), (-.7, -.4, .24), (-.55, .3, .3)): st_rock(mb, R, (x, y, -.07), (s*1.2, s, s*.8), rz=x*70, cuts=5, moss=.7, rough=0)
    st_grass(mb, R, [(-1.35, .1), (-.5, -.45), (.45, -.45), (1.4, .1), (.2, .35)], .6)
    return mb, B
def forest_trail_rope_posts(R):
    """Due pali di cedro con la corda in bando, interasse 2,2 m, alti 1,1 m: ripetibili lungo X."""
    mb = MB()
    a = st_post(mb, R, -1.1, 0, 1.08, .13, col='#7E4A2E'); b = st_post(mb, R, 1.1, 0, 1.12, .13, col='#7E4A2E')
    for p in (a, b): st_lash(mb, p.x, p.y, p.z-.34, .148, 4)
    st_rope(mb, sag((a.x+.1, a.y, a.z-.28), (b.x-.1, b.y, b.z-.3), .24), .045)
    st_rope(mb, sag((b.x+.1, b.y, b.z-.3), (1.55, -.05, .7), .05), .045)
    st_grass(mb, R, [(-1.1, -.15), (-1.0, .15), (1.1, -.15), (1.2, .12)], .9); st_pebbles(mb, R, 0, 0, 1.3, .2, 7, .08); st_needles(mb, R, 0, 0, 1.4, .4, 100)
    return mb, [((x-.14, -.14, -.2), (x+.14, .14, 1.1), 'rot', 0) for x in (-1.1, 1.1)]
def forest_trail_root_edge(R):
    """Ciglio basso di terra, radici, muschio e sassolini: 2,6 m."""
    mb = MB(); up = Vector((0, 0, 1)); S = st_sub(R)
    for i in range(5):
        x = -1.05+i*.52
        st_rock(mb, R, (x, .06, -.1), (.66, .5, .30+S.uniform(-.04, .08)), rz=S.uniform(-8, 8), cuts=5, col='#4A3A2A', rough=.1)
        st_moss(mb, st_sub(R), [Vector((x+dx, dy, .21)) for dx, dy in ((-.3, -.15), (.3, -.15), (.3, .28), (-.3, .28))], up, T=.09, hang=.5)
    for P_, r in (([(-1.4, .15, .1), (-.6, -.12, .2), (.1, -.18, .15), (.7, -.32, .1), (1.45, -.4, -.06)], .085), ([(-.3, -.05, .24), (.3, -.3, .12), (.35, -.55, -.05)], .06), ([(1.35, .1, .15), (.7, -.1, .22), (.2, .05, .27)], .06), ([(.7, -.28, .1), (1.0, -.55, -.05)], .04), ([(-.8, -.1, .19), (-1.0, -.45, -.05)], .04)):
        st_root(mb, P_, r, r*.35, '#8E482C')
    st_pebbles(mb, R, 0, -.42, 1.3, .14, 14, .08); st_grass(mb, R, [(-1.35, -.05), (-.5, .3, .15), (.6, .3, .15), (1.35, .0)], .6); st_needles(mb, R, 0, -.3, 1.4, .3, 110)
    return mb, [((-1.3, -.2, -.2), (1.3, .3, .24), 'rot', 0)]
def forest_trail_litter_heap(R):
    """Mucchio di pigne, scaglie di corteccia e rametti di cedro (1,8 m)."""
    mb = MB(); S = st_sub(R)
    with put(mb, 0, 0, .003): mound(mb, st_sub(R), 0, 0, .62, .48, .14, '#4A3420')
    for i in range(9): a = 6.283*i/9+S.uniform(-.2, .2); st_sprig(mb, R, (math.cos(a)*.22, math.sin(a)*.18, .06+S.uniform(0, .05)), a, S.uniform(.55, .8))
    for i in range(22): a = S.uniform(0, 6.28); d = S.uniform(0, .55); st_bark_strip(mb, R, (math.cos(a)*d, math.sin(a)*d*.75, .05+(.55-d)*.22), S.uniform(0, 6.28), S.uniform(.22, .55), S.uniform(.05, .13), curl=S.uniform(.1, .7), tilt=S.uniform(-.25, .25))
    st_bark_strip(mb, R, (-.02, .2, .38), 2.1, .85, .18, .35, tilt=.62, col='#A84A2C'); st_bark_strip(mb, R, (.22, .12, .26), -.45, .9, .2, .3, tilt=-.28, col='#96402A'); st_bark_strip(mb, R, (-.1, -.2, .2), .2, .55, .11, .4, col='#E0B070')
    st_cone(mb, R, (-.62, -.22, .13), .35, .36, .12); st_cone(mb, R, (-.3, .12, .2), 2.5, .34, .11, .45)
    st_needles(mb, R, 0, 0, .9, .7, 260)
    st_grass(mb, R, [(-.5, .4), (.6, -.3)], .4)
    return mb, []
def forest_trail_litter_scatter(R):
    """Minuteria sparsa: pigna, ramo, ciocco, scaglie, sassolini e stecchi (2,4 x 1,4 m)."""
    mb = MB(); S = st_sub(R)
    st_cone(mb, R, (-.95, .2, .09), .25, .32, .09)
    st_twig(mb, R, (-.2, .42, .06), .25, .62, .04, '#4E3A24');
    with tint(mb, '#8A5030'): log(mb, st_sub(R), (.55, .35, .11), (.92, .26, .11), .11, .11, wob=.12, seg=2)
    for x, y, az in ((-.55, -.25, .3), (.05, -.05, 2.6), (.4, -.12, .9), (.75, -.4, -.4), (-.8, -.45, 1.7)): st_bark_strip(mb, R, (x, y, .025), az, S.uniform(.24, .46), S.uniform(.06, .1), curl=.3)
    for i in range(9): st_twig(mb, R, (.75+S.uniform(-.2, .2), -.4+S.uniform(-.1, .1), .02+i*.006), S.uniform(-.5, .5), S.uniform(.3, .55), .011)
    st_pebbles(mb, R, -.05, -.45, .35, .12, 6, .13)
    for x, y, a in ((-1.1, -.3, 3.5), (.1, .15, .2), (1.05, .05, 1.2)): st_needles(mb, R, x, y, .22, .18, 40)
    st_grass(mb, R, [(-.3, .0), (.9, .1)], .25)
    return mb, []
def st_patch(mb, R, rx, ry, h, fz, col, uvk=1.4, shade=None):
    """Toppa di terreno piatta dall'orlo sfrangiato: fz(x, y) = rilievo in piu'."""
    n, m = L3(56, 26, 12), L3(16, 8, 3); sd = st_sub(R).uniform(0, 90); o = getattr(mb, 't', None); mb.t = None
    edge = lambda a: (abs(math.cos(a))**2.6+abs(math.sin(a))**2.6)**(-1/2.6)*(1+.14*n3((math.cos(a)*3, math.sin(a)*3, sd), 1.6)+.06*n3((math.cos(a)*11, math.sin(a)*11, sd), 1.))
    V = [Vector((0, 0, h+fz(0, 0)))]
    for j in range(1, m+1):
        t = j/m
        for i in range(n):
            a = 6.283*i/n; e = edge(a); x, y = math.cos(a)*rx*t*e, math.sin(a)*ry*t*e
            V.append(Vector((x, y, (h+fz(x, y))*(1-t**5)+.004)))
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(m-1) for i in range(n)]
    base = hx(col); cs = []
    for p in V:
        k = 1+.35*n3((p.x*2.2, p.y*2.2, sd), 1.)+(shade(p) if shade else 0); cs.append(tuple(min(1, q*k) for q in base))
    mb.add(V, F, [uv(PLASTER, tri_wave(p.x/uvk), tri_wave(p.y/uvk*1.7)) for p in V], cs, smooth=True); mb.t = o
def forest_trail_needle_carpet(R):
    """Tappeto di aghi scuri, 4,2 x 2 m: si cammina sopra (senza collisione propria)."""
    mb = MB(); fz = lambda x, y: .015*n3((x*3, y*3, 1), 1.)
    st_patch(mb, R, 2.1, 1.0, .03, fz, '#263022')
    st_needles(mb, R, 0, 0, 2.3, 1.12, 1500, z=.04, l=.15, cols=('#22381F', '#304A24', '#465C28', '#6A5224', '#8E6A30'))
    for i, (x, y) in enumerate(((-1.4, .3), (.5, -.55), (1.5, .35), (.1, .5))): st_cone(mb, R, (x, y, .065), i*1.9, .12, .04)
    st_twig(mb, R, (-.6, -.3, .06), .7, .5); st_grass(mb, R, [(-2.0, .5), (1.9, -.6), (.2, 1.0)], .3)
    return mb, []
def forest_trail_sawdust(R):
    """Sentiero di segatura chiara, 4,2 x 1,8 m."""
    mb = MB(); fz = lambda x, y: .02*n3((x*2.4, y*2.4, 4), 1.)
    st_patch(mb, R, 2.1, .9, .04, fz, '#D89C58')
    S = st_sub(R)
    for i in range(L3(620, 130, 20)):
        a = S.uniform(0, 6.28); d = S.random()**.55; x, y = math.cos(a)*2.25*d, math.sin(a)*1.0*d; s = S.uniform(.025, .075)*L3(1, 1.5, 3)
        b = S.uniform(0, 6.28); u = Vector((math.cos(b), math.sin(b), 0))*s; w = Vector((-u.y, u.x, 0))*.45; p = Vector((x, y, .055+fz(x, y)*(1-d**5)-(.04 if d > .93 else 0)))
        with tint(mb, S.choice(('#E8B06A', '#F4C888', '#C8854A', '#FFD89A', '#A86A38'))): mb.add([p-u, p-w, p+u+Vector((0, 0, S.uniform(0, .02))), p+w], [(0, 1, 2, 3)], [uv(W_PAINT[0], .4, .5)]*4, [1.]*4, smooth=False)
    for x, y, az in ((-1.3, .35, .4), (-.2, -.4, 2.0), (.9, .2, -.7)): st_bark_strip(mb, R, (x, y, .075), az, .32, .06, .5, col='#7A3A22')
    for x, y, az in ((.4, .45, 1.), (1.4, -.15, 3.), (1.6, .25, .2)): st_cone(mb, R, (x, y, .085), az, .12, .04)
    st_sprig(mb, R, (-1.0, -.6, .06), .5, .45); st_sprig(mb, R, (1.1, -.35, .06), 2.6, .35); st_grass(mb, R, [(-2.05, -.4), (1.6, .75)], .3)
    return mb, []
def forest_trail_mud_ruts(R):
    """Fango scuro con i solchi dei tronchi trascinati, 4,4 x 2,2 m."""
    mb = MB(); cr = (-.40, .38); yy = lambda x, y: y+.09*math.sin(x*1.3)
    def fz(x, y):
        r = sum(-.06*math.exp(-((yy(x, y)-c)/.14)**2)+.055*math.exp(-((abs(yy(x, y)-c)-.25)/.09)**2) for c in cr)
        return r+.028*n3((x*5.5, y*5.5, 2), 1.)+.02*n3((x*11, y*11, 8), 1.)
    def sh(p):
        k = sum(-.55*math.exp(-((yy(p.x, p.y)-c)/.12)**2)+.55*math.exp(-((abs(yy(p.x, p.y)-c)-.24)/.08)**2) for c in cr)
        return k+.5*n3((p.x*6, p.y*6, 3), 1.)
    st_patch(mb, R, 2.2, 1.1, .09, fz, '#43342A', 1.1, shade=sh)
    S = st_sub(R)
    for i in range(L3(70, 24, 6)):
        x, y = S.uniform(-1.9, 1.9), S.uniform(-.9, .9); s = S.uniform(.04, .11)
        st_rock(mb, S, (x, y, max(.005, .05+fz(x, y))), (s*1.4, s, s*.55), rz=S.uniform(0, 180), cuts=2, col=S.choice(('#44362A', '#362C22', '#4E3E2C')), rough=0, bev=0)
    st_pebbles(mb, R, 0, 0, 2.0, .95, 14, .09); st_needles(mb, R, 0, 0, 2.1, 1.0, 320, z=.09, cols=('#6A4A24', '#8E6A30', '#304024', '#A87838'))
    st_grass(mb, R, [(-2.0, .7), (1.7, -.85), (.4, 1.05)], .35)
    return mb, []
def st_cull(mb):
    """Toglie le facce del tutto sepolte dentro un altro blocco: non si vedono e pesano."""
    S = getattr(mb, 'solids', None)
    if not S: return
    deep = [any(all(n.dot(p)-d < -.3 for n, d in pl) for pl in S) for p in mb.v]
    keep = [i for i, f in enumerate(mb.f) if not all(deep[j] for j in f)]
    for a in ('f', 'uv', 'm', 'sm'): v = getattr(mb, a); setattr(mb, a, [v[i] for i in keep])
def st_piece(fn, seed):
    """Seme fisso e niente ciuffi automatici: le scatole escono girate di zero gradi."""
    name = fn.__name__
    def go(R):
        ST_CFG.clear(); ST_CFG.update(leaf=1., crag=name.startswith(('forest_rock_', 'forest_slab_', 'forest_trail_kerb_rough')), hi=name.startswith(('forest_rock_', 'forest_slab_', 'forest_ruin_', 'forest_trail_kerb_', 'forest_trail_bridge')), dens=20., angle=17.)
        ST_CFG.update(ST_PER.get(name, {}))
        mb, b = fn(random.Random(seed)); st_cull(mb); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
ST_RUIN = dict(dens=4., cap=16, lean=True, drapes=2, leaf=.6, step=.34, sides=8)
ST_PER = {'forest_ruin_tree_platform': ST_RUIN, 'forest_ruin_saw_pit': ST_RUIN, 'forest_ruin_shrine_plinth': ST_RUIN, 'forest_ruin_wall_roots': ST_RUIN, 'forest_trail_log_steps': dict(dens=8., lean=True, drapes=3, step=.3, sides=8), 'forest_rock_root_cliff': dict(grid=2.1, dens=1.8, cap=9, lean=True, cracks=.06, step=.42, sides=8, leaf=.6, drapes=3), 'forest_rock_stairs': dict(grid=5., dens=9., leaf=.8, drapes=7), 'forest_slab_arch': dict(grid=4.5, dens=2.8, cap=12, lean=True, cracks=.12, drapes=3, leaf=.6, step=.34, sides=8)}
STONES_KIT_ = (forest_rock_root_cliff, forest_rock_rooted_boulder, forest_rock_stairs, forest_slab_arch, forest_rock_flat_slab, forest_rock_shards,
               forest_ruin_tree_platform, forest_ruin_saw_pit, forest_ruin_shrine_plinth, forest_ruin_wall_roots,
               forest_trail_plank_walk, forest_trail_beam_walk, forest_trail_bridgehead, forest_trail_log_steps, forest_trail_kerb_dressed, forest_trail_kerb_rough,
               forest_trail_rope_posts, forest_trail_root_edge, forest_trail_litter_heap, forest_trail_litter_scatter, forest_trail_needle_carpet, forest_trail_sawdust, forest_trail_mud_ruts)
STONES_NAMES_ = [f_.__name__ for f_ in STONES_KIT_]
CEDAR_STONES = dict({n_: st_piece(f_, 9100+k_*17) for k_, (n_, f_) in enumerate(zip([f_.__name__ for f_ in STONES_KIT_], STONES_KIT_))})
# le sei grandi rocce della tavola 100 hanno una seconda versione (tondeggiante e fratturata)
exec(compile(open(f"{HERE}/cedar_rocks.py").read(), "cedar_rocks.py", "exec"), globals())
