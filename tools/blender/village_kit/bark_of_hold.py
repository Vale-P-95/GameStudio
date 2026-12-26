# ---------- Scrivenhold: alberelli in vaso, viti, edere e l'alberello del mastio con la corteccia vera
# Fuori dal giro: travi, pali, graticci e legna tagliata, che restano legno segato.
# I sorteggi non cambiano: chiome, foglie, muri e collisioni restano dove erano. Le quote e i raggi sono in metri.
HOLD_POTS = ("hold_topiary_a", "hold_topiary_b")
HOLD_VINES = ("hold_pergola", "hold_trellis", "hold_arch_garden_pergola", "hold_arch_cloister_bay_a", "hold_arch_cloister_bay_b", "hold_arch_cloister_corner",
              "hold_arch_scholar_a", "hold_arch_scholar_b", "hold_arch_scholar_c", "hold_shop_inks", "hold_shop_binder", "hold_shop_seals", "hold_shop_lamps", "hold_shop_maps")
BARK_OF.update({n_: "linden_city" for n_ in HOLD_POTS+HOLD_VINES}); BARK_OF["castle_keep"] = "thorn_plains"                 # il mastio sta nelle Pianure: la' il tiglio non e' in memoria, il biancospino si'
BARK_LOGS.update({n_: None for n_ in HOLD_POTS})
HOLD_IVY = "#5E4A36"                                                                               # tinta del tralcio dipinto da sch_ivy
HOLD_KEEP = (.031, .061)                                                                           # raggio del piede, sotto terra, perche' il fusto resti anche al secondo e al terzo livello
HOLD_NOW = {"tree": False}
class HoldWood(int): pass                                                                          # segno sulle facce del legno liscio: restano nel pezzo finche' line_backs ha fatto la fodera, poi se ne vanno
# Altri pezzi sono entrati in mezzo dopo che questi erano stati approvati: qui tengono il seme con cui sono nel gioco, senno' foglie e tralci cambiano posto.
SEED_AT.update({"hold_topiary_a": 211, "hold_topiary_b": 212, "hold_arch_cloister_bay_a": 731, "hold_arch_cloister_bay_b": 732, "hold_arch_cloister_corner": 733, "hold_arch_garden_pergola": 741, "hold_arch_scholar_a": 744,
                "hold_arch_scholar_b": 745, "hold_arch_scholar_c": 746, "hold_shop_inks": 597, "hold_shop_binder": 598, "hold_shop_seals": 599, "hold_shop_lamps": 600, "hold_shop_maps": 601})

def hold_ashlar():
    """I conci di hold.py: coast_land.py, caricato dopo, usa lo stesso nome per altro, e i vasi non si costruivano piu'."""
    import ast
    s_ = open(f"{HERE}/hold.py").read(); d_ = {**globals()}; exec(ast.unparse(next(n for n in ast.parse(s_).body if getattr(n, "name", "") == "ashlar")), d_); return d_["ashlar"]

def hold_mark(mb, k):
    for i in range(k, len(mb.f)): mb.sm[i] = HoldWood(mb.sm[i])

def hold_stem(mb, a, b, r0, r1):
    """Un pezzo di tralcio: prosegue quello appena fatto, o nasce dal punto piu' vicino di un altro."""
    a, b = mb.M @ Vector(a), mb.M @ Vector(b); last = LIMBS_[-1] if LIMBS_ and LIMBS_[-1].get("vine") else None
    if not last or (Vector(last["p"][-1])-a).length > .001:
        near = min((((Vector(q)-a).length, i, k) for i, l_ in enumerate(LIMBS_) if l_.get("vine") for k, q in enumerate(l_["p"]) if k), default=(9., 0, 0)); born = near[0] < .06
        if born and near[2] == len(LIMBS_[near[1]]["p"])-1: last = LIMBS_[near[1]]; last["fit"] = min(1., last["r"][-1]/r0); LIMBS_.remove(last); LIMBS_.append(last)   # nato in cima a un tralcio finito: e' lo stesso tralcio che continua
        else:
            last = {"p": [tuple(a)], "r": [r0], "twist": 0., "vine": True, "fit": 1.}
            if born: q = LIMBS_[near[1]]; last.update(fit=min(1., .9*q["r"][near[2]]/r0), born=True); last["p"].insert(0, q["p"][near[2]]); last["r"] = [r0*last["fit"]]*2   # un ramo non e' mai piu' grosso di chi lo porta
            LIMBS_.append(last)
    last["p"].append(tuple(b)); last["r"].append(r1*last["fit"])

_hold_twig = twig
def twig(mb, a, b, r0, r1):
    if NOW["piece"] not in HOLD_VINES+("castle_keep",) or (r0, r1) == (.008, .005): return _hold_twig(mb, a, b, r0, r1)    # cosi' sono gli steli della lavanda
    k = len(mb.f); _hold_twig(mb, a, b, r0, r1); hold_mark(mb, k); hold_stem(mb, a, b, r0, r1)

_hold_poly = sch_poly
def sch_poly(mb, pts, r=.028, col=SCH_IRON):
    if NOW["piece"] not in HOLD_VINES or col != HOLD_IVY: return _hold_poly(mb, pts, r, col)
    k = len(mb.f); _hold_poly(mb, pts, r, col); hold_mark(mb, k)
    for i, (a, b) in enumerate(zip(pts, pts[1:])): hold_stem(mb, a, b, r*(1.15-.6*i/len(pts)), r*(1.15-.6*(i+1)/len(pts)))

_hold_tree = tree
def tree(mb, *a, **k):
    HOLD_NOW["tree"] = NOW["piece"] == "castle_keep"
    try: return _hold_tree(mb, *a, **k)
    finally: HOLD_NOW["tree"] = False

_hold_log = log
def log(mb, R, a, b, r0, r1=None, *q, **k):
    """Nel mastio sono rami i tronchetti tinti di crag_tree e quelli di tree, che non hanno tinta e si riconoscono da chi li costruisce."""
    if NOW["piece"] != "castle_keep" or not (HOLD_NOW["tree"] or getattr(mb, "t", None) == hx("#7A5F48")): return _hold_log(mb, R, a, b, r0, r1, *q, **k)
    f0 = len(mb.f); out = _hold_log(mb, R, a, b, r0, r1, *q, **k); hold_mark(mb, f0); a, b = tuple(mb.M @ Vector(a)), tuple(mb.M @ Vector(b)); last = LIMBS_[-1] if LIMBS_ else None
    if last and (Vector(last["p"][-1])-Vector(a)).length < .01: last["p"].append(b); last["r"].append(r1 or r0)
    else: LIMBS_.append({"p": [a, b], "r": [r0, r1 or r0], "twist": 0.})
    return out

_hold_backs = line_backs
def line_backs(mb, v):
    """La fodera cambierebbe anche sul resto se il legno liscio mancasse: la si calcola con il legno al suo posto, poi si toglie il legno e la sua fodera."""
    n0 = len(mb.f); n = _hold_backs(mb, v); wood = {k for k in range(n0) if isinstance(mb.sm[k], HoldWood)}
    if not wood: return n
    from mathutils.kdtree import KDTree
    P_ = [Vector(p) for p in mb.v]; mid = lambda f: sum((P_[i] for i in f), Vector())/len(f); own = KDTree(len(wood))
    for q, k in enumerate(wood):
        f = mb.f[k]; N = sum((P_[a].cross(P_[b]) for a, b in zip(f, list(f[1:])+list(f[:1]))), Vector()).normalized(); own.insert(mid(f)-N*.012, q)
    own.balance(); keep = [k for k in range(len(mb.f)) if k not in wood and (k < n0 or own.find(mid(mb.f[k]))[2] > .0003)]
    for A_ in ("f", "uv", "m", "sm"): L = getattr(mb, A_); setattr(mb, A_, [L[i] for i in keep])
    used = sorted({i for f in mb.f for i in f}); mp = {j: i for i, j in enumerate(used)}; mb.v = [mb.v[j] for j in used]; mb.c = [mb.c[j] for j in used]; mb.f = [[mp[i] for i in f] for f in mb.f]
    return n

def hold_round(l_, times):
    """Ammorbidisce la spezzata: stessi punti, curva continua."""
    n = len(l_["p"])-1; r_ = l_["r"]; Q = catmull(l_["p"], n*times)
    l_["r"] = [lerp(r_[min(i//times, n-1)], r_[min(i//times, n-1)+1], i/times-min(i//times, n-1)) for i in range(n*times+1)]; l_["p"] = [tuple(q) for q in Q]

def hold_far_stem(mb):
    """Da lontano il gambo dell'alberello e' un prisma a cinque lati con la stessa corteccia: un fusto intero peserebbe quattro volte tanto."""
    a, b, k = Vector(LIMBS_[0]["p"][0]), Vector(LIMBS_[0]["p"][-1]), len(mb.v); high = (b-a).length/.6                          # .6 m: altezza del disegno su un fusto cosi' sottile
    for p, r in ((a, LIMBS_[0]["r"][0]), (b, LIMBS_[0]["r"][-1])):
        for i in range(5): mb.v.append(p+Vector((math.cos(i*1.2566)*r, math.sin(i*1.2566)*r, 0))); mb.c.append((0., 1., 1.))
    for i in range(5): j = (i+1) % 5; mb.f.append([k+i, k+j, k+5+j, k+5+i]); mb.uv.append([(i/5, 0.), ((i+1)/5, 0.), ((i+1)/5, high), (i/5, high)]); mb.m.append(BARK_SLOT[NOW["bark"]]); mb.sm.append(True)

def hold_finish(fn, piece):
    if fn.__name__ == "build_one": fn = fn.__closure__[0].cell_contents                             # questi pezzi hanno gia' il ciuffo nascosto: scrivenhold_tuft ne metterebbe un secondo, che si vede
    def go(R):
        global ashlar
        late_ = ashlar; ashlar = hold_ashlar() if piece in HOLD_POTS else late_
        try: out = fn(R)
        finally: ashlar = late_
        if piece.startswith("hold_shop_"):                                                         # ng1_fit ha gia' ristretto il resto della bottega con queste misure
            fit = lambda p: tuple(q*w for q, w in zip(p, (.935, .885, .94)))
            for l_ in LIMBS_: l_["p"] = [fit(p) for p in l_["p"]]
        if piece in HOLD_POTS and C.lod == 2: hold_far_stem(out[0]); LIMBS_.clear()
        for l_ in LIMBS_:
            if piece in HOLD_POTS: hold_round(l_, 6); continue
            if len(l_["p"]) > 2: hold_round(l_, 4 if not l_.get("vine") else 1 if piece == "castle_keep" else 2)      # sul mastio i tralci sono decine: pochi giri ciascuno
            if not l_.get("vine"): l_["r"][-1] = min(l_["r"][-1], .012); continue
            if not l_.get("born"): x, y, z = l_["p"][0]; l_["p"].insert(0, (x, y, z-.08)); l_["r"].insert(0, l_["r"][0])
            l_["r"][-1] = .003
        if LIMBS_ and piece != "castle_keep":                                                      # il fusto maggiore scende da solo di 45 cm: qui parte piu' in alto di altrettanto, e il piede resta dov'era
            t_ = max(LIMBS_, key=lambda b: b["r"][0]*len(b["p"]))
            if t_.get("vine"):
                z = t_["p"][0][2]+.45; k = next((i for i, q in enumerate(t_["p"]) if q[2] > z), 1); t_["p"], t_["r"] = [(*t_["p"][k][:2], z)]+t_["p"][k:], [t_["r"][0]]+t_["r"][k:]
        if C.lod:
            for l_ in LIMBS_:
                if piece in HOLD_POTS or l_.get("vine"): l_["r"][0] = max(l_["r"][0], HOLD_KEEP[C.lod-1])
        return out
    return go
for n_ in HOLD_POTS+HOLD_VINES+("castle_keep",): ALL[n_] = hold_finish(ALL[n_], n_)
