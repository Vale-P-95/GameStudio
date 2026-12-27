# ---------- Cedar Deep: masso con radici (forest_rock_rooted_boulder), tavola concept 100, quarta versione.
# Si carica subito dopo cedar_stones.py (che carica cedar_rocks.py): ridefinisce solo questo costruttore.
# Pietra: scisto a banchi. Pochi blocchi tagliati da piani di frattura, tutti con la stessa giacitura (strati inclinati di
# RB_DIP gradi verso destra), una spaccatura che stacca il blocco di destra, schegge mezze sepolte. Niente forme tonde.
# Radici: una radice madre sale dal terreno dietro, scavalca la cresta e si divide; i rami seguono spaccatura, gradini
# e spigoli, si assottigliano ed entrano nel terreno. Nessuna radice nasce dal nulla.
RB_NAME = 'forest_rock_rooted_boulder'
RK_PIECES[RB_NAME] = dict(amp=.45, round_=.12, cell=.6, dens=(34., 5., 2.), moss=(42., 10., 5.), cap=(520, 110, 45))
RB_DIP, RB_DIP_TO = 17., -28.                                              # inclinazione degli strati e verso (gradi, 0 = destra, -90 = fronte)

# Ogni blocco: at = centro a terra, sides = piani di frattura (gradi, distanza, inclinazione: + = si ritira salendo),
# beds = quote degli strati lungo la normale (fine, sporgenza), tilt = inclinazione propria in piu' (gradi, verso),
# caps = tagli del banco sommitale (gradi, distanza, inclinazione), splits = fratture {strato: (gradi, distanza, apertura, scorrimento)}, chips = angoli rotti (verso, alzo, profondita').
RB_BLOCKS = (
    # il masso intero: sperone che sporge in alto a sinistra, due banchi grossi, un letto sottile rientrante e mezza lastra in cima
    dict(at=(-.50, .25), sides=((-98, 1.16, 6), (-150, 1.30, -7), (174, 1.26, -4), (116, 1.2, 9), (70, 1.2, 8), (4, .96, 1), (-40, 1.20, 9)),
         beds=((.66, .06), (.75, -.05), (1.86, .0), (2.60, -.03)), caps=((-14, .78, 34), (-70, 1.05, 14)), bare=True, splits={0: (-172, .35, -3.5, .05), 2: (-14, .34, 3.5, .07)},
         chips=((-125, 30, .10), (-62, 30, .20), (150, 40, .16)), moss=.36, hang=.3),
    # il blocco staccato: scivolato a destra e in basso, la fessura si apre verso l'alto
    dict(at=(1.12, -.18), tilt=(10., 5), sides=((186, .56, -2), (-122, .98, 4), (-78, 1.0, 5), (-28, .92, 6), (28, .95, 3), (88, 1.0, 4)),
         beds=((.36, .05), (.44, -.05), (1.34, 0.)), chips=((-50, 30, .24), (20, 45, .15)), moss=.40, hang=.3),
    # gradino dietro e zoccolo davanti: gli stessi strati che affiorano piu' in basso
    dict(at=(.75, 1.05), sides=((-90, .8, 0), (175, 1.0, 5), (105, .72, 8), (50, .82, 5), (-8, .95, 6)), beds=((.72, .02),), chips=((60, 35, .18), (120, 30, .1)), moss=.5, hang=.3),
    dict(at=(-.30, -.95), sides=((-97, .50, 6), (-150, .74, 5), (90, .8, 0), (-35, .72, 8), (0, .8, 4), (180, .85, 4)), beds=((.44, .0),), chips=((-65, 30, .14),), moss=.5, hang=.3),
    # lastra caduta, appoggiata al fianco sinistro
    dict(at=(-1.80, -.42), tilt=(74., -165), lo=-.12, sides=((-90, .66, 3), (-150, .75, 8), (170, .80, 6), (100, .50, 0), (15, .9, 0)), beds=((.20, 0.),), chips=((170, 10, .12), (110, 10, .12)), moss=.3, hang=.1),
)
# schegge al piede: (x, y, quota, raggio, seme)
RB_CHUNKS = ((1.62, -1.18, .04, .40, 3), (1.98, -.72, .0, .24, 5), (.62, -1.52, .0, .26, 8), (-1.02, -1.62, .02, .30, 13), (-1.95, .55, .06, .36, 21), (.05, 1.78, .02, .30, 34), (1.9, 1.05, .0, .26, 55), (-1.35, 1.35, .02, .25, 89))


def rb_dir(a, e=0.):
    a, e = math.radians(a), math.radians(e); return Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))


def rb_frame(tilt=None):
    """Giacitura: porta l'asse z sulla normale degli strati, piu' l'eventuale inclinazione propria del blocco."""
    n = rb_dir(RB_DIP_TO)*math.sin(math.radians(RB_DIP))+Vector((0, 0, math.cos(math.radians(RB_DIP))))
    M = Vector((0, 0, 1)).rotation_difference(n).to_matrix()
    if tilt: M = Matrix.Rotation(math.radians(tilt[0]), 3, Vector((0, 0, 1)).cross(rb_dir(tilt[1]))) @ M
    return M


def rb_cut(M, at, sides, lo, hi, chips=()):
    """Poliedro convesso a facce piane: fette fra due strati, chiuso dai piani di frattura."""
    faces = [[Vector(p) for p in f] for f in ([[(v[0]*4, v[1]*4, v[2]*6-3) for v in (st_hex(2, 2, 1)[i] for i in q)] for q in ST_QUADS])]
    for a, d, lean in sides: faces = st_clip(faces, rb_dir(a, lean), d)
    faces = st_clip(st_clip(faces, Vector((0, 0, 1)), hi), Vector((0, 0, -1)), -lo)
    for a, e, k in chips:
        n = rb_dir(a, e); faces = st_clip(faces, n, max(n.dot(p) for f in faces for p in f)-k)
    faces = [[M @ p+Vector((at[0], at[1], 0)) for p in f] for f in faces]
    return st_clip(faces, Vector((0, 0, -1)), .52)                         # mezzo metro sotto terra


def rb_blocks(R):
    """Tutti i pezzi di pietra: (facce, muschio, ricaduta, seme) e i poliedri interi per la collisione."""
    out, hulls = [], []
    for b in RB_BLOCKS:
        S = st_sub(R); M = rb_frame(b.get('tilt')); lo = b.get('lo', -1.6); beds = b['beds']
        hulls.append(rb_cut(M, b['at'], b['sides'], lo, beds[-2 if b.get('caps') else -1][0], () if b.get('caps') else b['chips'][:2]))
        for i, (hi, off) in enumerate(beds):
            jit = [S.uniform(-.045, .045) for _ in b['sides']]; sd = st_sub(S); last = i == len(beds)-1
            if C.lod == 2 and i and hi-lo < .13: continue                   # da lontano gli strati sottili si fondono col banco sopra
            sides = [(a, d+off+j, l) for (a, d, l), j in zip(b['sides'], jit)]
            if last: sides += b.get('caps', ())
            f = rb_cut(M, b['at'], sides, lo, hi, b['chips'] if last else ())
            if last and b.get('caps'): hulls.append(f)                      # lo sperone ha la sua collisione: a destra si cammina sul banco sotto
            cut = b.get('splits', {}).get(i); parts = [f]                    # frattura verticale: due meta', una spostata di pochi centimetri
            if cut:
                n, n1 = M @ rb_dir(cut[0]), M @ rb_dir(cut[0]-cut[2]*(C.lod < 2)); q = M @ (rb_dir(cut[0])*cut[1])+Vector((*b['at'], 0))
                slip = M @ rb_dir(cut[0]+(-70 if cut[0] > -90 else 80))*cut[3]   # la fessura si apre verso il fronte e dietro si chiude: niente luce attraverso
                parts = [st_clip(f, n1, n1.dot(q)), [[p+slip for p in g] for g in st_clip(f, -n, -n.dot(q))]]
            for f in parts:
                if len(f) > 3: out.append((f, 0. if last and b.get('bare') else b['moss'], b['hang'], st_sub(sd)))
            lo = hi
    for x, y, z, r, sd in RB_CHUNKS:
        S = random.Random(sd); M = rb_frame((S.uniform(5, 32), S.uniform(0, 360))); a0 = S.uniform(0, 90)
        sides = [(a0+k*72+S.uniform(-18, 18), r*S.uniform(.72, 1.25), S.uniform(-4, 22)) for k in range(5)]
        f = rb_cut(M, (x, y), sides, -.5, z+r*S.uniform(.55, .95), ((S.uniform(0, 360), 38, r*.25),))
        if C.lod == 2 and r < .28: continue
        out.append((f, .58, .1, S))
        if r > .33: hulls.append(f)
    return out, hulls


def rb_solid(faces):
    """Piani (normale verso l'esterno, distanza) di un poliedro convesso."""
    pts = [p for f in faces for p in f]; cc = sum(pts, Vector())/len(pts); pl = []
    for f in faces:
        n = st_nrm(f); n = -n if n.dot(f[0]-cc) < 0 else n; pl.append((n, n.dot(f[0])))
    return pl


def rb_inside(p, pl, m=.004): return all(n.dot(p)-d < m for n, d in pl)


def rb_moss(mb, R, V, F, N, top, amount):
    """Cuscini di muschio sui ripiani: bordo affondato nella pietra, gobbe gonfie, zolle sul colmo, qualche lingua dal ciglio."""
    cfg = RK_PIECES[RB_NAME]; sd = R.uniform(0, 90); w = []
    for p, n in zip(V, N):
        v = rk_smooth(.55, .9, n.z)*1.15+.62*n3(p*1.15, 1., sd)+.24*n3(p*3.6, 1., sd+5)-1.0+.55*amount
        if n.z > .02: v = max(v, (n3(Vector((p.x*3.1, p.y*3.1, p.z*.5)), 1., sd+13)-.34)*rk_smooth(top-.45, top-.05, p.z)*.9)
        w.append(v if p.z > .05 else -1.)
    keep = [f for f in F if min(w[i] for i in f) > 0]
    up = {i: i for f in keep for i in f}                                    # isole separate: via i francobolli isolati
    def root(i):
        while up[i] != i: i = up[i]
        return i
    for f in keep:
        for i in f[1:]: up[root(i)] = root(f[0])
    size = {}
    for f in keep: size[root(f[0])] = size.get(root(f[0]), 0.)+rk_area(V, [f])
    keep = [f for f in keep if size[root(f[0])] > L3(.10, .22, .3)]
    if not keep: return
    used = sorted({i for f in keep for i in f}); mp = {j: i for i, j in enumerate(used)}; keep = [tuple(mp[i] for i in f) for f in keep]; count = {}
    for f in keep:
        for i, a in enumerate(f): k = frozenset((a, f[(i+1) % len(f)])); count[k] = count.get(k, 0)+1
    rim = {i for k, c in count.items() if c == 1 for i in k}; P_ = []
    for j, i in enumerate(used):
        t = min(1., w[i]/.22); h = -.03 if j in rim else .035+.075*math.sqrt(t)*(1+.9*n3(V[i]*4.2, 1., sd+21))
        P_.append(V[i]+N[i]*h)
    V2, F2 = rk_decimate(P_, keep, int(max(L3(24, 10, 5), rk_area(P_, keep)*L3(*cfg['moss'])))); kd = KDTree(len(P_))
    for i, p in enumerate(P_): kd.insert(p, i)
    kd.balance(); a, b, c = (hx(q) for q in ST_MOSS); cs = []
    for p in V2:
        i = kd.find(p)[1]; g = min(1., max(0., .30+.9*n3(p*2.4, 1., sd+25)+.7*n3(p*7.5, 1., sd+27)+.35*(N[used[i]].z-.7)))
        cs.append(tuple(z*(.55 if i in rim else 1.) for z in (mix3(a, b, g*2) if g < .5 else mix3(b, c, g*2-1))))
    mb.add(V2, F2, [uv(S_PAINT[0], tri_wave(q.x*.9+q.z*.4), tri_wave(q.y*.9+q.z*.6)) for q in V2], cs, smooth=True)
    if C.lod == 2: return
    inner = [j for j in range(len(P_)) if j not in rim and N[used[j]].z > .5]; edge = sorted(rim); area = rk_area(P_, keep)
    for _ in range(int(area*L3(8, 1.4, 0))):
        if inner: j = R.choice(inner); g = n3(P_[j]*2.4, 1., sd+25); st_clump(mb, R, P_[j]-N[used[j]]*.045, N[used[j]], R.uniform(.10, .20)*L3(1, 1.4, 1), '#6E801F' if g > .12 else ST_MOSS[1] if g > -.25 else '#35510F', h=.5)
    for _ in range(int(len(edge)*L3(.55, .12, 0))):
        j = R.choice(edge); n = N[used[j]]; d = (Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(-.9, .1)))+n*R.uniform(.2, .8)).normalized()
        st_leaflet(mb, R, P_[j]+n*.03, d, R.uniform(.05, .12)*L3(1., 1.6, 1), ST_MOSS[1 if R.random() < .7 else 0], n)


RB_RAYS = [Vector((math.cos(i*2.39996)*math.sqrt(1-z*z), math.sin(i*2.39996)*math.sqrt(1-z*z), z)) for i in range(40) for z in (1-2*(i+.5)/40,)]


def rb_open(tree, p, n, reach=1.1):
    """Quanto cielo vede un punto della pietra (0..1): scurisce la spaccatura, i sottosquadri e il piede."""
    q = p+n*.03; hit = tot = 0.
    for d in RB_RAYS:
        w = d.dot(n)
        if w <= .05: continue
        tot += w; h = tree.ray_cast(q, d, reach); dist = h[3] if h[0] is not None else reach
        if d.z < 0: dist = min(dist, max(0., -q.z/d.z))
        hit += w*(1-min(1., dist/reach))
    return 1-hit/tot if tot else 1.


def rb_facets(mb, piece, tree, solids, k0):
    """Facce piane con spigoli scheggiati e chiari; tinta ardesia, viola in ombra, occlusione nei colori dei vertici."""
    faces, moss, hang, S = piece
    bm = st_faces_bm(faces); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.015); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    size = max((a.co-b.co).length for a in bm.verts for b in bm.verts); rim = set()
    if C.lod == 0 and size > .75: rim = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(.034, size*.03), segments=1, affect='EDGES', clamp_overlap=True)['faces'])
    lay = bm.faces.layers.float.new('k'); edge = bm.faces.layers.float.new('e')
    for f in bm.faces: f[lay] = S.uniform(.80, 1.16); f[edge] = 1. if f in rim else 0.
    others = [s_ for i, s_ in enumerate(solids) if i != k0]
    step = L3(.66, 1.3, 9.)
    for _ in range(4):                                                      # maglia piu' fitta sulle facce piane: serve solo ai colori
        long_ = [e for e in bm.edges if e.calc_length() > step and any(f[edge] < .5 for f in e.link_faces)]
        if not long_: break
        bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.003); bm.normal_update(); B = rb_frame().inverted()
    for f in bm.faces:
        V = [v.co.copy() for v in f.verts]; n = f.normal.copy(); c = f.calc_center_median()
        if any(all(rb_inside(p, pl) for p in V) for pl in others): continue # faccia chiusa fra due strati
        cols = []; e = f[edge]
        for v in V:
            ao = rb_open(tree, v.lerp(c, .12), n)
            k = .86*f[lay]*(1+.13*n3(v*1.3, 1., 41))*(.24+.76*ao**1.25)*(1+.75*e*max(.25, n.z+.35))
            g = rk_smooth(.45, .9, n.z)*.55; sh = rk_smooth(.35, -.35, n.dot(Vector((.55, -.5, .67))))
            cols.append((k*(.84-.04*sh+.22*e), k*(.91+.12*g-.17*sh+.11*e), k*(1.27-.32*g+.16*sh-.18*e)))
        L = B @ n
        if abs(L.z) > .6: uvs = [rk_uv(v, n) for v in V]
        else: uvs = [((B @ v).dot(Vector((-L.y, L.x, 0)))/RK_METRES*.75+k0*.13, (B @ v).z/RK_METRES*1.9+k0*.07) for v in V]   # le crepe della texture si stendono lungo gli strati
        mb.add(V, [tuple(range(len(V)))], uvs, cols, mat=RK_SLOT[0], smooth=False)
    # maglia fine solo per il muschio, senza le parti coperte dagli altri blocchi
    for _ in range(5):
        long_ = [e for e in bm.edges if e.calc_length() > .17]
        if not long_: break
        bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); bm.normal_update()
    V = [v.co.copy() for v in bm.verts]; hid = [any(rb_inside(p+v.normal*.02, pl, 0.) for pl in others) for p, v in zip(V, bm.verts)]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]; N = rk_normals(V, F); bm.free()
    F = [f for f in F if not all(hid[i] for i in f)]
    zs = [v.z for v in V]
    if F and moss: rb_moss(mb, st_sub(S), V, F, N, max(zs), moss)


# Radici: punti (x, y, z) vicini alla pietra; z negativa = nel terreno. Ogni ramo: (madre, punti, raggi); si stacca dal punto della madre piu' vicino
RB_ROOTS = (
    # radice madre: esce dal terreno dietro, sale la parete, passa la sella a destra dello sperone e attraversa il fronte in diagonale
    (None, ((-.80, 2.0, -.25), (-.62, 1.75, .22), (-.35, 1.5, .8), (-.55, 1.35, 1.4), (-.35, 1.05, 1.95), (-.2, .5, 2.15), (-.45, -.3, 2.15), (-.4, -.85, 1.75), (.0, -.95, 1.25), (.3, -1.15, .75), (.7, -1.4, .25), (1.15, -1.65, -.04), (1.45, -1.8, -.14)), .27, .05),
    # ramo sinistro: segue il gradino sotto la lastra di cima e scende lo spigolo anteriore sinistro
    (0, ((-.85, -.6, 2.3), (-1.3, -.8, 1.9), (-1.35, -.95, 1.3), (-1.2, -1.1, .75), (-1.45, -1.35, .3), (-1.65, -1.65, -.12)), .16, .03),
    # ramo destro: scavalca la fessura, corre sul ciglio del blocco staccato e ne scende il fianco
    (0, ((.3, .1, 1.9), (.75, -.15, 1.55), (1.15, -.6, 1.5), (1.45, -.95, 1.35), (1.7, -1.2, 1.0), (1.9, -1.25, .55), (2.05, -1.4, .1), (2.2, -1.55, -.12)), .18, .035),
    # dietro: sul gradino basso
    (0, ((-.1, 1.45, 1.35), (.3, 1.3, 1.0), (.6, 1.6, .7), (.85, 1.9, .25), (1.05, 2.05, -.12)), .14, .03),
    (0, ((-.95, 1.5, .9), (-1.4, 1.2, .6), (-1.75, .95, .2), (-1.95, .8, -.12)), .13, .03),
    # sottile, corre nel letto rientrante fra i due banchi
    (0, ((-.05, -1.05, 1.1), (-.35, -1.05, .92), (-.75, -1.05, .95), (-1.0, -1.15, .6), (-.95, -1.45, .2), (-1.05, -1.65, -.12)), .10, .022),
    # punte
    (0, ((.25, -1.3, .5), (.15, -1.55, .2), (.2, -1.75, -.1)), .10, .022),
    (2, ((1.5, -1.35, .8), (1.55, -1.5, .35), (1.72, -1.72, .06), (1.8, -1.85, -.12)), .08, .02),
    (1, ((-1.65, -.75, 1.15), (-1.7, -.6, .85)), .07, .015),
)


def rb_out(solids, q, r):
    """Porta fuori dalla pietra un punto finito dentro un blocco, per la faccia piu' vicina; r = distanza da tenere."""
    for _ in range(5):
        deep = [max(((n.dot(q)-d-r, n) for n, d in pl), key=lambda k: k[0]) for pl in solids]; deep = [k for k in deep if k[0] < -.004]
        if not deep: break
        e, n = max(deep, key=lambda k: k[0]) if _ % 2 else min(deep, key=lambda k: k[0]); q = q-n*e
    return q


def rb_root(mb, tree, P_, r0, r1, seed=0, lead=0):
    """Radice tonda posata sulla pietra: i punti si appoggiano alla roccia vicina, poi si distendono."""
    S = random.Random(4000+seed); length = sum((b-a).length for a, b in zip(P_, P_[1:])); m = max(L3(9, 5, 3), round(length/L3(.20, .42, .62)))
    path = st_path(P_, m); Q, N, W = [], [], []
    for i, q in enumerate(path):
        t = i/m; rr = lerp(r0, r1, t**.9)*(1+.12*n3((t*length*2.2, seed, 2), 1.)); hit = tree.find_nearest(q)
        d = q-hit[0]; n = hit[1].normalized(); n = d.normalized() if d.dot(n) > .03 and d.length > .03 else n
        on = q.z > .16 and d.length < .8
        if on: q = hit[0]+n*rr*.62
        else: n = (n*.3+Vector((0, 0, 1))).normalized()
        if 0 < i < m: s_ = n.orthogonal().normalized(); q = q+s_*.035*n3((t*length*1.9, seed*3.1, 5), 1.)
        Q.append(q); N.append(n); W.append(rr)
    if lead: Q[0] = P_[0]
    for _ in range(L3(3, 2, 1)):
        Q[1:-1] = [Q[i]*.5+(Q[i-1]+Q[i+1])*.25 for i in range(1, m)]
        N[1:-1] = [(N[i]*2+N[i-1]+N[i+1]).normalized() for i in range(1, m)]
    for _ in range(L3(2, 1, 1)):
        for i in range(1, m):
            if Q[i].z > .12: Q[i] = rb_out(mb.solids, Q[i], W[i]*L3(.62, 1., 1.2))
        Q[1:-1] = [Q[i]*.6+(Q[i-1]+Q[i+1])*.2 for i in range(1, m)]
    for i in range(1, m):
        if Q[i].z > .12: Q[i] = rb_out(mb.solids, Q[i], W[i]*L3(.45, .8, 1.1))
    rb_tube(mb, S, Q, N, W, seed); return Q, W


def rb_tube(mb, S, Q, N, W, seed):
    """Sezione a coste, appena schiacciata contro la pietra; corteccia a fibre nel colore."""
    m = len(Q)-1; n = L3(9, 5, 3) if W[0] > .13 else L3(7, 4, 3)
    base = hx('#6E351C'); vs, cs, us = [], [], []; dist = 0.; tw = S.uniform(-.5, .5); o = getattr(mb, 't', None); mb.t = None
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized()
        up = N[i]-d*N[i].dot(d); up = up.normalized() if up.length > 1e-4 else d.orthogonal().normalized()
        side = d.cross(up)
        if i: dist += (p-Q[i-1]).length
        for k in range(n+1):
            a = 6.283*(k % n)/n+dist*tw
            rib = n3((math.cos(a)*2.3, math.sin(a)*2.3, dist*.7+seed), 1.); low = math.sin(a)       # -1 = contro la pietra
            v = p+(side*math.cos(a)*(1.10+.20*max(0., -low))+up*low*.92)*W[i]*(1+.34*rib); vs.append(v)
            sh = .90+1.05*rib+.16*n3((math.cos(a)*5, math.sin(a)*5, dist*1.6), 1.)+.20*max(0., low)
            sh *= .50+.50*rk_smooth(-.95, .1, low)                           # ombra dove tocca la pietra
            sh *= .60+.40*rk_smooth(-.05, .6, v.z); warm = max(0., low)*.16
            cs.append((min(1, base[0]*sh*(1+warm)), min(1, base[1]*sh*(1+warm*.8)), min(1, base[2]*sh)))
            us.append(uv(CLEAN, tri_wave(dist*.35), .08+.84*k/n))
    F = [(i*(n+1)+k, (i+1)*(n+1)+k, (i+1)*(n+1)+k+1, i*(n+1)+k+1) for i in range(m) for k in range(n)]
    vs += [Q[0], Q[-1]+(Q[-1]-Q[-2]).normalized()*W[-1]*1.6]; us += [us[0], us[-1]]; cs += [cs[0], cs[-1]]; e = m*(n+1)
    mb.add(vs, F+[(k, k+1, len(vs)-2) for k in range(n)]+[(e+k+1, e+k, len(vs)-1) for k in range(n)], us, cs, smooth=True); mb.t = o


def rb_skirt(mb, R, tree):
    """Terriccio e muschio addossati al piede: un bordo basso e irregolare che chiude il contatto col terreno."""
    S = st_sub(R); n = L3(46, 20, 11); V, cs, us = [], [], []; sd = 17.3; soil = hx('#4A3420'); moss = [hx(q) for q in ST_MOSS]
    for i in range(n):
        a = 6.283*i/n; d = Vector((math.cos(a), math.sin(a), 0)); h = tree.ray_cast(d*4+Vector((0, 0, .10)), -d, 4.)
        r = 4-h[3] if h[0] is not None else 1.6
        w = n3((d.x*2.2, d.y*2.2, sd), 1.); g = rk_smooth(-.25, .3, n3((d.x*1.7, d.y*1.7, sd+4), 1.))
        for r_, z, k in ((r-.16, .13+.16*w, .75), (r+.06+.06*w, .07+.07*w, 1.), (r+.26+.24*w, -.06, .7)):
            p = d*r_; p.z = z; V.append(p); q = min(1., max(0., g+.5*n3(p*3.1, 1., 7))); cs.append(tuple(c*k for c in mix3(soil, moss[1] if z > .05 else moss[0], q)))
            us.append(uv(S_PAINT[0], tri_wave(p.x*.9), tri_wave(p.y*.9)))
    F = [(i*3+j, i*3+j+1, ((i+1) % n)*3+j+1, ((i+1) % n)*3+j) for i in range(n) for j in range(2)]
    mb.add(V, F, us, cs, smooth=True)


def forest_rock_rooted_boulder(R):
    """Affioramento di scisto spaccato, a banchi inclinati, stretto dalle radici di un cedro."""
    mb = MB(); pieces, hulls = rb_blocks(R); mb.solids = solids = [rb_solid(p[0]) for p in pieces]
    for p in pieces: st_bvh(mb, p[0])
    tree = st_tree(mb)
    for i, p in enumerate(pieces): rb_facets(mb, p, tree, solids, i)
    done = []
    for i, (mother, pts, r0, r1) in enumerate(RB_ROOTS):
        if (C.lod == 2 and i > 4) or (C.lod == 1 and i > 7): done.append(None); continue
        P_ = [Vector(p) for p in pts]
        if mother is not None:
            Q, W = done[mother]; k = max(1, min(range(len(Q)), key=lambda j: (Q[j]-P_[0]).length)-1); P_ = [Q[k-1].lerp(Q[k], .3)]+P_; r0 = min(r0, W[k]*.9)
        done.append(rb_root(mb, tree, P_, r0, r1, seed=i*7+1, lead=mother is not None))
    rb_skirt(mb, R, tree)
    st_grass(mb, R, [(-1.7, -1.15), (.95, -1.6), (-.75, -1.75), (2.05, -.2), (-2.05, .2), (1.6, 1.3)][:L3(6, 6, 2)], 1.1); st_ferns(mb, R, [(-1.9, -.95, 0, .5), (.35, -1.65, 0, .36), (1.2, 1.75, 0, .42)])
    st_leaves(mb, R, -2.1, 2.2, -2.2, -1.5, 24)
    for x0, x1, y0, y1, k in ((-.2, .4, -.5, .8, 10), (.8, 1.8, -.8, .4, 9), (-.8, .2, -1.4, -1.0, 7)):   # foglie rosse sui ripiani, come in tavola
        st_leaves(mb, R, x0, x1, y0, y1, k, zf=lambda x, y: h[0].z+.10 if (h := tree.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1))))[0] and abs(h[1].z) > .75 else -2.)
    return mb, [st_world(mb, f) for f in hulls]


CEDAR_STONES[RB_NAME] = rk_piece(RB_NAME, forest_rock_rooted_boulder, 9100+1*17)
