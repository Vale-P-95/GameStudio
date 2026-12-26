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


def _rupe_cells(P, side, tall, sd):
    """Colonne di roccia spezzate: celle strette e alte. Rende tre numeri per cella e la distanza dalla fessura (m)."""
    from scipy.spatial import cKDTree
    g = _rnp.random.default_rng(sd); w = _rnp.stack([P[:, 0]+.35*_rupe_noise(P, .9, sd), P[:, 1]*side/tall+.12*P[:, 0], P[:, 2]+.35*_rupe_noise(P, 1.1, sd+3)], 1)
    lo, hi = w.min(0)-side, w.max(0)+side; n = _rnp.ceil((hi-lo)/side).astype(int); G = _rnp.stack(_rnp.meshgrid(*[_rnp.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    S = lo+(G+g.uniform(.08, .92, G.shape))*side; d, i = cKDTree(S).query(w, k=2); K = g.uniform(0, 1, (len(S), 3)); return K[i[:, 0]], d[:, 1]-d[:, 0]


def _rupe_field(P, rough=True, hollow=.85):
    """Roccia piena: positivo dentro."""
    x, y, z = P.T; e = .2; t = RUPE.top(x, z); gx, gz = (RUPE.top(x+e, z)-RUPE.top(x-e, z))/(2*e), (RUPE.top(x, z+e)-RUPE.top(x, z-e))/(2*e)
    s_ = _rnp.sqrt(1+gx**2+gz**2); f = (t-y)/s_; steep = RUPE.ss(.35, .75, 1-1/s_); _, _, _ = 0, 0, 0
    crack = _rnp.zeros(len(P))
    if rough:
        off = _rnp.abs(RUPE.stair(x, z)[1]); free = RUPE.ss(RUPE.WIDE+.25, RUPE.WIDE+1.4, off)
        K, d = _rupe_cells(P, 1.55, 6.2, 5); K2, d2 = _rupe_cells(P, .85, 2.6, 9); crack = _rnp.maximum(1-RUPE.ss(.03, .34, d), .55*(1-RUPE.ss(.02, .18, d2)))
        push = 1.45*(K[:, 0]-.45)+.38*(K2[:, 0]-.5)-.50*(1-RUPE.ss(.03, .34, d))-.16*(1-RUPE.ss(.02, .18, d2))
        lip = _rnp.exp(-((t-y-.5)/.7)**2)                                                             # il ciglio sporge: zolla di neve ed erba sopra la parete
        f = f+free*(steep*(push*(1-.7*lip)+.45*lip)+(1-steep)*(.20*_rupe_noise(P, .75, 2)+.09*_rupe_noise(P, 2.1, 4))); tone = K[:, 1]*.6+K2[:, 1]*.4
        cap = _rnp.maximum.reduce([t]+[RUPE.top(x+1.5*math.cos(a*.7854), z+1.5*math.sin(a*.7854)) for a in range(8)]); f = _rnp.minimum(f, cap+.15+.25*_rupe_noise(P, .9, 6)-y)   # la colonna sporge, non sale oltre il ciglio
    else: tone = _rnp.full(len(P), .5)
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
    snow *= _rnp.maximum(edge, RUPE.ss(.70, .85, up+wob)); grass = _rnp.maximum(grass*edge, RUPE.ss(.2, .5, 1-_rnp.abs(lid-y-1.15-.8*_rupe_noise(P, .7, 21)))*RUPE.ss(14, 17, y)*(1-snow)*RUPE.ss(-.6, .1, _rupe_noise(P, .5, 13)))
    H = lambda h_: _rnp.array(hx(h_)); lightness = (.56+.80*tone+.16*_rupe_noise(P, 1.9, 5))*(1-.62*crack)*(.74+.26*RUPE.ss(11, 21, y))*(1-.28*RUPE.ss(.35, .8, -n[:, 0]))
    c = _rupe_mix(H(_rupe_BROWN), H(_rupe_PALE), (tone*RUPE.ss(.35, 1, tone))[:, None])*lightness[:, None]; c = _rupe_mix(c, H(_rupe_DARK), (.55*crack)[:, None])
    far = _rnp.maximum(RUPE.ss(33, 37, x)*.7, RUPE.ss(.5, -3, x)*RUPE.ss(-13, -17, z)*.7)[:, None]; c = _rupe_mix(c, H('#6A7088')*lightness[:, None], far)                                  # a est la roccia torna ardesia, come la rupe vicina
    c = _rupe_mix(c, H(_rupe_GRASS)*(.75+.4*tone)[:, None], (.70*grass)[:, None]); sn = H(_rupe_SNOW)*(.90+.12*up+.05*_rupe_noise(P, 1.1, 3))[:, None]; c = _rupe_mix(c, sn, snow[:, None])
    used, inv = _rnp.unique(F, return_inverse=True); F = inv.reshape(-1, 3); white = snow[used][F].mean(1) > .5; V = [_rupe_p(P[i][0], P[i][2], P[i][1]) for i in used]; C_ = [tuple(float(q) for q in c[i]) for i in used]
    o = getattr(mb, 't', None); mb.t = None
    tw = lambda v: uv(PLASTER, tri_wave(v.x*.31), tri_wave(v.y*.31)); mb.add(V, [tuple(int(q) for q in f) for f in F[white]], [tw(v) for v in V], C_, 0, smooth=True)
    T_, K_ = [], []                                                                                # roccia: ogni faccia e' un piano spaccato col suo tono
    for f in F[~white]:
        q = [V[i] for i in f]; m = (q[1]-q[0]).cross(q[2]-q[0]); m = m.normalized() if m.length > 1e-9 else Vector((0, 0, 1)); g = .80+.24*m.z+.13*m.x+.22*((int(f[0])*37+int(f[2])*11) % 17)/16
        for i in f: w = float(snow[used[i]]); T_.append(V[i]); K_.append(tuple(min(1.3, e*lerp(g, 1, w)) for e in C_[i]))
    mb.add(T_, [(i, i+1, i+2) for i in range(0, len(T_), 3)], [tw(v) for v in T_], K_, M_BONE, smooth=False)
    mb.t = o; return P[used], n[used], grass[used]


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
                if C.lod < 2: [_faro_lite(snow_heap, mb, R, sg*(w-R.uniform(.05, .35)), d*.6, R.uniform(.28, .5), d*.62, .07, 0, z-.015) for sg in (-1, 1) if R.random() < L3(.55, .7, 0)]
    for i in range(L3(14, 7, 0)): q, rz = _rupe_lane(R.uniform(_rupe_LEN[1]+.2, _rupe_LEN[2]-.1), R.uniform(-1.2, 1.2)); bcn_slab(mb, R, q-Vector((0, 0, .02)), R.uniform(.6, 1.1), R.uniform(.5, .8), .12, rz+R.uniform(-15, 15))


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
    """Bocca e cavita': pareti a scaglie, turchese pallido all'orlo e cobalto in fondo, file di schegge che puntano dentro, cristalli dal pavimento."""
    X, Y0 = RUPE.CAVE[0], RUPE.CAVE[1]; D = RUPE.CAVE_DEEP; g = random.Random(5); o = getattr(mb, 't', None); mb.t = None
    PALE, TURQ, COB, NAVY = hx('#86D8EE'), hx('#14A4D2'), hx('#05528F'), hx('#04204F')
    def shade(d, k=1., low=0.):                                                                      # d 0 orlo, 1 fondo; low = vicino al pavimento la luce torna turchese
        A, B, t = (PALE, TURQ, d/.14) if d < .14 else (TURQ, COB, (d-.14)/.40) if d < .54 else (COB, NAVY, (d-.54)/.46); c = [lerp(a, b, min(1, max(0, t))) for a, b in zip(A, B)]; return tuple(min(1.6, lerp(q, e*1.15, low*.75)*k) for q, e in zip(c, TURQ))
    S_ = [(g.random(), g.uniform(-.08, 1.05), g.uniform(-.55, .55), g.uniform(-2.2, 2.2), g.uniform(-.5, .5), g.uniform(.68, 1.22)) for _ in range(150)]
    def arch(u, d):
        q = min(S_, key=lambda s_: ((s_[0]-u)*3.0)**2+((s_[1]-d)*1.25)**2); a = math.pi*u; dd = max(0, d); k = 1-.40*dd**1.35; bump = (q[2]+q[3]*(u-q[0])+q[4]*(d-q[1]))*(.75 if d > .02 else .5)
        w, t = (RUPE.CAVE_WIDE+.32)*k+bump, (RUPE.CAVE_HIGH+.32)*k+bump; co, si = math.cos(a), math.sin(a); e = 2/2.2; return _rupe_p(X-math.copysign(abs(co)**e, co)*w, Y0+.7-d*(D+.5), RUPE.GROUND-.2+si**e*t), q[5]
    nu, nd = L3(44, 28, 12), L3(20, 12, 5); G = [[arch(i/nu, -.02+1.02*(j/nd)**.9) for i in range(nu+1)] for j in range(nd+1)]; c0 = _rupe_p(X, Y0+.7, RUPE.GROUND+3.5); G[0] = [(p+(p-c0).normalized()*(.25+1.1*abs(n3((p.x*.9, p.z*.9, 4), 1.))), k) for p, k in G[0]]
    for j in range(nd):
        for i in range(nu):
            q = [(j, i), (j+1, i), (j+1, i+1), (j, i+1)]
            for t in ((0, 1, 2), (0, 2, 3)) if (i+j) % 2 else ((0, 1, 3), (1, 2, 3)):
                p = [G[q[k][0]][q[k][1]][0] for k in t]; k_ = G[q[t[0]][0]][q[t[0]][1]][1]; mb.add(p, [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [shade((q[k][0]/nd)**.9, k_, max(0, 1-v.z/4.5)*min(1, q[k][0]/nd*3)) for k, v in zip(t, p)], M_ICE, smooth=False)
    back = G[-1]; c = _rupe_p(X, Y0-D+.1, RUPE.GROUND+2.6)
    mb.add([back[nu][0], c, back[0][0]], [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [shade(1, .9), shade(.75, 1.2, .5), shade(1, .9)], M_ICE, smooth=False)
    for i in range(nu): mb.add([back[i][0], c, back[i+1][0]], [(0, 1, 2)], [uv(PLASTER, .3, .3)]*3, [shade(1, .9), shade(.75, 1.2, .5), shade(1, .9)], M_ICE, smooth=False)
    def spike(p, h, r, d, lean=(0, 0), low=0., rot=None, k=1.):
        """Cristallo coi colori della sua profondita'."""
        n0 = len(mb.c)
        if rot is None: ice_spike(mb, R, p, h, r, lean)
        else:
            q = Vector((0, 0, 1)).rotation_difference(rot.normalized()).to_matrix().to_4x4(); M = mb.M; mb.M = M @ Matrix.Translation(Vector(p)) @ q; ice_spike(mb, R, (0, 0, 0), h, r); mb.M = M
        base = shade(d, k, low); mb.c[n0:] = [tuple(min(1.7, b*(.62+.62*(sum(c_)/3))) for b in base) for c_ in mb.c[n0:]]
    for ring, (d, m, h0, h1, r0, r1) in enumerate(((-.03, 44, 1.6, 4.2, .30, .72), (.09, 30, 1.4, 3.0, .28, .60), (.22, 24, 1.2, 2.5, .25, .52), (.40, 18, 1.0, 2.1, .22, .45), (.60, 12, .8, 1.6, .20, .36))):   # scaglie a balze, come tegole di ghiaccio
        for i in range(L3(m, round(m*.72), m//3)):
            if d > .3 and i in (0, L3(m, round(m*.72), m//3)-1): continue
            u = lerp(.03, .97, (i+R.uniform(.15, .85))/L3(m, round(m*.72), m//3)); p, k = arch(u, d); mid = _rupe_p(X, Y0+.7-d*D, RUPE.GROUND+3.6); w = (mid-p).normalized(); along = Vector((-w.z, 0, w.x))*R.choice((-1, 1)); hang = max(0, math.sin(math.pi*u))
            way = along*R.uniform(.25, 1.1)*(1-.6*hang)+w*R.uniform(.25, .95)+Vector((0, R.uniform(-.25, .55), 0))+Vector((0, 0, -.55*hang)); h = R.uniform(h0, h1)*L3(1, 1.1, 1.4); spike(p-w*.35, h, R.uniform(r0, r1)*L3(1, 1.15, 1.6), max(0, d), 0, max(0, 1-p.z/4)*.6*(d > .05), way, k)
    for i in range(L3(40, 28, 8)):                                                                   # orlo: schegge che si perdono nella roccia
        u = (i+R.random())/L3(40, 28, 8); p, k = arch(u, -.02); w = Vector((p.x, 0, p.z-RUPE.GROUND*0-3.2)).normalized(); side = Vector((-w.z, 0, w.x))*R.uniform(-.9, .9); spike(p+Vector((0, R.uniform(.05, .35), 0)), R.uniform(.8, 2.4), R.uniform(.28, .60), .03, rot=w+side+Vector((0, -.12, 0)), k=k)
    for i in range(L3(34, 20, 6)):                                                                   # stalattiti
        u, d = R.uniform(.22, .78), R.uniform(.05, .85); p, k = arch(u, d); spike(p+Vector((0, 0, .25)), R.uniform(.8, 2.3)*(1-.4*d), R.uniform(.14, .30), d, rot=Vector((R.uniform(-.1, .1), 0, -1)), k=k)
    for i in range(L3(46, 26, 9)):                                                                   # cristalli dal pavimento, chiari: la luce viene da li'
        d = R.uniform(.10, .98); sg = R.choice((-1, 1)); half = RUPE.CAVE_WIDE*(1-.40*d**1.35); x = sg*half*(R.uniform(.62, .98) if d < .72 else R.uniform(0, .95)); h = R.uniform(.8, 3.4)*(1.1 if d > .7 else .8); spike(_rupe_p(X+x, Y0-d*D, RUPE.GROUND-.1), h, R.uniform(.25, .60), d*.55, (-sg*R.uniform(0, .28), R.uniform(-.2, .1)), .85, k=1.25)
    for x, z, h, r, lx in ((33.6, .6, 5.2, 1.25, .10), (35.0, 2.0, 3.3, .85, .22), (32.4, 2.4, 2.1, .70, -.18), (31.6, -.4, 2.9, .8, -.12), (34.2, 3.6, 1.5, .55, .25), (30.6, 1.6, 1.2, .55, -.3), (32.9, 4.2, 1.0, .5, .1), (15.0, -.6, 4.3, 1.15, -.16), (16.6, .2, 2.3, .75, .20), (14.0, .8, 1.9, .7, -.25), (17.6, 1.2, 1.2, .5, .2), (13.0, -.2, 1.3, .5, -.2)):  # i grandi cristalli ai lati della bocca
        spike(_rupe_p(x, z, RUPE.GROUND-.1), h, r, .10, (lx, R.uniform(-.14, .05)), .25, k=1.05)
    for i in range(L3(30, 16, 5)):                                                                    # blocchi rotti a riva
        a = R.choice((R.uniform(-.5, .9), R.uniform(2.3, 3.6))); q = _rupe_p(24+9.4*math.cos(a)*R.uniform(.92, 1.12), .8+5.2*math.sin(a)*R.uniform(.9, 1.1), RUPE.GROUND+.02); s_ = R.uniform(.35, .95); spike(q, s_, s_*R.uniform(.6, .9), .08, (R.uniform(-.7, .7), R.uniform(-.7, .7)), .2)
    # acqua chiara: turchese in fondo, pallida verso la riva, con increspature
    n, m = L3(44, 30, 14), L3(16, 10, 4); V_, K = [], []
    for j in range(m+1):
        for i in range(n+1):
            a = 2*math.pi*i/n; t = j/m; x = 9.3*math.cos(a)*(1+.05*math.sin(a*5+1)+.03*math.sin(a*11)); z = .8+5.3*math.sin(a)*(1+.05*math.sin(a*7)); z = z if z > .8 else .8+(z-.8)*3.4; x = x*(1-.40*max(0, min(1, (-4-z)/D))**1.35) if z < -4 else x; x, z = x*t, lerp(-4., z, t)
            w = n3((x*.55, z*1.5, 3), 1.)+.5*n3((x*1.3, z*3.6, 8), 1.); deep = min(1, max(0, (.9-t)*1.6)); c_ = [lerp(p, q, deep) for p, q in zip(hx('#86D8EE'), hx('#1590C8'))]; k = 1+.34*w+(.55 if w > .42 else 0); V_.append(_rupe_p(24+x, z, RUPE.GROUND+.05)); K.append(tuple(min(1.3, q*k) for q in c_))
    mb.add(V_, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1)[::-1] for j in range(m) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V_), K, 2, smooth=True); mb.t = o


def floe_rupe_spur(R):
    """Lo sperone della grotta: 44 x 26 m, alto 19. Origine alla bocca della grotta, a terra."""
    mb = MB(); T_ = lambda k: print('ROCCIA', C.lod, k, sum(len(f)-2 for f in mb.f)); P, N_, grass = _rupe_rock(mb, L3(.34, .42, .8), L3(21000, 8200, 2300)); T_('roccia'); _rupe_steps(mb, R); T_('gradini'); _rupe_rails(mb, R); T_('parapetto'); _rupe_ice(mb, R); T_('ghiaccio')
    rim = [i for i in range(len(P)) if grass[i] > .45]
    for _ in range(L3(130, 110, 0)):                                                                   # erba secca lungo i cigli
        i = R.choice(rim); q = _rupe_p(P[i][0], P[i][2], P[i][1]); s_ = R.uniform(.5, 1.15)
        for _ in range(L3(8, 4, 0)): blade(mb, R, (q.x+R.gauss(0, .16), q.y+R.gauss(0, .14), q.z-.05), s_*R.uniform(.6, 1.1), L3(.045, .11, .1), R.uniform(.3, 1.2), R.uniform(0, 6.28), 1, 1.05)
    for x, z, s_ in ((-5.4, -6.4, 1.0), (-4.6, -8.2, .6), (-3.0, -11.4, 1.1), (-1.8, -1.4, .55), (1.2, -2.5, .8), (6.0, -2.4, 1.0), (7.5, -1.7, .55), (11.2, -1.4, 1.2), (12.4, -.4, .6), (36.4, -1.4, 1.2), (37.2, .2, .7)):   # massi caduti al piede
        q = _rupe_p(x, z, RUPE.GROUND); n0, f0 = len(mb.c), len(mb.f); fv_rock(mb, R, q.x, q.y, 1.5*s_, 1.25*s_, 1.15*s_, R.uniform(0, 180), z=-.3); b_ = hx(_rupe_BROWN)
        for f, m_ in zip(range(f0, len(mb.f)), mb.m[f0:]):
            if m_ != M_ROCK: continue
            mb.m[f] = M_BONE
            for v in mb.f[f]:
                if v >= n0 and not isinstance(mb.c[v], list): r_, s2 = mb.c[v][0], mb.c[v][1]; mb.c[v] = [lerp(b*r_*.8, w, s2) for b, w in zip(b_, hx(FSNOW))]
        mb.c[n0:] = [tuple(c_) for c_ in mb.c[n0:]]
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
