# ---------- The Floe: ceppi, tronchi spiaggiati e arbusti contorti con la corteccia vera (design/art/cortecce-per-terra.md)
# driftwood = legno morto e nudo, pine_frost = legno che ha ancora la scorza. Neve, funghi, muschio e collisioni restano quelli di sempre.
# Qui il fusto e' coricato o tagliato: bark_add gli darebbe un piede sotto terra e una punta tonda, quindi questi pezzi usano fl_bark_add.
FL_BARK = {"floe_driftwood": "driftwood", "floe_stump_a": "pine_frost", "floe_stump_b": "driftwood", "floe_fungus_log": "pine_frost",
           "floe_log_seat": "driftwood", "floe_drift_cairn": "driftwood", "floe_krummholz_a": "pine_frost", "floe_krummholz_b": "pine_frost"}
BARK_OF.update(FL_BARK)
# il seme nasce dalla posizione nell'elenco dei pezzi, che nel frattempo si e' allungato: questi sono i semi dei modelli gia' approvati, cosi' forma e neve non cambiano
SEED_AT.update({"floe_driftwood": 468, "floe_stump_a": 730, "floe_stump_b": 470, "floe_krummholz_a": 471, "floe_krummholz_b": 472, "floe_fungus_log": 482, "floe_log_seat": 847, "floe_drift_cairn": 856})
FL_STUMP = {}                                                                                       # griglia del ceppo in corso: punti, normali, asse
# per livello di dettaglio: triangoli del rilievo del fusto, (anelli, lati) del fusto, (anelli, lati minimi, lati massimi) dei rami, raggio sotto cui un ramo sparisce
FL_COST = {"floe_driftwood": ((6100, 0, 0), ((26, 32), (8, 11), (5, 7)), ((15, 4, 8), (5, 3, 6), (3, 3, 4)), (0, .06, .10)),
           "floe_stump": ((6000, 0, 0), ((22, 48), (7, 20), (4, 10)), ((15, 6, 9), (6, 4, 6), (3, 3, 3)), (0, 0, 0)),
           "floe_fungus_log": ((2600, 0, 0), ((18, 28), (6, 9), (3, 6)), ((9, 5, 6), (3, 3, 4), (2, 3, 3)), (0, 0, .09)),
           "floe_log_seat": ((3000, 0, 0), ((18, 30), (6, 10), (3, 6)), ((9, 5, 6), (3, 3, 4), (2, 3, 3)), (0, 0, 0)),
           "floe_drift_cairn": ((0, 0, 0), ((9, 12), (3, 7), (2, 4)), ((9, 12, 14), (3, 6, 7), (2, 3, 3)), (0, 0, 0)),
           "floe_krummholz_a": ((0, 0, 0), ((14, 8), (5, 4), (3, 3)), ((14, 5, 8), (5, 3, 4), (3, 3, 3)), (0, .02, .04)),
           "floe_krummholz_b": ((3200, 0, 0), ((28, 20), (9, 8), (5, 5)), ((13, 5, 8), (4, 3, 5), (3, 3, 3)), (0, .03, .06))}
def fl_tubes(c): return FL_COST.get(c) or FL_COST["floe_stump"]

def fl_resample(P_, r_, m):
    """Lo stesso ramo con m tratti uguali."""
    import numpy as np
    P_, r_ = np.array(P_, float), np.array(r_, float); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; t = np.linspace(0, s_[-1], m+1)
    return np.stack([np.interp(t, s_, P_[:, k]) for k in range(3)], 1), np.interp(t, s_, r_)

def fl_grid(P_, r_, sides, sd, wave=.07, jag=(0., 0.)):
    """Griglia di un tronco lungo P_: sezione che ondeggia piano, capi strappati di jag metri. Rende punti (anelli, lati+1, 3)."""
    import numpy as np
    m = len(P_)-1; s_ = None; at, G = 0., []
    for j, p in enumerate(P_):
        d = Vector(P_[min(j+1, m)]-P_[max(j-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)) if s_ else d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))); s_.normalize(); u = d.cross(s_); at += float(np.linalg.norm(P_[j]-P_[max(j-1, 0)])); row = []
        for i in range(sides):
            a = 6.2832*i/sides; c, s = math.cos(a), math.sin(a); q = r_[j]*(1+wave*(1.6*n3((c*1.5, s*1.5, at*.7+sd), 1.)+.8*n3((c*3.2, s*3.2, at*1.2+sd), 1.))); o = Vector(p)+(s_*c+u*s)*q
            for e, end in ((0, -1), (m, 1)):
                if j == e and jag[e > 0]: o += d*end*jag[e > 0]*(.55*n3((c*2.2, s*2.2, sd+7+e), 1.)+.8*abs(n3((c*5.5, s*5.5, sd+3+e), 1.)))
            row.append(tuple(o))
        G.append(row+[row[0]])
    return np.array(G)

def fl_wear(out, br, G, budget, join, twist=0.):
    """Aggiunge a out la griglia G vestita di corteccia; con budget il rilievo e' inciso nella forma."""
    import numpy as np
    rows, w = G.shape[0], G.shape[1]; along = np.gradient(G, axis=0); ring = np.concatenate([G[:, -2:-1], G, G[:, 1:2]], 1); N = np.cross(ring[:, 2:]-ring[:, :-2], along); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    mid = G[:, :-1].mean(1, keepdims=True); N *= np.sign((N*(G-mid)).sum(2).mean())
    girth = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).mean(); wide = out.coat.wide; tiles = max(1, round(girth/wide)); tall = 2*max(girth/tiles, .3*wide)
    at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; k = np.linspace(0, 1, w)
    U = np.stack([np.stack([k*tiles+twist*a, np.full(w, a/tall)], 1) for a in at]); col = np.stack([np.zeros((rows, w)), np.ones((rows, w)), np.clip(G[..., 2]/1.2, 0, 1), np.ones((rows, w))], 2)
    p, n = G.reshape(-1, 3), N.reshape(-1, 3)
    if join and not budget: p, n, _ = join(p, n)
    faces = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(rows-1) for i in range(w-1)]; start = len(out.v)
    out.add(p, n, U.reshape(-1, 2), col.reshape(-1, 4), faces)
    if budget: br.roughen(out, start, rows, w-1, out.coat, budget, 1e3, max(.012, girth/170), join)

def fl_face(mb, ring, d, col, rings=4, rough=.0, sd=0., k_=1.):
    """Faccia di legno che chiude un capo: anelli di crescita, e con rough denti e fibre strappate."""
    ring = [Vector(tuple(p)) for p in ring]; d = Vector(tuple(d)).normalized(); n = len(ring); c = sum(ring, Vector())/n; e = (ring[0]-c); e = (e-d*e.dot(d)).normalized(); f = d.cross(e); big = max((p-c).length for p in ring); vs, cs, us, F = [c+d*rough*.3], [.55], [], []
    def spot(p): q = p-c; return uv(ENDS[0], .5+.47*q.dot(e)/big, .5+.47*q.dot(f)/big)
    for j in range(1, rings+1):
        for i, p in enumerate(ring):
            t = j/rings; q = c.lerp(p, t); h = 0. if j == rings else rough*(1.5*n3((q.dot(e)/big*4, q.dot(f)/big*4, sd), 1.)-.25); vs.append(q+d*h); cs.append((.70 if j == rings else 1.+.12*(-1)**j)*(.95+.35*n3((i*.9, j*1.7, sd), 1.))*1.35*k_)
    us = [spot(p) for p in vs]; up = (ring[1]-ring[0]).cross(c-ring[0]).dot(d) > 0
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, rings) for i in range(n)]
    if not up: F = [q[::-1] for q in F]
    with tint(mb, col): mb.add(vs, F, us, cs, smooth=False)

def fl_ends(mb, G, col, rough, sd, which=(0, 1)):
    """Chiude i capi di una griglia, spostando la faccia di mezzo millimetro dentro."""
    for e in which:
        row, near = (G[-1], G[-2]) if e else (G[0], G[1]); d = row[:-1].mean(0)-near[:-1].mean(0); fl_face(mb, row[:-1], d, col, L3(4, 2, 1), rough, sd+e)

def fl_bark_add(mb, v, lod):
    """Come bark_add, per i fusti coricati e i ceppi della Floe."""
    import numpy as np
    mt, br, lj = _tree_tools(); budget, trunk_, limb_, thin = fl_tubes(v); coat = br.Bark(mt.BARKS, NOW["bark"]); out = mt.Mesh(coat, False)
    B_ = [{"p": np.array(b["p"], float), "r": np.array(b["r"], float), "twist": b["twist"]} for b in {(b["p"][0], b["p"][-1]): b for b in LIMBS_}.values()]; main, raw = None, []   # woody() nelle tinte di WOOD_OF passa anche da limb(): lo stesso ramo arriva tre volte
    if v.startswith("floe_stump"): main = {"p": FL_STUMP["p"], "r": FL_STUMP["r"], "twist": .02}
    elif v == "floe_drift_cairn": pass
    elif v != "floe_krummholz_a": main = B_.pop(0)
    if v == "floe_driftwood": k = (16, 8, 3)[lod]; raw, B_ = B_[:k], B_[k:]                            # le schegge del capo schiantato non si fondono con il fusto
    if v == "floe_driftwood": e_ = -max(1, round(len(main["p"])*.09)); main["p"], main["r"] = main["p"][:e_], main["r"][:e_]   # il colletto finisce prima del centro delle radici, che lo coprono
    for b in raw+B_:                                                                                 # un rametto nato vicino alla punta non e' mai piu' largo del ramo che lo porta
        best = min(((float(np.linalg.norm(b["p"][0]-c["p"], axis=1).min()), i) for i, c in enumerate(B_) if c is not b and c["r"][0] > b["r"][0]*1.3), default=None) if v != "floe_drift_cairn" else None
        if best and best[0] < .02: c = B_[best[1]]; k_ = int(np.linalg.norm(b["p"][0]-c["p"], axis=1).argmin()); b["r"] = b["r"]*min(1., .85*float(c["r"][k_])/float(b["r"][0]))
    if v == "floe_krummholz_b":                                                                      # puntelli e radici che nascono fuori dal fusto: li si prolunga fino al suo cuore, senno' resta un tubo aperto
        for b in B_:
            far = np.linalg.norm(main["p"]-b["p"][0], axis=1); k_ = int(far.argmin())
            if far[k_] > .45*main["r"][k_]: b["p"] = np.vstack([main["p"][k_], b["p"]]); b["r"] = np.r_[min(b["r"][0], .7*main["r"][k_]), b["r"]]
    wide = float(max(main["r"])) if main else max(float(max(b["r"])) for b in B_); joints = lj.Joints(([main] if main else [])+B_, wide) if v != "floe_drift_cairn" else None
    if main:
        join = lambda p, n: joints.join(main, p, n)[:3]
        if v.startswith("floe_stump"): G = FL_STUMP["G"]
        else:
            P_, r_ = fl_resample(main["p"], main["r"], trunk_[lod][0]); jag = {"floe_driftwood": (.30, 0.), "floe_fungus_log": (.07, .06), "floe_log_seat": (.03, .03)}.get(v, (0., 0.)); G = fl_grid(P_, r_, trunk_[lod][1], len(v)*1.7, .10, jag)
            if v == "floe_driftwood":                                                                # il colletto si chiude a cupola dentro la raggiera di radici
                e = P_[-1]-P_[-2]; e = e/np.linalg.norm(e); q_ = float(r_[-1]); k = np.linspace(0, 1.5, (7, 4, 3)[lod])[1:]; P_ = np.vstack([P_]+[P_[-1:]+e*q_*.8*math.sin(a) for a in k]); r_ = np.r_[r_, [q_*math.cos(a) for a in k]]; G = fl_grid(P_, r_, trunk_[lod][1], len(v)*1.7, .10, jag); fl_ends(mb, G, "#A4B4D0", .16, len(v), (0,))
            elif v == "floe_krummholz_b": G[-1] = G[-1].mean(0)+(G[-1]-G[-1].mean(0))*.1
            else: fl_ends(mb, G, {"floe_fungus_log": "#A0AFCA", "floe_log_seat": "#A4B4D0"}[v], {"floe_fungus_log": .05}.get(v, .012), len(v))
        fl_wear(out, br, G, budget[lod], join, main["twist"])
    rows, low, top_ = limb_[lod]
    for b in raw+B_:
        r_ = float(b["r"][0])
        if r_ < thin[lod]: continue
        P_, w_ = fl_resample(b["p"], b["r"], rows if len(b["p"]) > 6 else max(2, rows//2)); s_ = min(top_, max(low, round(low+(top_-low)*r_/.16)))
        if v == "floe_drift_cairn": G = fl_grid(P_, w_, s_, r_*90, .12, (.03, .03)); fl_ends(mb, G, "#A4B4D0", .012, r_*50); fl_wear(out, br, G, 0, None, b["twist"]); continue
        w_[-1] = min(w_[-1], .004); b["p"], b["r"] = P_, w_; mt.tube(out, b, s_, 1, 2., None, joints=joints)
    k = len(mb.v); mb.v += [Vector([float(z) for z in p]) for p in out.v]; mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]
    for f in out.f: mb.f.append([k+i for i in f]); mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f]); mb.m.append(BARK_SLOT[NOW["bark"]]); mb.sm.append(True)
    return k, out.n

def fl_hook():
    """bark_add nasce dopo questo file: lo si avvolge quando parte il primo pezzo."""
    plain = globals()["bark_add"]
    if getattr(plain, "floe", False): return
    def go(mb, v, lod): return fl_bark_add(mb, v, lod) if v in FL_BARK else plain(mb, v, lod)
    go.floe = True; globals()["bark_add"] = go

def fl_piece(f_):
    def go(R): fl_hook(); return f_(R)
    return go

def fl_stump(kind):
    def go(R):
        """Il ceppo di floe_wood.py con gli stessi sorteggi: stesse misure e stesso contorno, piede che si allarga in costole morbide e corteccia vera."""
        import numpy as np
        fl_hook(); mb = MB(); a_ = kind == 'a'; H = 1.3 if a_ else 1.15; rows, n = fl_tubes("floe_stump")[1][C.lod]; Z = np.interp(np.linspace(0, 1, rows), (0, .45, 1), (-.15, .42, H))
        K = np.array([-.15, .12, .40, H*.7, H]); W_ = np.array([.98, .80, .66, .60, .62]); from scipy.interpolate import PchipInterpolator; width = PchipInterpolator(K, W_); G = []
        for z in Z:
            row = []
            for i in range(n):
                g = 6.2832*i/n; c, s = math.cos(g), math.sin(g); low = max(0., 1-max(z, 0)/H); q = float(width(z))*(1+.10*n3((c*2.2, s*2.2, 4 if a_ else 8), 1.))*(1+(.02+.10*low*low)*math.cos(8*g+1.3*n3((c*1.5, s*1.5, z*.8), 1.))+.04*n3((c*3, s*3, z*1.6), 1.))
                row.append((c*q, s*q, z+(.05*n3((c*2, s*2, 1), 1.) if z == Z[-1] else 0)))
            G.append(row+[row[0]])
        G = np.array(G); FL_STUMP.update(G=G, p=np.array([(0, 0, z) for z in Z]), r=np.array([np.linalg.norm(q[:-1, :2], axis=1).mean() for q in G]))
        top = [Vector(tuple(p)) for p in G[-1][:-1]]; mid = Vector((0, 0, H+.02)); fl_face(mb, top, (0, 0, 1), '#A4B4D0' if a_ else '#7A8494', L3(10, 4, 2), .012 if a_ else .035, 3.)
        if a_:
            if C.lod < 2: q = n//12; cord(mb, [mid+Vector((0, 0, .004)), mid.lerp(top[q], .45)+Vector((.03, -.02, .004)), mid.lerp(top[q], .8)], .007, '#5A4A38')
            snow_heap(mb, R, -.20, .22, .30, .17, .07, -40, H+.02)
        else:
            for i in range(L3(11, 7, 4)): a = 2.4*i; q = .50*math.sqrt(i/L3(11, 7, 4)); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, H+.02), .17, '#6E9474', .5, .05)
            m = L3(36, 20, 10)
            for i in range(0, m, 2): moss(mb, R, top[i*n//m]+Vector((0, 0, -.02)), .09, '#7BA383', .5, .12)
        roots(mb, R, 0, 0, .62, 8, 1.05, .50, DEAD); icy_foot(mb, R, 1.35, 5 if a_ else 7, .5, 9)
        return mb, [((-.65, -.65, -.2), (.65, .65, H))]
    return go
for n_ in FL_BARK: ALL[n_] = fl_piece(ALL[n_]) if not n_.startswith("floe_stump") else no_skirt(fl_stump(n_[-1]))
