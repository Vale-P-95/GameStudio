# ---------- The Floe, primo piano della tavola 10-floe-costa: affioramenti di roccia bruna a lastroni, massi con erba secca, blocchi di ghiaccio.
# Tecnica dello sperone (late_floe_rupe.py) in piccolo: un campo pieno (lastroni a facce piane, spezzati in colonne), la sua superficie, poi meno facce.
# La neve e' un secondo volume: la roccia spostata in su e ammorbidita, piu' il cumulo al piede; cosi' ha spessore vero e bordo tondo.
import numpy as _pnp
_pp_BROWN, _pp_PALE, _pp_DARK, _pp_ZB = '#C07C58', '#E8AC82', '#54362E', -.5
_pp_ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(_pnp.clip((x-a)/(b-a), 0, 1))
_pp_KEEP = {}                                                                                        # volume fitto di ogni pezzo: i tre livelli nascono dallo stesso


def _pp_noise(P, k, sd=0):
    x, y, z = P[:, 0]*k+sd, P[:, 1]*k+sd*1.7, P[:, 2]*k-sd; return (_pnp.sin(x+1.3*_pnp.sin(z*.9+sd))*_pnp.sin(y*1.1+1.1*_pnp.sin(z*.8+x*.6))+.5*_pnp.sin(x*2.1+z*1.3+sd)*_pnp.sin(y*2.3-z*.9))/1.5


def _pp_slab(P, s_, g, slope=1., chips=2):
    """Lastrone: solido a facce piane, positivo dentro (m). s_ = x, y, mezzo x, mezzo y, cima, gradi, pendenza verso x e verso y."""
    x, y, a, b, top, rz, lx, ly = s_; q = math.radians(rz); X, Y, Z = P[:, 0]-x-lx*P[:, 2], P[:, 1]-y-ly*P[:, 2], P[:, 2]; u, v = X*math.cos(q)+Y*math.sin(q), -X*math.sin(q)+Y*math.cos(q); d = []
    for sg in (-1, 1):
        for w, o, h in ((u, v, a), (v, u, b)): k, t = g.uniform(-.16, .16), g.uniform(.02, .13); d.append((h-sg*w-k*o-t*(Z-top*.4))/math.sqrt(1+k*k+t*t))
    kx, ky = g.uniform(-.46, -.16)*slope, g.uniform(-.38, -.04)*slope; d.append((top-Z-kx*X-ky*Y)/math.sqrt(1+kx*kx+ky*ky))
    for _ in range(chips): t = g.uniform(0, 6.28); n = _pnp.array([math.cos(t), math.sin(t), g.uniform(.1, 1.1)]); n /= _pnp.linalg.norm(n); d.append((abs(n[0])*a+abs(n[1])*b)*g.uniform(.72, .92)+n[2]*top*g.uniform(.62, .85)-u*n[0]-v*n[1]-Z*n[2])
    return _pnp.minimum.reduce(d)


def _pp_cells(P, side, tall, sd, lean):
    """Colonne spezzate: tre numeri per cella e distanza dalla fessura."""
    from scipy.spatial import cKDTree
    g = _pnp.random.default_rng(sd); w = _pnp.stack([P[:, 0]-lean*P[:, 2], P[:, 1], P[:, 2]*side/tall+.10*P[:, 0]], 1)
    lo, hi = w.min(0)-side, w.max(0)+side; n = _pnp.ceil((hi-lo)/side).astype(int); G = _pnp.stack(_pnp.meshgrid(*[_pnp.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    S = lo+(G+g.uniform(.08, .92, G.shape))*side; d, i = cKDTree(S).query(w, k=2); return g.uniform(0, 1, (len(S), 3))[i[:, 0]], d[:, 1]-d[:, 0]


def _pp_net(f, lo, st):
    """Superficie dello zero di un volume f (positivo dentro) a maglia st: un punto per cella attraversata, un quadrato per spigolo."""
    f = _pnp.pad(f, 1, constant_values=-.05); s_ = f > 0; n = _pnp.array(f.shape)-1; acc = _pnp.zeros((*n, 3)); cnt = _pnp.zeros(n); sl = lambda o, k: slice(o, o+k)
    for ax in range(3):                                                                              # incroci sui dodici spigoli della cella
        b, c = [q for q in range(3) if q != ax]
        for i in (0, 1):
            for j in (0, 1):
                o = [0, 0, 0]; o[b], o[c] = i, j; o2 = list(o); o2[ax] = 1; A, B = f[tuple(sl(o[q], n[q]) for q in range(3))], f[tuple(sl(o2[q], n[q]) for q in range(3))]; X = (A > 0) != (B > 0); t = _pnp.where(X, A/_pnp.where(X, A-B, 1), 0)
                for q in range(3): acc[..., q] += X*(t if q == ax else o[q])
                cnt += X
    on = cnt > 0; ix = -_pnp.ones(n, int); ix[on] = _pnp.arange(on.sum()); V_ = (_pnp.argwhere(on)+acc[on]/cnt[on][:, None]-1)*st+lo; F = []
    for ax in range(3):
        b, c = (ax+1) % 3, (ax+2) % 3; r = [slice(1, n[q]) for q in range(3)]; r[ax] = slice(0, n[ax]); r2 = list(r); r2[ax] = slice(1, n[ax]+1); E = _pnp.argwhere(s_[tuple(r)] != s_[tuple(r2)]); E += [int(q != ax) for q in range(3)]; ins = s_[tuple(E.T)]
        def cell(i, j): q = E.copy(); q[:, b] -= i; q[:, c] -= j; return ix[tuple(q.T)]
        Q = _pnp.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1); Q[~ins] = Q[~ins][:, ::-1]; F.append(Q)
    return V_, _pnp.concatenate(F)


def _pp_volume(name, slabs, sd, st=.045, cell=(.42, 1.7), push=.13, lean=.16, snow=(.16, .03), blur=.12, drift=.30, naked=.0, wind=(-.8, .6), noisy=.028, crumbs=.7, slope=1., patch=.15, thin=.09):
    """Campi fitti di un pezzo: roccia o ghiaccio, neve, luce."""
    if name in _pp_KEEP: return _pp_KEEP[name]
    from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, map_coordinates as mc
    x0, x1, y0, y1, z1 = min(s_[0]-s_[2] for s_ in slabs)-1.4, max(s_[0]+s_[2] for s_ in slabs)+1.6, min(s_[1]-s_[3] for s_ in slabs)-1.4, max(s_[1]+s_[3] for s_ in slabs)+1.4, max(s_[4] for s_ in slabs)+.9
    lo = _pnp.array([x0, y0, _pp_ZB]); ax = [_pnp.arange(a, b, st) for a, b in ((x0, x1), (y0, y1), (_pp_ZB, z1))]; sh = [len(a) for a in ax]; P = _pnp.stack(_pnp.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); g = _pnp.random.default_rng(sd)
    body = _pnp.maximum.reduce([_pp_slab(P, s_, g, slope) for s_ in slabs]); K, d = _pp_cells(P, *cell, sd, lean); K2, d2 = _pp_cells(P, cell[0]*.5, cell[1]*.5, sd+7, lean)
    base = body+push*(K[:, 0]-.55)+push*.35*(K2[:, 0]-.5); crack = _pnp.maximum(1-_pp_ss(.01, .13, d), .5*(1-_pp_ss(.01, .06, d2))); rock = (base-push*.75*(1-_pp_ss(.01, .15, d))-push*.25*(1-_pp_ss(0, .07, d2))+noisy*_pp_noise(P*_pnp.array([1, 1, .28]), 8., sd)+noisy*.6*_pp_noise(P, 4., sd+1)).reshape(sh)
    soft = gf(base.reshape(sh), blur/st); gz = -_pnp.gradient(soft, st, axis=2); up = gf(_pnp.clip(gz, -1, 1)*(_pnp.abs(soft) < .30), .10/st)/_pnp.maximum(.05, gf((_pnp.abs(soft) < .30).astype(float), .10/st)); thick, bulge = snow; k = int(round(thick/st))
    lift = _pnp.full(sh, -1.); lift[:, :, k:] = soft[:, :, :sh[2]-k]; N1 = (_pp_noise(P, 1.7, sd+5)+.9*_pp_noise(P, 4.6, sd+8)).reshape(sh); cap = gf(_pnp.maximum(lift, soft), .08/st)+(-.34+(.34+bulge)*_pp_ss(.38, .74, up+patch*N1-naked*(.5+N1)))    # tetto di neve: solo dove il piano guarda in su
    cap = cap-thin*(1-_pp_ss(.45, 1.15, ax[2]))[None, None]                                              # sui massi bassi la neve e' un velo, non una palla
    foot = (rock[:, :, int((.12-_pp_ZB)/st)] > 0); D = edt(~foot)*st; gx, gy = _pnp.meshgrid(ax[0], ax[1], indexing='ij'); th = _pnp.arctan2(gy, gx); fl = _pnp.stack([gx.ravel(), gy.ravel(), 0*gx.ravel()], 1)
    W_ = .5+.5*_pnp.cos(th-math.atan2(wind[1], wind[0])); high = drift*(.35+.75*W_+.5*_pp_noise(fl, 1.6, sd+2).reshape(gx.shape))*_pnp.exp(-(D/(.34+.34*W_))**1.35)-.07-.8*_pnp.maximum(0, D-(.28+.28*W_)); high = gf(high, .05/st)
    bank = (high[:, :, None]-ax[2][None, None])*.85; h_ = _pnp.clip(.5+.5*(cap-bank)/.12, 0, 1); white = bank*(1-h_)+cap*h_+.12*h_*(1-h_)                                          # le due nevi si fondono
    from scipy.ndimage import label; lb, _ = label(white > 0); few = (_pnp.bincount(lb.ravel())*st**3 < crumbs**1.5/10.6); few[0] = False; white = _pnp.where(few[lb], -.3, white)      # niente palline di neve, uguali a ogni livello
    full = _pnp.maximum(rock, white); ground = ax[2][None, None] < -.02; occ = gf((full > 0) | ground, .16/st, output=float, mode='nearest'); near = gf(((rock > 0) | ground).astype(float), .07/st, mode='nearest')
    at = lambda A, Q: mc(A, ((_pnp.asarray(Q)-lo)/st).T, order=1, mode='nearest'); _pp_KEEP[name] = r = dict(crumbs=crumbs, lo=lo, st=st, sh=sh, rock=rock, white=white, occ=occ, near=near, tone=(K[:, 1]*.65+K2[:, 1]*.35).reshape(sh), crack=crack.reshape(sh), up=up, at=at)
    r['body'], r['gf'] = {'Vr': (rock, white), 'Vs': (white, rock)}, gf; return r


def _pp_skin(r, key, crumbs=.05):
    """Superficie chiusa al livello corrente: piu' rada e ammorbidita da lontano, senza briciole."""
    if (key, C.lod) in r: return r[key, C.lod]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    own = r['body'][key][0]; q = L3(1, 2, 3); st = r['st']; f = own if q == 1 else r['gf'](own, q*.42)[::q, ::q, ::q]; V_, F = _pp_net(f, r['lo'], st*q)
    e = _pnp.concatenate([F[:, :2], F[:, 1:3], F[:, 2:]]); _, lab = cc(coo_matrix((_pnp.ones(len(e)), e.T), (len(V_), len(V_))), False); big = _pnp.bincount(lab[F[:, 0]], minlength=lab.max()+1)*(st*q)**2; F = F[big[lab[F[:, 0]]] > crumbs]
    used, inv = _pnp.unique(F, return_inverse=True); r[key, C.lod] = (V_[used], inv.reshape(-1, 4)); return r[key, C.lod]


def _pp_fewer(r, key, want, crumbs=.05):
    """Meno facce, stessi piani; solo dopo toglie quelle sepolte nell'altro volume o sul fondo: cosi' i bordi restano dentro e non si apre niente."""
    P, F = _pp_skin(r, key, crumbs); other = r['body'][key][1]; gone = lambda V_, T: _pnp.minimum.reduce([r['at'](other, sum(V_[T[:, q]]*w[q] for q in range(3))) for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33))]) > .055
    T = _pnp.concatenate([F[:, :3], F[:, [0, 2, 3]]]); want = want/max(.2, 1-gone(P, T).mean())
    me = bpy.data.meshes.new('pp'); me.from_pydata([tuple(p) for p in P], [], [tuple(int(q) for q in f) for f in T]); ob = bpy.data.objects.new('pp', me); sc.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1., want/len(T)); md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); q = ob.evaluated_get(dg).to_mesh(); q.calc_loop_triangles(); V_ = _pnp.array([tuple(v.co) for v in q.vertices]); T = _pnp.array([tuple(t.vertices) for t in q.loop_triangles]); N_ = _pnp.array([tuple(v.normal) for v in q.vertices]); bpy.data.objects.remove(ob); T = T[~(gone(V_, T) | (V_[T][:, :, 2] < _pp_ZB+.05).all(1))]; return V_, T, N_


def _pp_white(mb, r, want):
    """Neve: liscia, chiara in alto, azzurra nelle conche e al piede."""
    V_, F, N_ = _pp_fewer(r, 'Vs', want, r['crumbs']); occ = r['at'](r['occ'], V_); k = (.80+.13*N_[:, 2]+.05*_pp_noise(V_, 2.3, 3))*(1-.55*_pp_ss(.50, .86, occ)); H = _pnp.array(hx(FSNOW)); c = H*k[:, None]*_pnp.stack([1-.30*(1-k), 1-.10*(1-k), 1+.25*(1-k)], 1); o = getattr(mb, 't', None); mb.t = None
    mb.add([Vector(v) for v in V_], [tuple(int(q) for q in f) for f in F], [uv(PLASTER, .5+.04*math.sin(v[0]*2), .5+.04*math.sin(v[1]*2)) for v in V_], [tuple(float(min(1.15, q)) for q in e) for e in c], M_SNOW, smooth=True); mb.t = o


def _pp_faces(mb, V_, F, colour, mat):
    """Facce spaccate: ognuna piana, col suo tono."""
    P = V_[F]; n = _pnp.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= _pnp.maximum(1e-9, _pnp.linalg.norm(n, axis=1, keepdims=True)); c = colour(P, n); o = getattr(mb, 't', None); mb.t = None; Q = P.reshape(-1, 3)
    mb.add([Vector(v) for v in Q], [(i, i+1, i+2) for i in range(0, len(Q), 3)], [uv(PLASTER, .5+.04*math.sin((v[0]+v[1])*2), .5+.04*math.sin(v[2]*2)) for v in Q], [tuple(float(min(1.3, max(.02, q))) for q in e) for e in c.reshape(-1, 3)], mat, smooth=False); mb.t = o


def _pp_stone(mb, r, want):
    V_, F, _ = _pp_fewer(r, 'Vr', want); at = r['at']; H = lambda h: _pnp.array(hx(h)); B, L_, D = H(_pp_BROWN), H(_pp_PALE), H(_pp_DARK)
    def colour(P, n):
        Q = P.reshape(-1, 3); m = P.mean(1)-n*.02; tone, crack = _pnp.repeat(at(r['tone'], m), 3), at(r['crack'], Q); occ = at(r['occ'], Q); low = _pp_ss(-.1, .7, Q[:, 2]); nn = _pnp.repeat(n, 3, 0)
        face = _pnp.repeat(.86+.16*n[:, 2]-.10*n[:, 0]+.16*_pnp.modf(_pnp.abs(_pnp.round(n*2.5)@_pnp.array([12.9, 78.2, 37.7])))[0], 3); k = (.44+.58*tone)*face*(.72+.28*low)*(1-.45*_pp_ss(.52, .82, occ))*(1+.10*_pp_noise(Q, 3.1, 5))
        mix = _pnp.repeat(_pp_ss(.35, .95, _pnp.modf(at(r['tone'], m)*7.3)[0]), 3)[:, None]; b_ = B+(H("#7E6E68")-B)*(.28+.36*mix); c = b_+(L_-b_)*(tone*.45+.45*_pp_ss(.46, .26, occ))[:, None]; c = c*(k*L3(1, .88, .82)*(1+.35*_pp_ss(.42, .24, occ)))[:, None]; e = (.62*_pp_ss(.25, 1, crack)*_pp_ss(.30, .5, occ))[:, None]; return c*(1-e)+D*.8*e
    _pp_faces(mb, V_, F, colour, M_BLUFF)


def _pp_frozen(mb, r, want):
    """Ghiaccio squadrato: piano chiaro, fianco turchese con vene verticali, spigoli quasi bianchi, cuore blu in basso."""
    V_, F, _ = _pp_fewer(r, 'Vr', want); at = r['at']; T, M, D = _pnp.array(hx('#B4E8F5')), _pnp.array(hx('#36B4DC')), _pnp.array(hx('#14759F'))
    def colour(P, n):
        Q = P.reshape(-1, 3); m = P.mean(1)-n*.02; z = _pp_ss(-.1, .62, Q[:, 2]); occ = at(r['near'], Q); vein = _pp_noise(Q*_pnp.array([1, 1, .22]), 6.5, 4); up = _pnp.repeat(_pp_ss(.35, .85, n[:, 2]), 3); own = _pnp.repeat(.86+.26*at(r['tone'], m), 3)
        t = _pnp.clip(.62*z+.38+.22*vein, 0, 1)[:, None]; c = D+(M-D)*t; c = c+(T-c)*_pnp.clip(.62*up+.75*_pp_ss(.44, .26, occ)*(1-.4*up)+.15*_pp_ss(.35, .9, vein), 0, 1)[:, None]; return c*own[:, None]
    _pp_faces(mb, V_, F, colour, M_ICE)


def _pp_straw(mb, R, p, way, l, fall, w, k=1):
    """Filo d'erba secca lungo l: parte in su verso way e ricade; fall 0 = dritto, 1 = cascante."""
    p, way = Vector(p), Vector(way); s_ = Vector((-way.y, way.x, 0)); s_ = (s_.normalized() if s_.length > 1e-6 else Vector((1, 0, 0))); s_ = (s_+way.normalized()*R.uniform(-.6, .6))*w/2; r = BLADES[k]; out = way*l
    m, t = p+out*lerp(.42, .50, fall)+Vector((0, 0, l*lerp(.55, .22, fall))), p+out*lerp(.62, .92, fall)+Vector((0, 0, l*lerp(.95, -.16, fall)))
    if C.lod: mb.add([p-s_, p+s_, m.lerp(t, .72)], [(0, 1, 2)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .5, 1)], [.78, .78, 1.25], mat=1); return
    mb.add([p-s_, p+s_, m+s_*.8, m-s_*.8, t], [(0, 1, 2, 3), (3, 2, 4)], [uv(r, 0, 0), uv(r, 1, 0), uv(r, .9, .55), uv(r, .1, .55), uv(r, .5, 1)], [.72, .72, 1.1, 1.1, 1.3], mat=1)


def _pp_tufts(mb, R, r, lips, feet, size=.5, far=.62, keep=None):
    """Ciuffi: `lips` sui cigli, dove la neve finisce sulla roccia, che ricadono; `feet` dritti, dal cumulo al piede."""
    V_ = r['Vs', 0][0]; at = r['at']; e = .06; gx = [(at(r['rock'], V_-_pnp.eye(3)[q]*e)-at(r['rock'], V_+_pnp.eye(3)[q]*e)) for q in (0, 1)]; f = at(r['rock'], V_); G = _pnp.hypot(*gx); edge = [int(i) for i in _pnp.nonzero((_pnp.abs(f) < .05) & (G > .06) & (at(r['up'], V_) < .78) & (at(r['up'], V_) > .3))[0]]; g = random.Random(41)
    low = [int(i) for i in _pnp.nonzero((V_[:, 2] > -.02) & (V_[:, 2] < .22) & (f < -.05) & (f > -.45))[0]]
    for pool, want, gap, lip in (([i for i in edge if V_[i][2] > .45], lips, size*.95, True), (low, feet, size*1.2, False)):
        got = []
        for _ in range(900):
            if len(got) >= want or not pool: break
            i = g.choice(pool); p = Vector(V_[i])
            if (V_[i][1] > .5 and g.random() < .55) or any((p-q).length < gap for q in got): continue
            got.append(p); o = Vector((float(gx[0][i]), float(gx[1][i]), 0)); o = o.normalized() if o.length > 1e-6 else Vector((1, 0, 0)); s_ = size*g.uniform(.7, 1.2); a0 = math.atan2(o.y, o.x); sp = Vector((-o.y, o.x, 0))
            for _ in range(L3(*((15, 9, 4) if lip else (12, 7, 3)))):
                if lip:
                    a = a0+R.gauss(0, .55); q = p+sp*max(-.4, min(.4, R.gauss(0, .17)))*s_-o*R.uniform(-.02, .05)
                    if max(at(r['rock'], [q])[0], at(r['white'], [q])[0]) < 0: continue                 # radice in aria: niente filo
                    _pp_straw(mb, R, (q.x, q.y, q.z-.03), (math.cos(a)*R.uniform(.6, 1), math.sin(a)*R.uniform(.6, 1), 0), s_*R.uniform(.6, 1.15), R.betavariate(1.6, 1.3), L3(.038, .062, .14))
                else: a = R.uniform(0, 6.28); q = p+Vector((R.gauss(0, s_*.13), R.gauss(0, s_*.13), -.03)); l = R.uniform(.25, .75); _pp_straw(mb, R, q, (math.cos(a)*l, math.sin(a)*l, 0), s_*R.uniform(.6, 1.1), R.uniform(0, .45), L3(.038, .062, .14))


def _pp_boxes(r, slabs, big=.22):
    """Collisione: una scatola per lastrone, con ogni spigolo dentro la roccia (al piu' pochi cm fuori)."""
    out = []; at = r['at']
    solid_ = _pnp.maximum(r['rock'], r['white'])
    for x, y, a, b, top, rz, lx, ly in slabs:
        if top < big: continue
        q = math.radians(rz); best = None
        for h_ in (.86, .72, .58, .44):                                                               # la scatola piu' grande che sta dentro: si stringe e, se serve, si abbassa
            z = top*h_; m = z*.5; cx, cy = x+lx*m, y+ly*m; X, Y = cx*math.cos(q)+cy*math.sin(q), -cx*math.sin(q)+cy*math.cos(q)
            for k in (1., .92, .84, .76, .68, .6, .52, .44, .36):
                P_ = [(u*math.cos(q)-v*math.sin(q), u*math.sin(q)+v*math.cos(q), h) for h in (min(.12, m), m, z*.95) for u in (X-a*k, X, X+a*k) for v in (Y-b*k, Y, Y+b*k)]
                if at(solid_, P_).min() > -.03: break
            else: continue
            if best is None or k*k*z > best[0]*1.05: best = (k*k*z, ((X-a*k, Y-b*k, _pp_ZB), (X+a*k, Y+b*k, z), 'rot', rz))
        if best: out.append(best[1])
        else: print('LATE scatola mancante', x, y)
    return out


def _pp_piece(name, slabs, sd, hard, white, lips, feet, ice=False, size=.6, **kw):
    def go(R):
        mb = MB(); r = _pp_volume(name, slabs, sd, **kw); (_pp_frozen if ice else _pp_stone)(mb, r, L3(*hard)); _pp_white(mb, r, L3(*white)); _pp_tufts(mb, R, r, L3(lips, lips, lips//2), L3(feet, feet, feet//2), size); return mb, _pp_boxes(r, slabs)
    go.__name__ = name; return go


# x, y, mezza larghezza, mezza profondita', cima, gradi, pendenza verso x e y. Fronte = -Y; i lastroni pendono tutti dalla stessa parte, come gli strati della tavola.
_pp_A = [(.55, .35, 1.05, .95, 2.20, 10, .13, .05), (-.75, .25, .82, .92, 1.72, -7, .14, .05), (-1.65, .10, .55, .68, 1.02, 8, .12, .04), (.85, -.62, .72, .48, 1.50, -5, .12, .05), (-.15, -.70, .55, .48, 1.08, 14, .13, .05), (1.80, .15, .42, .70, 1.32, 12, .06, .02), (-1.02, -.78, .42, .34, .62, 26, .10, .04), (.25, 1.12, 1.05, .42, 1.62, 3, .10, -.05),
         (-1.75, -1.15, .38, .33, .46, 34, 0, 0), (1.75, -1.02, .34, .29, .36, -20, 0, 0)]
_pp_B = [(.25, .18, .80, .60, 1.18, 9, .13, .05), (-.72, .10, .60, .56, .86, -8, .13, .05), (1.00, .05, .38, .46, .72, 14, .08, .03), (-.10, -.45, .52, .30, .62, -10, .12, .05), (-1.18, -.12, .30, .34, .42, 20, .08, .03), (.72, -.52, .28, .24, .32, 24, .06, .03)]
_pp_M = [(-.05, .15, .56, .44, .58, 12, .06, .03), (-.90, -.10, .36, .30, .36, -24, .04, .02), (.80, -.22, .40, .32, .40, 34, .04, .02), (.18, -.72, .24, .20, .27, 60, 0, 0)]
_pp_I = [(0, 0, .80, .45, .56, 8, .10, .02), (1.02, .42, .38, .30, .36, -22, -.10, .04), (-.98, -.42, .28, .20, .22, 38, .16, 0), (.72, -.58, .13, .09, .16, 20, .3, 0), (-.40, -.66, .11, .08, .12, -30, -.2, .1), (1.38, -.05, .10, .09, .13, 55, .1, .2)]
SEPOLTI = (*SEPOLTI, 'floe_outcrop', 'floe_boulders')                                               # volumi chiusi: niente fodera dei rovesci
LATE.update({n_: no_skirt(f_) for n_, f_ in {
    'floe_outcrop_a': _pp_piece('floe_outcrop_a', _pp_A, 11, (8200, 2300, 480), (1700, 520, 110), 20, 8),
    'floe_outcrop_b': _pp_piece('floe_outcrop_b', _pp_B, 23, (4600, 1300, 290), (1100, 330, 70), 13, 6, size=.48, st=.035, cell=(.32, 1.1), push=.10, snow=(.13, .03), drift=.24),
    'floe_boulders_grass': _pp_piece('floe_boulders_grass', _pp_M, 31, (3200, 950, 210), (1000, 320, 65), 3, 13, size=.44, st=.03, cell=(.30, .6), push=.075, snow=(.09, .03), drift=.16, crumbs=.2, slope=.7, thin=.025, noisy=.022),
    'floe_ice_blocks': _pp_piece('floe_ice_blocks', _pp_I, 5, (750, 275, 75), (480, 165, 40), 0, 2, ice=True, size=.28, st=.028, cell=(.17, 1.6), push=.028, lean=.05, snow=(.055, .012), drift=.19, naked=.10, crumbs=.3, slope=.42, patch=.34, thin=0., noisy=.004)}.items()})
