# ---------- Eight Vales: ceppi e tronchi caduti con la corteccia vera (design/art/cortecce-per-terra.md)
# Caricato da bark_limbs.py prima delle sue funzioni. Le membra si raccolgono come negli alberi (LIMBS_), ma qui la prima e' un
# ceppo o un tronco coricato: niente piede che si allarga ne' punta tonda, e le testate restano chiuse da legno o schegge.
BV_PIECES = {   # tubi: tinte di es_tube che sono legno vivo; fusto: anelli, lati per livello e triangoli del rilievo; rami: anelli e lati; tagli: capi netti o spezzati (0 inizio, 1 fine)
    "mountain_stump_sapling": {"bark": "maple_gorge", "tubi": {EN_PALE, '#A8865E'}, "fusto": ((9, 6, 4), (32, 18, 9), 5000), "rami": ((14, 7, 4), (14, 6, 4)), "tagli": (1,), "sotto": .33},
    "mountain_stump_fern": {"bark": "cedar_vales", "tubi": set(), "fusto": ((9, 6, 4), (32, 18, 9), 4200), "rami": ((14, 7, 4), (14, 6, 4)), "tagli": (1,), "sotto": .33},
    "mountain_log_roots": {"bark": "pine_vales", "tubi": {'#967A58', '#6E5440', '#8A6E50'}, "fusto": ((16, 9, 5), (22, 12, 7), 5000), "rami": ((12, 5, 3), (10, 6, 3)), "tagli": (1,), "sotto": 0.},
    "mountain_log_arch": {"bark": "ginkgo_vales", "tubi": {'#8A6C50'}, "fusto": ((24, 13, 6), (22, 12, 7), 5200), "rami": ((8, 4, 3), (10, 5, 4)), "tagli": (0, 1), "sotto": 0.},
}
BARK_OF.update({k: v["bark"] for k, v in BV_PIECES.items()})


def bv_resample(p, r, m):
    """m anelli a passo uguale lungo la spezzata p, con i raggi r."""
    import numpy as np
    p, r = np.array(p, float), np.array(r, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], m)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1), np.interp(t, s, r)


def bv_grid(limb, piece):
    """Anelli del fusto (righe x lati+1 x 3) e lunghezza percorsa: la stessa griglia veste la corteccia e chiude i tagli."""
    import numpy as np
    K = BV_PIECES[piece]; p, r = bv_resample(limb["p"], limb["r"], K["fusto"][0][C.lod]); n = K["fusto"][1][C.lod]; ph = sum(map(ord, piece)) % 63/10
    if K["sotto"]: p = np.vstack([p[0]-(0, 0, K["sotto"]), p]); r = np.r_[r[0], r]                   # il ceppo scende sotto terra: su un pendio non si vede il fondo
    if piece == "mountain_log_roots":                                                               # il fusto arriva fin dentro la zolla delle radici
        d = (p[0]-p[1])/np.linalg.norm(p[0]-p[1]); p = np.vstack([p[0]+d*.13, p]); r = np.r_[r[0]*.92, r]
    m = len(p); ang = np.linspace(0, 2*np.pi, n+1); rows = []; a = None
    for i in range(m):
        d = p[min(i+1, m-1)]-p[max(i-1, 0)]; d /= np.linalg.norm(d); a = (np.array([1., 0, 0]) if abs(d[2]) > .8 else np.array([0, 1., 0])) if a is None else a
        a = a-d*(a@d); a /= np.linalg.norm(a); b = np.cross(d, a); q = i/(m-1); k = 1. if K["sotto"] else min(1., 5*(1-q), 5*q)    # testate spezzate: tonde come la corona di schegge
        g = 1+k*(.045*np.cos(3*ang+ph+i*.10)+.028*np.cos(5*ang+ph*2.3-i*.14)); rows.append(p[i]+(np.outer(np.cos(ang), a)+np.outer(np.sin(ang), b))*(r[i]*g)[:, None])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.array(rows), s, float(np.median(r))


def bv_trunk(out, limb, piece, joints, budget):
    """Fusto con normali vere e rilievo inciso; vicino ai tagli non si muove, cosi' il legno lo chiude."""
    import numpy as np
    br = _tree_tools()[1]; K = BV_PIECES[piece]; G, s, wide = bv_grid(limb, piece); m, w = G.shape[:2]; coat = out.coat
    ring = np.concatenate([G[:, -2:-1], G, G[:, 1:2]], 1); N = np.cross(ring[:, 2:]-ring[:, :-2], np.gradient(G, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    girth = 6.2832*wide; tiles = max(1, round(girth/coat.wide)); tall = 2*max(girth/tiles, .3*coat.wide)
    U = np.stack(np.broadcast_arrays(np.linspace(0, tiles, w)[None], s[:, None]/tall), 2); ends = [(G[e, :-1].mean(0), G[e, :-1].mean(0)-G[e+(1 if e == 0 else -1), :-1].mean(0)) for e in [(0, -1)[t] for t in K["tagli"]]]
    def hold(P, V):
        """Pelle comune con radici e rami, ferma negli ultimi centimetri prima di un taglio."""
        Q, F, free = joints.join(limb, P, V); k = np.ones(len(P))
        for c, d in ends: x = np.clip((np.abs((P-c)@(d/np.linalg.norm(d)))-.01)/.13, 0, 1); k = np.minimum(k, x*x*(3-2*x))
        F = V+(F-V)*k[:, None]; return P+(Q-P)*k[:, None], F/np.linalg.norm(F, axis=1, keepdims=True), 1-(1-free)*k
    v, n = G.reshape(-1, 3), N.reshape(-1, 3)
    if C.lod: v, n, _ = hold(v, n)
    k0 = len(out.v); z = np.clip(v[:, 2]/1.2, 0, 1); out.add(v, n, U.reshape(-1, 2), [(0., 1., float(h), 1.) for h in z], [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m-1) for j in range(w-1)])
    if not C.lod: br.roughen(out, k0, m, w-1, coat, budget, 1e3, max(.012, girth/200), hold)


def bv_add(mb, v, lod):
    """Come bark_add, per i pezzi di BV_PIECES."""
    import numpy as np
    mt, br, lj = _tree_tools(); K = BV_PIECES[v]; coat = br.Bark(mt.BARKS, K["bark"]); main = LIMBS_[0]; out = mt.Mesh(coat, False); B_ = [main]
    for b in LIMBS_[1:]:
        if v == "mountain_log_roots":                                                                # le radici partono dal bordo della zolla, non tutte dallo stesso centro
            far = [i for i, q in enumerate(b["p"]) if math.hypot(q[1]-.02, q[2]-.62) > (.22 if lod < 2 else 0)]; j = min(far[0] if far else 0, len(b["p"])-3); b = {**b, "p": b["p"][j:], "r": b["r"][j:]}
        thin = max(b["r"]) < .055; p, r = bv_resample(b["p"], b["r"], max(3, K["rami"][0][lod]//(2 if thin else 1))); d = p[1]-p[0]; p[0] -= d/np.linalg.norm(d)*.03
        if K["sotto"] and p[-1][2] < 0: r = r*(.42+.58*np.clip(np.linspace(0, 1, len(r))/.38, 0, 1)**.8)       # la radice nasce stretta dal ceppo e si allarga, senza gradino
        if b.get("chiuso", True): e = p[-1]-p[-2]; p = np.vstack([p, p[-1]+e/np.linalg.norm(e)*r[-1]*.7]); r = np.r_[r, .003]       # punta tonda, mai un tubo aperto
        B_.append({"p": p, "r": r, "twist": 0., "thin": thin})
    main.update(p=np.array(main["p"], float), r=np.array(main["r"], float)); joints = lj.Joints(B_, float(np.median(main["r"])))
    bv_trunk(out, main, v, joints, K["fusto"][2]); top = 2.
    for b in B_[1:]: s_ = K["rami"][1][lod]; mt.tube(out, b, max(3, s_*2//3) if b["thin"] else s_, 1, top, None, joints=joints)
    k = len(mb.v); mb.v += [Vector([float(z) for z in p]) for p in out.v]; mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]
    for f in out.f: mb.f.append([k+i for i in f]); mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f]); mb.m.append(BARK_SLOT[K["bark"]]); mb.sm.append(True)
    return k, out.n


def bv_cut(mb, R, c, ax, r, rings=6, plain=en_cut):
    """Taglio netto del ceppo: gli anelli del legno seguono il contorno vero della corteccia."""
    if r < .2: LIMBS_[-1]["chiuso"] = False; return plain(mb, R, c, ax, r, rings)                    # il taglietto del pollone chiude gia' il suo ramo
    plain(MB(), R, c, ax, r, rings); G = bv_grid(LIMBS_[0], NOW["piece"])[0][-1][:-1]; mid = Vector(G.mean(0)); rings = L3(rings+2, 3, 1); n = len(G)
    def ring(q, h): return [mid+(Vector(g)-mid)*q+Vector((0, 0, h)) for g in G]
    qs = [1.015, .95]+[.95*(1-(j+1)/(rings+1)) for j in range(rings)]
    for j in range(len(qs)-1):
        es_add(mb, ring(qs[j], .002+.012*(1-qs[j]))+ring(qs[j+1], .002+.012*(1-qs[j+1])), [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], '#6A4A34' if j == 0 else ('#E4B878' if j % 2 else '#C8955A'), r=PLASTER)
    es_add(mb, ring(qs[-1], .012)+[mid+Vector((0, 0, .018))], [(i, (i+1) % n, n) for i in range(n)], EN_WOOD)


def bv_cushion(mb, R, p, s, col, plain=cushion):
    """I cuscini di muschio sul fianco di un ceppo si coricano sulla corteccia, quelli sull'orlo rientrano: nessuno resta sospeso."""
    top = LIMBS_[0]["p"][-1][2]; p = Vector(p); q = math.hypot(p.x, p.y)
    if q > .6 or p.z < .15: return plain(mb, R, p, s, col)
    if p.z > top-.08: k = min(1., .23/q); return plain(mb, R, Vector((p.x*k, p.y*k, top+.012)), s, col)
    r = bv_resample(LIMBS_[0]["p"], LIMBS_[0]["r"], 40); w = float(min(zip(r[0], r[1]), key=lambda e: abs(e[0][2]-p.z))[1])-.015; M = mb.M.copy()
    mb.M = M @ Matrix.Translation((p.x/q*w, p.y/q*w, p.z)) @ Vector((p.x/q, p.y/q, .25)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    plain(mb, R, Vector((0, 0, 0)), s, col); mb.M = M


def bv_clod(mb, R, c, size, *a, plain=es_block, **k):
    """Zolla di terra al posto del blocco squadrato: chiude il piede del tronco fra le radici."""
    if size != (.34, .74, .72): return plain(mb, R, c, size, *a, **k)                                # le lastre di ardesia restano com'erano
    plain(MB(), R, c, size, *a, **k); n = L3(20, 11, 6); H = ((.02, .43), (.13, .42), (.23, .33), (.29, .17))[:L3(4, 4, 3)]
    vs = [(-1.40-x+(.045*n3((i*1.3, j*1.7, 4.), 1.) if j else 0), .02+math.cos(6.2832*i/n)*r*(1+.10*n3((i*.9, j, 2.), 1.)), .62+math.sin(6.2832*i/n)*r*(1+.10*n3((i*.9, j, 2.), 1.))) for j, (x, r) in enumerate(H) for i in range(n)]
    m = len(H); es_add(mb, vs+[(-1.72, .02, .62)], [(j*n+(i+1) % n, j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n) for j in range(m-1) for i in range(n)]+[((m-1)*n+(i+1) % n, (m-1)*n+i, m*n) for i in range(n)], '#7A5A42', ks=[.80+.30*((i*7) % 5)/4 for i in range(m*n)]+[1.], smooth=True, r=PLASTER)


def bv_piece(v, fn):
    """Il pezzo di sempre, con le tinte del suo legno prese come membra e i tagli su misura."""
    def go(R):
        G = globals(); K = BV_PIECES[v]; new = K["tubi"]-WOOD_OF; mine = {"en_cut": bv_cut, "cushion": bv_cushion} if K["sotto"] else {"es_block": bv_clod} if v == "mountain_log_roots" else {}; old = {k: G[k] for k in mine}; WOOD_OF.update(new); G.update(mine)
        if not G["bark_add"].__name__ == "bv_switch":                                                # bark_add nasce dopo questo file: si affianca alla prima chiamata
            base = G["bark_add"]
            def bv_switch(mb, piece, lod): return bv_add(mb, piece, lod) if piece in BV_PIECES else base(mb, piece, lod)
            G["bark_add"] = bv_switch
        try: mb, boxes = fn(R)
        finally: WOOD_OF.difference_update(new); G.update(old)
        if v == "mountain_log_arch":                                                                 # la punta appoggiata era un tubo aperto: schegge anche li'
            p, q = Vector(LIMBS_[0]["p"][-1]), Vector(LIMBS_[0]["p"][-2]); en_splint(mb, random.Random(41), p-(p-q).normalized()*.02, p-q, .17)
        return mb, boxes
    return go


for v_ in BV_PIECES: ALL[v_] = bv_piece(v_, ALL[v_])
