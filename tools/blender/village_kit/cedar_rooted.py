# ---------- Cedar Deep: masso con radici (forest_rock_rooted_boulder), tavola concept 100, terza versione.
# Si carica subito dopo cedar_stones.py (che carica cedar_rocks.py): ridefinisce solo questo costruttore.
# Pietra: poliedro irregolare a grandi facce. Radici: tubi tondi e rastremati, stesi sulla superficie della pietra
# (mezzo raggio affondato), con biforcazioni, partenze dentro la roccia e punte che entrano nel terreno.
RB_NAME = 'forest_rock_rooted_boulder'
RK_PIECES[RB_NAME] = dict(amp=.45, round_=.12, cell=.6, dens=(34., 5., 2.), moss=(24., 2.5, 1.2), cap=(520, 110, 45))


def rb_stone(mb, R, c, r, rz, facets=17, **k):
    """Masso poliedrico: scatola tagliata da piani irregolari, stesso ingombro del vecchio masso tondo."""
    S = st_sub(R)
    hx_, hy, hz = r[0]*1.02, r[1]*1.02, r[2]*1.04
    V = [Vector((sx*hx_*1.7, sy*hy*1.7, sz*hz*1.7)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [[V[i] for i in q] for q in ST_QUADS]
    for i in range(facets):                                                  # nessuna faccia della scatola sopravvive: solo piani obliqui
        z = 1-2*(i+.5)/facets; a = i*2.39996+S.uniform(-.3, .3); z = max(-1., min(1., z+S.uniform(-.07, .07)))
        n = Vector((math.cos(a)*math.sqrt(1-z*z), math.sin(a)*math.sqrt(1-z*z), z)).normalized()
        reach = math.sqrt((n.x*hx_)**2+(n.y*hy)**2+(n.z*hz)**2)
        faces = st_clip(faces, n, reach*S.uniform(.83, 1.02)*(1-.07*max(0., n.z)*(1-n.z)*4))   # spalle strette, forma a uovo
    pts = [p for f in faces for p in f]
    lo = [min(p[j] for p in pts) for j in range(3)]; hi = [max(p[j] for p in pts) for j in range(3)]; ext = (hx_, hy, hz)
    faces = [[Vector([-ext[j]+(p[j]-lo[j])/(hi[j]-lo[j])*2*ext[j] for j in range(3)]) for p in f] for f in faces]
    with put(mb, *c, rz): rb_facets(mb, S, faces, **k); return st_world(mb, faces)


def rb_facets(mb, S, faces, moss=.6, hang=.3):
    """Facce piane con spigoli smussati e chiari: stessa pietra e stesso muschio di cedar_rocks, senza arrotondamento."""
    bm = st_faces_bm(faces); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.02); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    rim = set()
    if C.lod == 0: rim = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.055, segments=1, affect='EDGES', clamp_overlap=True)['faces'])
    bm.normal_update()
    M = mb.M; NM = M.to_3x3().inverted().transposed()
    pts = [p for f in faces for p in f]; cc = sum(pts, Vector())/len(pts); pl = []
    for f in faces:
        nn = (NM @ st_nrm(f)).normalized(); q = M @ f[0]
        if nn.dot(q-M @ cc) < 0: nn = -nn
        pl.append((nn, nn.dot(q)))
    mb.solids = getattr(mb, 'solids', [])+[pl]
    o = getattr(mb, 't', None); mb.t = None
    for f in bm.faces:
        V = [v.co.copy() for v in f.verts]; nf = f.normal.copy(); wn = (NM @ nf).normalized()
        k = S.uniform(.70, 1.24)*(1.6 if f in rim else 1.)
        cols = []
        for v in V:
            wp = M @ v; c = k*(1+.14*n3(wp*1.3, 1., 41))*(.62+.38*rk_smooth(-.05, .9, wp.z))
            g = rk_smooth(.3, .85, wn.z)*.8
            cols.append((c*(1+.02*g), c*(1+.18*g), c*(1-.20*g)*(1+.10*max(0., -wn.z))))
        uvs = [rk_uv(M @ v, wn) for v in V]
        mb.add(V, [tuple(range(len(V)))], lambda fi, i, u=uvs: u[i], cols, mat=RK_SLOT[0], smooth=False)
    mb.t = o
    st_bvh(mb, [[v.co.copy() for v in f.verts] for f in bm.faces])
    # maglia fine solo per il muschio
    for _ in range(5):
        long_ = [e for e in bm.edges if e.calc_length() > .24]
        if not long_: break
        bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); bm.normal_update()
    V = [v.co.copy() for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    N = rk_normals(V, F); zs = [(M @ v).z for v in V]
    rk_moss(mb, st_sub(S), V, F, N, min(zs), max(zs), max(.72, moss) if moss > .7 else moss, hang)


def rb_surface(tree, a, z, out):
    """Punto della pietra all'angolo a (gradi, -90 = fronte) e quota z; out = distanza dal masso lungo il terreno."""
    a = math.radians(a); rad = Vector((math.cos(a), math.sin(a), 0))
    zs = max(.3, z); origin = Vector((0, 0, min(2.3, max(.45, zs-.55))))
    d = (rad*1.5+Vector((0, 0, zs))-origin).normalized()
    hit = tree.ray_cast(origin+d*6., -d, 7.)
    if hit[0] is None: hit = tree.find_nearest(origin+d*2.)
    p, n = hit[0].copy(), hit[1].normalized()
    if n.dot(d) < 0: n = -n
    low = rk_smooth(.55, .02, z)                                            # al piede la radice lascia la pietra e corre a terra
    p += rad*out*.55; p.z = p.z*(1-low)+z*low
    n = (n*(1-low)+Vector((0, 0, 1))*low).normalized()
    return p, n


def rb_root(mb, tree, ctrl, r0, r1, sink=(True, True), seed=0):
    """Radice tonda lungo punti (angolo, quota, distanza): restituisce (centri, raggi)."""
    S = random.Random(4000+seed)
    C_ = [Vector((c[0], c[1], c[2] if len(c) > 2 else 0.)) for c in ctrl]
    rough_len = sum(math.hypot(math.radians(b.x-a.x)*1.4, b.y-a.y)+abs(b.z-a.z) for a, b in zip(C_, C_[1:]))
    m = max(L3(8, 4, 3), round(rough_len/L3(.27, 1.0, 1.5)))
    path = st_path(C_, m)
    Q, N, W = [], [], []
    for i, q in enumerate(path):
        t = i/m
        rr = lerp(r0, r1, t**.85)*(1+.13*n3((i*rough_len/m*2.6, seed, 2), 1.))*(1+.35*max(0., 1-t/.18))
        p, n = rb_surface(tree, q.x, q.y, max(0., q.z))
        lift = rr*.48+.025
        if sink[0]: lift -= (rr*1.5+.04)*max(0., 1-t/.09)                    # nasce da dentro la roccia
        if sink[1] and q.y < .3: lift -= (rr*1.3+.05)*rk_smooth(.82, 1., t)   # la punta entra nel terreno
        side = n.cross(Vector((0, 0, 1))); wig = .045*n3((t*9., seed*3.1, 5), 1.)*(0 < i < m)
        Q.append(p+n*lift+(side.normalized()*wig if side.length > .1 else Vector())); N.append(n); W.append(rr)
    for _ in range(2):
        Q[1:-1] = [Q[i]*.5+(Q[i-1]+Q[i+1])*.25 for i in range(1, m)]
        N[1:-1] = [(N[i]*2+N[i-1]+N[i+1]).normalized() for i in range(1, m)]
    rb_tube(mb, S, Q, N, W, seed)
    return Q, W


def rb_tube(mb, S, Q, N, W, seed):
    """Tubo liscio a sezione leggermente schiacciata contro la pietra; corteccia a fibre nel colore."""
    m = len(Q)-1; n = L3(8, 4, 3) if W[0] > .11 else L3(5, 3, 3)
    base = hx('#86401F'); vs, cs, us = [], [], []; dist = 0.; tw = S.uniform(-.55, .55); o = getattr(mb, 't', None); mb.t = None
    for i, p in enumerate(Q):
        d = (Q[min(i+1, m)]-Q[max(i-1, 0)]).normalized()
        up = N[i]-d*N[i].dot(d); up = up.normalized() if up.length > 1e-4 else d.orthogonal().normalized()
        side = d.cross(up)
        if i: dist += (p-Q[i-1]).length
        rr = W[i]
        for k in range(n+1):
            a = 6.283*(k % n)/n+dist*tw
            rib = n3((math.cos(a)*2.3, math.sin(a)*2.3, dist*.7+seed), 1.)
            g = 1+.10*rib
            low = math.sin(a)                                                # -1 = contro la pietra
            wide = 1.12+.20*max(0., -low); high = .90
            vs.append(p+(side*math.cos(a)*wide+up*math.sin(a)*high)*rr*g)
            v = vs[-1]
            sh = .93+.42*rib+.14*n3((math.cos(a)*5, math.sin(a)*5, dist*1.6), 1.)+.20*max(0., low)
            sh *= .55+.45*rk_smooth(-.95, .1, low)                           # ombra dove tocca la pietra
            sh *= .62+.38*rk_smooth(-.05, .7, v.z)
            warm = max(0., low)*.16
            cs.append((min(1, base[0]*sh*(1+warm)), min(1, base[1]*sh*(1+warm*.8)), min(1, base[2]*sh)))
            us.append(uv(CLEAN, tri_wave(dist*.35), .08+.84*k/n))
    F = [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(m) for k in range(n)]
    vs += [Q[0], Q[-1]+(Q[-1]-Q[-2]).normalized()*W[-1]*1.6]; us += [us[0]]*2; cs += [cs[0], cs[-1]]; e = m*(n+1)
    mb.add(vs, F+[(k+1, k, len(vs)-2) for k in range(n)]+[(e+k, e+k+1, len(vs)-1) for k in range(n)], us, cs, smooth=True); mb.t = o


# (punti (angolo, quota, distanza a terra), raggio iniziale, raggio di punta)
RB_ROOTS = (
    # grande radice di traverso sul fronte, dalla spalla sinistra al piede destro
    (((-160, 3.05), (-128, 2.9), (-108, 2.45), (-90, 1.95), (-72, 1.7), (-60, 1.15), (-44, .7), (-34, .28, .18), (-27, .06, .65), (-16, -.02, 1.15)), .33, .035),
    # montante che s'intreccia sul fronte sinistro
    (((-145, 3.15), (-124, 2.55), (-134, 1.95), (-115, 1.45), (-118, .9), (-103, .45), (-96, .12, .3), (-86, -.06, .75)), .22, .03),
    # fianco sinistro
    (((-178, 2.95), (-160, 2.35), (-148, 1.6), (-156, .95), (-146, .4, .1), (-152, .06, .55), (-166, -.07, .95)), .23, .03),
    # corona: scavalca la cima e scende a destra
    (((165, 2.6), (-170, 3.05), (-120, 3.2), (-75, 2.85), (-38, 2.6), (-8, 2.05), (8, 1.25), (-4, .55), (6, .06, .35), (14, -.08, .7)), .20, .03),
    # retro
    (((150, 3.1), (110, 2.55), (98, 1.7), (116, .95), (104, .35, .1), (96, .03, .55), (84, -.08, .9)), .23, .03),
    (((180, 2.8), (158, 2.0), (170, 1.15), (150, .45, .1), (140, -.07, .65)), .17, .025),
    (((70, 3.0), (48, 2.2), (58, 1.3), (38, .55), (46, -.07, .6)), .18, .025),
)
# biforcazioni: (radice madre, frazione lungo la madre, punti successivi, raggio in proporzione alla madre)
RB_FORKS = (
    (0, .28, ((-72, 2.3), (-52, 2.05), (-42, 1.55), (-20, 1.2), (-22, .65)), .55),
    (0, .60, ((-66, .85), (-78, .45), (-68, .12, .25), (-58, -.07, .6)), .62),
    (0, .78, ((-24, .2, .25), (-6, .03, .65), (4, -.07, .9)), .70),
    (1, .42, ((-100, 1.9), (-84, 1.35), (-92, .8), (-80, .4)), .55),
    (1, .72, ((-126, .4), (-128, .1, .3), (-120, -.07, .65)), .70),
    (2, .55, ((-132, 1.05), (-126, .65), (-134, .2)), .55),
    (3, .30, ((-108, 2.8), (-95, 2.55), (-99, 2.05)), .5),
    (4, .50, ((128, 1.2), (134, .5), (126, -.06, .5)), .6),
)


def forest_rock_rooted_boulder(R):
    """Masso di scisto poliedrico abbracciato da radici di cedro."""
    mb = MB()
    B = [rb_stone(mb, R, (0, 0, 1.4), (1.64, 1.45, 2.0), 14, moss=.56, hang=.3)]
    B.append(st_rock(mb, R, (.75, .25, -.1), (1.3, 1.4, 1.5), rz=-25, cuts=9, moss=.7)); st_rock(mb, R, (-1.1, -.55, -.1), (.8, .8, .7), rz=40, cuts=7, moss=.8)
    tree = st_tree(mb)
    mains = [rb_root(mb, tree, P_, r0, r1, seed=i*7+1) for i, (P_, r0, r1) in enumerate(RB_ROOTS)]
    for j, (parent, t, pts, k) in enumerate(RB_FORKS):
        if (C.lod == 2 and j % 2) or (C.lod == 1 and j % 3 == 2): continue
        Q, W = mains[parent]; i = round(t*(len(Q)-1)); p = Q[i]
        start = (math.degrees(math.atan2(p.y, p.x)), p.z, 0.)
        first = pts[0]; delta = (first[0]-start[0]+180) % 360-180               # stesso giro dell'angolo
        start = (first[0]-delta, start[1], 0.)
        rb_root(mb, tree, (start,)+pts, W[i]*k*1.05, .016, sink=(False, True), seed=100+j)
    st_grass(mb, R, [(-1.5, -1.0), (-.6, -1.6), (.55, -1.6), (1.6, -.95), (-1.75, .3), (1.75, .45)], 1.1); st_ferns(mb, R, [(-1.65, -.65, 0, .55), (.35, -1.6, 0, .38)])
    st_leaves(mb, R, -2.0, 2.2, -2.1, -1.0, 30)
    return mb, B


CEDAR_STONES[RB_NAME] = rk_piece(RB_NAME, forest_rock_rooted_boulder, 9100+1*17)
