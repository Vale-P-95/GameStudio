# ---------- Cedar Deep, tavole 100-117 approvate (cedar_camp)
# Oggetti delle tavole 106 (cibo, banchi e cucina), 107 (attrezzi), 108 (mobili), 109 (contenitori e zaini), 113 (tessuti e tende).
# Fronte verso -Y, origine al centro a terra, metri, eroe di riferimento 1,70 m. Prefisso cp_ per non pestare gli altri moduli.
CAMP = {}
CP_WOOD, CP_RED, CP_DARK, CP_PALE, CP_SAWN = '#99512F', '#8E3E26', '#5E3222', '#D8A060', '#C4884E'
CP_ROPE = '#A8824A'
CP_GREEN, CP_RUST, CP_OCHRE, CP_GOLD, CP_CREAM = '#23422F', '#A0401F', '#C68A2C', '#D9A63C', '#E4D3AC'
CP_IRON, CP_STEEL, CP_CLAY, CP_BURLAP, CP_STONE, CP_LEAF = '#3C3A3A', '#7C8494', '#A2562F', '#B99A66', '#6E6C72', '#46652E'
# ---------- primitive
def cp_flat(mb, vs, fs, col, q=1., both=False, mat=0, smooth=False):
    """Facce a tinta unita."""
    qs = q if isinstance(q, list) else [q]*len(vs)
    with tint(mb, col):
        us = [uv(PLASTER, .45+.03*math.cos(i), .5+.03*math.sin(i)) for i in range(len(vs))]
        mb.add(vs, fs, us, qs, mat=mat, smooth=smooth)
        if both: mb.add(vs, [f[::-1] for f in fs], us, [v*.72 for v in qs], mat=mat, smooth=smooth)
def cp_turn(mb, col, prof, c=(0, 0, 0), n=None, rect_=None, rep=1):
    """Solido di rotazione tinto."""
    with tint(mb, col): lathe(mb, prof, rect_ or PLASTER, c, n=n or L3(10, 8, 5), rep=rep)
def cp_puff(mb, R, c, size, col, p=3.2, n=None, m=None, rough=.06, rz=0., pinch=0.):
    """Cuscino, sacco, pane: superellissoide liscio centrato in c. pinch stringe la parte alta."""
    n = n or L3(16, 10, 6); m = m or L3(9, 6, 4); sd = R.uniform(0, 90); vs, cs, us, fs = [], [], [], []
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    for j in range(m+1):
        ph = math.pi*j/m
        for i in range(n+1):
            th = 2*math.pi*(i % n)/n; d = Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), -math.cos(ph))); k = sum(abs(q)**p for q in d)**(-1/p); q = d*k*(1+rough*2*n3(d, 2.1, sd))
            s_ = 1-pinch*max(0, q.z)**1.5; vs.append(M @ Vector((q.x*size[0]/2*s_, q.y*size[1]/2*s_, q.z*size[2]/2))); us.append(uv(PLASTER, tri_wave(i/n*2), j/m)); cs.append(lerp(.66, 1.04, min(1, max(0, q.z*.9+.55))))
    w = n+1; fs = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)]
    with tint(mb, col): mb.add(vs, fs, us, cs)
def cp_bead(mb, p, r, col, h=None):
    """Bacca, ghianda, chicco: ottaedro (8 triangoli)."""
    p = Vector(p); h = h or r
    V = [p+Vector(v) for v in ((r, 0, 0), (0, r, 0), (-r, 0, 0), (0, -r, 0), (0, 0, h), (0, 0, -h))]
    cp_flat(mb, V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], col, [.9, .9, .75, .8, 1.15, .55], smooth=True)
def cp_berries(mb, R, x, y, z, rx, ry, k, r=.028, cols=('#A81E2C', '#8A1430', '#3E1E46'), dome=.04):
    if C.lod == 2:
        cp_puff(mb, R, (x, y, z+dome*.3), (rx*1.8, ry*1.8, max(.03, dome*1.6)), cols[0], n=7, m=3); return
    for i in range(L3(k, k//3, 0)):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random()); cp_bead(mb, (x+math.cos(a)*d*rx, y+math.sin(a)*d*ry, z+r*.7+dome*(1-d)*R.uniform(.4, 1)), r*R.uniform(.85, 1.15), R.choice(cols))
def cp_acorn(mb, R, p, s=.05, rz=None):
    with put(mb, p[0], p[1], p[2]+s*.72, R.uniform(0, 360) if rz is None else rz, 0, R.uniform(60, 110)):
        cp_turn(mb, '#9C5A22', [(0, -s, .6), (s*.6, -s*.6, 1), (s*.72, s*.1, 1.1), (s*.55, s*.45, .9)], n=L3(8, 5, 4))
        cp_turn(mb, '#6A4420', [(s*.78, s*.35, .7), (s*.72, s*.75, 1), (s*.1, s*1.0, 1), (0, s*1.25, .8)], n=L3(8, 5, 4))
def cp_mushroom(mb, R, p, s=.1, col='#8A4A22', rz=None, tilt=0.):
    """Fungo: gambo chiaro e cappello bruno, origine sotto il cappello."""
    with put(mb, *p, R.uniform(0, 360) if rz is None else rz, tilt, R.uniform(-12, 12)):
        cp_turn(mb, '#E0C69A', [(0, -s*1.05, .7), (s*.36, -s*.9, .9), (s*.27, -s*.1, 1), (s*.24, s*.1, .8)], n=L3(5, 4, 3))
        cp_turn(mb, col, [(s*.25, -s*.02, .45), (s*.92, -s*.04, .7), (s*.98, s*.12, 1), (s*.70, s*.46, 1.12), (0, s*.62, 1.15)], n=L3(8, 6, 5))
def cp_sprig(mb, R, a, b, w=.09, col=CP_LEAF, k=None):
    """Rametto di cedro: stelo e aghi a spina di pesce."""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; d.normalize(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .05 else d.cross(Vector((0, 1, 0))).normalized(); n = s_.cross(d)
    k = k or L3(8, 4, 2)
    with tint(mb, '#6A4226'): twig(mb, a, b, .008, .003)
    V, F, Q = [], [], []
    for i in range(k):
        t = (i+.4)/k; p = a+d*L*t; l = w*(1.15-t*.6)*R.uniform(.85, 1.2)
        for sg in (-1, 1):
            j = len(V); tip = p+s_*sg*l+d*l*.75+n*R.uniform(-.02, .02); V += [p-d*L/k*.35, p+d*L/k*.5, tip]; F.append((j, j+1, j+2)); Q += [.8, .9, 1.15]
    j = len(V); V += [b-s_*w*.18, b+s_*w*.18, b+d*w*.7]; F.append((j, j+1, j+2)); Q += [.9, .9, 1.2]
    cp_flat(mb, V, F, col, Q, both=True)
def cp_broadleaf(mb, R, p, s, col=CP_LEAF, up=1.):
    n = Vector((R.gauss(0, .3), R.gauss(0, .3), up)).normalized(); t = n.cross(Vector((0, 1, 0))).normalized(); a = R.uniform(0, 6.28); X = t*math.cos(a)+n.cross(t)*math.sin(a); Z = n.cross(X); p = Vector(p)
    V = [p, p+X*s*.45+Z*s*.28, p+X*s, p+X*s*.45-Z*s*.28, p+X*s*.5+n*s*.08]
    cp_flat(mb, V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], col, [.75, .95, 1.1, .95, 1.1], both=True)
def cp_prism(mb, R, pts, th, col, y=0., wood=True, q=1.):
    """Lastra di contorno pts (x, z), spessa th lungo Y."""
    n = len(pts)
    if sum(pts[i][0]*pts[(i+1) % n][1]-pts[(i+1) % n][0]*pts[i][1] for i in range(n)) < 0: pts = pts[::-1]
    with tint(mb, col):
        rw = R.choice(WOODS) if wood else PLASTER; x0 = min(p[0] for p in pts); z0 = min(p[1] for p in pts); W = max(.3, max(p[0] for p in pts)-x0); H = max(.3, max(p[1] for p in pts)-z0)
        vs = [(x, y-th/2, z) for x, z in pts]+[(x, y+th/2, z) for x, z in pts]; us = [uv(rw, (x-x0)/W, .1+.8*(z-z0)/H) for x, z in pts]*2
        mb.add(vs, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))], us, [q*(.92+.08*(i % 2)) for i in range(2*n)], smooth=False)
        us2 = [uv(rw, .1+.05*(i % 3), .2 if i < n else .6) for i in range(2*n)]
        mb.add(vs, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], us2, [q*.72]*(2*n), smooth=False)
def cp_loop(mb, c, rx, ry, r, col=CP_ROPE, k=None, z_wave=0., a0=0., a1=6.2832, plane='xy'):
    """Anello o arco di corda."""
    k = k or L3(16, 9, 5); c = Vector(c)
    P_ = []
    for i in range(k+1):
        a = lerp(a0, a1, i/k); u, v = math.cos(a)*rx, math.sin(a)*ry; w = z_wave*math.sin(a*3)
        P_.append(c+Vector((u, v, w) if plane == 'xy' else (u, w, v) if plane == 'xz' else (w, u, v)))
    cord(mb, P_, r, col)
def cp_lash(mb, p, r=.07, ax='z', k=2):
    """Legatura: giri di corda e una croce."""
    if C.lod == 2: return
    p = Vector(p); pl = {'z': 'xy', 'x': 'yz', 'y': 'xz'}[ax]; st = {'z': Vector((0, 0, 1)), 'x': Vector((1, 0, 0)), 'y': Vector((0, 1, 0))}[ax]
    for i in range(L3(k, 1, 0)): cp_loop(mb, p+st*(i-(k-1)/2)*.04, r, r, .019, k=L3(8, 6, 4), plane=pl)
def cp_cross_lash(mb, p, s=.09, y=-.001):
    """Croce di corda sulla faccia davanti di un incastro."""
    if C.lod == 2: return
    x, _, z = p; yy = p[1]+y
    for sg in (-1, 1): cord(mb, [Vector((x-s, yy+.03, z-s*sg)), Vector((x, yy-.012, z)), Vector((x+s, yy+.03, z+s*sg))], .022, CP_ROPE)
def cp_surface_n(f, u, v):
    e = .01; a = f(min(1, u+e), v)-f(max(0, u-e), v); b = f(u, min(1, v+e))-f(u, max(0, v-e)); q = a.cross(b); return q.normalized() if q.length > 1e-9 else Vector((0, 0, 1))
def cp_cuv(p, top):
    return ((0+min(.99, max(.01, p[0]/2.4+.5)))/4, max(0, min(1, (top-p[2])/2)))
def cp_cloth(mb, f, nu, nv, col, hang=None, out=1, q=None, under=.7, thick_=.006):
    """Telo sulla superficie f(u, v). hang = quota del filo di appoggio: allora superficie 3 (si muove al vento). out = verso della faccia buona."""
    vs = [f(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; m = nv+1
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nu) for j in range(nv)]
    if out < 0: F = [g[::-1] for g in F]
    qs = [(q(i/nu, j/nv) if q else .9+.1*math.sin(i*1.7+j*.9)) for i in range(nu+1) for j in range(nv+1)]
    if hang is not None:
        o = getattr(mb, 't', None); mb.t = None; c = hx(col); us = [cp_cuv(p, hang) for p in vs]
        mb.add(vs, F, us, [tuple(min(1, k*s_) for k in c) for s_ in qs], mat=3); mb.t = o
    else:
        cp_flat(mb, vs, F, col, qs, smooth=True)
        low = [p-cp_surface_n(f, i/nu, j/nv)*out*thick_ for p, (i, j) in zip(vs, ((i, j) for i in range(nu+1) for j in range(nv+1)))]
        cp_flat(mb, low, [g[::-1] for g in F], col, [s_*under for s_ in qs], smooth=True)
def cp_motif(mb, f, polys, col, out=1, off=.009, hang=None, sub=None, both=False):
    """Disegni piatti (triangoli o quadrilateri in coordinate u, v) che seguono la superficie f."""
    sub = sub or L3(2, 1, 1)
    if C.lod == 2: polys = polys[::2]
    V, F = [], []
    for side in ((1, -1) if both else (1,)):
        for P_ in polys:
            tris = [(P_[0], P_[i], P_[i+1]) for i in range(1, len(P_)-1)]
            for a, b, c in tris:
                base = len(V); ids = {}
                for i in range(sub+1):
                    for j in range(sub+1-i):
                        u = a[0]+(b[0]-a[0])*i/sub+(c[0]-a[0])*j/sub; v = a[1]+(b[1]-a[1])*i/sub+(c[1]-a[1])*j/sub
                        ids[i, j] = len(V); V.append(f(u, v)+cp_surface_n(f, u, v)*out*off*side)
                area = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
                for i in range(sub):
                    for j in range(sub-i):
                        t = [(ids[i, j], ids[i+1, j], ids[i, j+1])]+([(ids[i+1, j], ids[i+1, j+1], ids[i, j+1])] if i+j < sub-1 else [])
                        F += [g if (area*out*side) > 0 else g[::-1] for g in t]
    if not V: return
    if hang is not None:
        o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, [cp_cuv(p, hang) for p in V], [hx(col)]*len(V), mat=3, smooth=False); mb.t = o
    else: cp_flat(mb, V, F, col)
def cp_stripe(u0, u1, v0, v1, n=6):
    return [[(lerp(u0, u1, i/n), v0), (lerp(u0, u1, (i+1)/n), v0), (lerp(u0, u1, (i+1)/n), v1), (lerp(u0, u1, i/n), v1)] for i in range(n)]
def cp_band(mb, f, v0, v1, k=7, u0=0., u1=1., out=1, hang=None, both=False, base=CP_GREEN, a=CP_OCHRE, b=CP_RUST, edge=True, sub=None):
    """Fascia geometrica delle coperte: fondo scuro, orli, rombi e denti alternati."""
    h = v1-v0; w = (u1-u0)/k
    cp_motif(mb, f, cp_stripe(u0, u1, v0+h*.12, v1-h*.12, k), base, out, .007, hang, sub=sub, both=both)
    if edge:
        cp_motif(mb, f, cp_stripe(u0, u1, v0, v0+h*.12, k)+cp_stripe(u0, u1, v1-h*.12, v1, k), b, out, .009, hang, sub=sub, both=both)
    D, T = [], []
    for i in range(k):
        x = u0+w*(i+.5); m = (v0+v1)/2
        D.append([(x-w*.30, m), (x, m-h*.30), (x+w*.30, m), (x, m+h*.30)])
        T += [[(x+w*.30, v0+h*.14), (x+w*.70 if i < k-1 else x+w*.5, v0+h*.14), (x+w*.5, m-h*.08)], [(x+w*.30, v1-h*.14), (x+w*.5, m+h*.08), (x+w*.70 if i < k-1 else x+w*.5, v1-h*.14)]]
    cp_motif(mb, f, D, a, out, .012, hang, sub=sub, both=both)
    cp_motif(mb, f, T, b, out, .012, hang, sub=sub, both=both)
    if C.lod == 0:
        cp_motif(mb, f, [[(u0+w*(i+.5)-w*.09, (v0+v1)/2), (u0+w*(i+.5), (v0+v1)/2-h*.09), (u0+w*(i+.5)+w*.09, (v0+v1)/2), (u0+w*(i+.5), (v0+v1)/2+h*.09)] for i in range(k)], base, out, .016, hang, sub=1, both=both)
def cp_fringe(mb, R, f, v, k, l=.08, col=CP_OCHRE, hang=None, down=Vector((0, 0, -1))):
    k = L3(k, k//2, k//4); V, F = [], []
    for i in range(k):
        u = (i+.5)/k; p = f(u, v); s_ = (f(min(1, u+.3/k), v)-f(max(0, u-.3/k), v))*.6
        j = len(V); V += [p-s_/2, p+s_/2, p+down*l*R.uniform(.85, 1.15)+s_*R.uniform(-.2, .2)]; F.append((j, j+1, j+2))
    if hang is not None:
        o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, [cp_cuv(p, hang) for p in V], [hx(col)]*len(V), mat=3, smooth=False); mb.t = o
    else: cp_flat(mb, V, F, col, both=True)
def cp_grass(mb, R, pts, s=.6):
    tufts(mb, R, pts, s)
def cp_seed(mb):
    """Ogni pezzo deve avere la superficie dell'erba: un filo invisibile."""
    blade(mb, random.Random(1), (0, 0, -.004), .002, .001, 0, 0, 1, .5)
def cp_moss(mb, R, pts, s=.07):
    if C.lod == 2: return
    for p in pts: cushion(mb, R, Vector(p), s*R.uniform(.7, 1.3), R.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
def cp_box(mb, R, c, size, col, rz=0, long=None, bev=.016, rot=None):
    long = max(range(3), key=lambda i: size[i]) if long is None else long
    with tint(mb, col): plank(mb, R, c, size, rot or Matrix.Rotation(math.radians(rz), 4, 'Z'), long=long, bev=bev)
def cp_stick(mb, R, a, b, r0, r1=None, col=CP_WOOD, wob=.07, seg=None, ends=(1, 1)):
    with tint(mb, col): log(mb, R, a, b, r0, r1 if r1 else r0*.92, wob=wob, seg=seg, ends=ends)
def cp_curve(mb, R, pts, r, col=CP_WOOD, r1=None, m=None):
    """Legno curvato lungo i punti (dondoli, braccioli, manici)."""
    m = m or L3(3, 2, 1); P_, _ = spline(pts, (len(pts)-1)*m); n = L3(7, 5, 4); r1 = r if r1 is None else r1
    vs, cs, us = [], [], []; rw = W_PAINT[1]
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s_ = d.cross(Vector((0, 0, 1))); s_ = s_.normalized() if s_.length > .15 else d.cross(Vector((0, 1, 0))).normalized(); t = s_.cross(d); rr = lerp(r, r1, i/(len(P_)-1))
        for k in range(n+1): a = 2*math.pi*k/n; vs.append(p+(s_*math.cos(a)+t*math.sin(a))*rr); us.append(uv(rw, i/(len(P_)-1), .1+.8*tri_wave(k/n*2))); cs.append(.82+.18*math.sin(a))
    w = n+1
    with tint(mb, col):
        mb.add(vs, [(i*w+k, i*w+k+1, (i+1)*w+k+1, (i+1)*w+k) for i in range(len(P_)-1) for k in range(n)], us, cs)
        for i, sg in ((0, -1), (len(P_)-1, 1)):
            ring = vs[i*w:i*w+n]; er = ENDS[0]
            F = [(k, (k+1) % n, n) for k in range(n)]; F = F if sg > 0 else [f[::-1] for f in F]
            mb.add(ring+[P_[i]], F, [uv(er, .5+.4*math.cos(6.283*k/n), .5+.4*math.sin(6.283*k/n)) for k in range(n)]+[uv(er, .5, .5)], [.85]*n+[1.])
def cp_pot(mb, R, x, y, z, r, h, col, lid=None, rope=True):
    cp_turn(mb, col, [(0, 0, .5), (r*.72, 0, .6), (r, h*.3, .95), (r*1.02, h*.55, 1.1), (r*.82, h*.82, 1), (r*.62, h*.88, .75), (r*.72, h, 1.1), (r*.55, h, .7), (r*.5, h*.9, .35)], (x, y, z), n=L3(8, 7, 5))
    if lid: cp_turn(mb, lid, [(r*.74, h*.99, .8), (r*.68, h*1.08, 1), (r*.2, h*1.14, 1), (r*.16, h*1.24, 1.1), (0, h*1.26, 1)], (x, y, z), n=L3(8, 7, 5))
    else: cp_turn(mb, '#3A2416', [(r*.55, h*.92, 1), (0, h*.93, 1)], (x, y, z))
    if rope and C.lod == 0: cp_loop(mb, (x, y, z+h*.84), r*.80, r*.80, .012, k=10)
def cp_bowl(mb, R, x, y, z, r, col=CP_CLAY, h=None):
    h = h or r*.6
    cp_turn(mb, col, [(0, 0, .5), (r*.6, 0, .6), (r*.95, h*.6, .9), (r*1.04, h, 1.15), (r*.9, h, .8), (r*.7, h*.6, .55), (0, h*.5, .5)], (x, y, z))
def cp_spoon(mb, R, a, b, col='#A8643A', r=.075):
    a, b = Vector(a), Vector(b); d = (b-a).normalized()
    cp_curve(mb, R, [a, a.lerp(b, .5), b-d*r*.8], .022, col, m=L3(3, 2, 1))
    n = d.cross(Vector((0, 0, 1))); n = n.normalized() if n.length > .2 else Vector((1, 0, 0))
    q = d.to_track_quat('X', 'Z' if abs(d.z) < .9 else 'Y').to_matrix().to_4x4(); o = mb.M.copy(); mb.M = o @ Matrix.Translation(b) @ q
    cp_turn(mb, col, [(0, -.028, .7), (r*.75, -.016, .85), (r, .012, 1.1), (r*.78, .012, .7), (0, -.006, .55)]); mb.M = o
def cp_sack(mb, R, x, y, z, r, h, col, tied=True, fill=None, emblem=None, rz=0):
    """Sacco di tela: corpo gonfio, collo legato con la bocca a volant, oppure aperto e pieno."""
    n = L3(18, 11, 7); sd = R.uniform(0, 9)
    prof = [(0, .0), (.82, .0), (.99, .10), (1.04, .30), (.98, .50), (.84, .68), (.62, .80)]
    if tied: prof += [(.34, .88), (.25, .92), (.30, .95), (.46, 1.06), (.36, 1.07), (0, .99)]
    else: prof += [(.66, .87), (.80, .93), (.90, .87), (.82, .81), (.70, .85)]
    if C.lod == 2: prof = [prof[i] for i in (0, 1, 3, 5, 6, len(prof)-3, len(prof)-1)]
    def rad(a, z_, k): return r*k*(1+(.06*math.sin(a*5+sd)+.04*math.sin(a*9) if not tied and z_ > .8 else 0)+.07*n3((math.cos(a)*1.6, math.sin(a)*1.6, z_*3+sd), 1.2)+(.14*math.sin(a*7+sd)*max(0, z_-.9)*10 if tied else 0))
    V, U, Q = [], [], []
    for j, (k, z_) in enumerate(prof):
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n; q = rad(a, z_, k); V.append((x+math.cos(a)*q, y+math.sin(a)*q, z+h*z_)); U.append(uv(PLASTER, tri_wave(i/n*4), j/len(prof))); Q.append(.62+.42*min(1, z_*2.2)-(.08 if .84 < z_ < .93 else 0))
    w = n+1
    with tint(mb, col): mb.add(V, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(len(prof)-1) for i in range(n)], U, Q)
    if tied:
        cp_loop(mb, (x, y, z+h*.915), r*.29, r*.29, .02, k=L3(10, 7, 5))
        if C.lod < 2: cord(mb, [Vector((x, y-r*.3, z+h*.915)), Vector((x+r*.15, y-r*.62, z+h*.82)), Vector((x+r*.12, y-r*.88, z+h*.66))], .018, CP_ROPE)
    else:
        cp_loop(mb, (x, y, z+h*.855), r*.82, r*.82, .016, k=L3(16, 10, 6))
        cp_turn(mb, fill or CP_CREAM, [(r*.73, h*.84, .8), (r*.55, h*.92, 1), (r*.25, h*.99, 1.1), (0, h*1.01, 1.1)], (x, y, z), n=L3(14, 9, 6))
        if C.lod == 0 and fill:
            for _ in range(36): a = R.uniform(0, 6.28); d = math.sqrt(R.random())*.6; cp_bead(mb, (x+math.cos(a)*d*r, y+math.sin(a)*d*r, z+h*(1.0-d*.17)), .016, fill)
    if emblem:                                                                                    # foglia cucita sul davanti
        def f(u, v):
            a = math.radians(-90+rz)+(u-.5)*1.15; z_ = .18+.46*v; k = np_interp(z_, prof[:7]); q = rad(a, z_, k)+.006; return Vector((x+math.cos(a)*q, y+math.sin(a)*q, z+h*z_))
        cp_motif(mb, f, [[(.5, .98), (.36, .66), (.5, .52)], [(.5, .98), (.5, .52), (.64, .66)], [(.36, .68), (.12, .62), (.5, .40)], [(.64, .68), (.5, .40), (.88, .62)], [(.14, .42), (.5, .22), (.5, .44)], [(.86, .42), (.5, .44), (.5, .22)], [(.47, .28), (.47, .04), (.53, .04), (.53, .28)]], emblem, out=1, off=.008)
def np_interp(z_, prof):
    for (k0, z0), (k1, z1) in zip(prof, prof[1:]):
        if z0 <= z_ <= z1 and z1 > z0: return lerp(k0, k1, (z_-z0)/(z1-z0))
    return prof[-1][0]
def cp_stew(mb, R, x, y, z, rx, ry, k=30):
    """Superficie di zuppa o stufato con verdure e erbe."""
    n = L3(20, 12, 7); V = [(x, y, z+.012)]+[(x+math.cos(6.283*i/n)*rx*.6, y+math.sin(6.283*i/n)*ry*.6, z+.008) for i in range(n)]+[(x+math.cos(6.283*i/n)*rx, y+math.sin(6.283*i/n)*ry, z) for i in range(n)]
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+i, 1+n+i, 1+n+(i+1) % n, 1+(i+1) % n) for i in range(n)]
    cp_flat(mb, V, F, '#C27A28', [1.15]+[1.05]*n+[.8]*n, smooth=True)
    if C.lod == 2: return
    for _ in range(L3(k, k//3, 0)):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random())*.82; p = (x+math.cos(a)*d*rx, y+math.sin(a)*d*ry, z+.012); q = R.random()
        if q < .45: cp_puff(mb, R, p, (R.uniform(.05, .10),)*2+(R.uniform(.035, .06),), R.choice(('#E8CF8A', '#D9701E', '#E4DCB0', '#8A4A22')), n=L3(7, 5, 4), m=L3(4, 3, 3), rz=R.uniform(0, 180))
        else: cp_broadleaf(mb, R, (p[0], p[1], p[2]+.012), R.uniform(.035, .065), R.choice(('#4F7A2A', '#6E9436')))
def cp_logs_split(mb, R, x, y, z, L, r, rz=0):
    """Ciocco spaccato a meta'."""
    with put(mb, x, y, z, rz):
        with tint(mb, R.choice(('#7A482C', '#8E5634', '#6A3E28'))): log(mb, R, (-L/2, 0, 0), (L/2, 0, 0), r, r*.94, wob=.16, seg=1)
def cp_fire(mb, R, x, y, z, r, h):
    """Braci e lingue di fiamma (cella accesa dell'atlante)."""
    with tint(mb, '#F28A2A'):
        lathe(mb, [(r, 0, .7), (r*.6, .05, 1), (0, .08, 1)], FIRE, (x, y, z), n=L3(12, 8, 5))
    for i in range(L3(9, 6, 4)):
        a = R.uniform(0, 6.28); d = math.sqrt(R.random())*r*.85; hh = h*R.uniform(.45, 1)*(1-d/r*.4)
        with tint(mb, R.choice(('#FF9A24', '#FFC83C', '#F2661C'))):
            lathe(mb, [(.052, 0, .8), (.064, hh*.22, 1), (.026, hh*.62, 1.1), (0, hh, 1.1)], FIRE, (x+math.cos(a)*d, y+math.sin(a)*d, z+.02), n=L3(5, 4, 3))
def cp_stone_ring(mb, R, x, y, rad, z, h, k, d=.26, col=CP_STONE):
    for i in range(k):
        a = 6.283*(i+R.uniform(-.1, .1))/k
        with tint(mb, R.choice((col, '#7C787C', '#5E5C66'))), put(mb, x+math.cos(a)*rad, y+math.sin(a)*rad, z+h/2, math.degrees(a)+90): chunk(mb, R, (0, 0, 0), (2*math.pi*rad/k*1.05, d, h*1.15), rot=False, fine=False)
def cp_free(f_):
    """Niente ciuffi automatici ai piedi: l'erba di questi pezzi e' messa a mano."""
    def go(R): mb, b = f_(R); cp_seed(mb); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
# ====================================================================== tavola 106: cibo, banchi e cucina
def cp_roof(mb, R, X, yf, yb, zf, zb, zr, yr=0., cols=('#96381F', '#A8442A', '#86321E', '#B4522C', '#9A4024'), ex=.34, w=.31):
    fr = lambda u, v: Vector((lerp(-X, X, u), lerp(yf, yr, v), lerp(zf, zr, v)+.10*(2*u-1)**2*v+.03*(2*u-1)**2))
    bk = lambda u, v: Vector((lerp(-X, X, u), lerp(yb, yr, v), lerp(zb, zr, v)+.10*(2*u-1)**2*v+.03*(2*u-1)**2))
    for f in (fr, bk):
        ch_shakes(mb, R, f, (0, yr, zf-.3), ex=ex, w=w, th=.042, cols=cols, lining='#6A2E1C', moss=.08)
        for u, sx in ((0, -1), (1, 1)): ch_barge(mb, R, f, u, (sx*.03, 0, 0), CP_WOOD, L3(4, 3, 2), .13)
    with tint(mb, CP_WOOD):
        for i in range(4): a, b = i/4, (i+1)/4; h = lambda t: zr+.10*(2*t-1)**2+.03*(2*t-1)**2+.07; log(mb, R, (lerp(-X-.12, X+.12, a), yr, h(a)), (lerp(-X-.12, X+.12, b), yr, h(b)), .072, .072, wob=.08, ends=(i == 0, i == 3), seg=2)
    if C.lod == 0:
        for x in (-X*.45, X*.45): cp_loop(mb, (x, yr, zr+.085), .10, .10, .020, k=10, plane='yz')
def cp_frame(mb, R, X, yf, yb, zf, zb, zr, yr=0.):
    """Quattro pali squadrati, travi, saette e legature del banco."""
    for x in (-X, X):
        sx = 1 if x > 0 else -1
        for y, z in ((yf, zf), (yb, zb)):
            cp_box(mb, R, (x, y, z/2), (.17, .17, z), CP_WOOD, long=2, bev=.022)
            if y == yf: cp_cross_lash(mb, (x, y-.09, z-.06), .085)
            cp_lash(mb, (x, y, z-.22), .12, k=1)
            cp_stick(mb, R, (x-sx*.05, y, z-.52), (x-sx*.48, y, z-.08), .052, col=CP_WOOD, seg=1)
        cp_box(mb, R, (x, (yf+yb)/2, (zf+zb)/2-.03), (.13, yb-yf+.34, .15), CP_WOOD, long=1)
        cp_box(mb, R, (x, yr, ((zf+zb)/2+zr)/2-.06), (.11, .11, zr-(zf+zb)/2), CP_WOOD, long=2)
    for y, z in ((yf, zf), (yb, zb)): cp_box(mb, R, (0, y, z+.01), (2*X+.62, .14, .16), CP_WOOD, long=0, bev=.022)
def cp_counter(mb, R, x0, x1, y0, y1, h, col=CP_WOOD, cloth_at=None, cloth_w=.62, red=False):
    """Banco: piano di tavoloni, montanti, fiancate di assi e telo col bordo d'oro."""
    for i in range(3): yy = lerp(y0, y1, (i+.5)/3); cp_box(mb, R, ((x0+x1)/2, yy, h-.04), (x1-x0+.14, (y1-y0)/3-.012, .09), col, long=0)
    for x in (x0+.05, x1-.05):
        for y in (y0+.06, y1-.06): cp_box(mb, R, (x, y, (h-.08)/2), (.12, .12, h-.08), CP_DARK, long=2)
    k = max(2, round((x1-x0)/L3(.22, .34, .7)))
    for i in range(k): cp_box(mb, R, (lerp(x0+.1, x1-.1, (i+.5)/k), y0+.07, (h-.1)/2+.05), ((x1-x0-.2)/k-.012, .04, h-.2), R.choice((CP_WOOD, CP_RED, '#8A4A2C')), long=2, bev=.006)
    for x in (x0+.06, x1-.06): cp_box(mb, R, (x, (y0+y1)/2, h*.46), (.05, y1-y0-.2, h*.62), CP_RED, long=1)
    for z in (.14, h-.16): cp_box(mb, R, ((x0+x1)/2, y0+.03, z), (x1-x0, .06, .08), CP_DARK, long=0)
    if cloth_at is not None:
        cx = cloth_at; w = cloth_w; drop = h*.56
        def f(u, v):                                                                              # v: 0 dietro sul piano, poi oltre il bordo davanti
            x = cx-w/2+w*u; s_ = v*(y1-y0+drop)
            if s_ < (y1-y0)*.92: return Vector((x, y1-.04-s_, h+.016+.004*math.sin(u*9)))
            d = s_-(y1-y0)*.92; return Vector((x*1.0, y0-.075-.02*math.sin(u*math.pi*3)*min(1, d*3), h+.016-d))
        cp_cloth(mb, f, L3(8, 6, 3), L3(16, 9, 5), CP_GREEN, out=-1)
        t = ((y1-y0)*.92)/(y1-y0+drop)
        cp_motif(mb, f, cp_stripe(.06, .94, .945, .962, 5)+cp_stripe(.06, .94, t+.04, t+.052, 5)+cp_stripe(.06, .085, t+.05, .945, 1)+cp_stripe(.915, .94, t+.05, .945, 1), CP_GOLD, -1)
        m = lambda u, v: [[(u-.05, v), (u, v-.03), (u+.05, v), (u, v+.03)], [(u-.10, v+.012), (u-.055, v-.012), (u-.055, v+.02)], [(u+.10, v+.012), (u+.055, v+.02), (u+.055, v-.012)]]
        cp_motif(mb, f, m(.22, .90)+m(.78, .90)+m(.5, t+.10), CP_GOLD, -1)
        if red:
            def g(u, v):
                x = cx+w/2-.14+.32*u; s_ = v*(y1-y0+.26)
                if s_ < (y1-y0)*.92: return Vector((x, y1-.04-s_, h+.028))
                return Vector((x, y0-.10, h+.028-(s_-(y1-y0)*.92)))
            cp_cloth(mb, g, L3(6, 4, 2), L3(10, 6, 3), CP_RUST, out=-1)
            cp_motif(mb, g, cp_stripe(.12, .24, .05, .98, 1)+cp_stripe(.55, .72, .05, .98, 1), CP_GREEN, -1, sub=L3(8, 5, 3))
def cp_hang_bunch(mb, R, x, y, z, kind, L=.5):
    """Trecce appese: aglio, funghi o erbe."""
    cord(mb, [Vector((x, y, z)), Vector((x, y, z-L))], .014, CP_ROPE)
    cp_loop(mb, (x, y, z+.02), .08, .08, .016, k=L3(8, 6, 4), plane='yz')
    if kind == 'aglio':
        for i in range(L3(9, 6, 4)):
            t = i/L3(9, 6, 4); a = i*2.4; c = (x+math.cos(a)*.055, y+math.sin(a)*.055-.01, z-.1-L*t*.9)
            cp_turn(mb, R.choice(('#E8DCC0', '#D8C49A', '#EFE4CC')), [(0, -.05, .6), (.05, -.025, .9), (.052, .012, 1.1), (.014, .05, .9), (0, .085, .7)], c, n=L3(8, 5, 4))
    elif kind == 'funghi':
        for i in range(L3(7, 5, 3)):
            t = i/L3(7, 5, 3); a = i*2.3; cp_mushroom(mb, R, (x+math.cos(a)*.06, y+math.sin(a)*.05-.01, z-.12-L*t), .068, R.choice(('#8A4A22', '#A0602C', '#6E3A1E')), tilt=R.uniform(-30, 30))
    else:
        cp_loop(mb, (x, y, z-L*.45), .025, .025, .014, k=6)
        for i in range(L3(7, 6, 4)):
            a = R.uniform(0, 6.28); d = R.uniform(.02, .13); cp_sprig(mb, R, (x, y, z-L*.4), (x+math.cos(a)*d, y+math.sin(a)*d*.6, z-L-R.uniform(-.05, .12)), .045, R.choice(('#5A6A30', '#6E6430', '#46552A')), L3(5, 3, 2))
def cp_cauldron(mb, R, x, y, z0, hang=None):
    """Paiolo di ghisa sul fuoco con la pietraia attorno; hang = quota del gancio."""
    cp_stone_ring(mb, R, x, y, .80, 0, .17, L3(15, 13, 9), .24)
    cp_stone_ring(mb, R, x, y, .62, .13, .19, L3(11, 10, 7), .22)
    cp_turn(mb, '#2A1C16', [(.56, .02, 1), (0, .05, .8)], (x, y, 0), n=L3(14, 9, 6))
    for i in range(L3(7, 5, 3)):
        a = 6.283*i/L3(7, 5, 3)+.3; cp_stick(mb, R, (x+math.cos(a)*.52, y+math.sin(a)*.52, .10), (x+math.cos(a+.25)*.06, y+math.sin(a+.25)*.06, .19), .052, .042, '#3A241A', wob=.2, seg=1)
    cp_fire(mb, R, x, y, .10, .40, .42)
    n = L3(18, 13, 8)
    cp_turn(mb, '#2E2C30', [(0, 0, .5), (.25, .02, .6), (.45, .12, .8), (.55, .28, 1.), (.55, .44, 1.15), (.49, .57, 1.), (.47, .61, .8), (.525, .65, 1.5), (.53, .69, 1.3), (.47, .70, .8), (.45, .60, .4)], (x, y, z0), n=n)
    with tint(mb, '#FF7A1E'): lathe(mb, [(.20, -.004, .5), (.40, .075, .8), (.20, .010, .5)], FIRE, (x, y, z0), n=L3(14, 9, 0 if False else 5)) if C.lod == 0 else None
    cp_stew(mb, R, x, y, z0+.655, .47, .47, 16)
    zr = z0+.66
    for sg in (-1, 1):                                                                            # orecchie e manico ad arco
        cp_loop(mb, (x+sg*.545, y, zr-.07), .065, .065, .022, col='#34323A', k=L3(9, 6, 4), plane='xz')
    cp_curve(mb, R, [(x-.55, y, zr-.04), (x-.47, y, zr+.34), (x, y, zr+.56), (x+.47, y, zr+.34), (x+.55, y, zr-.04)], .022, '#3A3840')
    if C.lod < 2:
        cp_loop(mb, (x, y, zr+.56), .065, .05, .024, k=8, plane='xz')
        for q in (-.55, .55): cp_lash(mb, (x+q, y, zr-.02), .045, ax='x', k=2)
    if hang: cord(mb, [Vector((x, y, hang)), Vector((x, y, zr+.58))], .034, CP_ROPE)
    cp_spoon(mb, R, (x+.20, y-.44, zr+.13), (x+.38, y-.52, zr-.24), r=.072)
def forest_cauldron_kitchen(R):
    """La cucina grande della tavola 106: tettoia di scandole, paiolo appeso sul focolare di pietra, banco coi vasi."""
    mb = MB(); X, yf, yb, zf, zb, zr = 1.72, -.56, .80, 2.20, 2.34, 3.02
    cp_frame(mb, R, X, yf, yb, zf, zb, zr, .12)
    cp_roof(mb, R, X+.38, yf-.40, yb+.32, zf+.02, zb+.04, zr, .12)
    cx, cy = -.72, -.55
    cp_cauldron(mb, R, cx, cy, .36, hang=zf-.06)
    cp_lash(mb, (cx, yf, zf+.01), .11, ax='x', k=3); cord(mb, [Vector((cx, yf, zf-.08)), Vector((cx, cy, zf-.06))], .034, CP_ROPE)
    with tint(mb, '#B07040'): cp_spoon(mb, R, (cx-.60, cy-.66, .72), (cx-.42, cy-.80, .12), r=.095)
    cp_spoon(mb, R, (-.22, yf-.06, 2.10), (-.20, yf-.08, 1.66), r=.085)
    cp_counter(mb, R, .20, 1.66, -.62, .12, .92, cloth_at=.95, cloth_w=.72, red=True)
    for i in range(L3(12, 8, 4)): cp_box(mb, R, (.30+i*(1.28/L3(12, 8, 4))+.04, -.585, .12), (.09, .06, .18), R.choice((CP_RUST, '#8A2E1A')), long=2, bev=.008)
    for x_, y_, r_, h_, c_, l_ in ((.45, -.04, .13, .30, CP_GREEN, CP_GREEN), (.76, -.10, .12, .24, '#8E2A1E', '#8E2A1E'), (1.02, .02, .075, .17, CP_CLAY, CP_DARK), (1.08, -.22, .07, .10, CP_CLAY, None)): cp_pot(mb, R, x_, y_, .925, r_, h_, c_, l_)
    for i in range(4): cp_turn(mb, R.choice(('#8A4A24', '#A45E2E')), [(0, 0, .6), (.17-i*.006, .004, .8), (.185-i*.006, .03, 1.1), (.10, .048, 1), (0, .05, .9)], (1.40+R.uniform(-.015, .015), -.10+R.uniform(-.015, .015), .927+i*.046))
    cp_bowl(mb, R, .52, -.42, .945, .20, CP_DARK, .09)
    for i in range(L3(7, 6, 3)): a = R.uniform(0, 6.28); d = math.sqrt(R.random())*.13; cp_puff(mb, R, (.52+math.cos(a)*d, -.42+math.sin(a)*d, 1.025), (.075, .055, .045), R.choice(('#E8D4A8', '#D8B878', '#B8854A')), n=L3(7, 5, 4), m=L3(4, 3, 3), rz=R.uniform(0, 180))
    for i in range(L3(9, 5, 2)): cp_broadleaf(mb, R, (.45+R.gauss(0, .06), -.38+R.gauss(0, .05), 1.055), .10, R.choice(('#4F7A2A', '#6E9436')))
    for i, (dx, dz) in enumerate(((0, 0), (.14, 0), (.07, .09), (.02, .0))): cp_puff(mb, R, (.32+dx, .02+(.14 if i == 3 else 0), .965+dz), (.16, .12, .09), CP_STONE, n=L3(7, 6, 4), m=L3(4, 4, 3), rough=.14, rz=R.uniform(0, 90))
    for x_, y_, c_ in ((.02, -.30, '#8E2A1E'), (.04, .02, CP_GREEN)): cp_pot(mb, R, x_, y_, 0, .14, .34, c_, CP_CLAY)
    cp_pot(mb, R, .08, -.66, 0, .09, .22, CP_CLAY, CP_DARK); cp_pot(mb, R, .02, -.92, 0, .10, .12, CP_GREEN)
    # attizzatoio e molle appese al banco
    for sg in (-1, 1): cp_curve(mb, R, [(.27+sg*.03, -.70, .94), (.27-sg*.025, -.71, .55), (.27+sg*.06, -.72, .28), (.27+sg*.02, -.72, .12)], .016, '#2E2C30', m=L3(4, 2, 1))
    cp_hang_bunch(mb, R, 1.62, yf-.11, 2.02, 'funghi', .42); cp_hang_bunch(mb, R, X+.20, yf-.05, 2.10, 'aglio', .55); cp_hang_bunch(mb, R, .32, yf-.04, 2.12, 'erbe', .42)
    cp_hang_bunch(mb, R, 1.56, -.73, .74, 'aglio', .30)
    for i, (y_, z_) in enumerate(((-.62, .10), (-.42, .10), (-.22, .10), (-.52, .27), (-.32, .27), (-.42, .44), (.00, .10))):
        cp_logs_split(mb, R, -X-.32+R.uniform(-.05, .05), y_, z_, .62+R.uniform(-.08, .08), .095, R.uniform(-9, 9))
    cp_moss(mb, R, [(X, yf-.09, .03), (-X, yb, .03), (cx+.55, cy-.66, .12), (cx-.7, cy+.3, .15), (.3, -.66, .02)], .08)
    cp_grass(mb, R, [(x_+R.uniform(-.1, .1), y_) for x_, y_ in ((-1.95, .15), (-1.55, -1.05), (-.15, -1.42), (1.78, -.62), (1.8, .85), (-1.75, .9))], .55)
    b = [((x_-.1, y_-.1, 0), (x_+.1, y_+.1, z_)) for x_ in (-X, X) for y_, z_ in ((yf, zf), (yb, zb))]
    b += [((cx-.78, cy-.78, 0), (cx+.78, cy+.78, .34)), ((cx-.54, cy-.54, .34), (cx+.54, cy+.54, 1.06)), ((.2, -.68, 0), (1.72, .14, .96)), ((-X-.66, -.75, 0), (-X-.0, .12, .5))]
    return mb, b
def forest_market_stall(R):
    """Il banco piccolo della tavola 106: tetto di scandole, telo verde, ciotole, cesta davanti."""
    mb = MB(); X, yf, yb, zf, zb, zr = 1.02, -.40, .46, 2.00, 2.08, 2.52
    cp_frame(mb, R, X, yf, yb, zf, zb, zr)
    cp_roof(mb, R, X+.30, yf-.34, yb+.30, zf+.02, zb+.02, zr, 0., ex=.26, w=.25)
    cp_counter(mb, R, -X-.08, X+.08, -.48, .18, .88, cloth_at=.34, cloth_w=.78)
    for x_, y_, r_, cols, what in ((-.82, -.30, .15, ('#A81E2C', '#8A1430'), 'b'), (-.52, -.36, .13, ('#A81E2C',), 'b'), (-.40, -.04, .14, None, 'm'), (.10, -.06, .15, None, 'h'), (.52, -.02, .14, None, 'h'), (.82, -.22, .14, None, 'm')):
        cp_bowl(mb, R, x_, y_, .885, r_, CP_CLAY if what != 'h' else '#6E3A22')
        if what == 'b': cp_berries(mb, R, x_, y_, .945, r_*.8, r_*.8, 55, .024, cols, .07)
        elif what == 'm':
            for i in range(L3(7, 4, 2)): a = i*2.4; d = r_*.55*math.sqrt(i/7); cp_mushroom(mb, R, (x_+math.cos(a)*d, y_+math.sin(a)*d, 1.01+R.uniform(-.01, .02)), .058, '#D8B480', tilt=R.uniform(-25, 25))
        else:
            for i in range(L3(14, 7, 3)): cp_broadleaf(mb, R, (x_+R.gauss(0, r_*.3), y_+R.gauss(0, r_*.3), .97+R.uniform(0, .05)), .10, R.choice(('#4F7A2A', '#6E9436', '#3E5E26')))
    cp_pot(mb, R, .42, .12, .885, .08, .20, CP_CLAY)
    for z_, d in ((.20, .34), (.45, .20)):                                                        # gradini di cassa sul fianco
        cp_box(mb, R, (-X-.22-d/2+.14, -.18, z_), (d, .58, .05), CP_WOOD, long=1)
        for yy in (-.44, .08): cp_box(mb, R, (-X-.22-d/2+.14, yy, z_/2), (d*.8, .05, z_), CP_DARK, long=2)
    cp_loop(mb, (-X+.36, yf-.04, 1.74), .19, .26, .022, plane='xz', k=L3(18, 10, 6)); cord(mb, [Vector((-X+.36, yf-.02, zf-.05)), Vector((-X+.36, yf-.04, 1.98))], .022, CP_ROPE)
    cord(mb, [Vector((X+.27, yf, zf-.03)), Vector((X+.28, yf-.02, 1.30))], .02, CP_ROPE); cp_loop(mb, (X+.28, yf-.02, 1.27), .035, .035, .018, k=6, plane='xz')
    with put(mb, -.18, -.72, 0):
        merge(mb, basket(R, .24, .24), 0, 0, 0); cp_loop(mb, (0, 0, .235), .255, .255, .022, col='#8A6034')
        cp_cloth(mb, lambda u, v: Vector((-.05+.22*u, -.06-.22*v*min(1, v*2)+.0, .25+.035*math.sin(v*3.1)-.14*max(0, v-.6)*2)), L3(5, 3, 2), L3(6, 4, 2), '#5E7C38', out=-1)
        for i in range(L3(16, 8, 4)): cp_broadleaf(mb, R, (R.gauss(0, .09), R.gauss(.03, .07), .22+R.uniform(0, .09)), .13, R.choice(('#4F7A2A', '#6E9436', '#8AAE46')))
    cp_cross_lash(mb, (-X, yf-.09, 1.02), .09)
    cp_grass(mb, R, [(-1.55, -.3), (1.2, -.52), (1.15, .6), (-1.2, .6)], .5); cp_moss(mb, R, [(-X, yf-.08, .03), (X, yf-.08, .03)], .07)
    b = [((x_-.1, y_-.1, 0), (x_+.1, y_+.1, z_)) for x_ in (-X, X) for y_, z_ in ((yf, zf), (yb, zb))]+[((-X-.1, -.52, 0), (X+.1, .2, .9)), ((-X-.5, -.46, 0), (-X-.1, .1, .46)), ((-.44, -.97, 0), (.08, -.47, .26))]
    return mb, b
def cp_tray(mb, R, w, d, cols, k):
    """Setaccio: cornice di legno, rete di filo e bacche."""
    h = .09
    for sg in (-1, 1):
        cp_box(mb, R, (0, sg*(d/2-.035), h/2), (w, .07, h), '#8A5428', long=0)
        cp_box(mb, R, (sg*(w/2-.035), 0, h/2), (.07, d-.13, h), '#96602E', long=1)
    if C.lod == 0:
        for sx in (-1, 1):
            for sy in (-1, 1): cp_bead(mb, (sx*(w/2-.035), sy*(d/2-.035), h+.004), .016, '#C8964A', .01)
    cp_flat(mb, [(-w/2+.06, -d/2+.06, .022), (w/2-.06, -d/2+.06, .022), (w/2-.06, d/2-.06, .022), (-w/2+.06, d/2-.06, .022)], [(0, 1, 2, 3)], '#4A3420', both=True)
    nx, ny = L3(13, 7, 0), L3(9, 5, 0)
    for i in range(nx):
        x = -w/2+.07+(w-.14)*(i+.5)/max(1, nx); cp_flat(mb, [(x-.006, -d/2+.07, .030), (x+.006, -d/2+.07, .030), (x+.006, d/2-.07, .030), (x-.006, d/2-.07, .030)], [(0, 1, 2, 3)], '#C0A878')
    for i in range(ny):
        y = -d/2+.07+(d-.14)*(i+.5)/max(1, ny); cp_flat(mb, [(-w/2+.07, y-.006, .033), (w/2-.07, y-.006, .033), (w/2-.07, y+.006, .033), (-w/2+.07, y+.006, .033)], [(0, 1, 2, 3)], '#A89060')
    cp_berries(mb, R, 0, 0, .032, w/2-.12, d/2-.12, k, .023, cols, .03)
def forest_berry_trays(R):
    """Tre setacci di bacche a seccare, accavallati."""
    mb = MB()
    with put(mb, -.34, .02, .0, 22): cp_tray(mb, R, .86, .62, ('#4A1C3C', '#8A1430', '#2E1A40'), 130)
    with put(mb, .40, .18, .06, -14, 3, 0): cp_tray(mb, R, .86, .62, ('#A81E2C', '#8A1430', '#C0302C'), 140)
    with put(mb, -.10, .10, .20, 14, -4, 3): cp_tray(mb, R, .92, .66, ('#A81E2C', '#8A1430', '#3E1E46'), 190)
    cp_box(mb, R, (-.52, .26, .10), (.09, .09, .20), CP_DARK, long=2); cp_box(mb, R, (.10, -.14, .09), (.09, .09, .18), CP_DARK, long=2)
    for a, b in (((.52, -.34, .03), (.98, -.28, .05)), ((.55, -.30, .03), (.90, -.52, .04)), ((-.75, .30, .03), (-.95, .55, .04))): cp_sprig(mb, R, a, b, .11)
    for p in ((.30, -.50), (.40, -.55), (.48, -.45), (.22, -.58), (-.35, -.48)): cp_bead(mb, (p[0], p[1], .025), .026, '#8A1430')
    return mb, []
def forest_mushroom_rack(R):
    """Due pali, una traversa e cinque filze di funghi a seccare."""
    mb = MB(); X, H = .98, 1.72
    for x in (-X, X):
        cp_stick(mb, R, (x, 0, -.2), (x+R.uniform(-.02, .02), 0, H+.14), .075, .065, '#7A4A2A', wob=.12)
        cp_cross_lash(mb, (x, -.075, H), .09); cp_lash(mb, (x, 0, H), .085)
    P_ = [Vector((lerp(-X-.20, X+.20, i/6), -.045, H+.02-.035*math.sin(math.pi*i/6))) for i in range(7)]
    for i, (a, b) in enumerate(zip(P_, P_[1:])): cp_stick(mb, R, a, b, .052, .052, '#6E4228', ends=(i == 0, i == 5), seg=1)
    for q, x in enumerate((-.66, -.33, 0, .33, .66)):
        L = R.uniform(1.02, 1.24); zt = H-.02
        cord(mb, [Vector((x, -.05, zt)), Vector((x+R.uniform(-.02, .02), -.05, zt-L))], .016, CP_ROPE)
        cp_loop(mb, (x, -.045, zt+.03), .062, .062, .016, k=L3(8, 6, 4), plane='yz')
        k = L3(6, 5, 4)
        for i in range(k):
            z = zt-.22-(L-.28)*i/(k-1)
            for j in range(1 if (i+q) % 3 else 2):
                cp_mushroom(mb, R, (x+R.uniform(-.035, .035)+(j*.07-.03 if not (i+q) % 3 else 0), -.05+R.uniform(-.03, .03), z-j*.035), R.uniform(.072, .098), R.choice(('#8A4A22', '#A0602C', '#6E3A1E', '#B4722E')), tilt=R.uniform(-35, 35))
    for i in range(3): cp_sprig(mb, R, (-X-.03, -.10, H-.12), (-X-.20+i*.09, -.12, H-.62-.08*(i % 2)), .10)
    cp_grass(mb, R, [(x+R.uniform(-.12, .12), R.uniform(-.15, .15)) for x in (-X, -X, X, X)], .5)
    return mb, [((-X-.08, -.08, 0), (-X+.08, .08, H+.14)), ((X-.08, -.08, 0), (X+.08, .08, H+.14))]
def forest_flour_sacks(R):
    """Quattro sacchi con la foglia, uno aperto pieno di farina, ghiande e piattino."""
    mb = MB()
    cp_sack(mb, R, -.46, .14, 0, .27, .68, CP_BURLAP, emblem=CP_GOLD)
    cp_sack(mb, R, .04, .40, 0, .28, .84, '#AC8C5A')
    cp_sack(mb, R, .52, .16, 0, .25, .70, CP_BURLAP, emblem=CP_GOLD)
    cp_sack(mb, R, .06, -.14, 0, .34, .62, '#C2A470', tied=False, fill='#EAD8AE', emblem=CP_GOLD)
    for i, (x, y, z) in enumerate(((-.62, -.30, 0), (-.54, -.36, 0), (-.46, -.30, 0), (-.56, -.24, 0), (-.40, -.40, 0), (-.50, -.44, 0), (-.56, -.31, .07), (-.49, -.34, .07), (-.36, -.32, 0))): cp_acorn(mb, R, (x, y, z), .052)
    cp_acorn(mb, R, (.72, -.02, .32), .045)
    cp_bowl(mb, R, .46, -.42, 0, .13, '#B8864C', .05)
    cp_puff(mb, R, (.46, -.42, .04), (.21, .21, .07), '#EAD8AE', n=L3(10, 7, 5), m=L3(5, 4, 3), rough=.1)
    cp_puff(mb, R, (.30, -.50, .006), (.22, .16, .02), '#EAD8AE', n=L3(9, 6, 4), m=3, rough=.2)
    for i in range(L3(7, 4, 2)): cp_broadleaf(mb, R, (.66+R.gauss(0, .06), -.20+R.gauss(0, .08), .03+.012*i), .18, R.choice(('#4F6A2A', '#5E7E30')))
    return mb, [((-.72, -.1, 0), (.78, .66, .62)), ((-.3, -.48, 0), (.42, .2, .56))]
def cp_platter(mb, R, rx, ry, col='#8E4426'):
    """Piatto di corteccia sfrangiato."""
    n = L3(24, 16, 9); sd = R.uniform(0, 9)
    ring = lambda k, z, jag: [(math.cos(6.283*i/n)*rx*k*(1+jag*(.12*n3((i*.9, sd, k), 1.3)+(.07 if i % 2 else -.04))), math.sin(6.283*i/n)*ry*k*(1+jag*.08*n3((i*.7, sd+4, k), 1.3)), z+jag*.018*n3((i*.6, sd, 2), 1.)) for i in range(n)]
    rings = [ring(.55, 0, 0), ring(.92, .025, .3), ring(1.12, .085, 1), ring(.96, .062, .5), ring(.78, .042, 0), ring(.02, .040, 0)]
    V = sum(rings, []); Q = sum(([q]*n for q in (.6, .75, 1.15, .9, .72, .8)), [])
    cp_flat(mb, V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(5) for i in range(n)], col, Q)
    cp_flat(mb, rings[0], [tuple(range(n))[::-1]], col, .45)
    if C.lod == 0:
        for i in range(18):
            a = R.uniform(0, 6.28); p = Vector((math.cos(a)*rx*.86, math.sin(a)*ry*.86, .052)); q = Vector((math.cos(a)*rx*1.14, math.sin(a)*ry*1.14, .10)); s_ = Vector((-math.sin(a), math.cos(a), 0))*.016
            cp_flat(mb, [p-s_, p+s_, q], [(0, 1, 2)], R.choice(('#A8542C', '#6E3018', '#B8643A')), [.7, .8, 1.15], both=True)
def forest_served_food(R):
    """La tavola imbandita per terra: tre piatti di corteccia (stufato, pane e formaggio, funghi), tovaglioli, cucchiaio, ghiande."""
    mb = MB()
    for cx_, cy_, w, d, rz in ((.40, -.14, .55, .40, -10), (-.42, .08, .34, .26, 14)):
        with put(mb, cx_, cy_, .006, rz):
            f = lambda u, v, w=w, d=d: Vector((w*(u-.5)*1.5, d*(v-.5)*1.4, .006+.008*math.sin(u*11)*math.sin(v*8)))
            cp_cloth(mb, f, L3(10, 6, 3), L3(8, 5, 3), CP_GREEN, out=1)
            cp_motif(mb, f, cp_stripe(.02, .98, .07, .11, 6)+cp_stripe(.02, .98, .89, .93, 6)+cp_stripe(.90, .93, .11, .89, 1), CP_GOLD, 1)
    with put(mb, -.08, -.20, .025, -6):
        cp_platter(mb, R, .40, .29); cp_stew(mb, R, 0, 0, .075, .30, .22, 28)
    with put(mb, -.26, .30, .02, 12):
        cp_platter(mb, R, .34, .24)
        cp_turn(mb, '#D8A860', [(0, 0, .7), (.13, .004, .8), (.15, .025, 1.05), (.09, .046, 1.15), (0, .052, 1.1)], (.13, .03, .055), n=L3(16, 10, 6))
        for i in range(L3(18, 8, 0)): a = R.uniform(0, 6.28); d = math.sqrt(R.random())*.11; cp_bead(mb, (.13+math.cos(a)*d, .03+math.sin(a)*d, .106-d*.1), .012, '#8A4A1E', .006)
        for i in range(2): cp_puff(mb, R, (-.16+i*.07, -.03+i*.05, .075+i*.03), (.16, .14, .05), '#E8CE88', rz=20*i)
        cp_berries(mb, R, .0, -.10, .05, .09, .06, 22, .022, ('#A81E2C', '#8A1430'), .05)
        for i in range(L3(12, 6, 3)): cp_broadleaf(mb, R, (-.12+R.gauss(0, .06), .12+R.gauss(0, .03), .07+R.uniform(0, .03)), .12, R.choice(('#4F7A2A', '#6E9436')))
        for i in range(L3(4, 3, 1)): cp_mushroom(mb, R, (-.02+R.gauss(0, .05), .02+R.gauss(0, .04), .09), .045, '#A0602C', tilt=70)
    with put(mb, .46, .12, .025, -20):
        cp_platter(mb, R, .34, .22)
        for i in range(L3(11, 8, 4)): cp_mushroom(mb, R, (R.gauss(.03, .09), R.gauss(-.02, .06), .085+R.uniform(0, .02)), .048, R.choice(('#D8B480', '#E8CFA0', '#B4824A')), tilt=R.uniform(40, 90))
        for i in range(L3(15, 10, 4)): cp_broadleaf(mb, R, (R.gauss(-.07, .09), R.gauss(.03, .05), .07+R.uniform(0, .05)), .10, R.choice(('#4F7A2A', '#6E9436', '#8AAE46')))
    cp_bowl(mb, R, -.62, -.06, .012, .13, '#8A4A26', .09); cp_berries(mb, R, -.62, -.06, .075, .10, .10, 30, .024, ('#A81E2C', '#8A1430'), .045)
    cp_spoon(mb, R, (.74, -.44, .03), (.42, -.30, .055), r=.075)
    for p in ((.66, -.14), (.74, -.10), (.72, -.22), (.80, -.18), (.60, -.04), (-.44, -.42)): cp_acorn(mb, R, (p[0], p[1], .012), .045)
    for a, b in (((-.55, -.30, .03), (-.88, -.44, .04)), ((-.50, -.34, .03), (-.62, -.56, .03)), ((.62, .22, .04), (.95, .10, .06)), ((.55, -.36, .03), (.90, -.34, .04)), ((-.50, .22, .03), (-.76, .38, .05))): cp_sprig(mb, R, a, b, .085)
    return mb, []
# ====================================================================== tavola 107: attrezzi di mestiere
CP_HAFT, CP_BLADE, CP_FIT = '#A84E22', '#6E7486', '#38363A'
def cp_studs(mb, pts, y, r=.018):
    if C.lod: return
    for x, z in pts:
        for sg in (-1, 1): cp_bead(mb, (x, sg*y, z), r, '#D9A63C', r*.8)
def cp_grip(mb, R, z0, z1, r, col='#B89458', band=True):
    """Fasciatura di corda sul manico verticale, con le ghiere di ferro."""
    if C.lod < 2:
        k = max(2, int((z1-z0)/.028)); P_ = []
        for i in range(k*L3(9, 5, 0)+1):
            t = i/(k*L3(9, 5, 1)); a = 6.283*k*t; P_.append(Vector((math.cos(a)*r, math.sin(a)*r, lerp(z0, z1, t))))
        cord(mb, P_, .0165, col)
    else: cp_turn(mb, col, [(r, z0, .8), (r, z1, 1)])
    if band:
        for z in (z0-.028, z1+.028): cp_turn(mb, CP_FIT, [(r-.004, z-.022, .7), (r+.014, z-.014, 1.2), (r+.014, z+.014, 1.2), (r-.004, z+.022, .7)])
def cp_haft(mb, R, pts, r, r1=None):
    cp_curve(mb, R, pts, r, CP_HAFT, r1)
def cp_felling_axe(mb, R, grip=True):
    """Scure da abbattimento: manico curvo lungo 0,85 m in piedi lungo +Z, taglio verso +X."""
    cp_haft(mb, R, [(0, 0, 0), (0, 0, .09), (.022, 0, .34), (-.012, 0, .62), (0, 0, .86)], .033, .030)
    cp_turn(mb, CP_HAFT, [(0, -.02, .7), (.048, 0, .9), (.052, .05, 1.1), (.036, .09, 1)], rect_=W_PAINT[0])
    with put(mb, .012, 0, 0): cp_grip(mb, R, .12, .22, .038)
    cp_prism(mb, R, [(-.075, .66), (.03, .665), (.11, .64), (.20, .555), (.245, .545), (.262, .68), (.255, .80), (.215, .875), (.11, .81), (.03, .815), (-.075, .82)], .062, CP_BLADE, wood=False)
    cp_prism(mb, R, [(.175, .575), (.245, .545), (.262, .68), (.255, .80), (.215, .875), (.18, .835), (.215, .71)], .040, '#C9D0DA', wood=False, q=1.0)
    with put(mb, -.012, 0, 0): cp_grip(mb, R, .605, .645, .036, band=False)
    cp_turn(mb, CP_FIT, [(.036, .575, .8), (.048, .59, 1.1), (.038, .61, .8)]); cp_studs(mb, [(0, .59), (.0, .74)], .044)
    cp_turn(mb, CP_HAFT, [(.032, .815, .9), (.040, .86, 1.1), (0, .875, 1)], rect_=W_PAINT[0])
def cp_hatchet(mb, R):
    """Accetta leggera col becco: 0,6 m."""
    cp_haft(mb, R, [(0, 0, 0), (0, 0, .2), (.008, 0, .40)], .027, .025)
    for z in (.03, .24): cp_grip(mb, R, z, z+.05, .030)
    cp_prism(mb, R, [(-.018, .38), (.022, .38), (.022, .47), (.085, .495), (.155, .44), (.175, .52), (.16, .615), (.105, .60), (.025, .565), (-.02, .555), (-.085, .605), (-.13, .60), (-.09, .545), (-.02, .51)], .030, CP_BLADE, wood=False)
    cp_prism(mb, R, [(.13, .455), (.155, .44), (.175, .52), (.16, .615), (.135, .60), (.152, .52)], .020, '#D0D8E0', wood=False)
    cp_studs(mb, [(0, .40), (.002, .46)], .018, .013)
def cp_mallet(mb, R):
    """Mazzuolo di legno cerchiato: manico lungo +Z, testa orizzontale lungo X."""
    cp_haft(mb, R, [(0, 0, 0), (0, 0, .2), (0, 0, .42)], .030, .033)
    cp_turn(mb, CP_HAFT, [(0, -.02, .7), (.044, 0, 1), (.046, .06, 1.1), (.032, .08, 1)], rect_=W_PAINT[0])
    cp_grip(mb, R, .10, .20, .034, '#4A3424'); cp_grip(mb, R, .325, .36, .036, band=False)
    cp_box(mb, R, (0, 0, .50), (.31, .165, .175), CP_HAFT, long=0, bev=.026)
    for x in (-.105, .105): cp_box(mb, R, (x, 0, .50), (.038, .178, .188), CP_FIT, long=2, bev=.006); cp_studs(mb, [(x, .50)], .092, .014)
def cp_froe(mb, R):
    """Coltellaccio da spacco: manico corto e lama lunga e dritta."""
    cp_haft(mb, R, [(0, 0, 0), (0, 0, .13), (0, 0, .27)], .036, .032)
    cp_turn(mb, CP_HAFT, [(0, -.025, .7), (.05, -.01, 1), (.05, .045, 1.1), (.038, .065, 1)], rect_=W_PAINT[0])
    cp_grip(mb, R, .14, .20, .037)
    cp_box(mb, R, (0, 0, .285), (.09, .056, .06), CP_FIT, long=0, bev=.008)
    cp_prism(mb, R, [(-.042, .30), (.042, .30), (.050, .74), (-.040, .70)], .016, CP_BLADE, wood=False)
    cp_prism(mb, R, [(.020, .31), (.043, .31), (.050, .74), (.026, .725)], .019, '#C4CCD8', wood=False)
    cp_studs(mb, [(-.02, .285), (.02, .285)], .032, .011)
def cp_tongs(mb, R):
    """Tenaglie da tronchi: due manici di legno, perno e ganasce curve, una catenella."""
    for sg in (-1, 1):
        cp_haft(mb, R, [(sg*.13, 0, .42), (sg*.19, 0, .70), (sg*.23, 0, .93)], .028, .030)
        for z, x in ((.46, .14), (.86, .217)):
            with put(mb, sg*x, 0, z, 0, 0, sg*12): cp_turn(mb, CP_FIT, [(.028, -.035, .7), (.042, -.02, 1.2), (.042, .02, 1.2), (.028, .035, .7)])
        cp_curve(mb, R, [(sg*.135, 0, .44), (sg*.085, 0, .34), (-sg*.02, 0, .27), (-sg*.10, 0, .17), (-sg*.115, 0, .08), (-sg*.045, 0, .0)], .026, CP_FIT, .016)
    with put(mb, 0, 0, .29, 0, 90): cp_turn(mb, CP_FIT, [(0, -.045, .7), (.075, -.04, 1), (.075, .04, 1), (0, .045, .7)])
    cp_studs(mb, [(0, .29)], .048, .030)
    for i in range(L3(6, 4, 0)):
        t = i/5; c = (.235+.05*math.sin(t*3.1), 0, .93-.02-.075*i)
        cp_loop(mb, c, .028, .046, .010, col=CP_FIT, k=L3(9, 6, 4), plane='xz' if i % 2 else 'yz')
def cp_hook(mb, R):
    """Zappino da tronchi: asta lunga 1,4 m, punta al piede e uncino in cima."""
    cp_haft(mb, R, [(0, 0, .10), (0, 0, .6), (0, 0, 1.12)], .029, .028)
    cp_turn(mb, CP_FIT, [(0, -.06, .8), (.022, .03, 1.1), (.036, .10, 1), (.036, .16, 1.1), (.028, .17, .8)])
    cp_grip(mb, R, 1.00, 1.08, .032)
    cp_curve(mb, R, [(0, 0, 1.10), (0, 0, 1.22), (.02, 0, 1.32), (.09, 0, 1.37), (.17, 0, 1.33), (.19, 0, 1.24), (.155, 0, 1.19)], .030, CP_FIT, .008)
    cp_prism(mb, R, [(-.015, 1.24), (-.085, 1.285), (-.02, 1.31)], .020, CP_BLADE, wood=False)
    cp_studs(mb, [(0, .13)], .036, .012)
def cp_handle_saw(mb, R, s):
    """Impugnatura a D del segone (lato s = -1 o 1 lungo X), con l'occhiello vero."""
    O = [(0, -.02), (.10, -.035), (.22, -.04), (.30, .02), (.31, .10), (.27, .15), (.30, .24), (.22, .28), (.12, .265), (.02, .255), (-.10, .235), (-.12, .17), (-.03, .15), (-.02, .06)]
    I = [(.07, .06), (.11, .045), (.16, .045), (.20, .07), (.215, .10), (.20, .13), (.19, .165), (.17, .19), (.135, .195), (.09, .19), (.065, .17), (.055, .14), (.055, .11), (.06, .085)]
    n = len(O); th = .062
    with tint(mb, CP_HAFT):
        rw = W_PAINT[1]; V = [(s*x, y, z) for y in (-th/2, th/2) for P_ in (O, I) for x, z in P_]
        us = [uv(rw, (x+.12)/.45, .1+.8*(z+.05)/.35) for y in (0, 1) for P_ in (O, I) for x, z in P_]
        F = []
        for i in range(n):
            j = (i+1) % n
            F += [(i, j, n+j, n+i), (2*n+j, 2*n+i, 3*n+i, 3*n+j), (j, i, 2*n+i, 2*n+j), (n+i, n+j, 3*n+j, 3*n+i)]
        if s < 0: F = [g[::-1] for g in F]
        mb.add(V, F, us, [1. if i % n % 2 else .9 for i in range(len(V))], smooth=False)
    for k in range(L3(3, 2, 0)): cp_loop(mb, (s*(.005+k*.028), 0, .105), .045, .135, .016, k=L3(10, 7, 5), plane='yz')
    cp_box(mb, R, (-s*.06, 0, .10), (.07, .078, .21), CP_FIT, long=2, bev=.008)
    cp_studs(mb, [(-s*.06, .05), (-s*.06, .15), (-s*.03, .215)], .042, .018)
def cp_crosscut(mb, R, L=1.30):
    """Segone a due mani: dorso arcuato, denti grandi, scanalatura coi ribattini e impugnature a D."""
    k = L3(16, 16, 6); top = lambda t: .175+.085*math.sin(math.pi*t); bot = lambda t: .03+.085*math.sin(math.pi*t)*.8
    pts = [(lerp(-L/2, L/2, t), top(t)) for t in (i/10 for i in range(11))]
    for i in range(k, 0, -1):
        t, t2 = i/k, (i-.55)/k; pts += [(lerp(-L/2, L/2, t), bot(t)), (lerp(-L/2, L/2, t2)+.01, bot(t2)-.075)]
    pts.append((-L/2, bot(0)))
    cp_prism(mb, R, pts, .016, CP_BLADE, wood=False)
    m = L3(14, 8, 4); P_ = [(lerp(-L/2+.10, L/2-.10, i/m), top(.08+.84*i/m)-.055) for i in range(m+1)]
    cp_prism(mb, R, [(x, z-.008) for x, z in P_]+[(x, z+.008) for x, z in P_[::-1]], .024, '#40404E', wood=False)
    cp_studs(mb, [(lerp(-L/2+.12, L/2-.12, t), top(.1+.8*t)-.055) for t in (0, .27, .73, 1)], .016, .020)
    for s in (-1, 1):
        with put(mb, s*(L/2+.02), 0, .02): cp_handle_saw(mb, R, s)
def cp_block(mb, R, x, y, r, h, col='#7A3A22'):
    """Ceppo con la corteccia a solchi e la testa a legno vivo."""
    bark_log(mb, R, (x, y, -.02), (x+.005, y, h), r*1.08, r*.96, col=col, seg=L3(3, 2, 1))
    if C.lod < 2:
        for i in range(L3(5, 3, 0)):
            a = 6.283*i/5+R.uniform(-.4, .4); cp_curve(mb, R, [(x+math.cos(a)*r*.8, y+math.sin(a)*r*.8, h*.55), (x+math.cos(a)*r*1.1, y+math.sin(a)*r*1.1, .07), (x+math.cos(a)*r*1.55, y+math.sin(a)*r*1.55, -.02)], r*.14, col, .01, m=L3(3, 2, 1))
def forest_crosscut_saw(R):
    """Il segone grande a due mani appoggiato su due ceppi."""
    mb = MB()
    for x in (-.52, .52): cp_block(mb, R, x, .06, .17, .36)
    with put(mb, 0, -.02, .36+.045-.115+.02, 0, -10): cp_crosscut(mb, R, 1.36)
    cp_sprig(mb, R, (.30, -.20, .02), (.78, -.30, .05), .13); cp_sprig(mb, R, (.36, -.16, .02), (.62, -.42, .03), .11); cp_sprig(mb, R, (-.30, -.18, .02), (-.02, -.34, .04), .10)
    cp_acorn(mb, R, (-.34, -.30, 0), .06)
    cp_grass(mb, R, [(-.78, .08), (.80, .14), (.4, .28)], .45); cp_moss(mb, R, [(-.40, -.06, .03), (.62, .18, .03)], .09)
    return mb, [((-.9, -.18, 0), (.9, .28, .66))]
def forest_tool_stump(R):
    """Ceppo da lavoro con la scure piantata, il mazzuolo sopra, coltellaccio e accetta appoggiati."""
    mb = MB(); h = .55
    cp_block(mb, R, 0, 0, .33, h)
    with put(mb, .42, -.04, h+.33, 0, 0, -114): cp_felling_axe(mb, R)
    with put(mb, -.12, .12, h, 24): cp_mallet(mb, R)
    with put(mb, -.34, -.34, .02, 35, -17, 14): cp_froe(mb, R)
    with put(mb, .30, -.40, .02, -28, -20, -10): cp_hatchet(mb, R)
    chips(mb, R, .1, -.45, .45, 16)
    cp_sprig(mb, R, (.40, -.30, .02), (.72, -.18, .04), .11)
    cp_grass(mb, R, [(-.46, .2), (.42, .26), (.05, .42)], .5); cp_moss(mb, R, [(-.30, -.18, .04), (.22, .28, .04)], .09)
    return mb, [((-.36, -.36, 0), (.36, .36, h)), ((-.3, -.1, h), (.5, .28, h+.4))]
def forest_tool_rest(R):
    """Cavalletto basso con le tenaglie con la catena, lo zappino e l'accetta appoggiati."""
    mb = MB(); zt = .74
    for x in (-.62, .62):
        for sg in (-1, 1): cp_stick(mb, R, (x, .14+sg*.24, -.04), (x, .14-sg*.05, zt+.10), .042, .036, '#7A4628')
        cp_lash(mb, (x, .14, zt-.02), .062, ax='x', k=2)
    cp_stick(mb, R, (-.82, .14, zt), (.82, .14, zt), .052, col='#8A5030')
    with put(mb, -.34, -.06, .02, 0, -12): cp_tongs(mb, R)
    with put(mb, .20, -.22, .06, 0, -15, 3): cp_hook(mb, R)
    with put(mb, .48, -.10, .02, 180, 10, 0): cp_hatchet(mb, R)
    cp_sprig(mb, R, (-.05, -.30, .02), (.30, -.36, .04), .10); cp_grass(mb, R, [(-.7, .3), (.72, .3), (.1, -.3)], .45); cp_moss(mb, R, [(-.62, -.08, .02), (.66, .34, .02)], .08)
    return mb, [((-.82, -.2, 0), (.82, .42, zt+.08))]
# ====================================================================== tavola 108: mobili
def cp_bed_blanket(mb, R, x0, x1, yf, yb, z, col, drop, stripe=CP_GOLD, at=None, wave=.012):
    """Coperta sul letto che ricade sul davanti, con la balza d'oro."""
    W = yb-yf
    def f(u, v):
        x = lerp(x0, x1, u); s_ = v*(W+drop)
        if s_ < W-.05: return Vector((x, yb-.02-s_, z+wave*math.sin(u*13+v*4)+.02*math.sin(u*math.pi)*math.sin(math.pi*s_/W)))
        d = s_-(W-.05); r = min(d, .08)/.08*1.5708; dd = max(0, d-.08)
        return Vector((x, yf+.03-.075*math.sin(r)-.012*math.sin(u*15)*min(1, dd*6), z-.065*(1-math.cos(r))-dd))
    cp_cloth(mb, f, L3(14, 8, 4), L3(16, 10, 6), col, out=-1)
    t = (W-.05)/(W+drop)
    for u0, u1 in (at or ((.04, .085), (.915, .96))): cp_motif(mb, f, [[(u0, lerp(.02, .99, i/8)), (u1, lerp(.02, .99, i/8)), (u1, lerp(.02, .99, (i+1)/8)), (u0, lerp(.02, .99, (i+1)/8))] for i in range(8)], stripe, -1)
    if C.lod == 0: cp_motif(mb, f, [[(u0+.012, lerp(.04, .96, i/16)), ((u0+u1)/2, lerp(.04, .96, i/16)-.018), (u1-.012, lerp(.04, .96, i/16)), ((u0+u1)/2, lerp(.04, .96, i/16)+.018)] for u0, u1 in (at or ((.04, .085), (.915, .96))) for i in range(1, 16)], CP_GREEN, -1, off=.013, sub=1)
    cp_motif(mb, f, cp_stripe(.04, .96, .955, .985, 8), stripe, -1)
    return f
def cp_rope_net(mb, x0, x1, y0, y1, z, step=.13):
    if C.lod == 2: return
    step = step*L3(1, 1.8, 1)
    k = int((x1-x0)/step); m = int((y1-y0)/step)
    for i in range(1, k): x = lerp(x0, x1, i/k); cord(mb, [Vector((x, y0, z)), Vector((x, (y0+y1)/2, z-.012)), Vector((x, y1, z))], .0095, CP_ROPE)
    for j in range(1, m): y = lerp(y0, y1, j/m); cord(mb, [Vector((x0, y, z+.008)), Vector(((x0+x1)/2, y, z-.006)), Vector((x1, y, z+.008))], .0095, CP_ROPE)
def forest_bunk_bed(R):
    """Letto a castello di cedro legato con le corde, due coperte, cuscini e scaletta."""
    mb = MB(); X, Y, H = 1.06, .46, 1.82
    for x in (-X, X):
        for y in (-Y, Y):
            cp_box(mb, R, (x, y, H/2), (.135, .135, H), CP_RED, long=2, bev=.024)
            cp_box(mb, R, (x, y, H+.03), (.11, .11, .07), CP_WOOD, long=0, bev=.028)
        for z in (.52, 1.40, 1.66) if x < 0 else (.36, .66, 1.20, 1.52):
            cp_box(mb, R, (x, 0, z), (.06, 2*Y-.1, .15), CP_WOOD if z > 1 else CP_RED, long=1)
    for z in (.34, 1.18):
        for y in (-Y, Y):
            cp_stick(mb, R, (-X-.02, y, z), (X+.02, y, z), .058, .058, CP_RED, wob=.05)
            if C.lod < 2:
                for i in range(L3(13, 6, 0)): x = lerp(-X+.16, X-.16, i/(L3(13, 6, 2)-1)); cp_loop(mb, (x, y, z), .068, .068, .016, k=L3(9, 6, 4), plane='yz')
        cp_rope_net(mb, -X+.05, X-.05, -Y+.05, Y-.05, z-.02)
        cp_box(mb, R, (0, Y-.01, z+.20), (2*X, .05, .10), CP_WOOD, long=0)
        cp_puff(mb, R, (-.02, 0, z+.10), (2*X-.14, 2*Y-.08, .19), '#D9C69C', p=8, n=L3(20, 12, 8), m=L3(8, 6, 4), rough=.012)
        for x in (-X, X): cp_lash(mb, (x, -Y, z+.01), .10, k=3); cp_cross_lash(mb, (x, -Y-.07, z+.01), .08)
    cp_puff(mb, R, (-.76, .0, 1.45), (.38, .68, .17), '#E8D8B4', p=3., rough=.07, rz=4)
    cp_puff(mb, R, (-.72, .02, .62), (.40, .66, .19), CP_RUST, p=2.8, rough=.08, rz=-5)
    cp_bed_blanket(mb, R, -.50, .95, -Y+.02, Y-.03, 1.385, CP_GREEN, .10, at=((.035, .10),))
    cp_bed_blanket(mb, R, -.44, .96, -Y+.02, Y-.03, .545, CP_GREEN, .20, at=((.03, .09),))
    g = cp_bed_blanket(mb, R, .08, .66, -Y+.005, Y-.04, .575, CP_RUST, .44, at=((.05, .12), (.88, .95)))
    cp_fringe(mb, R, g, 1., 18, .09, CP_GREEN)
    for x in (.64, .90): cp_stick(mb, R, (x, -Y-.11, .04), (x, -Y-.11, 1.34), .033, col=CP_WOOD)
    for z in (.20, .46, .72, .98, 1.22):
        cp_stick(mb, R, (.60, -Y-.11, z), (.94, -Y-.11, z), .028, col=CP_WOOD, seg=1)
        for x in (.64, .90): cp_lash(mb, (x, -Y-.11, z), .045, k=2)
    for z in (.36, 1.06):
        cp_loop(mb, (X+.005, -Y-.10, z-.05), .055, .065, .014, col=CP_IRON, k=L3(12, 8, 5), plane='xz'); cp_bead(mb, (X, -Y-.08, z+.02), .03, CP_IRON)
    cp_grass(mb, R, [(x+R.uniform(-.06, .06), y-.08) for x in (-X, X) for y in (-Y,)]+[(X+.08, Y)], .3); cp_moss(mb, R, [(x, y-.08, .01) for x in (-X, X) for y in (-Y, Y)], .065)
    return mb, [((-X-.07, -Y-.07, 0), (X+.07, Y+.07, .66)), ((-X-.07, -Y-.07, 1.08), (X+.07, Y+.07, 1.52))]+[((x-.07, y-.07, 0), (x+.07, y+.07, H)) for x in (-X, X) for y in (-Y, Y)]
def forest_plank_bench(R):
    """Panca di un tronco spaccato con lo schienale a tavoloni, cuscino verde e ciocchi sotto."""
    mb = MB(); X = 1.08; wood, lt = '#C98A44', '#DCA258'
    for x in (-X+.22, X-.22):
        for sg in (-1, 1): cp_box(mb, R, (x, sg*.19+.02, .17), (.13, .11, .40), '#6E5236', long=2, rot=Matrix.Rotation(sg*.22, 4, 'X'))
        cp_box(mb, R, (x, .02, .34), (.17, .56, .10), '#7E5E3C', long=1)
        cp_box(mb, R, (x, .02, .16), (.08, .46, .08), '#7E5E3C', long=1)
        for y in (-.20, .24): cp_bead(mb, (x, y-.06, .34), .025, '#5A3E26')
    cp_box(mb, R, (0, -.03, .445), (2*X+.06, .52, .14), wood, long=0, bev=.04)
    for sg in (-1, 1):                                                                            # teste del tronco con gli anelli
        with put(mb, sg*(X+.033), -.03, .445, 0, 0, sg*90):
            n = L3(14, 10, 6)
            with tint(mb, '#E8B468'): mb.add([(math.cos(6.283*i/n)*.062, math.sin(6.283*i/n)*.25, .004) for i in range(n)]+[(0, 0, .008)], [(i, (i+1) % n, n) for i in range(n)], [uv(ENDS[0], .5+.45*math.cos(6.283*i/n), .5+.45*math.sin(6.283*i/n)) for i in range(n)]+[uv(ENDS[0], .5, .5)], [.8]*n+[1.])
    k = L3(14, 8, 4)
    for z0, z1, amp, col in ((.53, .72, .0, wood), (.735, .98, .055, lt)):
        top = [(lerp(-X, X, i/k), z1+amp*(math.sin(i/k*7.5+1)*.6+math.sin(i/k*17)*.25)) for i in range(k+1)]
        with put(mb, 0, .235, 0, 0, -7): cp_prism(mb, R, [(-X, z0), (X, z0)]+top[::-1], .085, col, y=(z0-.5)*.0)
    for x in (-X+.22, X-.22): cp_box(mb, R, (x, .30, .64), (.11, .09, .56), '#6E5236', long=2, rot=Matrix.Rotation(-.12, 4, 'X'))
    cp_puff(mb, R, (-.52, -.06, .555), (.68, .42, .11), CP_GREEN, p=5., rough=.04, rz=3)
    for sg in (-1, 1):
        cp_loop(mb, (-.52, -.06+sg*.0, .558), .345, .215, .010, col=CP_GOLD, k=L3(20, 12, 7)) if sg > 0 else None
    cp_fringe(mb, R, lambda u, v: Vector((-.84+.64*u, -.285, .53)), 0, 18, .075)
    for i, (y, z) in enumerate(((-.14, .09), (.04, .09), (.22, .09), (-.05, .24), (.13, .24))):
        cp_stick(mb, R, (-.42+R.uniform(-.05, .05), y, z), (.30+R.uniform(-.05, .05), y+R.uniform(-.02, .02), z), .085, .08, R.choice(('#C0683A', '#A85830', '#CC8048')), wob=.14, seg=2)
    cp_grass(mb, R, [(-X+.1, .3), (X-.1, .26)], .35)
    return mb, [((-X-.04, -.29, 0), (X+.04, .21, .52)), ((-X, .22, 0), (X, .36, 1.02))]
def forest_rocking_chair(R):
    """Sedia a dondolo di cedro curvato, seduta di corda, cuscino verde e scialle rosso sullo schienale."""
    mb = MB(); wd = '#A84E26'; X = .33
    for x in (-X, X):
        cp_curve(mb, R, [(x, -.62, .17), (x, -.48, .075), (x, -.20, .035), (x, .10, .035), (x, .38, .075), (x, .62, .19)], .046, wd, .040)
        cp_curve(mb, R, [(x, -.34, .05), (x, -.26, .22), (x, -.30, .40), (x, -.33, .52), (x, -.30, .66), (x, -.36, .71), (x*1.05, -.42, .665)], .040, wd, .034)       # gamba davanti
        cp_curve(mb, R, [(x, .24, .05), (x, .17, .22), (x, .24, .42), (x, .34, .70), (x, .43, .96), (x, .48, 1.14), (x, .57, 1.20), (x, .62, 1.14)], .045, wd, .030)  # montante e schienale
        cp_curve(mb, R, [(x*1.05, -.42, .665), (x*1.08, -.36, .725), (x*1.08, -.16, .715), (x*1.06, .10, .68), (x, .34, .70)], .038, wd)                        # bracciolo
        cp_curve(mb, R, [(x, -.34, .14), (x, -.08, .24), (x, .18, .16)], .028, wd)
        for p in ((x, -.34, .06), (x, .23, .06), (x, -.31, .40), (x, .34, .68)): cp_lash(mb, p, .056, k=1)
    for y, z in ((-.31, .40), (.22, .38)): cp_stick(mb, R, (-X-.04, y, z), (X+.04, y, z), .038, col=wd)
    for y, z in ((.30, .56), (.46, 1.06)): cp_stick(mb, R, (-X-.02, y, z), (X+.02, y, z), .030, col=wd)
    if C.lod < 2:
        for i in range(L3(11, 6, 0)): x = lerp(-X+.05, X-.05, i/(L3(11, 6, 2)-1)); cord(mb, [Vector((x, -.33, .42)), Vector((x, -.05, .41)), Vector((x, .23, .40))], .019, CP_ROPE)
        for i in range(L3(6, 4, 0)):
            x = lerp(-X+.07, X-.07, i/(L3(6, 4, 2)-1)); cord(mb, [Vector((x, .30, .56)), Vector((x, .46, 1.06))], .011, CP_ROPE)
        for i in range(L3(5, 3, 0)): t = (i+.5)/L3(5, 3, 1); cord(mb, [Vector((-X, lerp(.30, .46, t), lerp(.56, 1.06, t))), Vector((X, lerp(.30, .46, t), lerp(.56, 1.06, t)))], .011, CP_ROPE)
    cp_puff(mb, R, (0, -.07, .485), (.60, .52, .135), CP_GREEN, p=3.6, rough=.05)
    cp_loop(mb, (0, -.07, .485), .295, .258, .011, col=CP_GOLD, k=L3(24, 12, 7))
    def shawl(x0, x1, col, drop_f, drop_b, off):
        def f(u, v):
            x = lerp(x0, x1, u)+.02*math.sin(v*9+u*3); s_ = v*(drop_b+drop_f)
            if s_ < drop_b: d = drop_b-s_; return Vector((x, .50+.07+off*.5-.10*d/.6+.014*math.sin(u*13), 1.155-d))
            d = s_-drop_b
            if d < .12: a = math.pi*d/.12; return Vector((x, .50+(.07+off*.5)*math.cos(a), 1.155+(.04+off)*math.sin(a)))
            d -= .12; return Vector((x, .43-off-.34*d*d/max(.3, drop_f)*.6-.20*d+.016*math.sin(u*15)*min(1, d*4), 1.155-d))
        cp_cloth(mb, f, L3(10, 6, 3), L3(18, 12, 7), col, hang=1.19, out=-1)
        return f
    f = shawl(-.27, .12, CP_RUST, .46, .34, .012)
    cp_motif(mb, f, cp_stripe(.03, .97, .93, .965, 6), CP_GOLD, -1, hang=1.19); cp_fringe(mb, R, f, 1., 12, .07, CP_GOLD, hang=1.19)
    g = shawl(.06, .24, CP_GREEN, .56, .30, .030)
    cp_motif(mb, g, cp_stripe(.05, .95, .91, .945, 4)+cp_stripe(.72, .86, .5, .99, 1), CP_GOLD, -1, hang=1.19); cp_fringe(mb, R, g, 1., 6, .08, CP_GREEN, hang=1.19)
    return mb, [((-.40, -.45, 0), (.40, .34, .72)), ((-.40, .26, .72), (.40, .62, 1.22))]
def forest_stump_table(R):
    """Tavolo di un ceppo largo con le radici, ciotola di pani, boccale verde, formaggio e tovagliolo."""
    mb = MB(); h = .62; r = .62
    n = L3(52, 28, 12); m = L3(7, 4, 2); sd = R.uniform(0, 9)
    rad = lambda a, t: r*(1+.30*(1-t)**3+.055*math.sin(a*7+sd)*(1-t*.5)+.035*math.sin(a*17+1)+.04*n3((math.cos(a)*3, math.sin(a)*3, t*2), 1.4, 3))
    V, Q, U = [], [], []; rw = W_PAINT[2]
    for j in range(m+1):
        t = j/m
        for i in range(n+1):
            a = 6.283*(i % n)/n; groove = i % 3 == 0; q = rad(a, t)*(.94 if groove else 1.); V.append((math.cos(a)*q, math.sin(a)*q*.94, -.03+(h+.03)*t)); Q.append(.5 if groove else .82+.3*t); U.append(uv(rw, tri_wave(i/n*8), .1+.8*t))
    w = n+1; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(m) for i in range(n)]
    with tint(mb, '#5A3020'): mb.add(V[:w*(m//2+1)], F[:n*(m//2)], U[:w*(m//2+1)], Q[:w*(m//2+1)])
    with tint(mb, '#8A4224'):
        b0 = w*(m//2); mb.add(V[b0:], [tuple(k-b0 for k in f) for f in F[n*(m//2):]], U[b0:], Q[b0:])
    top = [(math.cos(6.283*i/n)*rad(6.283*i/n, 1)*(.94 if i % 3 == 0 else 1), math.sin(6.283*i/n)*rad(6.283*i/n, 1)*.94*(.94 if i % 3 == 0 else 1), h) for i in range(n)]
    with tint(mb, '#D08A44'):
        V2 = top+[(x*.5, y*.5, h+.004) for x, y, _ in top]+[(0, 0, h+.006)]
        F2 = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]
        mb.add(V2, F2, [uv(ENDS[0], .5+.49*x/(r*1.1), .5+.49*y/(r*1.1)) for x, y, _ in V2], [.82]*n+[.98]*n+[1.05])
    for i in range(L3(11, 7, 0)):                                                                 # spacchi a raggiera
        a = 6.283*i/11+R.uniform(-.2, .2); L = R.uniform(.16, .34); e = rad(a, 1)*.95; s_ = Vector((-math.sin(a), math.cos(a), 0))*.012; d = Vector((math.cos(a), math.sin(a)*.94, 0))
        cp_flat(mb, [d*e-s_+Vector((0, 0, h+.008)), d*e+s_+Vector((0, 0, h+.008)), d*(e-L)+Vector((0, 0, h+.009))], [(2, 0, 1)], '#4A2414')
    for i in range(L3(7, 5, 3)):
        a = 6.283*i/L3(7, 5, 3)+R.uniform(-.3, .3); c_, s_ = math.cos(a), math.sin(a)*.94
        cp_curve(mb, R, [(c_*r*.95, s_*r*.95, .24), (c_*r*1.2, s_*r*1.2, .06), (c_*r*1.48, s_*r*1.48, -.03)], .085, '#5A3020', .012, m=L3(3, 2, 1))
    cp_moss(mb, R, [(math.cos(a)*r*1.24, math.sin(a)*r*1.17, .02) for a in (6.283*i/11+.2 for i in range(11))], .10)
    cp_grass(mb, R, [(math.cos(a)*r*1.42, math.sin(a)*r*1.34) for a in (6.283*i/7+.5 for i in range(7))], .4)
    cp_bowl(mb, R, .16, .16, h+.006, .21, '#9A3E22', .12)
    for x, y, z in ((.09, .15, .13), (.24, .13, .13), (.17, .23, .14)): cp_puff(mb, R, (x, y, h+z), (.16, .15, .11), '#C8883E', p=2.4, rough=.08)
    cp_turn(mb, CP_GREEN, [(0, 0, .6), (.085, 0, .8), (.09, .03, 1), (.082, .06, .9), (.084, .16, 1.1), (.098, .175, 1), (.098, .20, 1.2), (.075, .20, .7), (.07, .15, .4), (0, .14, .3)], (-.24, .04, h+.006))
    for z in (.035, .17): cp_turn(mb, CP_GOLD, [(.093, z-.008, .8), (.10, z, 1.1), (.093, z+.008, .8)], (-.24, .04, h+.006))
    cp_loop(mb, (-.34, .04, h+.11), .05, .06, .017, col=CP_GREEN, k=L3(10, 7, 5), plane='xz', a0=1.2, a1=5.1)
    cp_box(mb, R, (.36, -.14, h+.018), (.24, .17, .025), '#7A3A1E', rz=-18, bev=.006)
    cp_prism(mb, R, [(.28, h+.03), (.46, h+.03), (.46, h+.105), (.28, h+.065)], .11, '#E8B43C', y=-.14, wood=False, q=1.05)
    with put(mb, .08, -.26, h+.012, 24):
        f = lambda u, v: Vector((.36*(u-.5), .24*(v-.5), .006+.008*math.sin(u*9)*math.sin(v*7)))
        cp_cloth(mb, f, L3(7, 4, 2), L3(5, 3, 2), CP_GREEN, out=1)
        cp_motif(mb, f, cp_stripe(.06, .94, .08, .16, 5)+cp_stripe(.82, .90, .16, .92, 1), CP_GOLD, 1)
    return mb, [((-.62, -.6, 0), (.62, .6, h))]
def cp_hank(mb, R, x, y, z, rx, rz, turns=4):
    """Rotolo di corda appeso."""
    for i in range(L3(turns, 2, 1)): cp_loop(mb, (x+R.uniform(-.012, .012), y-.008*i, z+R.uniform(-.012, .012)), rx*R.uniform(.82, 1.02), rz*R.uniform(.9, 1.02), .014, col=R.choice((ROPE, '#B8925A')), k=L3(14, 9, 6), plane='xz')
def cp_peg_wood(mb, R, x, y, z, l=.09):
    cp_stick(mb, R, (x, y+l*.3, z), (x, y-l, z+.015), .022, col=CP_WOOD, seg=1)
def forest_tool_wall(R):
    """Parete degli attrezzi a se stante: assi, travi legate, corde, scure, sega, martelli, scalpelli, forbici e teli."""
    mb = MB(); X, yw = .80, .10
    for x in (-X, X):
        cp_box(mb, R, (x, yw-.01, .90), (.14, .14, 1.80), CP_WOOD, long=2, bev=.022)
        cp_cross_lash(mb, (x, yw-.11, 1.66), .09); cp_cross_lash(mb, (x, yw-.09, .14), .07)
        cp_box(mb, R, (x, yw, .045), (.20, .55, .09), CP_DARK, long=1)
        for sg in (-1, 1): cp_stick(mb, R, (x, yw+sg*.24, .06), (x, yw, .42), .04, col=CP_DARK, seg=1)
    k = 9
    for i in range(k):
        x = lerp(-X+.07, X-.07, (i+.5)/k); zt = 1.66+.10*math.sin(math.pi*(i+.5)/k); w = (2*X-.14)/k
        cp_box(mb, R, (x, yw+.02, (.16+zt)/2), (w-.008, .05, zt-.16), R.choice(('#8E4A28', '#9A5430', '#7E4024')), long=2, bev=.009)
    P_ = [Vector((lerp(-X-.14, X+.14, i/6), yw-.03, 1.66+.11*math.sin(math.pi*i/6))) for i in range(7)]
    for a, b in zip(P_, P_[1:]): d = (b-a).normalized(); cp_box(mb, R, ((a.x+b.x)/2, yw-.03, (a.z+b.z)/2), ((b-a).length+.03, .12, .13), CP_WOOD, long=0, rot=Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'))
    for i in range(L3(6, 4, 2)): x = -X+.2+i*(2*X-.4)/5; cp_box(mb, R, (x, yw-.10, 1.69+.11*math.sin(math.pi*(x+X)/(2*X))), (.11, .03, .13), R.choice(('#C8864A', '#B06C38')), long=2, bev=.006)
    cp_box(mb, R, (0, yw-.07, .17), (2*X+.20, .20, .09), CP_WOOD, long=0); cp_box(mb, R, (0, yw, .07), (2*X, .09, .08), CP_DARK, long=0)
    y = yw-.04
    cp_peg_wood(mb, R, -.62, y, 1.56); cp_hank(mb, R, -.62, y-.05, 1.34, .12, .20)
    f = lambda u, v: Vector((-.47+(.10+.14*min(1, v*1.6))*(u-.0)+.07*(1-min(1, v*1.6)), y-.07-.022*math.sin(u*9)*v, 1.56-.52*v-.03*u*v))
    cp_peg_wood(mb, R, -.37, y, 1.56)
    cp_cloth(mb, f, L3(8, 5, 3), L3(9, 6, 3), CP_GREEN, hang=1.58, out=-1); cp_motif(mb, f, cp_stripe(.04, .96, .84, .89, 4)+cp_stripe(.04, .96, .94, .97, 4), CP_GOLD, -1, hang=1.58); cp_fringe(mb, R, f, 1., 10, .07, CP_GOLD, hang=1.58)
    with put(mb, -.08, y-.05, .90):
        with put(mb, 0, 0, 0, 0, 0, 0, .78): cp_felling_axe(mb, R)
    cp_peg_wood(mb, R, -.04, y, 1.50, .07)
    with put(mb, .22, y-.02, 1.50, 0, 0, 194):                                                    # sega a lama
        cp_haft(mb, R, [(0, 0, 0), (0, 0, .08), (0, 0, .15)], .030); cp_grip(mb, R, .09, .12, .032)
        pts = [(-.035, .15), (.035, .15), (.03, .52), (-.03, .48)]
        for i in range(8, 0, -1): pts += [(-.038, .17+.33*i/8), (-.064, .17+.33*(i-.5)/8)]
        cp_prism(mb, R, pts, .012, CP_BLADE, wood=False)
    with put(mb, .39, y-.03, 1.18):                                                               # forbici
        for sg in (-1, 1):
            cp_prism(mb, R, [(sg*.008, .10), (sg*.028, .10), (-sg*.045, .33), (-sg*.055, .33)], .012+.004*sg, CP_IRON, wood=False)
            cp_loop(mb, (sg*.043, 0, .05), .032, .048, .011, col=CP_IRON, k=L3(10, 7, 5), plane='xz')
        cp_bead(mb, (0, -.012, .135), .016, CP_GOLD)
    with put(mb, .56, y-.05, 1.04):
        cp_haft(mb, R, [(0, 0, 0), (0, 0, .25), (0, 0, .50)], .024); cp_box(mb, R, (0, 0, .50), (.20, .09, .10), '#5A5450', long=0, bev=.02); cp_box(mb, R, (0, 0, .50), (.05, .10, .11), CP_FIT, long=2, bev=.005)
    cp_peg_wood(mb, R, .72, y, 1.55, .08); cp_hank(mb, R, .68, y-.05, 1.30, .075, .23); cp_lash(mb, (.68, y-.06, 1.30), .04, k=2)
    with put(mb, -.62, y-.05, .50, 0, 0, 8):                                                      # martello con peso
        cp_haft(mb, R, [(0, 0, .20), (0, 0, .36), (0, 0, .50)], .026)
        cp_box(mb, R, (0, 0, .52), (.21, .09, .10), '#5E5852', long=0, bev=.02)
        cp_turn(mb, '#7A7E8A', [(0, -.02, .8), (.02, .02, 1.2), (.05, .06, 1), (.03, .09, .8), (.055, .15, 1.1), (.028, .21, .9)])
    for i, x in enumerate((-.37, -.27, -.17)):                                                    # scalpelli
        cp_haft(mb, R, [(x, y-.06, .72), (x, y-.06, .80), (x, y-.06, .88)], .022); cp_prism(mb, R, [(x-.016, .72), (x+.016, .72), (x+.018, .56), (x, .52), (x-.018, .56)], .012, '#9AA2B0', y=y-.06, wood=False)
    cp_box(mb, R, (-.27, y-.06, .73), (.34, .07, .045), CP_DARK, long=0)
    cp_box(mb, R, (-.04, y-.05, .73), (.07, .035, .44), CP_SAWN, long=2, bev=.006, rot=Matrix.Rotation(.1, 4, 'Y'))
    cp_peg_wood(mb, R, .13, y, .90, .07); cp_hank(mb, R, .13, y-.05, .68, .055, .19, 5); cp_lash(mb, (.13, y-.06, .76), .036, k=4)
    g = lambda u, v: Vector((.29+.22*u*(.8+.2*v), y-.11-.02*math.sin(u*10)*v, .98-.56*v))
    cp_stick(mb, R, (.26, y-.085, .985), (.55, y-.085, .985), .026, col=CP_WOOD, seg=1)
    cp_cloth(mb, g, L3(8, 5, 3), L3(8, 5, 3), CP_GREEN, hang=.99, out=-1); cp_motif(mb, g, cp_stripe(.04, .96, .88, .93, 4)+cp_stripe(.05, .11, .02, .88, 1), CP_GOLD, -1, hang=.99)
    cp_hank(mb, R, .65, y-.05, .64, .085, .24); cp_peg_wood(mb, R, .65, y, .88, .07); cp_box(mb, R, (.65, y-.04, 1.00), (.17, .04, .06), CP_SAWN, long=0)
    for x, sg in ((-.40, 1), (.06, -1)):
        with put(mb, x, yw-.12, .255, 6*sg, 0, sg*90):
            cp_haft(mb, R, [(0, 0, -.08), (0, 0, .10), (0, 0, .28)], .024); cp_box(mb, R, (0, 0, .29), (.11, .10, .12), '#4E4A4A', long=0, bev=.022)
    cp_moss(mb, R, [(x, yw-.10, .22) for x in (-X-.05, -.55, .5, X+.05)]+[(-X, yw-.05, 1.81), (X-.1, yw-.06, 1.77)], .055)
    cp_grass(mb, R, [(-X-.1, yw-.2), (X+.12, yw-.15), (.1, yw+.2)], .35)
    return mb, [((-X-.12, yw-.18, 0), (X+.12, yw+.12, 1.84))]
# ====================================================================== tavola 109: contenitori e zaini
CP_STRAP = '#203629'
def cp_cyl(r_of, a0, a1, z0, z1, off=0., sy=1.):
    """Superficie su un corpo di rotazione: u gira, v sale."""
    def f(u, v):
        a = lerp(a0, a1, u); z = lerp(z0, z1, v); q = r_of(z)+off; return Vector((math.cos(a)*q, math.sin(a)*q*sy, z))
    return f
def cp_zigzag(mb, f, n, v0, v1, col, w=.22, out=-1):
    """Fregio a zigzag spezzato, il motivo dorato del villaggio."""
    P_ = []
    for i in range(n):
        a, m, b = i/n, (i+.5)/n, (i+1)/n; d = (v1-v0)*w
        P_ += [[(a, v0), (m, v1-d), (m, v1), (a, v0+d)], [(m, v1-d), (b, v0), (b, v0+d), (m, v1)], [(a+.3/n, v0), (b-.3/n, v0), (m, lerp(v0, v1, .42))]]
    cp_motif(mb, f, P_, col, out, .009, sub=L3(3, 2, 1))
def cp_buckle(mb, R, x, y, z, w=.07, h=.09):
    for dx in (-w/2, w/2): cp_box(mb, R, (x+dx, y, z), (.018, .022, h), '#B8862C', long=2, bev=.004)
    for dz in (-h/2, h/2, 0): cp_box(mb, R, (x, y, z+dz), (w, .022, .016), '#C8963A', long=0, bev=.004)
def forest_bark_basket(R):
    """Cesta di corteccia intrecciata con fasce scure, manici di corda e teli."""
    mb = MB(); H = .46
    rr = lambda z: .24+.13*math.sin(min(1, max(0, z/H))*1.9)
    n = L3(22, 13, 9)
    cp_turn(mb, '#5A2A1A', [(0, 0, .5), (rr(0)-.03, 0, .6)]+[(rr(z)-.02, z, .7) for z in (.12, .26, .4)]+[(rr(H)-.02, H, .9), (rr(H)-.045, H, .7), (rr(.25)-.07, .2, .35), (0, .14, .25)], n=n)
    for i in range(n):                                                                            # listelli di corteccia in diagonale
        a = 6.283*i/n+R.uniform(-.05, .05); tw = R.uniform(.25, .55)*(1 if (i//5) % 2 else -1); col = R.choice(('#8E3A20', '#A04A28', '#7A3018', '#9A4222'))
        for z0, z1, t_ in ((.02, .25, tw), (.24, H, -tw*.35)):
            m = L3(3, 2, 1); V = []
            for j in range(m+1):
                z = lerp(z0, z1+R.uniform(-.02, .025), j/m); b = a+t_*j/m; w = .5*6.283/n*1.15
                for s_ in (-1, 1): q = rr(z)+.004+.004*(i % 3); V.append(Vector((math.cos(b+s_*w)*q, math.sin(b+s_*w)*q, z)))
            cp_flat(mb, V, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], col, [.7+.45*((k//2) % 2) for k in range(len(V))])
    for z0, z1 in ((.255, .335), (.03, .075)):
        f = cp_cyl(lambda z: rr(z)+.022, 0, 6.2832, z0, z1)
        cp_cloth(mb, f, L3(32, 18, 9), 1, CP_STRAP, out=1)
    f = cp_cyl(lambda z: rr(z)+.023, -2.9, -.25, .265, .325)
    if C.lod < 2: cp_motif(mb, f, [[(u-.012, .5), (u, .12), (u+.012, .5), (u, .88)] for u in (.08, .3, .7, .92)]+[[(.47, .2), (.49, .2), (.53, .8), (.51, .8)], [(.51, .2), (.53, .2), (.49, .8), (.47, .8)]], CP_GOLD, 1, .008)
    cp_loop(mb, (0, 0, H-.015), rr(H), rr(H), .024, k=L3(30, 18, 10))
    for s_ in (-1, 1):
        x = s_*(rr(H)-.015)
        cp_curve(mb, R, [(x, -.14, H-.04), (x+s_*.02, -.11, H+.11), (x+s_*.02, 0, H+.17), (x+s_*.02, .11, H+.11), (x, .14, H-.04)], .032, '#B08A52')
        for y in (-.14, .14):
            cp_lash(mb, (x, y, H-.01), .045, k=3); cp_stick(mb, R, (x-s_*.04, y, H-.085), (x+s_*.11, y, H-.085), .024, col=CP_RED, seg=1)
    f = lambda u, v: Vector((lerp(-.22, .20, u)*(1-.12*v), .18+.06*math.sin(u*3.1)-.30*v*v, H-.02+.17*(1-v)*math.sin(.4+u*2.6)-.12*v))
    cp_cloth(mb, f, L3(10, 6, 3), L3(8, 5, 3), CP_GREEN, out=-1)
    cp_motif(mb, f, [[(.40, .30), (.50, .18), (.60, .30), (.50, .42)], [(.44, .46), (.50, .40), (.56, .46), (.50, .52)]], CP_GOLD, -1)
    g = lambda u, v: Vector((.04+.30*u, -.16-(rr(H)-.14)*v-.03*v*math.sin(u*9), H+.02-.19*max(0, v-.55)*2.2-.05*v*u))
    cp_cloth(mb, g, L3(8, 5, 3), L3(10, 6, 3), '#B8862C', out=-1)
    cp_motif(mb, g, [[(.05+.3*i, .55), (.20+.3*i, .93), (.35+.3*i, .55), (.20+.3*i, .72)] for i in range(3)], CP_GREEN, -1)
    cp_moss(mb, R, [(math.cos(a)*.27, math.sin(a)*.27, .0) for a in (-2.2, -.8, .9)], .05); cp_grass(mb, R, [(-.3, -.2), (.3, -.18)], .25)
    return mb, []
def cp_chevrons(mb, R, x0, x1, z0, z1, y, k, col=CP_GOLD, back='#7A2E1C'):
    """Pannello di V incastrate, piano XZ rivolto a -Y."""
    cp_flat(mb, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], back)
    f = lambda u, v: Vector((lerp(x0, x1, u), y, lerp(z0, z1, v)))
    def vee(h0, h1, t, a=0., b=1.):
        m = (a+b)/2; return [[(a, h1), (m, h0), (m, h0+t), (a, h1+t)], [(m, h0), (b, h1), (b, h1+t), (m, h0+t)]]
    for i in range(k):
        a, b = i/k, (i+1)/k; m = (a+b)/2; w = b-a
        cp_motif(mb, f, vee(.05, .60, .15, a+w*.02, b-w*.02), col, 1, .007, sub=1)
        cp_motif(mb, f, vee(.28, .72, .13, a+w*.10, b-w*.10), CP_STRAP, 1, .007, sub=1)
        cp_motif(mb, f, vee(.51, .83, .13, a+w*.16, b-w*.16), col, 1, .007, sub=1)
        cp_motif(mb, f, [[(m-w*.17, .985), (m, .78), (m+w*.17, .985)]], CP_STRAP, 1, .007, sub=1)
        cp_motif(mb, f, [[(a+w*.02, .03), (a+w*.32, .03), (a+w*.02, .34)], [(b-w*.32, .03), (b-w*.02, .03), (b-w*.02, .34)]], CP_STRAP, 1, .007, sub=1)
def forest_carved_chest(R):
    """Cassapanca intagliata: coperchio a botte di scandole, fasce scure con fibbie, V dorate, piedi di pietra e serratura."""
    mb = MB(); X, Y, H = .66, .33, .52; ry = .30
    for x in (-X+.06, X-.06):
        for y in (-Y+.05, Y-.05):
            with tint(mb, '#2E4436'): chunk(mb, R, (x, y, .065), (.19, .17, .15), rot=False, fine=False)
    k = 3
    for i in range(k):
        z = .10+(H-.10)*(i+.5)/k; hh = (H-.10)/k-.008
        for sg in (-1, 1):
            cp_box(mb, R, (0, sg*(Y-.035), z), (2*X-.06, .06, hh), R.choice((CP_RED, '#9A462A', '#80361E')), long=0)
            cp_box(mb, R, (sg*(X-.035), 0, z), (.06, 2*Y-.08, hh), R.choice((CP_RED, '#80361E')), long=1)
    cp_flat(mb, [(-X+.05, -Y+.05, H-.01), (X-.05, -Y+.05, H-.01), (X-.05, Y-.05, H-.01), (-X+.05, Y-.05, H-.01)], [(0, 1, 2, 3)], '#3A1A10')
    for x in (-X, X):
        for y in (-Y, Y): cp_box(mb, R, (x*.97, y*.95, (H+.08)/2), (.11, .10, H-.06), CP_RED, long=2, bev=.02)
    for y_, sy in ((-Y-.001, -1), (Y+.001, 1)):
        with put(mb, 0, 0, 0, 0 if sy < 0 else 180):
            cp_chevrons(mb, R, -X+.09, -.30, .11, H-.09, -Y-.001, 1)
            cp_chevrons(mb, R, -.27, .27, .11, H-.09, -Y-.001, 1)
            cp_chevrons(mb, R, .30, X-.09, .11, H-.09, -Y-.001, 1)
    for sg in (-1, 1):
        with put(mb, 0, 0, 0, 90*sg): cp_chevrons(mb, R, -Y+.08, Y-.08, .15, H-.12, -X-.001, 1)
    for z in (.125, H-.06):
        for sg in (-1, 1): cp_box(mb, R, (0, sg*(Y+.004), z), (2*X+.02, .045, .075), CP_RED, long=0); cp_box(mb, R, (sg*(X+.004), 0, z), (.045, 2*Y, .075), CP_RED, long=1)
    # coperchio a botte: scandole a corsi
    zl = H+.05
    f = lambda u, v: Vector((lerp(-X-.01, X+.01, u), -math.cos(math.pi*v)*(Y+.02), zl+max(0, math.sin(math.pi*v))**.75*ry))
    cp_cloth(mb, lambda u, v: Vector((lerp(-X+.01, X-.01, u), -math.cos(math.pi*v)*(Y-.02), zl+max(0, math.sin(math.pi*v))**.75*(ry-.04))), 1, L3(12, 8, 5), '#4A2014', out=1, thick_=.004)
    rows = L3(7, 6, 4); nc = L3(9, 6, 3)
    for half in (0, 1):
        for r_ in range(rows//2+rows % 2):
            v0, v1 = r_/rows-.012, (r_+1.18)/rows
            v1 = min(v1, .515)
            for i in range(nc):
                u0, u1 = i/nc+.004, (i+1)/nc-.004; dz = R.uniform(.0, .008)
                g = (lambda v: v) if not half else (lambda v: 1-v)
                P_ = []
                for v, lift in ((v0+R.uniform(-.012, .008), .026), ((v0+v1)/2, .014), (v1, .002)):
                    for u in (u0, u1): a, b = f(u, g(v)), cp_surface_n(f, u, g(v)); b = b if b.z > -.1 and (b.y < 0 if g(v) < .5 else b.y > 0) else -b; P_.append(a+b*(lift+dz))
                F = [(0, 1, 3, 2), (2, 3, 5, 4)]
                if half: F = [q[::-1] for q in F]
                cp_flat(mb, P_, F, R.choice((CP_RED, '#9E442A', '#7C3420', '#8A3A22')), [1.15, 1.1, .9, .85, .6, .55])
    for x in (-X, X):                                                                             # testate del coperchio
        k = L3(12, 8, 5); pts = [(-math.cos(math.pi*i/k)*(Y+.0), zl+math.sin(math.pi*i/k)**.75*(ry-.01)) for i in range(k+1)]
        with put(mb, x*.985, 0, 0, 90): cp_prism(mb, R, pts+[(Y, zl-.05), (-Y, zl-.05)], .04, CP_RED)
    for sg in (-1, 1):
        cp_box(mb, R, (0, sg*(Y+.012), H+.035), (2*X+.05, .04, .11), CP_STRAP, long=0, bev=.008); cp_box(mb, R, (sg*(X+.012), 0, H+.035), (.04, 2*Y+.03, .11), CP_STRAP, long=1, bev=.008)
        for x in (-.55, -.20, .20, .55):
            if C.lod == 0: cp_prism(mb, R, [(x-.024, H+.035), (x, H+.008), (x+.024, H+.035), (x, H+.062)], .012, CP_GOLD, y=sg*(Y+.035), wood=False)
        for x in (-X-.0, X+.0): cp_box(mb, R, (x, sg*(Y+.0), H+.035), (.10, .09, .13), '#B8862C', long=0, bev=.02)
    for x in (-.37, .37):                                                                         # cinghie sopra il coperchio e fibbie
        g = lambda u, v, x=x: Vector((x-.04+.08*u, -math.cos(math.pi*v)*(Y+.065), zl-.02+max(0, math.sin(math.pi*v))**.75*(ry+.055)))
        cp_cloth(mb, g, 1, L3(14, 9, 5), CP_STRAP, out=-1, under=.8, thick_=.012)
        cp_box(mb, R, (x, -Y-.042, (.10+H)/2+.02), (.08, .024, H-.02), CP_STRAP, long=2, bev=.006); cp_box(mb, R, (x, Y+.042, (.10+H)/2+.02), (.08, .024, H-.02), CP_STRAP, long=2, bev=.006)
        cp_buckle(mb, R, x, -Y-.065, H-.02)
    c = lambda u, v: Vector((lerp(-.19, .19, u), -math.cos(math.pi*lerp(.06, .36, v))*(Y+.062), zl+max(0, math.sin(math.pi*lerp(.06, .36, v)))**.75*(ry+.052)))
    cp_motif(mb, c, [[(.5, .99), (.36, .72), (.5, .76)], [(.5, .99), (.5, .76), (.64, .72)], [(.5, .74), (.24, .44), (.5, .52)], [(.5, .74), (.5, .52), (.76, .44)], [(.5, .50), (.10, .14), (.5, .26)], [(.5, .50), (.5, .26), (.90, .14)], [(.46, .24), (.46, .02), (.54, .02), (.54, .24)]], CP_GOLD, -1 if cp_surface_n(c, .5, .5).y > 0 else 1, .006)
    cp_box(mb, R, (0, -Y-.05, H-.03), (.17, .035, .18), '#2C3C34', long=2, bev=.012)
    cp_loop(mb, (0, -Y-.085, H-.085), .055, .058, .015, col='#C8963A', k=L3(14, 9, 6), plane='xz')
    cp_box(mb, R, (0, -Y-.10, H-.17), (.095, .05, .10), '#8A3A22', long=2, bev=.022)
    for x in (-X+.02, X-.02): cp_lash(mb, (x*.985, -Y*.98, .30), .082, k=2)
    cp_moss(mb, R, [(-X, -Y-.02, .12), (X-.05, -Y-.04, .12), (X-.1, -Y, H+.08), (-.45, -Y-.03, .02)], .05); cp_grass(mb, R, [(-X-.08, -Y-.05), (X+.08, -.1)], .25)
    return mb, [((-X-.04, -Y-.04, 0), (X+.04, Y+.04, H+ry+.08))]
def forest_open_barrel(R):
    """Botte aperta cerchiata di corda, col fregio d'oro e il coperchio appoggiato."""
    mb = MB(); H = .86
    rr = lambda z: .285+.075*math.sin(math.pi*min(1, max(0, z/H)))
    n = L3(22, 13, 8)
    for i in range(n):
        a0, a1 = 6.283*i/n+.008, 6.283*(i+1)/n-.008; col = R.choice((CP_RED, '#9A4428', '#843820', '#A04C2A')); zt = H+R.uniform(-.012, .016)
        m = L3(5, 3, 2); V = []
        for j in range(m+1):
            z = zt*j/m
            for a in (a0, a1): V.append(Vector((math.cos(a)*rr(z), math.sin(a)*rr(z), z)))
        for j in range(m+1):
            z = zt*j/m
            for a in (a0, a1): V.append(Vector((math.cos(a)*(rr(z)-.045), math.sin(a)*(rr(z)-.045), z)))
        o = 2*(m+1); F = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)]
        cp_flat(mb, V[:o], F, col, [.72+.35*math.sin(math.pi*(k//2)/m*.9) for k in range(o)])
        cp_flat(mb, V[o:], [f[::-1] for f in F], '#3A1C38', [.25+.6*(k//2)/m for k in range(o)])
        cp_flat(mb, [V[o-2], V[o-1], V[2*o-1], V[2*o-2]], [(0, 1, 2, 3)], '#B06038', 1.1)
    cp_turn(mb, '#2A1420', [(.28, .06, 1), (0, .08, 1)], n=n); cp_turn(mb, CP_DARK, [(0, 0, .4), (.27, .0, .5)], n=n)
    for z in (.12, .165, .62, .665, .71):
        cp_loop(mb, (0, 0, z), rr(z)+.022, rr(z)+.022, .024, k=L3(36, 20, 10))
    for z, a in ((.665, -2.1), (.14, -.6)):
        q = rr(z)+.05; cp_cross_lash(mb, (math.cos(a)*q, math.sin(a)*q, z), .065)
    f = cp_cyl(lambda z: rr(z)+.008, -3.6, .5, .25, .53)
    cp_cloth(mb, f, L3(22, 14, 8), 1, CP_STRAP, out=1)
    cp_zigzag(mb, cp_cyl(lambda z: rr(z)+.011, -3.55, .45, .27, .51), 5, .05, .95, CP_GOLD, out=1)
    for a in (-2.25, -.25, 1.4, 3.0):
        g = cp_cyl(lambda z: rr(z)+.026, a-.09, a+.09, .03, H-.04); cp_cloth(mb, g, 1, L3(10, 6, 3), CP_STRAP, out=1, thick_=.014)
    for a, z in ((-2.55, .70), (.05, .70), (-2.55, .44), (.05, .22)):
        q = rr(z); cp_stick(mb, R, (math.cos(a)*q, math.sin(a)*q, z), (math.cos(a)*(q+.11), math.sin(a)*(q+.11), z), .030, col=CP_RED, seg=1)
    with put(mb, -.50, -.12, .245, 0, 0, 68):                                                     # il coperchio appoggiato
        cp_turn(mb, '#7E3A28', [(0, -.02, .6), (.25, -.022, .8), (.262, .0, 1), (.25, .022, 1.1), (0, .022, .95)], rect_=W_PAINT[2], n=L3(20, 12, 8))
        if C.lod == 0:
            for x in (-.12, 0, .12): cp_box(mb, R, (x, 0, .024), (.008, 2*math.sqrt(.062-x*x)*.98, .004), '#3A1A14', long=1, bev=.001)
    cp_moss(mb, R, [(math.cos(a)*.31, math.sin(a)*.31, .0) for a in (-2.4, -1.0, .4)]+[(-.48, -.18, .01)], .05); cp_grass(mb, R, [(.36, -.2), (-.3, .28)], .25)
    return mb, [((-.38, -.38, 0), (.38, .38, H))]
def forest_honey_pot(R):
    """Orcio del miele col fregio d'oro, coperchio di legno legato e due sacchettini."""
    mb = MB()
    prof = [(0, 0), (.17, 0), (.245, .05), (.29, .14), (.285, .23), (.22, .31), (.19, .34), (.215, .37), (.17, .375)]
    cp_turn(mb, '#21402F', [(r, z, q) for (r, z), q in zip(prof, (.4, .5, .75, 1, 1.15, 1, .8, 1.2, .6))], n=L3(26, 14, 8))
    rz_ = lambda z: np_interp(z, prof[1:6])
    cp_zigzag(mb, cp_cyl(lambda z: rz_(z)+.004, -3.5, .36, .075, .225), 6, .04, .96, CP_GOLD, .25, out=1)
    for z in (.065, .235): cp_loop(mb, (0, 0, z), rz_(z)+.004, rz_(z)+.004, .008, col=CP_GOLD, k=L3(30, 16, 9))
    for z in (.315, .345): cp_loop(mb, (0, 0, z), .212, .212, .019, k=L3(26, 14, 8))
    cp_turn(mb, '#8A3A22', [(.20, .372, .7), (.195, .40, 1.1), (.15, .45, 1), (.07, .485, 1.1), (0, .495, 1)], rect_=W_PAINT[1], n=L3(20, 12, 8))
    if C.lod == 0:
        for i in range(12): a = 6.283*i/12; cp_flat(mb, [(math.cos(a)*.197, math.sin(a)*.197, .402), (math.cos(a+.04)*.197, math.sin(a+.04)*.197, .402), (math.cos(a+.02)*.05, math.sin(a+.02)*.05, .494)], [(0, 1, 2)], '#4A1A10', both=True)
    cp_loop(mb, (0, 0, .49), .085, .07, .022, k=L3(14, 9, 6), plane='xz', a0=0, a1=3.14)
    cp_puff(mb, R, (.07, -.15, .43), (.12, .10, .045), '#F0A818', rough=.12)
    for x, l in ((.04, .07), (.09, .10), (.12, .05)): cp_curve(mb, R, [(x, -.18, .43), (x+.004, -.205, .39), (x+.006, -.215, .43-l)], .016, '#F4B020', .007, m=L3(3, 2, 1))
    for s_ in (-1, 1): cp_loop(mb, (s_*.285, 0, .24), .04, .075, .019, k=L3(12, 8, 5), plane='xz')
    cp_box(mb, R, (.255, -.10, .20), (.035, .06, .22), CP_STRAP, long=2, rot=Matrix.Rotation(-.25, 4, 'Y'))
    cp_sack(mb, R, -.33, -.14, 0, .075, .15, '#4A5238'); cp_sack(mb, R, -.26, -.25, 0, .055, .10, CP_BURLAP)
    for a, b in (((-.20, -.30, .025), (-.10, -.34, .025)), ((-.36, -.27, .02), (-.30, -.33, .02))): cp_stick(mb, R, a, b, .024, col='#A8743E', seg=1)
    cp_moss(mb, R, [(-.18, -.18, .01), (.2, -.14, .01)], .045)
    return mb, []
def forest_cloth_sacks(R):
    """Il sacco scuro rappezzato e quello rosso piu' piccolo, legati con la corda."""
    mb = MB()
    cp_sack(mb, R, -.10, .05, 0, .27, .58, '#24382E')
    cp_sack(mb, R, .28, -.14, 0, .19, .40, '#9A3C1E')
    for x_, y_, r, h, col, zz in ((-.10, .05, .27, .58, '#C08A34', .34), (.28, -.14, .19, .40, '#5A2414', .30)):
        a0 = -2.2 if x_ < 0 else -1.3
        f = cp_cyl(lambda z: r*np_interp(z/h, ((0.82, 0.0), (.99, .10), (1.04, .30), (.98, .50), (.84, .68)))*1.07, a0-.28, a0+.28, h*zz-h*.13, h*zz+h*.13)
        g = lambda u, v, f=f, x_=x_, y_=y_: f(u, v)+Vector((x_, y_, 0))
        cp_motif(mb, g, [[(.06, .10), (.94, .06), (.97, .90), (.03, .86)]], col, 1, .004, sub=3)
        if x_ < 0:
            cp_motif(mb, g, [[(.24, .50), (.50, .22), (.76, .50), (.50, .78)]], '#24382E', 1, .008, sub=2); cp_motif(mb, g, [[(.38, .50), (.50, .38), (.62, .50), (.50, .62)]], col, 1, .012, sub=1)
        if C.lod == 0: cp_motif(mb, g, [[(u-.015, v-.07), (u+.015, v-.07), (u+.015, v+.07), (u-.015, v+.07)] for u in (.2, .4, .6, .8) for v in (.09, .87)], '#D8BC80', 1, .012, sub=1)
    cp_curve(mb, R, [(-.02, -.03, .53), (.12, -.10, .52), (.15, -.13, .46)], .014, '#B89050'); cp_stick(mb, R, (-.04, -.28, .34), (-.02, -.30, .25), .022, col='#A84E22', seg=1)
    cord(mb, [Vector((-.07, -.04, .535)), Vector((-.05, -.24, .42)), Vector((-.04, -.29, .33))], .014, CP_ROPE)
    cp_moss(mb, R, [(.05, -.24, .0), (-.30, -.08, .0)], .05); cp_grass(mb, R, [(-.36, .0), (.44, -.05)], .22)
    return mb, [((-.36, -.2, 0), (.42, .3, .42))]
def cp_roll(mb, R, c, L, r, col, band=None, spiral=True, rz=0, droop=.0):
    """Rotolo di coperta lungo X con le teste a chiocciola."""
    with put(mb, *c, rz):
        n = L3(12, 10, 7); m = L3(5, 4, 2); V, Q, U = [], [], []
        for j in range(m+1):
            t = j/m; x = L*(t-.5); e = 1-.10*(abs(2*t-1)**8)
            for i in range(n+1):
                a = 6.283*(i % n)/n; q = r*e*(1+.06*math.sin(a*3+x*9)+.05*n3((x*4, a, c[2]), 1.)); V.append((x, math.cos(a)*q, math.sin(a)*q*.92-droop*(2*t-1)**2)); Q.append(.72+.34*max(0, math.sin(a)*.6+.5)); U.append(uv(PLASTER, t, tri_wave(i/n*2)))
        w = n+1
        with tint(mb, col): mb.add(V, [(j*w+i, (j+1)*w+i, (j+1)*w+i+1, j*w+i+1) for j in range(m) for i in range(n)], U, Q)
        for s_ in (-1, 1):
            x = s_*L/2
            cp_flat(mb, [(x, math.cos(6.283*i/n)*r*.90, math.sin(6.283*i/n)*r*.83-droop) for i in range(n)]+[(x+s_*.015, 0, -droop)], [(i, (i+1) % n, n) if s_ > 0 else ((i+1) % n, i, n) for i in range(n)], col, .6, smooth=False)
            if spiral and C.lod == 0:
                cord(mb, [Vector((x+s_*.014, math.cos(a)*r*.82*(1-a/17), math.sin(a)*r*.76*(1-a/17)-droop)) for a in (i*.7 for i in range(20))], .009, '#C0A468' if band else '#D09050')
        if band:
            for x in (-L*.33, L*.33):
                f = lambda u, v, x=x: Vector((x-.03+.06*u, math.cos(6.283*v)*(r+.012), math.sin(6.283*v)*(r*.92+.012)-droop*(2*x/L)**2))
                cp_cloth(mb, f, 1, L3(14, 9, 6), band, out=1 if cp_surface_n(f, .5, .25).z > 0 else -1, thick_=.008)
def forest_frame_pack(R):
    """Zaino a telaio dei boscaioli: coperta arrotolata in cima, rotoli rossi, sacche scure e cinghie."""
    mb = MB()
    for x in (-.31, .31):
        cp_stick(mb, R, (x*1.25, -.17, -.01), (x*.82, .02, 1.02), .036, .030, CP_RED)
        cp_stick(mb, R, (x*1.15, .22, -.01), (x*.82, .06, .90), .033, .028, CP_RED)
    for y, z, w in ((-.15, .13, .44), (-.06, .60, .38), (.0, .84, .36), (.19, .16, .40)):
        cp_stick(mb, R, (-w, y, z), (w, y, z), .028, col=CP_RED, seg=1)
        for s_ in (-1, 1): cp_lash(mb, (s_*w*.83, y, z), .046, ax='x', k=1)
    cp_roll(mb, R, (.0, .0, 1.02), .76, .115, '#24402E', band='#C0A068')
    cp_roll(mb, R, (-.01, -.04, .77), .52, .10, '#A2401E')
    cp_roll(mb, R, (.02, -.07, .59), .50, .095, '#8E3618')
    with put(mb, .34, .06, .60, 0, 0, 80): cp_roll(mb, R, (0, 0, 0), .46, .075, '#24382E')
    cp_puff(mb, R, (-.08, -.02, .32), (.38, .28, .29), '#1E3428', p=2.6, rough=.1)
    cp_sack(mb, R, .20, -.14, .12, .12, .30, '#24382E')
    cp_motif(mb, lambda u, v: Vector((.15+.10*u, -.268, .18+.11*v)), [[(.5, .02), (.98, .5), (.5, .98), (.02, .5)]], CP_GOLD, 1, .001, sub=1)
    cp_motif(mb, lambda u, v: Vector((.175+.05*u, -.272, .208+.055*v)), [[(.5, .02), (.98, .5), (.5, .98), (.02, .5)]], CP_STRAP, 1, .001, sub=1)
    for x in (-.17, .15):
        cp_curve(mb, R, [(x, -.02, 1.14), (x, -.13, 1.07), (x-.02, -.20, .80), (x-.10, -.24, .48), (x-.15, -.28, .22), (x-.08, -.25, .10)], .024, '#24382E')
        cp_buckle(mb, R, x-.012, -.195, .93, .06, .065)
    for x, z in ((-.14, .77), (.17, .77), (-.10, .59)): cp_loop(mb, (x, -.055, z), .11, .11, .016, k=L3(16, 10, 6), plane='yz')
    cord(mb, [Vector((.12, -.19, .62)), Vector((.14, -.21, .38)), Vector((.13, -.24, .30))], .016, CP_ROPE)
    cp_moss(mb, R, [(-.38, -.17, .0), (.36, -.16, .0), (.2, -.1, .01)], .045); cp_grass(mb, R, [(-.42, .1), (.42, .15)], .25)
    return mb, [((-.42, -.22, 0), (.45, .24, 1.15))]
# ====================================================================== tavola 113: tessuti, tende e reti
def cp_rail(mb, R, X, H, col='#6E4024', foot=True, proj=.14, y=0.):
    """Due pali e una traversa legata."""
    for x in (-X, X):
        cp_stick(mb, R, (x, y, -.15), (x, y, H+.08), .055, .048, col, wob=.1)
        cp_cross_lash(mb, (x, y-.055, H), .075); cp_lash(mb, (x, y, H), .065, k=2)
        if foot:
            with tint(mb, CP_STONE): chunk(mb, R, (x, y, .03), (.24, .22, .10), fine=False)
    cp_stick(mb, R, (-X-proj, y-.04, H), (X+proj, y-.04, H), .048, col=col)
def cp_drape(x0, x1, y, z, front, back, R_, fold=.03, flare=.0, sd=0.):
    """Telo a cavallo di una traversa: v = 0 orlo dietro, poi sopra la trave e giu' davanti."""
    L = front+back+math.pi*R_
    def f(u, v):
        s_ = v*L; w = lerp(x0, x1, u)
        if s_ < back: d = back-s_; yy = R_+.01*min(1, d*3); zz = z-d; k = d/max(.01, back)
        elif s_ < back+math.pi*R_: a = (s_-back)/R_; return Vector((w, y+math.cos(a)*R_, z+math.sin(a)*R_))
        else: d = s_-back-math.pi*R_; yy = -R_-.01*min(1, d*3); zz = z-d; k = d/max(.01, front)
        cx = (x0+x1)/2; w = cx+(w-cx)*(1+flare*k)
        yy += (-1 if s_ > back else 1)*(fold*k*(math.sin(u*14+sd)+.5*math.sin(u*23+sd*2)))
        zz -= .05*k*math.sin(u*5+sd)
        return Vector((w, y+yy, zz))
    return f, back/L, (back+math.pi*R_)/L
def forest_blanket_rack(R):
    """Coperta ocra a fasce geometriche, con rattoppo e frange, stesa su un cavalletto."""
    mb = MB(); X, H = .86, .98
    for x in (-X, X):
        for sg in (-1, 1): cp_stick(mb, R, (x*1.05, .0+sg*.34, -.03), (x, -sg*.02, H+.05), .052, .046, '#6E3A20')
        cp_lash(mb, (x, 0, H-.02), .085, ax='x', k=2)
    cp_stick(mb, R, (-X-.2, 0, H), (X+.2, 0, H), .062, col='#7A4224')
    for x, sg in ((-X-.02, -1), (X+.02, 1)): cp_lash(mb, (x, 0, H), .075, ax='x', k=2)
    f, a, b = cp_drape(-.70, .70, 0, H, .72, .50, .085, .032, .10, 1.3)
    cp_cloth(mb, f, L3(22, 14, 7), L3(26, 16, 9), CP_OCHRE, hang=H+.09, out=-1)
    lo = lambda t: b+(1-b)*t
    cp_band(mb, f, lo(.54), lo(.86), 8, out=-1, hang=H+.09)
    cp_motif(mb, f, cp_stripe(0, 1, lo(.91), lo(.95), 10), CP_RUST, -1, hang=H+.09)
    cp_band(mb, f, a*.14, a*.46, 8, out=-1, hang=H+.09)
    cp_motif(mb, f, [[(.70, lo(.16)), (.88, lo(.19)), (.87, lo(.40)), (.69, lo(.37))]], '#D8AC5A', -1, .010, H+.09)
    if C.lod == 0:
        for i in range(7):
            u = .70+.18*i/6
            for v0 in (lo(.16)+.003*i*.1, lo(.375)): cp_motif(mb, f, [[(u, v0-.012), (u+.006, v0-.012), (u+.012, v0+.012), (u+.006, v0+.012)]], '#4A2A14', -1, .014, H+.09, sub=1)
    cp_fringe(mb, R, f, 1., 36, .09, CP_OCHRE, hang=H+.09); cp_fringe(mb, R, f, 0., 36, .09, CP_OCHRE, hang=H+.09)
    g = lambda u, v: Vector((-.14+.58*u+.14*v, -.13-.30*v-.02*math.sin(u*9), max(.03, .58-.72*v)+.012*math.sin(u*11)))
    cp_cloth(mb, g, L3(10, 6, 3), L3(12, 7, 4), CP_OCHRE, out=-1)
    cp_band(mb, g, .42, .70, 4, out=-1); cp_fringe(mb, R, g, 1., 14, .09, CP_OCHRE, down=Vector((.2, -1, -.1)))
    cp_grass(mb, R, [(-X-.08, -.3), (X+.1, .3)], .3)
    return mb, [((-X-.1, -.32, 0), (X+.1, .32, H+.08))]
def forest_blanket_stool(R):
    """Tre coperte piegate impilate sullo sgabello."""
    mb = MB()
    for x in (-.36, .36):
        for y in (-.20, .20): cp_box(mb, R, (x, y, .14), (.09, .09, .28), '#7A4224', long=2, bev=.018)
        cp_box(mb, R, (x, 0, .24), (.07, .40, .06), '#7A4224', long=1)
    for i in range(4): cp_box(mb, R, (0, -.19+i*.127, .295), (.90, .115, .04), R.choice(('#8E4E2A', '#7A4224')), long=0)
    z = .315
    for q, (col, band, w, d) in enumerate((('#A0401E', CP_OCHRE, .84, .50), (CP_GREEN, CP_RUST, .82, .48), (CP_OCHRE, CP_GREEN, .76, .45))):
        h = .155; x0 = R.uniform(-.03, .03); sd = R.uniform(0, 9)
        def f(u, v, z=z, w=w, d=d, x0=x0, h=h, sd=sd):                                            # v: dal fondo, attorno alla piega davanti, fino sopra
            x = x0+w*(u-.5); r = h/2
            a = d*.82; L = 2*a+math.pi*r; s_ = v*L
            if s_ < a: yy, zz = d/2-r*.3-a+a-s_ if False else d/2-s_-.0, .008
            elif s_ < a+math.pi*r: t = (s_-a)/r; yy, zz = d/2-a-math.sin(t)*r, r-math.cos(t)*r+.008*(1-t/math.pi)
            else: yy, zz = d/2-a+(s_-a-math.pi*r), h
            return Vector((x, yy+.008*math.sin(u*9+sd), z+zz+.008*math.sin(u*7+sd)*math.sin(v*9)))
        cp_cloth(mb, f, L3(10, 6, 3), L3(20, 12, 8), col, out=1, thick_=.004)
        cp_puff(mb, R, (x0, .02, z+h*.5), (w-.03, d*.84, h*.86), col, p=7, n=L3(14, 10, 8), m=L3(6, 4, 4), rough=.015)
        cp_motif(mb, f, cp_stripe(.08, .13, .02, .98, 1)+cp_stripe(.87, .92, .02, .98, 1), band, 1, .006, sub=L3(14, 8, 4))
        cp_band(mb, f, .41, .59, 6, u0=.15, u1=.85, out=1, base=CP_GREEN if col != CP_GREEN else '#16281C', a=CP_OCHRE if q != 2 else CP_CREAM, b=CP_RUST, sub=L3(2, 2, 1))
        if q == 2: cp_motif(mb, f, [[(.42, .80), (.50, .70), (.58, .80), (.50, .90)]], CP_GREEN, 1, .008); cp_motif(mb, f, [[(.46, .80), (.50, .75), (.54, .80), (.50, .85)]], CP_OCHRE, 1, .011)
        z += h+.004
    return mb, [((-.45, -.28, 0), (.45, .28, z))]
def forest_shawl_rail(R):
    """Due scialli a disegni appesi ai pioli di una traversa."""
    mb = MB(); X, H = .52, 1.60
    cp_rail(mb, R, X, H)
    for x in (-.24, .0, .22): cp_stick(mb, R, (x, -.06, H), (x, -.19, H+.02), .024, col=CP_WOOD, seg=1)
    for x0, w, col, L, y, sd in ((-.40, .34, CP_GREEN, 1.12, -.17, .7), (-.03, .36, CP_OCHRE, .98, -.145, 2.9)):
        def f(u, v, x0=x0, w=w, L=L, y=y, sd=sd):
            sp = .22+.78*min(1, v*1.5); c = x0+w/2; x = c+(u-.5)*w*sp*(1.1-.2*max(0, v-.6))
            drop = L*v*(1-.22*abs(u-(.62 if x0 < -.2 else .38))*v)
            return Vector((x, y-.035*v*math.sin(u*13+sd)-.02*math.sin(u*math.pi)*(1-v), H+.035-drop))
        cp_cloth(mb, f, L3(14, 9, 5), L3(16, 10, 6), col, hang=H+.04, out=-1)
        base = CP_RUST if col == CP_GREEN else CP_GREEN
        cp_band(mb, f, .66, .86, 4, out=-1, hang=H+.04, base=base, a=CP_OCHRE, b=CP_GREEN if base == CP_RUST else CP_RUST)
        cp_motif(mb, f, cp_stripe(.04, .11, .08, .64, 1)+cp_stripe(.89, .96, .08, .64, 1), CP_RUST, -1, hang=H+.04, sub=L3(10, 6, 3))
        cp_motif(mb, f, cp_stripe(.02, .98, .91, .94, 4), CP_OCHRE if col == CP_GREEN else CP_RUST, -1, hang=H+.04)
        cp_fringe(mb, R, f, 1., 16, .10, CP_OCHRE, hang=H+.04)
    cp_grass(mb, R, [(-X-.1, -.1), (X+.1, .08)], .3)
    return mb, [((-X-.07, -.07, 0), (-X+.07, .07, H+.1)), ((X-.07, -.07, 0), (X+.07, .07, H+.1))]
def forest_apron_rail(R):
    """Due grembiuli di cuoio con le tasche, cinture e custodia degli attrezzi."""
    mb = MB(); X, H = .80, 1.60
    cp_rail(mb, R, X, H)
    for x in (-.55, -.24, .24, .55): cp_stick(mb, R, (x, -.06, H), (x, -.19, H+.02), .026, col=CP_WOOD, seg=1)
    pr = ((0, .12), (.16, .135), (.30, .20), (.42, .27), (.70, .285), (1.0, .27))                  # (quota relativa, mezza larghezza)
    half = lambda t: np_interp(t, [(w, t_) for t_, w in pr])
    for cx, col, sg in ((-.32, '#8E361C', 1), (.32, '#2A3428', -1)):
        top, L = 1.27, .80
        def f(u, v, cx=cx, sg=sg):
            x = cx+(u-.5)*2*half(v); return Vector((x, -.155-.022*math.sin(u*11+sg)*v-.035*math.sin(u*math.pi)*(1-v*.3), top-L*v-.018*math.sin(u*math.pi)*(v > .9)))
        cp_cloth(mb, f, L3(10, 7, 4), L3(14, 9, 5), col, hang=top, out=-1)
        dk = '#5A2012' if sg > 0 else '#161E18'
        for u0, u1, v0, v1 in ((.16, .50, .55, .80), (.56, .84, .55, .80)) if sg < 0 else ((.52, .86, .52, .82),):
            cp_motif(mb, f, [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], col if sg > 0 else '#323E30', -1, .012, top, sub=L3(3, 2, 1))
            cp_motif(mb, f, cp_stripe(u0, u1, v0-.012, v0+.012, 2)+cp_stripe(u0, u1, v1-.008, v1+.008, 2)+cp_stripe(u0-.012, u0+.012, v0, v1, 1)+cp_stripe(u1-.012, u1+.012, v0, v1, 1), dk, -1, .016, top)
        cp_motif(mb, f, cp_stripe(.04, .96, .015, .06, 4)+cp_stripe(.04, .96, .955, .985, 4), dk, -1, .008, top)
        if C.lod == 0:
            for v in (.10, .92): cp_motif(mb, f, [[(.07+.08*i, v), (.10+.08*i, v), (.10+.08*i, v+.008), (.07+.08*i, v+.008)] for i in range(11)], CP_GOLD, -1, .014, top, sub=1)
        for s_ in (-1, 1):
            cp_curve(mb, R, [(cx+s_*.105, -.17, top-.02), (cx+s_*.085, -.185, 1.45), (cx+s_*.02, -.18, H+.04), (cx, -.15, H+.06)], .013, '#4A2414', m=L3(3, 2, 1))
            cp_buckle(mb, R, cx+s_*.095, -.195, top+.06, .04, .05)
            cp_curve(mb, R, [(cx+s_*.27, -.17, .93), (cx+s_*.32, -.18, .80), (cx+s_*.30, -.17, .55), (cx+s_*.33, -.15, .44)], .012, '#4A2414', m=L3(3, 2, 1))
    cp_loop(mb, (X+.06, -.10, H-.22), .04, .12, .016, plane='xz', k=L3(12, 8, 5)); cp_lash(mb, (X+.06, -.10, H-.13), .03, k=2)
    for k in range(L3(3, 2, 1)): cp_loop(mb, (.36, -.32, .035+.028*k), .13-.012*k, .085-.008*k, .022, col='#6A3018', k=L3(18, 10, 7))
    cp_box(mb, R, (.62, -.34, .035), (.30, .19, .05), '#54240E', rz=-22, bev=.02)
    for dx in (-.07, .05): cp_box(mb, R, (.62+dx*.93, -.34-dx*.37, .066), (.035, .20, .016), '#3A1808', rz=-22, long=1, bev=.004)
    cp_grass(mb, R, [(-X-.1, -.1), (X+.1, .08)], .3)
    return mb, [((-X-.07, -.07, 0), (-X+.07, .07, H+.1)), ((X-.07, -.07, 0), (X+.07, .07, H+.1))]
def forest_hide_curtain(R):
    """Telaio a due pali con la tenda di tela grezza divisa in due teli, rammendata e con la fascia geometrica."""
    mb = MB(); X, H = .76, 1.98
    cp_rail(mb, R, X, H, col='#6A3E24')
    for q, (x0, x1) in enumerate(((-.62, -.01), (.03, .62))):
        sg = -1 if q == 0 else 1
        def f(u, v, x0=x0, x1=x1, sg=sg, q=q):
            x = lerp(x0, x1, u); inner = 1-u if sg < 0 else u
            x += sg*.055*max(0, v-.45)*(1.8 if (u > .5) == (sg < 0) else -.5)+.012*math.sin(v*11+u*7+q)*v
            z = H-.09-1.62*v+.07*math.sin(u*math.pi)*(1-v)*0-.04*math.sin(u*math.pi)*(v < .02)
            z += v**6*(.07*n3((u*5+q*3, 1.3, 0), 1.6)-.10*((u if sg > 0 else 1-u) < .12))
            y = -.04-.045*v*math.sin(u*13+q*2)-.02*math.sin(u*29)*v
            return Vector((x, y, z))
        cp_cloth(mb, f, L3(16, 10, 5), L3(24, 14, 8), '#8E765A' if q == 0 else '#86705A', hang=H, out=-1, q=lambda u, v, q=q: .84+.16*math.sin(u*13+q*2+1.5)+.05*n3((u*3, v*5, q), 1.))
        cp_band(mb, f, .66, .87, 4, out=-1, hang=H, both=False, base='#3A2A1C', a=CP_OCHRE, b=CP_RUST)
        cp_motif(mb, f, cp_stripe(0, 1, .635, .66, 8), CP_RUST, -1, .010, H)
        cp_motif(mb, f, cp_stripe(0, 1, .895, .915, 8), '#3A2A1C', -1, .010, H)
        if q == 0: cp_motif(mb, f, [[(.06, .58), (.40, .645), (.06, .645)]], CP_RUST, -1, .012, H, sub=3)
        else: cp_motif(mb, f, [[(.58, .10), (.60, .10), (.69, .34), (.67, .34)]], '#4A3624', -1, .012, H, sub=3)
        if C.lod == 0:
            seams = [(.60+.09*i/8, .10+.24*i/8) for i in range(9)] if q else [(.22+.03*math.sin(i), .20+.3*i/8) for i in range(9)]
            cp_motif(mb, f, [[(u-.035, v-.004), (u+.035, v+.012), (u+.035, v+.019), (u-.035, v+.003)] for u, v in seams], '#3A2818', -1, .016, H, sub=1)
        for u in (.07, .93): cp_loop(mb, (lerp(x0, x1, u), -.04, H-.04), .062, .062, .014, k=L3(10, 7, 5), plane='yz')
    for x in (-X, X):
        s_ = 1 if x > 0 else -1
        cp_lash(mb, (x, 0, .95), .065, k=3); cord(mb, [Vector((x, -.06, .95)), Vector((x-s_*.09, -.09, 1.02)), Vector((s_*.62, -.06, .97))], .018, CP_ROPE); cord(mb, [Vector((x, -.06, .93)), Vector((x+s_*.02, -.09, .66))], .016, CP_ROPE)
    return mb, [((-X-.07, -.07, 0), (-X+.07, .07, H+.1)), ((X-.07, -.07, 0), (X+.07, .07, H+.1))]
def cp_coil(mb, R, x, y, r_out, r_in, layers, r=.028, col='#C09050'):
    """Cima abbisciata a terra."""
    k = L3(3, 2, 2)
    for j in range(layers):
        for i in range(k-(j == layers-1 and k > 2)):
            q = lerp(r_in, r_out, (i+.5*(j == layers-1))/(k-1) if k > 1 else 1); cp_loop(mb, (x+R.uniform(-.012, .012), y+R.uniform(-.012, .012), r+j*r*1.7), q, q*.96, r, col=col, k=L3(15, 12, 9), z_wave=.008)
def forest_rope_coils(R):
    """Le matasse di corda: rotolo grande, due piccoli, capi annodati e caviglie di legno."""
    mb = MB()
    cp_coil(mb, R, -.40, .14, .34, .19, L3(3, 3, 2), .033)
    cp_coil(mb, R, .02, -.30, .19, .10, L3(3, 2, 1), .023)
    cp_coil(mb, R, .40, .12, .16, .09, L3(3, 2, 1), .022)
    for i in range(L3(3, 2, 1)): cp_loop(mb, (.40, .10+i*.022, .27+i*.006), .09, .11, .022, col='#C09050', k=L3(16, 10, 7), plane='xz')
    cord(mb, [Vector(p) for p in ((-.60, -.14, .05), (-.55, -.30, .03), (-.38, -.36, .03), (-.22, -.44, .03), (-.34, -.52, .03))], .024, '#C09050')
    cord(mb, [Vector(p) for p in ((.52, .02, .06), (.56, -.14, .03), (.42, -.24, .03), (.50, -.36, .03), (.66, -.40, .03), (.62, -.52, .03), (.40, -.50, .03))], .022, '#B8884A')
    cp_loop(mb, (.53, -.36, .035), .055, .045, .024, col='#B8884A', k=L3(10, 7, 5))
    cp_stick(mb, R, (.70, -.34, .04), (.98, -.26, .04), .030, col='#96562C', seg=1); cp_stick(mb, R, (.78, -.44, .04), (.86, -.22, .08), .022, col='#96562C', seg=1)
    cp_lash(mb, (.82, -.31, .05), .036, ax='x', k=2)
    return mb, []
def forest_trunk_tent(R):
    """Il riparo addossato al cedro: pedana su pietre, tenda a due falde coi bordi rossi e ocra, pali legati, tappeto e casse."""
    mb = MB(); X, Y0, Y1, F = 1.78, -1.45, 1.30, .36
    tx, ty = -.55, 1.72
    bark_log(mb, R, (tx, ty, -.2), (tx+.02, ty, 1.0), .66, .50, col='#6E3420', caps=(0, 0), seg=L3(3, 2, 1))
    bark_log(mb, R, (tx+.02, ty, .98), (tx+.06, ty+.02, 3.55), .50, .43, col='#7E3C22', caps=(0, 1), seg=L3(3, 2, 1))
    for i in range(L3(9, 6, 0)):
        a = 6.283*i/9+R.uniform(-.2, .2); c_, s_ = math.cos(a), math.sin(a)
        cp_curve(mb, R, [(tx+c_*.50, ty+s_*.50, R.uniform(.9, 1.6)), (tx+c_*.66, ty+s_*.66, .35), (tx+c_*1.02, ty+s_*1.02, -.06)], .10, '#6E3420', .025, m=L3(3, 2, 1))
    cp_stick(mb, R, (tx-.40, ty, 2.55), (tx-1.05, ty-.05, 3.02), .12, .07, '#5E3020'); cp_stick(mb, R, (tx-.80, ty-.03, 2.83), (tx-.95, ty, 3.20), .05, .03, '#5E3020', seg=1)
    cp_moss(mb, R, [(tx-.62, ty-.2, .95), (tx-.45, ty-.45, .45), (tx+.5, ty-.45, .55), (tx-.95, ty-.06, 2.97)], .15)
    # pedana
    k = L3(13, 9, 5)
    for i in range(k):
        x = lerp(-X+.05, X-.05, (i+.5)/k); cp_box(mb, R, (x, (Y0+Y1)/2+R.uniform(-.03, .03), F-.04), ((2*X-.1)/k-.012, Y1-Y0, .08), R.choice(('#8A5028', '#7A4422', '#9A5C30')), long=1, bev=.012)
    for y in (Y0+.06, Y1-.06): cp_stick(mb, R, (-X-.10, y, F-.14), (X+.10, y, F-.14), .10, col='#7A4422', wob=.08)
    for x in (-X+.05, X-.05): cp_stick(mb, R, (x, Y0-.05, F-.20), (x, Y1, F-.20), .075, col='#6E3A20')
    for x in (-X+.15, .0, X-.15):
        for y in (Y0+.14, Y1-.2):
            for dx, dy, z, w in ((0, 0, .02, .42), (.02, 0, .13, .34)):
                with tint(mb, R.choice(('#5A5864', '#68626A', '#4E4E5A'))): chunk(mb, R, (x+dx, y+dy, z), (w, .36, .15), rot=False, fine=False)
    cp_moss(mb, R, [(x, Y0-.03, z) for x, z in ((-X, F-.08), (-X+.4, .1), (.15, F-.08), (X-.1, F-.06), (X-.5, .08), (-.9, .05))]+[(X+.02, -.4, F-.08), (-X-.02, .3, F-.1)], .11)
    # ossatura e tenda
    zr0, zr1, ze0, ze1, W = 2.55, 3.05, 1.55, 1.72, 2.12
    ridge = lambda t: Vector((0, lerp(ty-.45, Y0-.20, t), lerp(zr1-.14, zr0+.30, t)))
    cp_stick(mb, R, ridge(-.04)+Vector((0, .1, 0)), ridge(1.12), .065, col='#7A4422')
    for sg in (-1, 1):
        e0, e1 = Vector((sg*W, Y1+.05, ze1)), Vector((sg*(W+.04), Y0-.05, ze0))
        cp_stick(mb, R, e0+(e0-e1)*.04, e1+(e1-e0)*.07, .055, col='#7A4422')
        for y, z in ((Y0+.08, ze0), (Y1-.1, ze1)):
            cp_stick(mb, R, (sg*(X-.10), y, F-.05), (sg*(W-.10), y, z-.02), .050, .044, '#6E3A20')
            cp_lash(mb, (sg*(W-.09), y, z-.02), .085, ax='y', k=2)
        cp_stick(mb, R, (sg*.85, Y1-.15, F), (sg*1.75, Y1-.15, 1.78), .046, col='#5E3220')
        def f(u, v, sg=sg, e0=e0, e1=e1):                                                          # u: dal fondo al fronte, v: dal colmo alla gronda
            a = ridge(u)+Vector((sg*.02, 0, .06)); b = e0.lerp(e1, u)+Vector((0, 0, .065)); p = a.lerp(b, v)
            p.z -= .10*math.sin(math.pi*v)*(.5+.5*math.sin(math.pi*u))+.012*math.sin(u*19+sg)*math.sin(math.pi*v)
            if v > .995: p.z -= .0
            return p
        out = 1 if cp_surface_n(f, .5, .5).z > 0 else -1
        cp_cloth(mb, f, L3(22, 14, 7), L3(16, 10, 6), '#1E3A2A', out=out, under=.55, thick_=.012)
        cp_motif(mb, f, cp_stripe(.0, .85, .80, .995, 12), '#8E2E1A', out, .012)
        cp_motif(mb, f, [[(0, lerp(0, .80, i/5)), (.09, lerp(0, .80, i/5)), (.09, lerp(0, .80, (i+1)/5)), (0, lerp(0, .80, (i+1)/5))] for i in range(5)], '#8E2E1A', out, .012)
        cp_motif(mb, f, [[(.85, lerp(0, .995, i/8)), (.995, lerp(0, .995, i/8)), (.995, lerp(0, .995, (i+1)/8)), (.85, lerp(0, .995, (i+1)/8))] for i in range(8)], '#C8922E', out, .015)
        cp_motif(mb, f, [[(.70, .62), (.86, .58), (.86, .80), (.74, .76)]] if sg < 0 else [[(.20, .30), (.34, .26), (.36, .48), (.22, .50)]], '#B8802E' if sg < 0 else '#8E2E1A', out, .016)
        if C.lod == 0:
            cp_motif(mb, f, [[(.845, v), (.82, v+.012), (.82, v+.02), (.845, v+.008)] for v in (i/22 for i in range(1, 21))]+[[(u, .79), (u+.008, .79), (u+.016, .765), (u+.008, .765)] for u in (i/26 for i in range(1, 22))], '#D8B060', out, .018, sub=1)
        for u in (0., 1.): cp_lash(mb, f(u, 1.)-Vector((0, 0, .06)), .075, ax='y', k=2)
    for sg in (-1, 1):                                                                            # corde tese davanti
        a = Vector((sg*(W+.0), Y0-.08, ze0)); cord(mb, [a, Vector((sg*(X+.05), Y0-.05, F-.05))], .022, CP_ROPE)
        cp_loop(mb, (sg*(X+.02), Y0-.02, F-.12), .11, .11, .022, k=L3(12, 8, 5), plane='xz')
    for x, y, z, kind in ((0, Y0-.24, zr0+.22, 'ball'), (1.55, Y0-.08, ze0, 'tassel'), (-2.05, Y0-.06, ze0, 'cord'), (.75, Y0+.0, 1.95, 'cord')):
        L = {'ball': .75, 'tassel': .42, 'cord': .45}[kind]
        if kind == 'cord' and x > 0: z = 1.95
        cord(mb, [Vector((x, y, z)), Vector((x, y, z-L))], .022, CP_ROPE)
        cp_turn(mb, '#C08A34', [(0, -.07, .7), (.055, -.04, 1), (.05, .03, 1.1), (0, .07, .9)], (x, y, z-L))
        if kind == 'tassel':
            cp_turn(mb, '#C8922E', [(0, -.10, .8), (.10, -.11, .9), (.085, .02, 1.1), (.02, .09, 1)], (x, y, z-L-.14))
            cp_turn(mb, CP_GREEN, [(0, -.20, .6), (.11, -.20, .9), (.05, -.04, 1), (0, -.02, 1)], (x, y, z-L-.22))
        elif kind == 'ball': cord(mb, [Vector((x, y, z-L-.06)), Vector((x, y, z-L-.22))], .03, CP_ROPE)
    # tappeto, casse e corde
    g = lambda u, v: Vector((lerp(-.85, 1.0, u), lerp(-1.05, .35, v), F+.012+.004*math.sin(u*9)*math.sin(v*7)))
    cp_cloth(mb, g, L3(10, 6, 3), L3(8, 5, 3), CP_OCHRE, out=1, thick_=.004)
    cp_band(mb, g, .02, .20, 10); cp_band(mb, g, .80, .98, 10)
    for u0, u1 in ((.0, .10), (.90, 1.0)):
        cp_motif(mb, g, cp_stripe(u0+.012, u1-.012, .20, .80, 1), CP_GREEN, 1, sub=L3(2, 2, 1))
        cp_motif(mb, g, [[(u0+.02, .25+.11*i), (u0+.05, .22+.11*i), (u0+.08, .25+.11*i), (u0+.05, .28+.11*i)] for i in range(5)], CP_RUST, 1, .012)
    cp_motif(mb, g, [[(.30, .50), (.50, .30), (.70, .50), (.50, .70)]], '#D8A848', 1, .009, sub=3)
    cp_fringe(mb, R, lambda u, v: g(0, u), 0, 16, .10, CP_CREAM, down=Vector((-1, 0, -.05))); cp_fringe(mb, R, lambda u, v: g(1, u), 0, 16, .10, CP_CREAM, down=Vector((1, 0, -.05)))
    for x, y, w, h in ((.85, .80, .62, .34), (-.15, .98, .42, .28)):
        for i in range(2): cp_box(mb, R, (x, y, F+h*(.25+.5*i)), (w, w*.62, h*.48), '#6E3A20', long=0, bev=.02)
        for dx in (-w*.36, w*.36): cp_box(mb, R, (x+dx, y, F+h*.5), (.06, w*.64, h+.02), '#4A2414', long=2)
        cp_loop(mb, (x, y, F+h*.52), w*.52, w*.34, .016, k=L3(14, 9, 6))
    cp_coil(mb, R, 1.35, -1.05, .20, .10, 1, .028)
    with put(mb, 1.35, -1.05, F): pass
    with put(mb, 0, 0, F):
        for i in range(L3(2, 1, 1)): cp_loop(mb, (-1.30+i*.03, -1.10, .03+i*.045), .19-i*.02, .17-i*.02, .028, col='#C09050', k=L3(20, 12, 8))
    cp_grass(mb, R, [(x+R.uniform(-.1, .1), y) for x, y in ((-X-.2, Y0), (X+.2, Y0+.3), (-X-.15, .4), (X+.15, 1.0), (tx-.9, ty), (tx+.9, ty+.1), (.3, Y0-.2))], .6)
    b = [((-X, Y0, 0), (X, Y1, F)), ((tx-.52, ty-.52, 0), (tx+.52, ty+.52, 3.5)), ((.52, .58, F), (1.18, 1.0, F+.36)), ((-.38, .84, F), (.08, 1.12, F+.30))]
    b += [((sg*(X-.04)-.08, y-.08, F), (sg*(X-.04)+.08, y+.08, 1.5)) for sg in (-1, 1) for y in (Y0+.08, Y1-.1)]
    return mb, b
# ----------
CAMP = {n_: ch_seeded(cp_free(f_), 7600+k_*17) for k_, (n_, f_) in enumerate((
    ("forest_cauldron_kitchen", forest_cauldron_kitchen), ("forest_market_stall", forest_market_stall), ("forest_berry_trays", forest_berry_trays), ("forest_mushroom_rack", forest_mushroom_rack), ("forest_flour_sacks", forest_flour_sacks), ("forest_served_food", forest_served_food),
    ("forest_crosscut_saw", forest_crosscut_saw), ("forest_tool_stump", forest_tool_stump), ("forest_tool_rest", forest_tool_rest),
    ("forest_bunk_bed", forest_bunk_bed), ("forest_plank_bench", forest_plank_bench), ("forest_rocking_chair", forest_rocking_chair), ("forest_stump_table", forest_stump_table), ("forest_tool_wall", forest_tool_wall),
    ("forest_bark_basket", forest_bark_basket), ("forest_carved_chest", forest_carved_chest), ("forest_open_barrel", forest_open_barrel), ("forest_honey_pot", forest_honey_pot), ("forest_cloth_sacks", forest_cloth_sacks), ("forest_frame_pack", forest_frame_pack),
    ("forest_trunk_tent", forest_trunk_tent), ("forest_blanket_rack", forest_blanket_rack), ("forest_blanket_stool", forest_blanket_stool), ("forest_shawl_rail", forest_shawl_rail), ("forest_apron_rail", forest_apron_rail), ("forest_hide_curtain", forest_hide_curtain), ("forest_rope_coils", forest_rope_coils)))}
