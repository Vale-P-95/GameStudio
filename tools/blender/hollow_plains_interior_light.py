"""Finitura di qualita' degli interni (D-055, zero crediti). Eseguito da hollow_plains_interiors.py dopo le stanze.
Per ogni stanza: infittisce le facce grandi, calcola normali pesate (spigoli morbidi), usura dei bordi e sporco negli incavi, classe di
superficie (metallo, vetro smaltato, legno, stoffa) e luce indiretta con rimbalzi, tracciata con Cycles e salvata nei vertici.
Nel GLB: COLOR_0 tinta, TEXCOORD_1 = (metallo, ruvidita'), TEXCOORD_2 e 3 = luce dei fuochi RGB e bordo o incavo,
TEXCOORD_4 e 5 = luce del giorno RGB (bianca: colore ed energia li mette il gioco secondo l'ora)."""
import numpy as np
SAMPLES = int(os.environ.get('CAMPIONI', 160)); WINDOWS = []; UP_W = 39.5                          # watt Blender per 1 di energia omni Godot
METAL = {IRONC: (.75, .52), STEEL: (.9, .34), COPPER: (.95, .32), BRASS: (.95, .30), '#9A9C9C': (.85, .38), '#8C9296': (.85, .36), '#A9793C': (.9, .38), '#34302F': (.6, .55), '#54525A': (.75, .50), '#77757C': (.8, .45), '#6A6866': (.8, .45), '#59636B': (.8, .42), '#4A4442': (.7, .58), '#55514E': (.75, .5), '#77746E': (.7, .55), '#B8683A': (.95, .30), '#A8603A': (.9, .35), GOLDC: (.8, .35)}
GLAZE, CLOTH_, WAX = (0., .22), (-1., .95), (0., .45)
# ---------- classe di superficie, scritta mentre i pezzi si costruiscono
_tint0 = tint
@contextmanager
def tint(mb, h, neutral=True):
    o = getattr(mb, 'hexa', None); mb.hexa = h
    try:
        with _tint0(mb, h, neutral): yield
    finally: mb.hexa = o
def _inside(p, r): return r[0]-1e-4 <= p[0] <= r[0]+r[2]+1e-4 and r[1]-1e-4 <= p[1] <= r[1]+r[3]+1e-4
def _surface(s, p):
    if getattr(s, 'cls', None): return s.cls
    if getattr(s, 'hexa', None) in METAL: return METAL[s.hexa]
    if _inside(p, IRON): return (.75, .55)
    y = 1-p[1]; return (0., .56) if y < .25 else (0., .80) if y < .5 else (0., .90) if y < .75 or p[0] < .5 else (0., .72)
_add_base = MB.add
def _surf_add(s, vs, fs, uvs, cs, mat=0, smooth=True):
    b, k = len(s.v), len(s.uv); s.s = getattr(s, 's', []); s.s += [(0., .8)]*(b-len(s.s)); _add_base(s, vs, fs, uvs, cs, mat, smooth)
    if len(s.uv) > k: s.s += [_surface(s, s.uv[k][0])]*(len(s.v)-b)
    if getattr(s, 'sky', False): s.m[k:] = [3]*(len(s.m)-k)
MB.add = _surf_add
_merge0 = merge
def merge(mb, o, x=0, y=0, z=0, rz=0, s=1.):
    b = len(mb.v); mb.s = getattr(mb, 's', []); mb.s += [(0., .8)]*(b-len(mb.s)); _merge0(mb, o, x, y, z, rz, s); q = getattr(o, 's', []); mb.s += q+[(0., .8)]*(len(o.v)-len(q))
    W = mb.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4); mb.fires = getattr(mb, 'fires', [])+[(W @ p, h*s, w*s) for p, h, w in getattr(o, 'fires', [])]
def _classed(fn, c):
    def f(mb, *a, **k):
        o = getattr(mb, 'cls', None); mb.cls = c
        try: return fn(mb, *a, **k)
        finally: mb.cls = o
    f.__doc__ = fn.__doc__; return f
def _classed_piece(fn, c):
    """Come sopra per gli arredi interi (tappeti): cambia classe solo a cio' che non e' metallo."""
    def f(*a, **k): mb = fn(*a, **k); mb.s = [q if q[0] > .5 else c for q in mb.s]; return mb
    return f
bottle, jar, bowl = (_classed(q, GLAZE) for q in (bottle, jar, bowl))
drape, towel, curtain, garment, quilt = (_classed(q, CLOTH_) for q in (drape, towel, curtain, garment, quilt))
p_rug, p_rug_round, p_rug_oval, p_tapestry, p_torn_banner = (_classed_piece(q, CLOTH_) for q in (p_rug, p_rug_round, p_rug_oval, p_tapestry, p_torn_banner))
embers = _classed(embers, (1., .9)); LIVE_FIRE = [True]
_flame0 = flame
def flame(mb, R, h=.3, w=.16, k=3):
    """Nelle stanze il fuoco e' animato da Godot: qui si registra solo dove sta. Negli arredi sciolti restano le lingue modellate."""
    if LIVE_FIRE[0]: mb.fires = getattr(mb, 'fires', [])+[(mb.M @ Vector((0, 0, 0)), h, w)]
    else: _flame0(mb, R, h, w, k)
def stone(mb, R, x0, z0, w, h, d=.12, y=0, gap=.003, warp=None):
    """Pietra sbozzata a mano: sagoma irregolare, spigolo consumato su piu' anelli, faccia con gobbe e scheggiature, grana che gira sui fianchi."""
    n = 18; cx, cz = x0+w/2, z0+h/2; a, b = w/2-gap, h/2-gap; sq = R.uniform(3.4, 7); ph = R.uniform(0, 1); jit = [R.uniform(.93, 1.03) for _ in range(12)]; tw = R.uniform(-.05, .05); r = R.choice(STONES); fu, fv = R.random() < .5, R.random() < .5
    t_ = R.uniform(.80, 1.0); warm = R.uniform(-.05, .05); base = (t_*(1+warm), t_, t_*(1-warm)); out = []; sd = R.uniform(0, 90); big = min(1., max(a, b)/.16)
    for i in range(n):
        t = 2*math.pi*(i+ph)/n; ct, st = math.cos(t), math.sin(t); k = (abs(ct)**sq+abs(st)**sq)**(-1/sq)*(1-.10*big*max(0, n3((ct*1.3, st*1.3, sd), 1.4))); out.append((a*k*ct, b*k*st))
    tx, tz = R.uniform(-.16, .16), R.uniform(-.16, .08); dd = d*R.uniform(.75, 1.2); q_ = min(1., .9*max(w, h)/2/max(.02, d)); us, vs, cs, fs = [], [], [], []
    prof = ((1.02, 0, .15, 1.), (1.01, .34, .50, lerp(1, .90, q_)), (.985, .64, .74, lerp(1, .80, q_)), (.92, .85, .92, lerp(1, .74, q_)), (.78, .97, 1., lerp(1, .64, q_)), (.44, 1.0, 1., lerp(1, .36, q_)))
    for s_, q, sh, k_ in prof:
        for px, pz in out:
            X, Z = px*s_, pz*s_; X, Z = X-Z*tw*.4, Z+X*tw*.4; ux, uz = X*k_/max(s_, .4), Z*k_/max(s_, .4)
            if warp: u_, w_ = X/(w/2), (Z/(h/2)+1)/2; X += lerp(warp[2], warp[3], (u_+1)/2)*(w_-.5)*2; Z += lerp(warp[0](cx+X), warp[1](cx+X), w_)
            bump = n3((cx+X+sd, Z+cz, 0), 7)*.55+n3((cx+X, Z+cz+sd, 3), 17)*.30; chip = max(0, n3((cx+X, Z+cz+sd, 9), 11)-.25)*.9*(q > .5)*(s_ > .7)
            vs.append((cx+X-.35*chip*px*.2, y-dd*q*(1+tx*px/a+tz*pz/b)+(.026*big*bump+.05*big*chip if q else 0), cz+Z)); m_ = sh*(1+.10*bump)*(1+.12*chip); cs.append(tuple(lerp(INK[j], base[j]*(1 if pz > -b*.3 else .88), m_) for j in range(3)))
            us.append(uv(r, .5+(-1 if fu else 1)*.5*ux/max(a, b), .5+(-1 if fv else 1)*.5*uz/max(a, b)))
    vs.append((cx, y-dd*1.01+.02*big*n3((cx+sd, cz, 0), 7), cz+((warp[0](cx)+warp[1](cx))/2 if warp else 0))); cs.append(base); us.append(uv(r, .5, .5)); N = len(prof)
    for q in range(N-1):
        for i in range(n): j = (i+1) % n; fs.append((q*n+i, q*n+j, (q+1)*n+j, (q+1)*n+i))
    fs += [((N-1)*n+i, (N-1)*n+(i+1) % n, N*n) for i in range(n)]; mb.add(vs, fs, us, cs)
_view0 = view
def view(mb, w, h, seed=0, lit=1.):
    """Vetrata: la luce del cielo e una sagoma sfocata di colline, disegnate dallo shader dei vetri; registra la finestra per i raggi."""
    WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True
    try:
        with glow(mb, '#FFFFFF'): mb.t = None; n = 6; mb.add([(-w/2+w*i/n, 0, h*j/n) for j in range(n+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], [(0, 0)]*(n+1)**2, [(i/n, j/n, (seed*.37) % 1) for j in range(n+1) for i in range(n+1)], smooth=False)
    finally: mb.sky = o
# ---------- geometria
def refine(mb, step=.36):
    """Divide i quadrilateri grandi in una griglia: le facce piane raccolgono luce e ombre a grana fine."""
    F, U, Mt, S = [], [], [], []; mb.s = getattr(mb, 's', []); mb.s += [(0., .8)]*(len(mb.v)-len(mb.s))
    for f, u, m, sm in zip(mb.f, mb.uv, mb.m, mb.sm):
        if len(f) == 4 and m == 0:
            p = [mb.v[i] for i in f]; a = max((p[1]-p[0]).length, (p[2]-p[3]).length); b = max((p[3]-p[0]).length, (p[2]-p[1]).length); na, nb = max(1, min(24, round(a/step))) if a > .5 else 1, max(1, min(24, round(b/step))) if b > .5 else 1
            if na*nb > 1:
                G = {}; bi = lambda q, s_, t: q[0]*((1-s_)*(1-t))+q[1]*(s_*(1-t))+q[2]*(s_*t)+q[3]*((1-s_)*t); c = [Vector(mb.c[i]) for i in f]; uu = [Vector(q) for q in u]
                for j in range(nb+1):
                    for i in range(na+1):
                        k = {(0, 0): 0, (na, 0): 1, (na, nb): 2, (0, nb): 3}.get((i, j)); s_, t = i/na, j/nb
                        if k is None: G[i, j] = len(mb.v); mb.v.append(bi(p, s_, t)); mb.c.append(tuple(bi(c, s_, t))); mb.s.append(mb.s[f[0]])
                        else: G[i, j] = f[k]
                for j in range(nb):
                    for i in range(na): F.append([G[i, j], G[i+1, j], G[i+1, j+1], G[i, j+1]]); U.append([tuple(bi(uu, x/na, y/nb)) for x, y in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]); Mt.append(m); S.append(sm)
                continue
        F.append(f); U.append(u); Mt.append(m); S.append(sm)
    mb.f, mb.uv, mb.m, mb.sm = F, U, Mt, S
def bake_scene(rm, parts):
    """Luce indiretta e luce delle finestre sui vertici di tutta la stanza, con Cycles (due passate: rimbalzi delle luci vive, poi cielo e fiammelle)."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SAMPLES; cy.max_bounces = 6; cy.diffuse_bounces = 6; cy.sample_clamp_indirect = 3.; cy.sample_clamp_direct = 6.; cy.use_denoising = False; cy.caustics_reflective = cy.caustics_refractive = False
    sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.
    V, F, UV_, M, CO = [], [], [], [], []
    for mb in parts: k = len(V); V += mb.v; F += [[k+i for i in f] for f in mb.f]; UV_ += mb.uv; M += mb.m; CO += mb.c
    me = bpy.data.meshes.new("bake"); me.from_pydata(V, [], F); ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.array([q for u in UV_ for q in u], 'f4').ravel()); ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set("color", np.c_[np.array(CO, 'f4'), np.ones(len(CO), 'f4')].ravel())
    li = me.color_attributes.new("Luce", 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = li; me.polygons.foreach_set("use_smooth", [True]*len(F)); me.polygons.foreach_set("material_index", M)
    def mat(name, emit):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        if emit is None:
            d = nt.nodes.new("ShaderNodeBsdfDiffuse"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = BAKE_ATLAS(); x = nt.nodes.new("ShaderNodeMix"); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1.; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(vc.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0])
        else: e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(vc.outputs[0], e.inputs[0]); e.inputs[1].default_value = emit; nt.links.new(e.outputs[0], o.inputs[0]); m['e'] = 1
        return m
    ms = [mat("b0", None), mat("b1", None), mat("b2", 0.), mat("b3", 0.)]; [me.materials.append(m) for m in ms]; ob = bpy.data.objects.new("bake", me); sc.collection.objects.link(ob); lamps, sky = [], []
    def lamp_(kind, col, w): d = bpy.data.lights.new("l", kind); d.color = [(int(col[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)]; d.energy = w; o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); return o
    for l in rm.lights: o = lamp_('POINT', l['color'], l['energy']*UP_W*.62); o.data.shadow_soft_size = .10; o.location = (l['pos'][0], -l['pos'][2], l['pos'][1]); lamps.append(o)
    for W, w, h in list(rm.windows)+getattr(rm, 'open', []): o = lamp_('AREA', '#FFFFFF', 5.2*math.pi*w*h*rm.info.get('sky', rm.info_sky if hasattr(rm, 'info_sky') else 1. if rm.name in GAIN else 1.7)); o.data.shape = 'RECTANGLE'; o.data.size, o.data.size_y = w, h; o.matrix_world = W @ Matrix.Translation((0, -.10, h/2)) @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'X'); sky.append(o)
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    def run(flt, a, b, e):
        for o in lamps: o.hide_render = not a
        for o in sky: o.hide_render = not b
        for m in ms[2:3]: next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[1].default_value = e
        bpy.ops.object.bake(type='DIFFUSE', pass_filter=flt, target='VERTEX_COLORS'); q = np.empty(len(V)*4, 'f4'); li.data.foreach_get("color", q); return q.reshape(-1, 4)[:, :3].copy()
    G = run({'INDIRECT'}, True, False, 0.); cy.samples = max(24, SAMPLES//2); G = np.c_[G+run({'DIRECT', 'INDIRECT'}, False, False, 7.), G*0]
    if sky: cy.samples = SAMPLES; G[:, 3:] = run({'DIRECT', 'INDIRECT'}, False, True, 0.)
    for o in lamps+sky+[ob]: bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me); [bpy.data.materials.remove(m) for m in ms]
    # toglie il rumore: media tra vertici vicini lungo i lati, poi tra vertici doppi nello stesso punto
    E = np.array([(f[i], f[(i+1) % len(f)]) for f in F for i in range(len(f))]); P = np.array(V); G = np.nan_to_num(G); L = np.linalg.norm(P[E[:, 0]]-P[E[:, 1]], axis=1); wt = np.exp(-(L/.30)**2)
    for _ in range(2):
        A, B_ = G.copy(), np.ones(len(G))
        for a, b in ((0, 1), (1, 0)): np.add.at(A, E[:, a], G[E[:, b]]*wt[:, None]*.5); np.add.at(B_, E[:, a], wt*.5)
        G = A/B_[:, None]
    return np.clip(G, 0, 6)
_atl = []
def BAKE_ATLAS():
    """Atlante ridotto a 1024 px, basta per il colore dei rimbalzi."""
    if not _atl:
        from PIL import Image as PI
        p = f"{tempfile.mkdtemp()}/atl.png"; PI.open(f"{TEX}/../hp_village_kit/hp_village_kit_albedo.png").convert("RGB").resize((1024, 1024), PI.LANCZOS).save(p); _atl.append(bpy.data.images.load(p))
    return _atl[0]
def finish(rm, groups, bake=True, flat=.42):
    """Ritorna gli oggetti Blender pronti per l'esportazione, uno per gruppo."""
    mbs = [(k, rm.g[k]) for k in groups if rm.g[k].v]; [refine(m) for k, m in mbs if k != 'Props']; pr = probes(rm) if bake else None; Vn, wear = [], []
    for _, m in mbs:
        P = np.array([tuple(p) for p in m.v], 'f8'); N = np.zeros_like(P); K = np.zeros_like(P); cnt = np.zeros(len(P)); FN = []
        for f in m.f:
            q = P[f]; c = q.mean(0); w = np.zeros(3)
            for i in range(1, len(f)-1): w += np.cross(q[i]-q[0], q[i+1]-q[0])
            FN.append(w); N[f] += w*(np.linalg.norm(w)+1e-9)**.5; d = c-q; K[f] += d/(np.linalg.norm(d, axis=1)[:, None]+1e-9); cnt[f] += 1
        N /= np.linalg.norm(N, axis=1)[:, None]+1e-12; wear.append(np.clip(-(K*N).sum(1)/np.maximum(cnt, 1)*2.2, -1, 1)); Vn.append((N, FN))
    G = bake_scene(rm, [m for _, m in mbs]+[pr]) if bake else None; out, k = [], 0
    for (name, m), (N, FN), a in zip(mbs, Vn, wear):
        n = len(m.v); g = G[k:k+n] if bake else np.c_[np.full((n, 3), flat), np.zeros((n, 3))]; k += n
        if name == 'Props': Gq = g; continue
        o = m.obj(name, bpy.context.scene.collection); me = o.data; ci = np.array([i for f in m.f for i in f]); s = np.array(m.s, 'f8')
        me.polygons.foreach_set("use_smooth", [True]*len(m.f)); fn = np.array(FN); fn /= np.linalg.norm(fn, axis=1)[:, None]+1e-12; fc = np.repeat(fn, [len(f) for f in m.f], 0); vn = N[ci]; ok = (vn*fc).sum(1) > .55; nn = np.where(ok[:, None], vn, fc)
        for nm, A, B_ in (("Superficie", s[:, 0], s[:, 1]), ("LuceRG", g[:, 0], g[:, 1]), ("LuceBA", g[:, 2], a), ("GiornoRG", g[:, 3], g[:, 4]), ("GiornoB", g[:, 5], g[:, 5]*0)): me.uv_layers.new(name=nm).data.foreach_set("uv", np.c_[A[ci], 1-B_[ci]].astype('f4').ravel())
        me.normals_split_custom_set(nn.tolist()); out.append(o)
    if bake: lit(rm, Gq if rm.g['Props'].v else np.zeros((0, 6)), G[k:]); G = G[:k]; m_ = [round(float(v), 3) for v in np.minimum(G, 1.5).mean(0)]; rm.info['bounce'], rm.info['bounce_day'] = m_[:3], m_[3:]
    return out
