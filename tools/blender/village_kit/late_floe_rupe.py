# ---------- The Floe, tema "rupe": lo sperone di roccia bruna della tavola 10-floe-costa. Un solo volume scolpito: roccia, scala diagonale con
# parapetto di corda, bocca della grotta di ghiaccio. La forma sta in design/levels/floe/rupe.py, la stessa che da' il terreno sotto.
import importlib.util as _rupe_iu
import numpy as _rnp
_rupe_s = _rupe_iu.spec_from_file_location("floe_rupe_shape", f"{HERE}/../../../design/levels/floe/rupe.py"); RUPE = _rupe_iu.module_from_spec(_rupe_s); _rupe_s.loader.exec_module(RUPE)
_rupe_BROWN, _rupe_PALE, _rupe_DARK, _rupe_GRASS, _rupe_SNOW = '#C07C58', '#E8AC82', '#54362E', '#C0843A', FSNOW
_rupe_p = lambda x, z, y: Vector((x-RUPE.ORIGIN[0], -(z-RUPE.ORIGIN[2]), y-RUPE.ORIGIN[1]))           # dal livello al modello
_rupe_mix = lambda a, b, t: a+(b-a)*t


def _rupe_noise(P, k, sd=0):
    """Rumore liscio veloce su molti punti: somma di onde piegate."""
    x, y, z = P[:, 0]*k+sd, P[:, 1]*k+sd*1.7, P[:, 2]*k-sd; return (_rnp.sin(x+1.3*_rnp.sin(z*.9+sd))*_rnp.sin(z*1.1+1.1*_rnp.sin(y*.8))+.5*_rnp.sin(x*2.1+y*1.3+sd)*_rnp.sin(z*2.3-y*.9))/1.5


def _rupe_cells(P, side, tall, sd, wob=.22):
    """Lastroni di roccia: celle strette e alte a facce piane. Rende quattro numeri per cella, la distanza dalla fessura (m) e lo scarto dal centro."""
    from scipy.spatial import cKDTree
    g = _rnp.random.default_rng(sd); w = _rnp.stack([P[:, 0]+wob*_rupe_noise(P, .9, sd), P[:, 1]*side/tall+.10*P[:, 0], P[:, 2]+wob*_rupe_noise(P, 1.1, sd+3)], 1)
    lo, hi = w.min(0)-side, w.max(0)+side; lo = _rnp.floor(lo/side)*side; n = _rnp.ceil((hi-lo)/side).astype(int); G = _rnp.stack(_rnp.meshgrid(*[_rnp.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    I = (G+_rnp.round(lo/side)).astype(int); q = [_rnp.modf(_rnp.abs(_rnp.sin(I @ _rnp.array(v)+sd*7.7)*43758.5453))[0] for v in ((127.1, 311.7, 74.7), (269.5, 183.3, 246.1), (113.5, 271.9, 124.6), (419.2, 371.9, 53.3), (91.7, 27.3, 217.1), (157.3, 97.9, 331.9), (61.1, 203.7, 17.9))]   # legati al posto: uguali a ogni livello di dettaglio
    S = lo+(G+.08+.84*_rnp.stack(q[:3], 1))*side; d, i = cKDTree(S).query(w, k=2); K = _rnp.stack(q[3:], 1); return K[i[:, 0]], d[:, 1]-d[:, 0], w-S[i[:, 0]]


def _rupe_bite(u):
    """Dove la roccia scavalca l'orlo di ghiaccio: 0 niente, 1 morso pieno. u da sinistra a destra lungo la bocca."""
    return _rnp.max([k*_rnp.clip(1.5*(1-_rnp.abs(_rnp.asarray(u, float)-c)/w), 0, 1) for c, w, k in ((.155, .035, .9), (.31, .028, .7), (.40, .045, 1.), (.52, .025, .6), (.735, .035, 1.), (.875, .03, .8))], axis=0)


def _rupe_field(P, rough=True, hollow=.85):
    """Roccia piena: positivo dentro."""
    x, y, z = P.T; e = .2; t = RUPE.top(x, z); gx, gz = (RUPE.top(x+e, z)-RUPE.top(x-e, z))/(2*e), (RUPE.top(x, z+e)-RUPE.top(x, z-e))/(2*e)
    s_ = _rnp.sqrt(1+gx**2+gz**2); f = (t-y)/s_; steep = RUPE.ss(.35, .75, 1-1/s_); _, _, _ = 0, 0, 0
    crack = _rnp.zeros(len(P))
    if rough:
        off = _rnp.abs(RUPE.stair(x, z)[1]); free = RUPE.ss(RUPE.WIDE+.25, RUPE.WIDE+1.4, off)
        near = lambda r: _rnp.maximum.reduce([t]+[RUPE.top(x+r*math.cos(a*.7854), z+r*math.sin(a*.7854)) for a in range(8)]); cap = near(1.5); below = near(2.6)-y
        K, d, o_ = _rupe_cells(P, 2.7, 10.5, 5); K2, d2, o2 = _rupe_cells(P, 1.25, 2.9, 9, .12); gap, gap2 = 1-RUPE.ss(.04, .42, d), 1-RUPE.ss(.02, .20, d2); crack = _rnp.maximum(gap, .5*gap2)
        push = 1.55*(K[:, 0]-.5)+o_[:, 0]*(K[:, 2]-.5)*.62+.50*(K2[:, 0]-.5)+o2[:, 0]*(K2[:, 2]-.5)*.55-.85*gap-.20*gap2          # lastroni: ognuno col suo sbalzo e la sua inclinazione, crepe fonde fra loro
        b_ = (y-RUPE.GROUND+1.5*(K[:, 1]-.5)+.5*_rupe_noise(P, .33, 31))/3.5; step_ = b_-_rnp.floor(b_); push += 1.05*(step_-.5)*RUPE.ss(.0, .12, step_)*(K[:, 3] > .22)                                    # cenge: ogni balza sporge in alto, poi rientra di colpo
        brow = RUPE.ss(2.5, 1.5, below); push = push*(1-.55*brow)+1.0*brow-.55*_rnp.exp(-((below-3.3)/.8)**2)                    # il ciglio aggetta, sotto la parete rientra
        f = f+free*(steep*push+(1-steep)*(.20*_rupe_noise(P, .75, 2)+.09*_rupe_noise(P, 2.1, 4))); tone = K[:, 1]*.55+K2[:, 1]*.45
        f = _rnp.minimum(f, cap+.15+.25*_rupe_noise(P, .9, 6)-y)                                       # la colonna sporge, non sale oltre il ciglio
    else: tone = _rnp.full(len(P), .5)
    if rough:                                                                                          # sull'orlo la roccia morde il ghiaccio: la bocca non e' un cerchio pulito
        u = _rnp.arctan2(_rnp.maximum(0, y-RUPE.GROUND)/RUPE.CAVE_HIGH, (RUPE.CAVE[0]-x)/RUPE.CAVE_WIDE)/math.pi; hollow = hollow-.95*_rupe_bite(u)*RUPE.ss(-4.9, -4.2, z)
    return _rnp.minimum(f, RUPE.cave(x, y, z, hollow)), tone, crack


def _rupe_march(step, rough=True):
    """Superficie della roccia a maglia di `step` metri: punti nel livello, facce, normali."""
    from skimage.measure import marching_cubes
    ax = [_rnp.arange(a, b, step) for a, b in ((-7., 39.), (10.4, 32.2), (-29.5, 0.))]; G = _rnp.stack(_rnp.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    f = _rupe_field(G, rough)[0].reshape([len(a) for a in ax]).astype('f4'); f = _rnp.pad(f, 1, constant_values=-1.)[1:-1, 1:-1, 1:-1]
    v, F, _, _ = marching_cubes(f, 0.); g = _rnp.stack([_rnp.interp(0, [0], [0])*v[:, 0]]*3, 1)
    from scipy.ndimage import map_coordinates as mc
    g = _rnp.stack([mc(q, v.T, order=1) for q in _rnp.gradient(f)], 1); n = -g/_rnp.maximum(1e-6, _rnp.linalg.norm(g, axis=1, keepdims=True)); P = v*step+_rnp.array([a[0] for a in ax])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    E = _rnp.concatenate([F[:, :2], F[:, 1:]]); _, lab = cc(coo_matrix((_rnp.ones(len(E)), E.T), (len(P), len(P))), False); F = F[lab[F[:, 0]] == _rnp.bincount(lab).argmax()]     # via le schegge rimaste in aria
    a, b, c = (P[F[:, i]] for i in range(3)); m = _rnp.einsum('ij,ij->i', _rnp.cross(b-a, c-a), n[F].mean(1)) < 0; F[m] = F[m][:, ::-1]; return P, F, n


def _rupe_buried(mid, n):
    """Facce sotto il terreno (ripiano dell'orlo, vedetta, pendio alle spalle): non si vedono mai."""
    rim = RUPE.outside(mid[:, 0], mid[:, 2], RUPE.RIM); peak = _rnp.hypot((mid[:, 0]-24.6)/8.2, (mid[:, 2]+24.4)/4.4); off = _rnp.abs(RUPE.stair(mid[:, 0], mid[:, 2])[1])
    out = (mid[:, 1] < 10.95) | ((rim < -1.2) & (mid[:, 1] < RUPE.LANDING+.15) & (off > 2.4)) | ((peak < .86) & (mid[:, 2] < -20.6)) | (mid[:, 2] < -27.2)
    return out | ((mid[:, 1] < 20) & (mid[:, 2] < -21) & (mid[:, 0] > -1)) | ((n[:, 1] < -.5) & (mid[:, 1] < 12)) | (RUPE.cave(*mid.T, .1) < 1.) & (mid[:, 2] < -6.)


def _rupe_lighter(P, F, want):
    """Meno facce a parita' di piani: la roccia resta spaccata, non colata. Rende punti, facce e normali."""
    me = bpy.data.meshes.new('rupe'); me.from_pydata([tuple(p) for p in P], [], [tuple(int(q) for q in f) for f in F]); ob = bpy.data.objects.new('rupe', me); sc.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1., want/len(F)); dg = bpy.context.evaluated_depsgraph_get(); q = ob.evaluated_get(dg).to_mesh(); q.calc_loop_triangles()
    P = _rnp.array([tuple(v.co) for v in q.vertices]); F = _rnp.array([tuple(t.vertices) for t in q.loop_triangles]); n = _rnp.array([tuple(v.normal) for v in q.vertices]); bpy.data.objects.remove(ob); return P, F, n


def _rupe_rock(mb, step, want):
    P, F, n = _rupe_march(step); mid = P[F].mean(1); F = F[~_rupe_buried(mid, n[F].mean(1))]; used, inv = _rnp.unique(F, return_inverse=True); P, F, n = _rupe_lighter(P[used], inv.reshape(-1, 3), want); x, y, z = P.T; _, tone, crack = _rupe_field(P)
    up = n[:, 1]; wob = .11*_rupe_noise(P, 1.3, 7)+.05*_rupe_noise(P, 3.3, 8); snow = RUPE.ss(.46, .64, up+wob); grass = RUPE.ss(.12, .34, up+wob)*(1-RUPE.ss(.52, .70, up+wob))*RUPE.ss(13.5, 17, y)*RUPE.ss(-.35, .25, _rupe_noise(P, .55, 11))
    lid = RUPE.top(x, z); edge = RUPE.ss(2.6, .8, lid-y)                                                  # ciglio: neve a tetto e, appena sotto, zolla d'erba secca
    snow *= _rnp.maximum(edge, RUPE.ss(.56, .72, up+wob)); grass = _rnp.maximum(grass*edge, RUPE.ss(.2, .5, 1-_rnp.abs(lid-y-1.15-.8*_rupe_noise(P, .7, 21)))*RUPE.ss(14, 17, y)*(1-snow)*RUPE.ss(-.6, .1, _rupe_noise(P, .5, 13)))
    H = lambda h_: _rnp.array(hx(h_)); lightness = (.56+.80*tone+.16*_rupe_noise(P, 1.9, 5))*(1-.70*crack)*(.74+.26*RUPE.ss(11, 21, y))*(1-.28*RUPE.ss(.35, .8, -n[:, 0]))
    c = _rupe_mix(H(_rupe_BROWN), H(_rupe_PALE), (tone*RUPE.ss(.35, 1, tone))[:, None])*lightness[:, None]; c = _rupe_mix(c, H(_rupe_DARK), (.62*crack)[:, None])
    far = _rnp.maximum(RUPE.ss(33, 37, x)*.7, RUPE.ss(.5, -3, x)*RUPE.ss(-13, -17, z)*.7)[:, None]; c = _rupe_mix(c, H('#6A7088')*lightness[:, None], far)                                  # a est la roccia torna ardesia, come la rupe vicina
    c = _rupe_mix(c, H(_rupe_GRASS)*(.62+.5*tone)[:, None], (.84*grass)[:, None])
    lit = snow[F].mean(1) > .5; q = P[F]; fn = _rnp.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); fn /= _rnp.maximum(1e-9, _rnp.linalg.norm(fn, axis=1, keepdims=True)); lit = (lit | (fn[:, 1] > .80)) & (fn[:, 1] > .36)
    V = [_rupe_p(p[0], p[2], p[1]) for p in P]; o = getattr(mb, 't', None); mb.t = None; tw = lambda v: uv(PLASTER, tri_wave(v.x*.31), tri_wave(v.y*.31)); W = F[lit]; used, inv = _rnp.unique(W, return_inverse=True)
    sn = H(_rupe_SNOW)*(.86+.16*_rnp.clip(up, 0, 1)+.07*_rupe_noise(P, 1.1, 3))[:, None]*_rupe_mix(_rnp.array([.80, .90, 1.04]), _rnp.ones(3), RUPE.ss(.45, .95, up)[:, None])                      # neve: azzurrina dove la falda gira all'ombra
    mb.add([V[i] for i in used], [tuple(int(q) for q in f) for f in inv.reshape(-1, 3)], [tw(V[i]) for i in used], [tuple(float(q) for q in sn[i]) for i in used], M_SNOW, smooth=True)
    T_, K_ = [], []                                                                                # roccia: ogni faccia e' un piano spaccato col suo tono, spigoli netti
    for f, m in zip(F[~lit], fn[~lit]):
        g = .74+.30*m[1]+.17*m[0]+.24*((int(f[0])*37+int(f[2])*11) % 17)/16; mean = c[f].mean(0)
        for i in f: T_.append(V[i]); K_.append(tuple(float(min(1.3, e*g)) for e in mean*.72+c[i]*.28))
    mb.add(T_, [(i, i+1, i+2) for i in range(0, len(T_), 3)], [tw(v) for v in T_], K_, M_BLUFF, smooth=False)
    mb.t = o; return P, n, grass


def _rupe_lane(s_, off):
    """Punto della scala a s_ metri dal piede, spostato di off a destra di chi sale; e la direzione."""
    for a, b in zip(RUPE.STAIRS, RUPE.STAIRS[1:]):
        l = math.hypot(b[0]-a[0], b[1]-a[1])
        if s_ <= l or b is RUPE.STAIRS[-1]: break
        s_ -= l
    t = s_/l; dx, dz = (b[0]-a[0])/l, (b[1]-a[1])/l; return _rupe_p(lerp(a[0], b[0], t)-dz*off, lerp(a[1], b[1], t)+dx*off, lerp(a[2], b[2], t)), math.degrees(math.atan2(-dz, dx))


_rupe_LEN = [0.]
for _a, _b in zip(RUPE.STAIRS, RUPE.STAIRS[1:]): _rupe_LEN.append(_rupe_LEN[-1]+math.hypot(_b[0]-_a[0], _b[1]-_a[1]))


def _rupe_steps(mb, R):
    """Gradoni di pietra consumati, larghi 2,7 m, con la neve negli angoli; lastre larghe sul pianerottolo."""
    rise = L3(.20, .40, .80)
    for (a, b), (za, zb) in zip(((_rupe_LEN[0], _rupe_LEN[1]), (_rupe_LEN[2], _rupe_LEN[3])), ((RUPE.STAIRS[0][2], RUPE.LANDING), (RUPE.LANDING, RUPE.CREST))):
        n = round((zb-za)/rise); d = (b-a)/n
        for i in range(n):
            p, rz = _rupe_lane(a+i*d, 0); z = za+(zb-za)*(i+1)/n-RUPE.GROUND; w = RUPE.WIDE; cuts = [-w, R.uniform(-.4, .4), w] if C.lod == 0 and i % 3 else [-w, w]
            with put(mb, p.x, p.y, 0, rz-90):
                for x0, x1 in zip(cuts, cuts[1:]):
                    with tint(mb, R.choice(('#9A8C80', '#8A7C72', '#A89C90', '#7C7270'))): cut_box(mb, x0-R.uniform(0, .10)*(x0 == -w)+.012, x1+R.uniform(0, .10)*(x1 == w)-.012, -R.uniform(0, .05), d+.09, z+R.uniform(-.012, .012), rise+.22, R.uniform(.92, 1.18), .03)
                if C.lod < 2: [_faro_lite(snow_heap, mb, R, sg*(w-R.uniform(.05, .30)), d*.62, R.uniform(.30, .72), d*.66, R.uniform(.07, .13), 0, z-.015) for sg in (-1, 1) if R.random() < L3(.92, .7, 0)]
    for i in range(L3(14, 7, 0)): q, rz = _rupe_lane(R.uniform(_rupe_LEN[1]+.2, _rupe_LEN[2]-.1), R.uniform(-1.2, 1.2)); bcn_slab(mb, R, q-Vector((0, 0, .02)), R.uniform(.6, 1.1), R.uniform(.5, .8), .12, rz+R.uniform(-15, 15))


def _rupe_banks(mb, R):
    """Neve addossata ai montanti lungo tutta la scala: una falda per lato, bassa sui gradini, alta contro i pali."""
    for sd, sg in ((3., -1), (8., 1)):
        for a, b in ((0., _rupe_LEN[1]-.05), (_rupe_LEN[2]+.05, _rupe_LEN[3])):
            n = max(4, round((b-a)/L3(.42, 1.1, 3.))); V, K = [], []
            for i in range(n+1):
                s_ = lerp(a, b, i/n); h = .10+.26*max(0, .5+n3((s_*.55, sd, 1), 1.))+.10*n3((s_*1.7, sd, 4), 1.); w = RUPE.WIDE-.26-.34*max(0, n3((s_*.8, sd, 9), 1.)+.35)
                for off, z, c_ in ((w, -.06, .90), (lerp(w, RUPE.WIDE+.14, .55), .06+h*.75, 1.), (RUPE.WIDE+.16, .08+h, 1.04), (RUPE.WIDE+.55, h*.35-.05, .92), (RUPE.WIDE+.85, -.55, .80)): V.append(_rupe_lane(s_, sg*off)[0]+Vector((0, 0, lerp(-.40, z, min(1, (s_-a)/.7+.0, (b-s_)/.7))))); K.append((c_*.97, c_*1.0, c_*1.05))
            F = [(i*5+j, i*5+j+1, i*5+j+6, i*5+j+5) for i in range(n) for j in range(4)]
            with tint(mb, FSNOW): mb.add(V, F if sg > 0 else [f[::-1] for f in F], [uv(PLASTER, tri_wave(v.x*.31), tri_wave(v.y*.31)) for v in V], K, M_SNOW, smooth=True)


def _rupe_block(mb, R, p, r, h, rz=0, snow=True, tilt=.12):
    """Masso spaccato: blocco squadrato a piani netti, con la neve in cima."""
    import bmesh
    bm = bmesh.new(); M = Matrix.Translation(p) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(R.uniform(-tilt, tilt), 4, 'X') @ Matrix.Rotation(R.uniform(-tilt, tilt), 4, 'Y')
    for zz, k in ((-.3, 1.05), (.45, 1.), (1., .74)):
        for i in range(L3(6, 5, 4)): a = 2*math.pi*(i+R.uniform(-.28, .28))/L3(6, 5, 4)+zz*.5; e = R.uniform(.82, 1.12)*k; bm.verts.new(M @ Vector((math.cos(a)*r*e*1.15, math.sin(a)*r*e*.9, h*(zz+(R.uniform(-.14, .12) if zz > 0 else 0)))))
    out = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in out['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS'); bm.normal_update(); o = getattr(mb, 't', None); mb.t = None; k_ = R.uniform(.62, .92)
    for f in bm.faces:
        P_ = [v.co.copy() for v in f.verts]; white = snow and f.normal.z > .62; g = k_*(.74+.30*f.normal.z+.18*f.normal.x+R.uniform(-.08, .12)); c_ = hx(FSNOW) if white else [q*g for q in hx(_rupe_BROWN)]
        mb.add(P_, [tuple(range(len(P_)))], [uv(PLASTER, tri_wave(v.x*.31+v.z*.2), tri_wave(v.y*.31+v.z*.3)) for v in P_], [tuple(min(1.2, q*(1. if white else .72+.28*min(1, max(0, v.z/h)))) for q in c_) for v in P_], M_SNOW if white else M_BLUFF, smooth=False)
    bm.free(); mb.t = o


def _rupe_rails(mb, R):
    """Parapetto: pali di legno grezzo legati e corda che fa pancia, tutto il lato del vuoto e, a tratti, il lato della roccia."""
    L = _rupe_LEN[-1]
    for off, spans in ((-RUPE.WIDE-.14, ((.2, _rupe_LEN[1]-.1), (_rupe_LEN[2]+.5, L-.2))), (RUPE.WIDE+.14, ((.2, 7.6), (_rupe_LEN[2]+3.4, _rupe_LEN[2]+7.6)))):
        for a, b in spans:
            k = max(2, round((b-a)/1.95)); tops = []
            for i in range(k+1):
                q, _ = _rupe_lane(lerp(a, b, i/k), off); h = R.uniform(1.12, 1.34); up = q+Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), h))
                with tint(mb, R.choice(('#8A5E38', '#7A5030', '#96683E'))): log(mb, R, q-Vector((0, 0, .9)), up, .125, .105, wob=.12, seg=L3(2, 1, 1))
                _faro_lite(fl_lash, mb, up-Vector((0, 0, .24)), (0, 0, 1), .125, 5, .026, FC_HEMP); tops.append(up-Vector((0, 0, .22)))
                if C.lod < 2: _faro_lite(snow_heap, mb, R, up.x, up.y, .14, .14, .09, 0, up.z-.01); f_ = q; _faro_lite(snow_heap, mb, R, f_.x, f_.y, .30, .26, .20, 0, f_.z-.02)
            for p, q in zip(tops, tops[1:]):
                _faro_lite(cord, mb, sag(p, q, .20), L3(.036, .042, .06), ROPE_T)
                if C.lod < 2: _faro_lite(cord, mb, sag(p-Vector((0, 0, .46)), q-Vector((0, 0, .46)), .14), .026, ROPE_T)


def _rupe_ice(mb, R):
    """La grotta: cinque quinte di ghiaccio una dietro l'altra, spesse e dentate, con vuoti scuri fra loro. Orlo pallido incastrato nella roccia,
    turchese luminoso a mezza via, blu profondo in fondo; dal pavimento sale il bagliore. In fondo, cristalli accesi."""
    X, Y0, D = RUPE.CAVE[0], RUPE.CAVE[1], RUPE.CAVE_DEEP; g = random.Random(5); o = getattr(mb, 't', None); mb.t = None; e_ = 2/2.2
    RAMP = ((0., '#A9DDEB'), (.10, '#7CD0E8'), (.24, '#38BCDF'), (.42, '#169CCB'), (.62, '#0B6CA6'), (.82, '#074379'), (1., '#052A58')); GLOW, DARK = hx('#5FE6F6'), hx('#04234C')
    mix = lambda a, b, t: tuple(p+(q-p)*t for p, q in zip(a, b))
    def ramp(d):
        d = min(1, max(0, d))
        for (a, p), (b, q) in zip(RAMP, RAMP[1:]):
            if d <= b: return mix(hx(p), hx(q), (d-a)/(b-a))
    def arch(u, d, out=0., hang=0.):
        """Punto della volta: u da sinistra a destra, d metri dentro la bocca, out verso la roccia, hang verso il basso."""
        a = math.pi*min(1, max(0, u)); k = 1-.40*max(0, d/D)**1.35; co, si = math.cos(a), math.sin(a); return _rupe_p(X-math.copysign(abs(co)**e_, co)*(RUPE.CAVE_WIDE*k+out), Y0-d, RUPE.GROUND-.2+si**e_*(RUPE.CAVE_HIGH*k+out)-hang*si**1.5)
    def tri(p, c, k=1.):
        """Faccia piana: il chiaroscuro sta nel colore, perche' il ghiaccio nel gioco schiarisce le ombre."""
        n = (p[1]-p[0]).cross(p[2]-p[0]); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); s_ = k*(.80+.20*n.z-.22*n.x-.10*n.y+.26*g.random()); mb.add(p, [tuple(range(len(p)))], [uv(PLASTER, .3, .3)]*len(p), [tuple(min(1.25, q*s_) for q in c_) for c_ in c], M_ICE, smooth=False)
    def strip(rows):
        """Pelle sfaccettata fra file di (punto, colore)."""
        for j, (A, B) in enumerate(zip(rows, rows[1:])):
            for i in range(len(A)-1):
                q = (A[i], B[i], B[i+1], A[i+1])
                for t in ((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3)): tri([q[k][0] for k in t], [q[k][1] for k in t])
    def prism(p, way, h, r, root, tip, n=None, flat=1., q=None):
        """Cristallo a facce piane da p lungo way: radice scura, punta accesa, punta scheggiata a sbieco."""
        n = n or L3(g.choice((5, 6)), 5, 4); way = Vector(way).normalized(); M = Vector((0, 0, 1)).rotation_difference(way).to_matrix(); a0 = g.uniform(0, 6.28); A = [a0+2*math.pi*(i+g.uniform(-.24, .24))/n for i in range(n)]; q = q or g.uniform(.50, .74); p = Vector(p)
        ring = lambda z, k, j=0.: [p+M @ Vector((math.cos(a)*r*k, math.sin(a)*r*k*flat, h*(z+g.uniform(-j, j)))) for a in A]; B, C_ = ring(0, .92), ring(q, .84, .09); t = p+M @ Vector((g.uniform(-.35, .35)*r, g.uniform(-.35, .35)*r*flat, h)); m = mix(root, tip, .62)
        if C.lod < 2 and (way.z < .8 or p.z > .5): tri(B[::-1], [root]*n)                              # radice chiusa dove si puo' vedere
        for i in range(n): k = (i+1) % n; tri([B[i], B[k], C_[k], C_[i]], [root, root, m, m]); tri([C_[i], C_[k], t], [m, m, tip])
    # ---- orlo: colletto largo che si aggrappa alla roccia, a punte disuguali
    nu = L3(46, 26, 12); U = [min(1, max(0, (i+(g.uniform(-.30, .30) if 0 < i < nu else 0))/nu)) for i in range(nu+1)]; Rn = [i*.5 for i in range(80)]
    def front(p):
        """Dove comincia la roccia davanti a questo punto (z del livello)."""
        zz = _rnp.arange(.6, -8., -.12); Q = _rnp.stack([_rnp.full(len(zz), p.x+RUPE.ORIGIN[0]), _rnp.full(len(zz), p.z+RUPE.GROUND), zz], 1); f = _rupe_field(Q)[0]; k = _rnp.nonzero(f > 0)[0]; return float(zz[k[0]]) if len(k) else Y0-.6
    rows = [[], [], [], [], []]; ZM = []
    for i, u in enumerate(U):
        top_ = math.sin(math.pi*u); horn = g.choice((.0, .15, .3, .5, .9)) if i % 2 else 0; bite = float(_rupe_bite(u)); wide_ = lerp(1.0+.8*abs(n3((u*9, 2, 1), 1.))+horn*(.7+1.1*top_)+1.3*max(0, 1-abs(u-.61)/.07)+.7*max(0, 1-abs(u-.24)/.05), .30, bite)
        w = arch(u, 0, wide_); zf = max(front(w), Y0-2.2); m = arch(u, 0, min(.52+.25*g.random(), wide_*.55)); zm = max(zf, front(arch(u, 0, 1.0)))+lerp(g.uniform(.35, .75), -.25, bite); inn = arch(u, 0, -.10-.25*g.random(), .25*g.random())
        ZM.append((u, max(0., Y0+.35-zm))); at = lambda p, z: Vector((p.x, -(z-RUPE.ORIGIN[2]), p.z)); pale = ramp(g.uniform(0, .08))
        rows[0].append((at(w, zf-.45), mix(pale, DARK, .45))); rows[1].append((at(arch(u, 0, wide_*.93), zf+.10+.12*g.random()), pale)); rows[2].append((at(m, zm), mix(pale, (1, 1, 1), .10))); rows[3].append((at(inn, zm-.85-.3*g.random()), ramp(.13))); rows[4].append((arch(u, 1.5+ZM[-1][1], .55), ramp(.5)))
    strip(rows)
    # ---- lastre lunghe sdraiate sull'orlo, come scaglie sovrapposte, e punte che entrano nella roccia a gruppi disuguali
    along = lambda u: (arch(min(1, u+.02), 0)-arch(max(0, u-.02), 0)).normalized()
    for i in range(L3(26, 18, 8)):
        u = (i+g.random())/L3(26, 18, 8); u = .03+.94*u; b_ = float(_rupe_bite(u)); p = arch(u, 0, g.uniform(.15, .75)-.5*b_); p.y = -(max(front(arch(u, 0, 1.0)), Y0-1.6)+g.uniform(.05, .35)-RUPE.ORIGIN[2]); wn = Vector((p.x, 0, p.z-3.4)).normalized(); sg = g.choice((-1, 1)) if .3 < u < .7 else (1 if u < .5 else -1)
        way = along(u)*sg*g.uniform(.5, 1.2)-wn*g.uniform(.10, .45)+Vector((0, g.uniform(.05, .45), 0)); c = ramp(g.uniform(0, .13)); prism(p-way.normalized()*.5, way, g.uniform(2.4, 4.3), g.uniform(.60, 1.02)*L3(1, 1.1, 1.5), mix(c, DARK, .16), mix(c, (1, 1, 1), .16), flat=.42, q=g.uniform(.45, .65))
    for u, h, r in ((.055, 1.5, .5), (.10, 2.1, .55), (.20, 1.8, .5), (.235, 2.7, .72), (.27, 1.5, .45), (.345, 1.2, .4), (.45, 1.3, .45), (.575, 2.0, .6), (.61, 3.1, .95), (.645, 2.2, .6), (.69, 1.2, .45), (.79, 2.3, .65), (.82, 1.4, .45), (.93, 1.9, .55))[::L3(1, 1, 2)]:
        p = arch(u, 0, .35); wn = Vector((p.x, 0, p.z-3.2)).normalized(); e = _rupe_p(0, 0, 0); q = p+wn*h*.8; z0, z1 = front(arch(u, 0, 1.0)), max(front(q), Y0-2.2); p.y, q.y = -(z0+.12-RUPE.ORIGIN[2]), -(z1+.10-RUPE.ORIGIN[2]); prism(p, q-p+along(u)*g.uniform(-.5, .5), h+.3, r*L3(1, 1.05, 1.3), ramp(.10), ramp(0), flat=.6, q=g.uniform(.35, .55))
    # ---- quinte: faccia, dente, spessore, rientro buio
    Q = ((.55, 1.35, .75, 1.15, .14, 38, 24, 11), (2.9, .75, .55, 1.35, .25, 34, 20, 9), (5.3, 1.25, .75, 1.10, .40, 30, 18, 8), (8.0, .65, .60, 1.05, .62, 26, 14, 7), (10.6, 1.0, .55, .80, .82, 20, 12, 5)); lips = []
    for w_, (d0, th, lip, drop, tone, *nn) in enumerate(Q):
        n = nn[C.lod]; U = [min(1, max(0, (i+(g.uniform(-.33, .33) if 0 < i < n else 0))/n)) for i in range(n+1)]; end = Q[w_+1][0] if w_ < 4 else D-.1; r_ = [[] for _ in range(6)]; L_ = []
        for i, u in enumerate(U):
            si = math.sin(math.pi*u); d0 = Q[w_][0]+(float(_rnp.interp(u, *zip(*ZM))) if w_ == 0 else 0); low = max(0, 1-si*1.5); tooth = (1. if i % 2 else .25)*g.uniform(.55, 1.15); inn = lip*(.55+.55*g.random())*(.55+.45*si); hang = drop*tooth*si; c = ramp(tone); edge = mix(ramp(tone-.10), GLOW, .22+.30*low); jd = g.uniform(-.28, .28)
            r_[0].append((arch(u, d0-.45, .62), mix(ramp(tone+.2), DARK, .7))); r_[1].append((arch(u, d0+jd*.5, .22+.2*g.random()), mix(c, DARK, .25))); r_[2].append((arch(u, d0+.12+jd, -inn*.62, hang*.45), c)); r_[3].append((arch(u, d0+.42+jd, -inn, hang), edge))
            r_[4].append((arch(u, d0+th+jd, -inn*.75, hang*.55), mix(c, GLOW, .12+.25*low))); r_[5].append((arch(u, d0+th+.25, .60), mix(ramp(tone+.25), DARK, .75))); L_.append((u, d0+.5+jd, inn, hang, c, edge))
        strip(r_); back_ = []                                                                                    # poi la parete rientrata, buia
        for d in (Q[w_][0]+th+.2, end+.15): back_.append([(arch(i/L3(20, 12, 6), d, .66-.45*g.random()), mix(ramp(tone+.3), DARK, .72)) for i in range(L3(20, 12, 6)+1)])
        strip(back_); lips.append(L_)
    # ---- fondo: parete a pieghe, chiara in basso
    n = L3(18, 12, 6); K = [[(arch(i/n, D-.2+(.3-.8*g.random() if j else 0), 1.0-k-(.4 if j else 0)), None) for i in range(n+1)] for j, k in enumerate((0, 1.2, 2.5, 3.8))]; c0 = _rupe_p(X, Y0-D+.2, RUPE.GROUND-.2); tone = lambda p: mix(ramp(1), hx('#33C2E2'), max(0, 1-p.z/6.5)**.8*.92)
    K = [[(p, tone(p)) for p, _ in r] for r in K]; strip(K)
    for a, b in zip(K[-1], K[-1][1:]): tri([a[0], c0, b[0]], [a[1], hx('#6FE6F6'), b[1]])
    # ---- stalattiti: grosse dalle prime quinte, sottili in fondo
    for w_, L_ in enumerate(lips):
        up = [q for q in L_ if .16 < q[0] < .84]; many = (13, 12, 11, 8, 6)[w_]; many = L3(many, round(many*.62), max(2, many//4)); g.shuffle(up)
        for q in range(many):
            u, d, inn, hang, c, edge = up[q % len(up)]; si = math.sin(math.pi*u); big = q < many*.4; h = (g.uniform(1.5, 2.7) if big else g.uniform(.6, 1.3))*(1-.09*w_)*(.45+.55*si); p = arch(u, d+g.uniform(0, .5), -inn*.55, hang*.35)
            prism(p+Vector((0, 0, .35)), (g.uniform(-.10, .10)+.28*math.cos(math.pi*u), g.uniform(-.12, .06), -1), h+.35, (g.uniform(.30, .52) if big else g.uniform(.13, .24))*L3(1, 1.1, 1.5), mix(c, DARK, .22), mix(edge, (1, 1, 1), .10), q=.34)
    # ---- prismi ai fianchi di ogni quinta: salgono dall'acqua appoggiati alla parete
    for w_, (d0, th, *_x) in enumerate(Q):
        tone = _x[2]
        for sg in (-1, 1):
            for i in range(L3((5, 5, 5, 4, 4)[w_], 3, 1)):
                half = RUPE.CAVE_WIDE*(1-.40*(d0/D)**1.35); x = X+sg*(half-.15-i*.42-g.uniform(0, .25)); h = ((4.4, 4.3, 3.9, 3.3, 2.7)[w_]-i*.78)*g.uniform(.62, 1.15); c = ramp(tone+.05); prism(_rupe_p(x, Y0-d0-g.uniform(-.2, th+.3), RUPE.GROUND-.25), (-sg*g.uniform(.02, .24), g.uniform(-.14, .06), 1), max(.7, h), max(.20, .66-.10*i)*g.uniform(.8, 1.2)*L3(1, 1.05, 1.5), mix(c, GLOW, .30), mix(ramp(tone-.16), GLOW, .30))
    # ---- il cuore acceso: cristalli chiari in fondo
    for i in range(L3(26, 16, 5)):
        d = g.uniform(8.6, 12.9); half = RUPE.CAVE_WIDE*(1-.40*(d/D)**1.35)-.9; x = g.uniform(-1, 1)*half; far = (d-8.6)/4.3
        if abs(x) < 1.3 and d < 10.5: continue
        prism(_rupe_p(X+x, Y0-d, RUPE.GROUND-.2), (g.uniform(-.2, .2), g.uniform(-.15, .1), 1), g.choice((.8, 1.1, 1.5, 2.2))+1.5*far*g.random(), g.uniform(.24, .62)*L3(1, 1.1, 1.6), hx('#5FE4F6'), mix(hx('#2CB6DE'), hx('#B4F8FF'), g.random()))
    # ---- i grandi cristalli ai lati della bocca e la frana di blocchi a destra
    P1, P2, P3 = hx('#4FBFE0'), hx('#BFE9F2'), hx('#86D6EA')
    for x, z, h, r, lx in ((33.6, .6, 5.4, 1.45, .06), (35.0, 2.0, 3.5, 1.0, .20), (32.4, 2.6, 2.3, .85, -.16), (31.7, -.6, 3.4, .95, -.14), (34.4, 3.7, 1.6, .7, .25), (33.0, -2.2, 4.6, 1.1, -.20), (15.0, -.6, 4.7, 1.6, -.10), (16.5, -.9, 3.2, 1.0, .10), (13.6, .5, 2.2, .85, -.22), (17.3, .3, 1.6, .65, .20), (12.6, -.5, 1.4, .6, -.2), (15.0, -2.4, 5.6, 1.1, .14)):
        prism(_rupe_p(x, z, RUPE.GROUND-.25), (lx, g.uniform(-.10, .05), 1), h+.25, r, P1, P2, q=g.uniform(.42, .58), flat=.86)
    def chunk(x, z, r):
        """Blocco di ghiaccio spezzato, posato di sbieco."""
        a = g.uniform(0, 6.28); ti = g.uniform(.5, 1.25); prism(_rupe_p(x, z, RUPE.GROUND+r*.18)-Vector((math.cos(a), math.sin(a), 0))*r*.8, (math.cos(a)*ti, math.sin(a)*ti, .55), r*1.9, r*.72, P3 if g.random() < .5 else P1, P2, q=.62, n=L3(5, 4, 4), flat=.85)
    L_ = ((30.6, 2.0, .95), (31.4, 3.6, 1.0), (32.8, 4.6, .8), (30.0, 3.6, .6), (31.0, 5.2, .7), (33.6, 5.4, .55), (29.4, 4.9, .5), (32.2, 6.1, .45), (30.2, .6, .7), (34.9, 4.9, .6), (28.8, 2.9, .4), (35.9, 3.2, .7), (30.4, 6.3, .35), (17.6, 1.6, .55), (16.2, 1.5, .75), (14.7, 2.2, .6), (18.4, .4, .4), (17.0, 2.7, .4), (15.7, 3.1, .35), (13.3, 1.9, .45))
    for x, z, r in L_[:len(L_) if C.lod < 2 else 6]: chunk(x, z, r)
    for i in range(L3(34, 12, 0)):                                                                    # scaglie minute lungo la riva
        a = g.choice((g.uniform(-.35, .95), g.uniform(2.35, 3.4))); chunk(24+9.3*math.cos(a)*g.uniform(.90, 1.08), .8+5.2*math.sin(a)*g.uniform(.88, 1.08), g.uniform(.14, .30))
    # ---- acqua: stretta fra i cristalli, poi si apre a ventaglio; accesa in fondo, pallida e gelata a riva
    n, m = L3(56, 34, 14), L3(16, 9, 4); V_, K = [], []
    def shore(a): k = 1+.055*math.sin(a*5+1)+.035*math.sin(a*11)+.02*math.sin(a*23); return 9.4*math.cos(a)*k, .7+5.4*math.sin(a)*k
    for j in range(m+1):
        for i in range(n+1):
            a = 2*math.pi*i/n; t = j/m; x, z = shore(a)
            if z <= .7:                                                                                   # dietro la riva: il pavimento segue la grotta
                zz = .7+(z-.7)*3.75; d = max(0, Y0-zz); zz = max(zz, -4-D-.45); x = math.cos(a)*(9.4+1.0*min(1, d/3))*(1-.40*min(1, d/D)**1.35)*(1-.10*math.exp(-((zz+3)/1.6)**2)); z = zz
            x, z = x*t, lerp(-3.2, z, t); far = min(1, max(0, (Y0-z)/D)); out = min(1, max(0, (z+3)/9)); fan = math.atan2(x, z+9.5); w = n3((fan*9, (z+9)*.35, 3), 1.)+.6*n3((x*1.2, z*2.6, 8), 1.); c_ = mix(mix(hx('#22AEDA'), hx('#8FDCEF'), out**1.2), hx('#0E7FB4'), far**.8*.8); rim_ = max(0, (t-.86)/.14)*out
            V_.append(_rupe_p(24+x, z, RUPE.GROUND+.05)); K.append(tuple(min(1.2, q*(1+.26*w+(.38 if w > .5 else 0))) for q in mix(c_, hx('#D6EFF6'), rim_*.85)))
    mb.add(V_, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1)[::-1] for j in range(m) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V_), K, 2, smooth=True); mb.t = o


def floe_rupe_spur(R):
    """Lo sperone della grotta: 44 x 26 m, alto 19. Origine alla bocca della grotta, a terra."""
    mb = MB(); T_ = lambda k: print('ROCCIA', C.lod, k, sum(len(f)-2 for f in mb.f)); P, N_, grass = _rupe_rock(mb, L3(.29, .42, .8), L3(38000, 9900, 2950)); T_('roccia'); _rupe_steps(mb, R); _rupe_banks(mb, R); T_('gradini'); _rupe_rails(mb, R); T_('parapetto'); _rupe_ice(mb, R); T_('ghiaccio')
    rim = [i for i in range(len(P)) if grass[i] > .45]
    for _ in range(L3(60, 40, 0)):                                                                   # erba secca lungo i cigli
        i = R.choice(rim); q = _rupe_p(P[i][0], P[i][2], P[i][1]); s_ = R.uniform(.5, 1.15)
        for _ in range(L3(8, 4, 0)): blade(mb, R, (q.x+R.gauss(0, .16), q.y+R.gauss(0, .14), q.z-.05), s_*R.uniform(.6, 1.1), L3(.045, .11, .1), R.uniform(.3, 1.2), R.uniform(0, 6.28), 1, 1.05)
    edge = [i for i in range(len(P)) if .25 < RUPE.CREST+3-P[i][1] and -.35 < N_[i][1] < .62 and N_[i][2] > .3 and P[i][2] > -14 and P[i][1] > 14.5 and -.4 < float(RUPE.top(P[i][0], P[i][2]-2.2))-P[i][1] < 1.9 and abs(float(RUPE.stair(P[i][0], P[i][2])[1])) > 2.2 and float(RUPE.cave(P[i][0], P[i][1], P[i][2])) > 2.8]
    for i in ([R.choice(edge) for _ in range(L3(105, 60, 0))] if edge else []):                        # ciuffi che ricadono dal ciglio e dalle cenge
        q = _rupe_p(P[i][0], P[i][2], P[i][1]); m = N_[i]; s_ = R.uniform(.55, 1.2)
        with put(mb, q.x, q.y, q.z, math.degrees(math.atan2(-m[2], m[0]))+90, R.uniform(38, 74)):
            for _ in range(L3(9, 4, 0)): blade(mb, R, (R.gauss(0, .24), 0, -.06), s_*R.uniform(.6, 1.15), L3(.055, .13, .1), R.uniform(.5, 1.3), -math.pi/2+R.uniform(-.5, .5), 1, 1.05)
    for x, z, r, h in ((-5.9, -7.2, .9, 1.0), (-4.7, -9.2, .6, .7), (-3.3, -11.8, 1.1, 1.2), (1.6, -3.6, .75, .9), (3.6, -3.9, 1.0, 1.4), (5.2, -3.1, .5, .5), (7.4, -3.5, 1.25, 1.9), (9.3, -2.7, .7, .8), (11.0, -2.4, 1.35, 2.2), (12.7, -1.5, .75, .9), (35.6, -2.2, 1.4, 2.5), (37.4, -1.6, .9, 1.1), (37.9, -4.2, 1.2, 1.7), (36.6, -.4, .55, .6)):   # grossi blocchi caduti al piede, mezzi dentro la parete
        q = _rupe_p(x, z, RUPE.GROUND); _rupe_block(mb, R, q, r, h, R.uniform(0, 180))
        if C.lod < 2: _faro_lite(snow_heap, mb, R, q.x+R.uniform(-.3, .3), q.y-r*.75, r*1.3, r*.75, h*.30, R.uniform(-12, 12), -.05)
    for x, z, rx, ry, h in ((2.6, -2.9, 2.0, .8, .45), (6.6, -2.7, 2.2, .9, .6), (10.2, -1.9, 2.0, .8, .55), (36.2, -1.0, 1.9, 1.0, .6), (-4.6, -6.6, .8, 1.8, .6), (-3.0, -13.0, .9, 2.2, .7)): q = _rupe_p(x, z, RUPE.GROUND); snow_heap(mb, R, q.x, q.y, rx, ry, h, 0, -.05)     # neve spinta dal vento contro il piede
    T_('erba e massi')
    # ---- collisione: la roccia liscia, la scala come rampa piena, i parapetti
    P, F, n = _rupe_march(.9, False); mid = P[F].mean(1); F = F[(mid[:, 1] > 11.0) & ~((RUPE.outside(mid[:, 0], mid[:, 2], RUPE.RIM) < -1.2) & (mid[:, 1] < RUPE.LANDING+.1))]; used, inv = _rnp.unique(F, return_inverse=True); P, F, _ = _rupe_lighter(P[used], inv.reshape(-1, 3), 3200)
    low = _rnp.abs(RUPE.stair(P[:, 0], P[:, 2])[1]) < RUPE.WIDE+.9; high = RUPE.stair(P[:, 0], P[:, 2])[0]; P[:, 1] = _rnp.where(low, _rnp.minimum(P[:, 1], high-.22), P[:, 1])
    V = [tuple(_rupe_p(p[0], p[2], p[1])) for p in P]; F = [tuple(int(q) for q in f) for f in F]
    A = RUPE.STAIRS; ext = lambda a, b, k: tuple(q+(q-p)*k/math.hypot(b[0]-a[0], b[1]-a[1]) for p, q in zip(a, b))
    way = [ext(A[1], A[0], .9)]+A[:3]+A[3:]+[(*RUPE.TOP_WALK[1], RUPE.CREST-.02)]; sides = []
    for i, p in enumerate(way):
        a, b = way[max(0, i-1)], way[min(len(way)-1, i+1)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, nz = -(b[1]-a[1])/l, (b[0]-a[0])/l; w = RUPE.WIDE+.12; sides.append([(p[0]+nx*w*s_, p[1]+nz*w*s_, p[2]) for s_ in (-1, 1)])
    quad = lambda a, b, c, d: (V.extend(tuple(_rupe_p(*q)) for q in (a, b, c, d)), F.append(tuple(range(len(V)-4, len(V)))))
    lift = lambda q, h: (q[0], q[1], q[2]+h)
    for (a, b), (c, d) in zip(sides, sides[1:]): quad(a, b, d, c)
    for k, rows in ((0, (0, 1, 3)), (1, (1,))):                                                        # parapetti: dal piede al pianerottolo, dal pianerottolo alla cima
        for i in rows: a, b = sides[i][k], sides[i+1][k]; a = a if i else sides[1][k]; quad(a, b, lift(b, 1.1), lift(a, 1.1)) if a != b else None
    J = RUPE.RIM_JOIN[0]; quad((*A[1][:2], RUPE.LANDING), (*A[2][:2], RUPE.LANDING), (J[0]+1.6, J[1]-1.2, RUPE.LANDING-.06), (J[0]-1.6, J[1]-.2, RUPE.LANDING-.06))
    V, F = _faro_both([Vector(v) for v in V], F); boxes = [('mesh', [tuple(v) for v in V], F)]
    for x, z, h, r in ((33.6, .6, 4.0, 1.1), (15.0, -.6, 3.4, 1.0), (35.0, 2.0, 2.4, .8)): q = _rupe_p(x, z, RUPE.GROUND); boxes.append(((q.x-r*.8, q.y-r*.8, -.2), (q.x+r*.8, q.y+r*.8, h), 'rot', 0))
    return mb, boxes


LATE['floe_rupe_spur'] = no_skirt(floe_rupe_spur)
