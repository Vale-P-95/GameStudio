# ---------- Cedar Deep: le grandi rocce della tavola concept 100, seconda versione (tondeggianti, fratturate, muschio a cuscino).
# Si carica in coda a cedar_stones.py. Cambia solo i sei pezzi di RK_PIECES: stessi nomi, stessi ingombri, stesse collisioni.
# Ogni roccia parte dal poliedro di prima (che resta la collisione), passa per una maglia fitta a voxel (spigoli arrotondati,
# blocchi sfalsati, fratture incise), poi viene decimata; le normali della maglia fitta vanno sulla maglia leggera.
# La pietra usa un materiale proprio, M_CD_Rock, con due texture ripetibili condivise (albedo e normali) scritte accanto ai pezzi
# in cedar_deep/forest_rock_atlas/. Il muschio resta nel materiale del kit (quindi col suo contorno).
import numpy as np
from mathutils.kdtree import KDTree
RK_MAT, RK_DIR, RK_TEX, RK_METRES = "M_CD_Rock", "forest_rock_atlas", 2048, 3.4
# densita' della maglia (triangoli per m2 ai tre LOD) e del muschio, per pezzo
RK_PIECES = {
    'forest_rock_root_cliff': dict(dens=(14., 3.6, 1.2), moss=(30., 6., 1.6), cap=(1500, 420, 130)),
    'forest_rock_rooted_boulder': dict(amp=1.9, round_=.6, cell=.3, dens=(75., 17., 5.), moss=(70., 14., 4.), cap=(3400, 800, 220)),
    'forest_rock_stairs': dict(dens=(42., 7., 2.), moss=(40., 9., 2.5), cap=(700, 130, 36)),
    'forest_slab_arch': dict(amp=1.25, round_=.8, dens=(23., 4.4, 2.0), moss=(40., 7., 3.), cap=(900, 230, 80)),
    'forest_rock_flat_slab': dict(floor=-1., dens=(75., 15., 6.), moss=(70., 15., 4.), cap=(1900, 420, 160)),
    'forest_rock_shards': dict(dens=(80., 24., 7.), moss=(60., 12., 4.), cap=(600, 160, 56)),
}
def rk_smooth(a, b, x): t = min(1., max(0., (x-a)/(b-a))); return t*t*(3-2*t)
def rk_modified(V, F, kind, **k):
    """Applica un modificatore di Blender a una maglia sciolta e restituisce (vertici, facce)."""
    me = bpy.data.meshes.new("rk"); me.from_pydata(V, [], F); o = bpy.data.objects.new("rk", me); sc.collection.objects.link(o)
    m = o.modifiers.new("m", kind)
    for a, b in k.items(): setattr(m, a, b)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); out = ev.to_mesh()
    R_ = [v.co.copy() for v in out.vertices], [tuple(p.vertices) for p in out.polygons]
    ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return R_
def rk_normals(V, F):
    N = [Vector() for _ in V]
    for f in F:
        n = Vector()
        for i, a in enumerate(f): n += V[f[i]].cross(V[f[(i+1) % len(f)]])
        for i in f: N[i] += n
    return [n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)) for n in N]
def rk_neigh(n, F):
    E = [set() for _ in range(n)]
    for f in F:
        for i, a in enumerate(f): b = f[(i+1) % len(f)]; E[a].add(b); E[b].add(a)
    a = np.array([i for i, s_ in enumerate(E) for _ in s_], np.int64); b = np.array([j for s_ in E for j in s_], np.int64); return a, b, np.maximum(1, np.bincount(a, minlength=n))[:, None]
def rk_relax(P_, nb, it, f=.6):
    a, b, deg = nb
    for _ in range(it):
        S = np.zeros_like(P_); np.add.at(S, a, P_[b]); P_ = P_+(S/deg-P_)*f
    return P_
def rk_high(R, faces):
    """Maglia fitta della roccia: (vertici, facce, normali, fessura 0..1, spigolo 0..1, passo)."""
    bm = st_faces_bm(faces); bm.verts.index_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    V0 = [v.co.copy() for v in bm.verts]; F0 = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    lo = np.min([tuple(p) for p in V0], axis=0); hi = np.max([tuple(p) for p in V0], axis=0); d = hi-lo; big = float(d.max()); small = float(d.min())
    vox = min(.075, max(.018, big/62), max(.018, small/6.))*L3(1., 1.7, 2.6)
    vox = min(vox, max(.015, small/4.))
    V, F = rk_modified(V0, F0, 'REMESH', mode='VOXEL', voxel_size=vox)
    if len(V) < 8: V, F = V0, F0
    P_ = np.array([tuple(p) for p in V]); nb = rk_neigh(len(V), F)
    cfg = RK_PIECES[ST_CFG['round']]; radius = min(.085, max(.022, small*.075))*cfg.get('round_', 1.)                                                     # raggio dello smusso
    P_ = rk_relax(P_, nb, max(2, min(14, round((radius/vox)**2*2.2))))
    N = rk_normals([Vector(p) for p in P_], F)
    # blocchi sfalsati: ogni punto segue il "concio" piu' vicino, fra due conci resta un gradino netto
    S = random.Random(R.randrange(1 << 30)); cell = min(1.5, max(.22, big*cfg.get('cell', .42))); seeds = []; order = list(range(len(V))); S.shuffle(order)
    met = np.array((1., 1., .6))
    for i in order:
        q = P_[i]*met
        if not seeds or min(np.linalg.norm(q-s_) for s_ in seeds) > cell: seeds.append(q)
    off = np.array([S.uniform(-1., .7) for _ in seeds]); tilt = np.array([[S.uniform(-1, 1), S.uniform(-1, 1), S.uniform(-.6, .9)] for _ in seeds])
    amp = min(.085, max(.008, small*.06))*cfg.get('amp', 1.); Q = P_*met
    D = np.stack([np.linalg.norm(Q-s_, axis=1) for s_ in seeds]); near = np.argmin(D, axis=0); d1 = D[near, np.arange(len(V))]
    D[near, np.arange(len(V))] = 1e9; d2 = D.min(axis=0) if len(seeds) > 1 else d1+9.
    push = off[near]*amp+np.einsum('ij,ij->i', tilt[near], Q-np.array(seeds)[near])*amp*.5/cell
    push = np.clip(push, -amp*1.5, amp)
    gap = d2-d1; seam = np.clip(1-gap/(vox*2.2), 0, 1); push -= seam*amp*.7
    # fratture: piani quasi verticali e un letto orizzontale, incisi solo per un tratto
    cuts = []
    for k in range(min(5, max(1, int(big*1.1)))):
        if k == 1 and d[2] > .9: n = Vector((S.uniform(-.2, .2), S.uniform(-.2, .2), 1))
        else: a = S.uniform(0, 6.283); n = Vector((math.cos(a), math.sin(a), S.uniform(-.45, .45)))
        n.normalize(); p = Vector([float(lo[j]+d[j]*S.uniform(.22, .78)) for j in range(3)]); cuts.append((n, n.dot(p), S.uniform(0, 90)))
    groove = np.zeros(len(V)); wid = max(vox*1.7, min(.075, small*.075)); deep = min(.085, max(.015, small*.07))
    for n, dist, sd in cuts:
        for i in range(len(V)):
            p = Vector(P_[i]); s_ = n.dot(p)-dist
            if abs(s_) > wid+.16: continue
            s_ += .11*n3(p*1.5, 1., sd)+.04*n3(p*5., 1., sd+3)
            if abs(s_) < wid:
                g = (1-abs(s_)/wid)*rk_smooth(-.4, .05, n3(p*.8, 1., sd+7))
                if g > groove[i]: groove[i] = g
    push -= groove*deep
    NA = np.array([tuple(n) for n in N])
    rough = np.array([n3(Vector(p)*3.1, 1., 11)*.55+n3(Vector(p)*1.2, 1., 29) for p in P_])*amp*.35
    calm = 1-.7*np.clip((NA[:, 2]-.75)/.2, 0, 1)                                                  # i piani di sopra restano quasi piani
    P_ = P_+NA*((push+rough)*calm)[:, None]
    P_ = rk_relax(P_, nb, 2, .45)
    # stessi ingombri di prima
    l2, h2 = P_.min(axis=0), P_.max(axis=0); P_ = (P_-l2)/np.maximum(h2-l2, 1e-6)*d+lo
    N = rk_normals([Vector(p) for p in P_], F); NA = np.array([tuple(n) for n in N])
    conv = np.einsum('ij,ij->i', P_-rk_relax(P_, nb, 7), NA); edge = np.clip(conv/(radius*.55), 0, 1)*(1-np.clip(groove*2, 0, 1))
    cleft = np.clip(np.maximum(groove*1.3, seam*.8), 0, 1)
    return [Vector(p) for p in P_], F, N, cleft, edge, vox
def rk_area(V, F): return sum(sum(((V[f[i]]-V[f[0]]).cross(V[f[i+1]]-V[f[0]]) for i in range(1, len(f)-1)), Vector()).length/2 for f in F)
def rk_decimate(V, F, target):
    T = sum(len(f)-2 for f in F)
    if T <= target: V2, F2 = V, F
    else: V2, F2 = rk_modified(V, F, 'DECIMATE', ratio=target/T, use_collapse_triangulate=True)
    out = []
    for f in F2: out += [(f[0], f[i], f[i+1]) for i in range(1, len(f)-1)]
    return V2, out
def rk_uv(p, n):
    """Proiezione a scatola in metri: l'asse dominante della faccia sceglie il piano."""
    a = [abs(c) for c in n]
    if a[2] >= a[0]*.95 and a[2] >= a[1]*.95: u, v = p.x, p.y if n.z > 0 else -p.y
    elif a[0] > a[1]: u, v = (p.y if n.x > 0 else -p.y)+1.37, p.z
    else: u, v = (p.x if n.y < 0 else -p.x)+.53, p.z
    return (u/RK_METRES, v/RK_METRES)
def rk_solid(mb, R, faces, tone=None, moss=0., lichen=0., hang=.5):
    """Disegna una roccia tonda e fratturata al posto del poliedro, poi il suo cuscino di muschio."""
    cfg = RK_PIECES[ST_CFG['round']]; S = st_sub(R); HV, HF, HN, cleft, edge, vox = rk_high(S, faces)
    M = mb.M; M3 = M.to_3x3(); NM = M3.inverted().transposed()
    pts = [p for f in faces for p in f]; cc = sum(pts, Vector())/len(pts); pl = []
    for f in faces:
        n = (M3 @ st_nrm(f)).normalized(); q = M @ f[0]
        if n.dot(q-M @ cc) < 0: n = -n
        pl.append((n, n.dot(q)))
    mb.solids = getattr(mb, 'solids', [])+[pl]
    area = rk_area(HV, HF); target = int(min(L3(*cfg['cap']), max(L3(96, 36, 16), area*L3(*cfg['dens']))))
    V, F = rk_decimate(HV, HF, target)
    kd = KDTree(len(HV))
    for i, p in enumerate(HV): kd.insert(p, i)
    kd.balance()
    W = [M @ p for p in V]; WN = []; LN = []; cs = []; reach = max(vox*1.8, .05)
    shade = S.uniform(.9, 1.08); zlo = min((M @ p).z for p in HV); zhi = max((M @ p).z for p in HV)
    for p, wp in zip(V, W):
        near = kd.find_range(p, reach) or [kd.find(p)]
        n = sum((HN[i] for _, i, _d in near), Vector()); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
        c_ = max(cleft[i] for _, i, _d in near); e_ = sum(edge[i] for _, i, _d in near)/len(near)
        wn = (NM @ n).normalized(); LN.append(n); WN.append(wn)
        k = shade*(1+.22*n3(wp*.9, 1., 41)+.10*n3(wp*2.7, 1., 43))
        k *= .62+.38*rk_smooth(-.05, .75, wp.z)                                                    # ombra al piede
        k *= 1+.55*e_                                                                              # spigoli in luce
        col = [k*(1+.10*e_), k*(1+.07*e_), k*(1-.02*e_)]
        under = rk_smooth(.05, -.55, wn.z); col = [col[0]*(1-.30*under), col[1]*(1-.40*under), col[2]*(1-.18*under)]
        col = [col[0]*(1-.68*c_), col[1]*(1-.73*c_), col[2]*(1-.76*c_)]                            # fessure seppia
        g = rk_smooth(.35, .9, wn.z)*(.55+.45*n3(wp*1.6, 1., 47))*min(1., moss*1.3)                # alone verde attorno al muschio
        col = [col[0]*(1+.02*g), col[1]*(1+.20*g), col[2]*(1-.22*g)]
        cs.append(tuple(max(.05, q) for q in col))
    st_bvh(mb, [[V[i] for i in f] for f in F])
    o = getattr(mb, 't', None); mb.t = None
    def uvf(fi, i):
        f = F[fi]; n = (V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]]); n = (NM @ n).normalized(); return rk_uv(W[i], n)
    mb.add(V, F, uvf, cs, mat=RK_SLOT[0], smooth=True); mb.t = o
    NT = getattr(mb, 'rk_n', None)
    if NT is None: NT = mb.rk_n = {}
    for wp, wn in zip(W, WN): NT[(round(wp.x, 4), round(wp.y, 4), round(wp.z, 4))] = wn
    if moss: rk_moss(mb, st_sub(R), HV, HF, HN, zlo, zhi, max(cfg.get('floor', .72), moss), hang)
def rk_moss(mb, R, V, F, N, zlo, zhi, amount, hang):
    """Cuscino di muschio colato sulle facce alte: segue la roccia, orlo frastagliato e lingue che scendono dal ciglio."""
    cfg = RK_PIECES[ST_CFG['round']]; M = mb.M; NM = M.to_3x3().inverted().transposed(); sd = R.uniform(0, 90); H = max(.1, zhi-zlo)
    w = np.empty(len(V))
    for i, p in enumerate(V):
        q = M @ p; wn = (NM @ N[i]).normalized()
        top = rk_smooth(.42, .88, wn.z)
        patch = .75*n3(q*1.05, 1., sd)+.30*n3(q*3.3, 1., sd+5)+.16*n3(q*9., 1., sd+9)
        v = top*1.0+patch*.9-1.0+.45*amount
        high = rk_smooth(zhi-H*(.15+.4*hang), zhi-H*.05, q.z)
        if high > 0 and wn.z > -.25:
            tongue = n3(Vector((q.x*3.1, q.y*3.1, q.z*.55)), 1., sd+13)+.35*n3(q*7., 1., sd+17)
            v = max(v, (tongue-.30)*high*1.1*min(1, hang*2.2))
        w[i] = v if q.z > .06 else -1.
    keep = [f for f in F if min(w[i] for i in f) > 0]
    if not keep: return
    used = sorted({i for f in keep for i in f}); mp = {j: i for i, j in enumerate(used)}; keep = [tuple(mp[i] for i in f) for f in keep]
    count = {}
    for f in keep:
        for i, a in enumerate(f): k = frozenset((a, f[(i+1) % len(f)])); count[k] = count.get(k, 0)+1
    rim = {i for k, c in count.items() if c == 1 for i in k}
    P_, T = [], []
    for j, i in enumerate(used):
        q = M @ V[i]; t = min(1., w[i]/.32)
        h = .016+.07*math.sqrt(t)+.055*n3(q*5.5, 1., sd+21)*t+.02*n3(q*13., 1., sd+23)
        if j in rim: h = .004
        P_.append(V[i]+N[i]*h); T.append(t)
    area = rk_area(P_, keep)
    if area < .03: return
    V2, F2 = rk_decimate(P_, keep, int(max(L3(20, 8, 4), area*L3(*cfg['moss']))))
    kd = KDTree(len(P_))
    for i, p in enumerate(P_): kd.insert(p, i)
    kd.balance()
    a, b, c = (hx(q) for q in ST_MOSS); cs = []; uvs = []
    for p in V2:
        i = kd.find(p)[1]; q = M @ p; t = T[i]; wz = (NM @ N[used[i]]).normalized().z
        g = min(1., max(0., .02+.5*t+1.2*n3(q*2.4, 1., sd+25)+.7*n3(q*7.5, 1., sd+27)+.3*(wz-.6)))
        col = mix3(a, b, g*2) if g < .5 else mix3(b, c, g*2-1)
        k = .62 if i in rim else .92
        cs.append(tuple(z*k for z in col)); uvs.append(uv(S_PAINT[0], tri_wave(q.x*.9+q.z*.4), tri_wave(q.y*.9+q.z*.6)))
    o = getattr(mb, 't', None); mb.t = None; mb.add(V2, F2, uvs, cs, smooth=True); mb.t = o
    if C.lod == 2: return
    # ciuffi sull'orlo: rompono il profilo del cuscino
    edge_pts = [i for i in sorted(rim)]; R.shuffle(edge_pts)
    for i in edge_pts[:min(L3(46, 8, 0), int(len(edge_pts)*L3(.16, .04, 0))+1)]:
        p = P_[i]; n = N[used[i]]; down = M.to_3x3().inverted() @ Vector((0, 0, -1))
        d = (down*R.uniform(.3, 1.)+n*R.uniform(.2, .7)+Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(-.3, .3)))).normalized()
        st_leaflet(mb, R, p, d, R.uniform(.035, .085)*L3(1., 1.6, 1), ST_MOSS[1 if R.random() < .7 else 0], n)
_rk_lip_old = st_lip
def st_lip(mb, R, x0, x1, y, z, d, T=.06):
    if not ST_CFG.get('round'): return _rk_lip_old(mb, R, x0, x1, y, z, d, T)
    S = st_sub(R)
    if x1-x0 > .5 and S.random() < .4: x0, x1 = (x0, x0+(x1-x0)*S.uniform(.7, .9)) if S.random() < .5 else (x1-(x1-x0)*S.uniform(.7, .9), x1)
    nx = max(2, round((x1-x0)/L3(.085, .3, .9))); ny = L3(6, 3, 2); sd = S.uniform(0, 90); V, cs, uvs = [], [], []; a, b, c = (hx(q) for q in ST_MOSS)
    for i in range(nx+1):
        x = lerp(x0, x1, i/nx); end = min(1., min(i, nx-i)/(nx*.22)+.15)
        back = d*(1+.6*n3((x*4.2, sd, 0), 1.))*end; drop = max(.02, .07+.15*n3((x*5.5, sd, 3), 1.))*end
        for j in range(ny+1):
            t = j/ny; rim = j in (0, ny) or i in (0, nx)
            h = .004 if rim else max(.012, .05+.06*n3((x*7, t*5, sd), 1.)+.03*n3((x*17, t*11, sd), 1.))*end
            if j <= ny//3 and ny > 2 or j == 0: k = t/.34 if ny > 2 else 0.; p = Vector((x, y-h*.7, z-drop*(1-k)+h*.3*k))                  # ricade sull'alzata
            else: k = (t-.34)/.66; p = Vector((x, y+back*k, z+h*(1-k*k*.5)))
            V.append(p); g = min(1., max(0., .35+1.1*n3((x*2.6, t*2, sd), 1.)+.5*n3((x*8, t*6, sd), 1.)+(.2 if .3 < t < .7 else -.1)))
            col = mix3(a, b, g*2) if g < .5 else mix3(b, c, g*2-1); cs.append(tuple(q*(.62 if rim else .92) for q in col))
            uvs.append(uv(S_PAINT[0], tri_wave(p.x*.9+p.z*.4), tri_wave(p.y*.9+p.z*.6)))
    m = ny+1; F = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(nx) for j in range(ny)]
    o = getattr(mb, 't', None); mb.t = None; mb.add(V, F, uvs, cs, smooth=True); mb.t = o
    if C.lod == 0:
        for _ in range(int((x1-x0)*34)):
            i = S.randrange(nx+1); st_leaflet(mb, S, V[i*m+S.choice((0, 1, m-1))], Vector((S.uniform(-.7, .7), S.uniform(-.8, .2), S.uniform(-1, .5))).normalized(), S.uniform(.03, .07), S.choice(ST_MOSS[:2]), Vector((0, -1, 0)))
_rk_solid_old = st_solid
def st_solid(mb, R, faces, bev=.05, tone=None, moss=0., lichen=0., rough=.07, base_dark=True, hang=.5):
    if not ST_CFG.get('round'): return _rk_solid_old(mb, R, faces, bev, tone, moss, lichen, rough, base_dark, hang)
    rk_solid(mb, R, faces, tone, moss, lichen, hang)
def forest_rock_flat_slab_round(R):
    """Lastrone piatto coperto di licheni pallidi e muschio: 3,4 x 2,5 m, piano a 0,6 m (stessa pianta di prima)."""
    mb = MB(); S = st_sub(R)
    out = [(-1.75, -.5), (-1.25, -1.15), (-.1, -1.3), (1.15, -1.05), (1.75, -.3), (1.6, .75), (.55, 1.25), (-.8, 1.15), (-1.65, .55)]
    def ring(k, z, j): return [Vector((x*k+S.uniform(-j, j), y*k+S.uniform(-j, j), z+S.uniform(-.015, .015))) for x, y in out]
    n = len(out); up = Vector((0, 0, 1)); T = st_sub(R)
    def prism(a, b):
        return [list(reversed(a)), list(b)]+[[a[i], a[(i+1) % n], b[(i+1) % n], b[i]] for i in range(n)]
    levels = [ring(.90, -.12, .03), ring(.99, .16, .07), ring(.90, .30, .05), ring(1.0, .38, .05), ring(1.01, .55, .04), ring(.93, .62, .03)]   # come prima: la collisione non cambia
    low = levels[:3]; topA = [Vector((p.x, p.y, .25)) for p in levels[3]]; topB = [Vector((p.x*1.06, p.y*1.06, .66)) for p in levels[5]]
    # due banchi sovrapposti: la fessura di stratificazione si legge sul fianco
    rk_solid(mb, st_sub(R), prism(low[0], low[2]), moss=0.)
    rk_solid(mb, st_sub(R), prism(topA, topB), moss=-.35, hang=.9)
    for x, y, r in ((-.9, .1, .68), (.15, .6, .55), (.55, -.35, .66), (1.1, .35, .44), (-.35, -.72, .46)):              # licheni
        q = [Vector((x+math.cos(a)*r*(k_ := T.uniform(.5, 1.3)), y+math.sin(a)*r*.75*k_, .672)) for a in (6.283*i/15 for i in range(15))]
        st_moss(mb, st_sub(R), q, up, T=.02, cols=ST_LICHEN, k=1., hang=0, tuft=False)
    st_grass(mb, R, [(x*1.02, y*1.04) for x, y in out]+[(-1.5, -.9), (1.6, .3, .6), (-1.6, .1, .6)])
    st_leaves(mb, R, -1.4, 1.4, -.9, .9, 10, zf=lambda x, y: .70)
    V = [tuple(p) for p in levels[0]]+[tuple(p) for p in levels[-2]]+[tuple(p) for p in levels[-1]]
    return mb, [('mesh', V, [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(2) for i in range(n)]+[tuple(range(2*n, 3*n))])]
# ---------- texture ripetibili della pietra (grigio-verde spento, fratture seppia)
def rk_noise(n, beta, seed, lo=1., hi=1e9):
    """Rumore periodico a spettro 1/f^beta, media 0 e deviazione 1."""
    g = np.random.default_rng(seed); fx = np.fft.fftfreq(n)*n; f = np.sqrt(fx[None, :]**2+fx[:, None]**2); amp = np.where((f >= lo) & (f <= hi), np.maximum(f, 1.)**-beta, 0.)
    a = np.fft.ifft2(np.fft.fft2(g.standard_normal((n, n)))*amp).real; return (a-a.mean())/a.std()
def rk_cells(n, k, seed, wx, wy):
    """Celle di Voronoi periodiche k x k, deformate: (F1, F2 - F1, indice della cella, dx, dy)."""
    g = np.random.default_rng(seed); jx = g.uniform(.1, .9, (k, k)); jy = g.uniform(.1, .9, (k, k))
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); u = ((x/n*k)+wx) % k; v = ((y/n*k)+wy) % k; iu = np.floor(u).astype(int); iv = np.floor(v).astype(int)
    f1 = np.full((n, n), 9e9, np.float32); f2 = f1.copy(); idx = np.zeros((n, n), np.int32); ox = f1*0; oy = f1*0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cu, cv = (iu+a) % k, (iv+b) % k; dx = u-(iu+a+jx[cv, cu]); dy = v-(iv+b+jy[cv, cu]); d = np.sqrt(dx*dx+dy*dy).astype(np.float32); near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d)); idx = np.where(near, cv*k+cu, idx); ox = np.where(near, dx, ox); oy = np.where(near, dy, oy); f1 = np.where(near, d, f1)
    return f1, f2-f1, idx, ox, oy
def rk_textures(folder, n=RK_TEX):
    os.makedirs(folder, exist_ok=True)
    w1, w2 = rk_noise(n, 2.0, 1, 2, 24), rk_noise(n, 2.0, 2, 2, 24); g = np.random.default_rng(5)
    height = np.zeros((n, n)); cracks = np.zeros((n, n)); lit = np.zeros((n, n)); tone = np.zeros((n, n))
    for k, seed, depth, width, tilt_, keep in ((4, 11, 1.0, .040, 9., .60), (9, 23, .40, .036, 3.5, .34)):
        f1, gap, idx, ox, oy = rk_cells(n, k, seed, w1*.13+rk_noise(n, 1.8, seed+1, 12, 90)*.012, w2*.13+rk_noise(n, 1.8, seed+2, 12, 90)*.012)
        tx = g.uniform(-1, 1, k*k); ty = g.uniform(-1, 1, k*k); t = g.uniform(-1, 1, k*k)
        height += (tx[idx]*ox+ty[idx]*oy)*tilt_*(n/2048)*np.clip(gap/.10, 0, 1)*4/k*2.2
        tone += t[idx]*depth
        show = np.clip((rk_noise(n, 2.4, seed+3, 2, 16)+keep*1.6-.55)*1.4, 0, 1)                      # solo una parte dei giunti e' una frattura
        line = np.clip(1-gap/(width*np.clip(1+.4*rk_noise(n, 2.0, seed+4, 4, 24), .4, 1.8)), 0, 1)*show
        cracks = np.maximum(cracks, line*(.6+.4*depth))
        height -= line*7.*depth*(n/2048)+np.clip(1-gap/(width*3.5), 0, 1)*show*3.*depth*(n/2048)
        lit = np.maximum(lit, np.clip(1-np.abs(gap-width*1.5)/(width*.7), 0, 1)*show*(oy < 0))
    broad, mid, fine, grain = rk_noise(n, 1.8, 31, 1, 30), rk_noise(n, 1.5, 32, 8, 120), rk_noise(n, 1.0, 33, 60, 500), rk_noise(n, .3, 34, 250)
    height += (mid*1.3+fine*.55+grain*.16)*(n/2048)
    gy, gx = np.gradient(height); strength = .55*(2048/n)
    N = np.dstack((-gx*strength, gy*strength, np.ones((n, n)))); N /= np.linalg.norm(N, axis=2, keepdims=True)
    base = np.array((81., 93., 85.)); col = np.tile(base, (n, n, 1))
    wash = np.clip((broad-.2)*1.6, 0, 1)[..., None]; col = col*(1-wash)+np.array((95., 101., 80.))*wash            # velature oliva
    wash = np.clip((-broad-.3)*1.6, 0, 1)[..., None]; col = col*(1-wash)+np.array((63., 74., 82.))*wash             # ombre ardesia
    step = np.round(mid*1.5)/1.5                                                                                 # pennellate a toni piatti
    col *= (1+.055*np.clip(step, -2, 2)+.035*np.clip(tone, -1.5, 1.5)+.022*np.clip(fine, -2.5, 2.5)+.012*np.clip(grain, -2.5, 2.5))[..., None]
    speck = np.clip((rk_noise(n, .9, 35, 40, 260)-2.0)*1.6, 0, 1)[..., None]; col = col*(1-speck*.7)+np.array((150., 160., 128.))*speck*.7
    col = col*(1-(lit*.45)[..., None])+np.array((142., 150., 128.))*(lit*.45)[..., None]
    c_ = np.clip(cracks*1.6, 0, 1)[..., None]; col = col*(1-c_*.92)+np.array((34., 26., 22.))*c_*.92
    for name, a in (("forest_rock_albedo", np.clip(col, 0, 255)), ("forest_rock_normal", (N*.5+.5)*255)):
        p = f"{folder}/{name}.png"; PI.fromarray(a.astype(np.uint8), "RGB").save(p+f".{os.getpid()}.tmp", "PNG", optimize=True); os.replace(p+f".{os.getpid()}.tmp", p)
# ---------- aggancio al costruttore del kit (build.py resta com'e')
RK_SLOT = [0]; RK_DONE = []
def rk_glb(path, edit):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); edit(j)
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); rest = b[20+n:]; open(path, "wb").write(b[:8]+struct.pack("<II", 20+len(t)+len(rest), len(t))+b[16:20]+t+rest)
def rk_textured(j):
    for m in j.get("materials", []):
        if m["name"] != "M_CD_Rock_hold": continue
        m["name"] = RK_MAT; j.setdefault("images", []); j.setdefault("textures", []); j.setdefault("samplers", [])
        j["samplers"].append({"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}); s_ = len(j["samplers"])-1; ids = []
        for name in ("forest_rock_albedo", "forest_rock_normal"):
            j["images"].append({"mimeType": "image/png", "name": name, "uri": f"../{RK_DIR}/{name}.png"}); j["textures"].append({"sampler": s_, "source": len(j["images"])-1}); ids.append(len(j["textures"])-1)
        m["pbrMetallicRoughness"] = {"baseColorTexture": {"index": ids[0]}, "metallicFactor": 0., "roughnessFactor": .93}; m["normalTexture"] = {"index": ids[1], "scale": 1.}
def rk_setup():
    """Materiale della pietra e due passaggi dell'esportazione. Si chiama dentro build.py, quando export esiste gia'."""
    if RK_DONE: return
    RK_DONE.append(1)
    m = bpy.data.materials.new(RK_MAT); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .93
    ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Col"; nt.links.new(ca.outputs[0], b.inputs["Base Color"]); m.use_backface_culling = True
    RK_SLOT[0] = len(MATS); MATS.append(m)
    G = globals(); maps, fix = G['surface_maps'], G['fix_uri']
    def surface_maps(path, lit=False):
        def hide(j):
            for q in j["materials"]:
                if q["name"] == RK_MAT: q["name"] = "M_HP_Limestone"               # surface_maps conosce solo i nomi del kit: nome in prestito
        rk_glb(path, hide); maps(path, lit)
    def fix_uri(path):
        fix(path)
        if os.path.basename(path).startswith(tuple(RK_PIECES)):
            def show(j):
                for q in j.get("materials", []):
                    if q["name"] == "M_HP_Limestone": q["name"] = "M_CD_Rock_hold"
                rk_textured(j)
            rk_glb(path, show)
    G['surface_maps'], G['fix_uri'] = surface_maps, fix_uri
    rk_textures(f"{OUT}/cedar_deep/{RK_DIR}")
def rk_cull(mb, deep_=.17):
    """Toglie le facce sepolte in un altro blocco e quelle rivolte in giu' sotto terra."""
    S = getattr(mb, 'solids', [])
    P_ = np.array([tuple(p) for p in mb.v]); inside = np.zeros(len(mb.v), bool)
    for pl in S:
        A = np.array([tuple(n) for n, _ in pl]); d = np.array([d for _, d in pl]); inside |= ((P_ @ A.T-d) < -deep_).all(axis=1)
    keep = []
    for i, f in enumerate(mb.f):
        if all(inside[j] for j in f): continue
        if all(mb.v[j].z < -.3 for j in f): continue                                             # resta un po' di roccia interrata, per i pendii
        keep.append(i)
    for a in ('f', 'uv', 'm', 'sm'): v = getattr(mb, a); setattr(mb, a, [v[i] for i in keep])
def rk_keep_normals(mb):
    """All'oggetto finito si rimettono le normali della maglia fitta (solo sulla pietra)."""
    table = getattr(mb, 'rk_n', {})
    def obj(name, col):
        o = MB.obj(mb, name, col); me = o.data; me.update()
        loops = [Vector(c.vector) for c in me.corner_normals]
        for p in me.polygons:
            if p.material_index != RK_SLOT[0]: continue
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co; n = table.get((round(v.x, 4), round(v.y, 4), round(v.z, 4)))
                if n is not None: loops[li] = n
        me.normals_split_custom_set(loops); return o
    mb.obj = obj
def rk_piece(name, fn, seed):
    def go(R):
        rk_setup(); ST_CFG.clear(); ST_CFG.update(leaf=1., crag=False, hi=True, dens=20., angle=17.)
        ST_CFG.update(ST_PER.get(name, {})); ST_CFG['round'] = name
        mb, b = fn(random.Random(seed)); rk_cull(mb); rk_keep_normals(mb); ST_CFG.pop('round'); return mb, [(*q, 'rot', 0) if len(q) == 2 else q for q in b]
    return go
for _k, _f in enumerate(STONES_KIT_):
    if _f.__name__ in RK_PIECES:
        CEDAR_STONES[_f.__name__] = rk_piece(_f.__name__, forest_rock_flat_slab_round if _f.__name__ == 'forest_rock_flat_slab' else _f, 9100+_k*17)
