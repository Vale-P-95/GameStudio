# ---------- legno morto delle Pianure con la corteccia vera (tavole 119, 120; design/art/cortecce-per-terra.md)
# Tronco caduto, ceppo e groviglio di radici: stesso scheletro, stesso seme e stesso ordine dei sorteggi di hollow_plains_deadwood.py.
# Il fusto si costruisce partendo dal capo rotto: li' il tubo e' aperto e il suo bordo si chiude con una faccia di legno chiaro
# con gli anelli; l'altro capo finisce nella calotta di corteccia, sotto le radici o sotto terra.
BARK_OF.update(fallen_trunk="oak_dry", old_stump="oak_plains", root_tangle="oak_dry")
BARE.update(("fallen_trunk", "old_stump", "root_tangle"))                                          # l'erba ai piedi e' gia' nel pezzo
# lati del fusto e lati massimi dei rami per livello, triangoli del rilievo, anelli dei rami; cut = il fusto ha un capo rotto
PL_BARK = {"fallen_trunk": dict(trunk=(22, 12, 7), limb=(16, 6, 4), relief=7000, times=2, skip=(1, 2, 3), cut=.045),
           "old_stump": dict(trunk=(22, 10, 7), limb=(11, 5, 4), relief=3600, times=1, skip=(1, 4, 4), cut=.022),
           "root_tangle": dict(trunk=(12, 6, 4), limb=(18, 6, 4), relief=0, times=2, skip=(1, 2, 3), cut=0)}
_road, _entry = (open(f"{HERE}/../hollow_plains_{q}.py", encoding="utf-8").read() for q in ("roadside", "entry"))
PL = dict(globals(), K=globals(), STRAW=[rect(320*k+64, 3200, 128, 768) for k in range(4)])         # pietra scalpellata ed erba piumata: le primitive di prima, in uno spazio loro
for s_, a_, b_ in ((_road, "def cube_sphere", "\ndef tuft"), (_road, "def ear", "\ndef flag"), (_entry, "def grass_clump", "\ndef rubble")): exec(compile(s_[s_.index(a_):s_.index(b_)], "legno_pianure", "exec"), PL)

def pl_grass(mb, R, rx, ry, count, h):
    PL["LOD"] = C.lod
    for i in range(count):
        a = 2*math.pi*i/count+R.uniform(-.3, .3)
        PL["grass_clump"](mb, R, rx*math.cos(a), ry*math.sin(a), 14, R.uniform(*h), spread=.10, ears=i % 4 == 0)

def pl_bough(mb, R, start, direction, length, radius, depth, spread=.7, along=None):
    """Ramo storto che si biforca: il primo figlio prosegue il padre senza interruzione, gli altri si innestano sul fianco."""
    p, d, r = Vector(start), Vector(direction).normalized(), radius; P_, W_ = along or ([p], [r])
    for _k in range(3): d = (d+Vector((R.uniform(-.35, .35), R.uniform(-.35, .35), R.uniform(-.12, .30)))).normalized(); p = p+d*length/3; r *= .84; R.random(); P_.append(p); W_.append(r)
    if depth <= (1 if C.lod == 2 else 0): R.random(); W_[-3:] = [w*k for w, k in zip(W_[-3:], (.92, .78, .58))]; P_.append(p+d*length*.35); W_.append(.006); _limb_path(mb, en_path(P_, len(P_)*3), W_); return
    for _k in range(R.choice((2, 2, 3))):
        side = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.1, .8))).normalized(); go = d*(1-spread)+side*spread; reach = length*R.uniform(.62, .8)
        pl_bough(mb, R, p, go, reach, r*(.95 if _k == 0 else .72), depth-1, spread, (P_, W_) if _k == 0 else None)

def pl_splinter(mb, W, a, b, w, out):
    """Scheggia di legno chiaro da a a b: larga w lungo la fibra dell'anello, sottile verso `out`, in punta quasi niente."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); o = (Vector(out)-d*Vector(out).dot(d)).normalized(); s_ = d.cross(o); er = ENDS[1]; vs, us, cs = [], [], []; rows = ((0, 1.), (.38, W.uniform(.72, .9)), (.74, W.uniform(.32, .5)), (1, .06)); rows = rows if C.lod == 0 else rows[::2]+rows[3:]; m = len(rows)-1
    for t, k in rows:
        side = s_*w*.16*W.uniform(-1, 1)*(0 < t < 1)
        for i, (x, y) in enumerate(((-1, -.3), (1, -.3), (1, .3), (-1, .3), (-1, -.3))): vs.append(a.lerp(b, t)+side+s_*x*w*k*.5+o*y*w*k*.5); us.append(uv(er, .36+.26*t, .74+.10*abs(2-i)/2)); cs.append(lerp(.74, 1., t))   # gli anelli dell'atlante, presi di lato, fanno la fibra
    mb.add(vs, [(j*5+i, j*5+i+1, j*5+i+6, j*5+i+5) for j in range(m) for i in range(4)]+[(m*5, m*5+1, m*5+2, m*5+3)], us, cs)

def pl_face(mb, W, rim, d, jag):
    """Chiude il bordo `rim` (punti in giro) con il legno: orlo scuro di corteccia, poi gli anelli dell'atlante, mossi di `jag` lungo d."""
    c = sum(rim, Vector())/len(rim); x = d.orthogonal().normalized(); y = d.cross(x); an = lambda p: math.atan2((p-c).dot(y), (p-c).dot(x)) % math.tau
    rim = sorted(rim, key=an); A = [an(p) for p in rim]; n = len(rim); m = min(n, L3(30, 11, 7)); er = W.choice(ENDS); sd = W.uniform(0, 90)
    def edge(g):
        k = next((i for i, q in enumerate(A) if q > g), 0); a, b = A[k-1], A[k]; return rim[k-1].lerp(rim[k], ((g-a) % math.tau)/max((b-a) % math.tau, 1e-6))
    def cell(g, k): return uv(er, .5+k*math.cos(g), .5+k*math.sin(g))
    vs, us, cs = list(rim), [cell(g, .475) for g in A], [.62]*n; G = [math.tau*i/m for i in range(m)]; rows = ((.93, .425, .95), (.62, .29, 1.), (.30, .14, 1.)) if C.lod == 0 else ((.90, .42, .97),)
    for k, r_, sh in rows:
        for g in G: p = c.lerp(edge(g), k); vs.append(p+d*(jag*(.35+1.5*n3((math.cos(g)*k*2.2, math.sin(g)*k*2.2, sd), 1.4)) if C.lod < 2 else .004)); us.append(cell(g, r_)); cs.append(sh)
    vs.append(c+d*jag*.5); us.append(cell(0, 0)); cs.append(1.); F = []; i = j = 0
    while i < n or j < m:                                                                          # cucitura fra il bordo fitto e il primo anello
        if j >= m or (i < n and (A[(i+1) % n]+math.tau*(i+1 >= n)) <= G[(j+1) % m]+math.tau*(j+1 >= m)): F.append((i % n, (i+1) % n, n+j % m)); i += 1
        else: F.append((i % n, n+(j+1) % m, n+j % m)); j += 1
    for q in range(len(rows)-1): F += [(n+q*m+i, n+q*m+(i+1) % m, n+(q+1)*m+(i+1) % m, n+(q+1)*m+i) for i in range(m)]
    e = n+(len(rows)-1)*m; F += [(e+i, e+(i+1) % m, len(vs)-1) for i in range(m)]
    mb.add(vs, F, us, cs)

def pl_rim(out, p0, r0):
    """Bordo aperto di una maglia attorno al punto p0: i vertici degli spigoli con una faccia sola, senza doppioni."""
    key = [tuple(round(float(q), 5) for q in p) for p in out.v]; count = {}
    for f in out.f:
        ids = [key[i] for i in f]
        for a, b in zip(ids, ids[1:]+ids[:1]):
            if a != b: e = (a, b) if a < b else (b, a); count[e] = count.get(e, 0)+1
    return [Vector(q) for q in {p for e, k in count.items() if k == 1 for p in e} if (Vector(q)-p0).length < r0*1.9]

def pl_bark_add(mb, v, lod):
    """Come bark_add, ma il fusto e' la prima membra raccolta, puo' stare coricato (niente piede svasato) e il suo primo capo si chiude col legno."""
    import numpy as np
    mt, br, lj = _tree_tools(); name, S = NOW["bark"], PL_BARK[v]; coat = br.Bark(mt.BARKS, name); out = mt.Mesh(coat, lod == 0 and S["relief"] > 0)
    B_ = [{"p": np.array(b["p"], float), "r": np.array(b["r"], float), "twist": b["twist"]} for b in LIMBS_]; B_[0].update(trunk=True, aloft=v != "old_stump")
    top = max(q[2] for b in LIMBS_ for q in b["p"]); wide = float(B_[0]["r"].max()); joints = lj.Joints(B_, wide); rough = br.roughen
    br.roughen = lambda mesh, start, rows, sides, bark, budget, *q: rough(mesh, start, rows, sides, bark, S["relief"], *q)
    try:
        for b in B_:
            r_ = float(b["r"][0]); tr = b.get("trunk"); sides = S["trunk"][lod] if tr else max(3, round(S["limb"][lod]*min(1., .35+r_*4)))
            if r_ >= BARK_THIN[lod]: mt.tube(out, b, sides, 1 if tr and lod < 2 else S["skip"][lod], top, None, joints=joints, times=S["times"] if lod == 0 and r_ > .05 and not tr else 1)
            if tr and S["cut"]: rim = pl_rim(out, Vector(B_[0]["p"][0]), float(B_[0]["r"][0]))
    finally: br.roughen = rough
    if S["cut"]: pl_face(mb, random.Random(5), rim, (Vector(B_[0]["p"][0])-Vector(B_[0]["p"][1])).normalized(), S["cut"])
    k = len(mb.v); mb.v += [Vector([float(z) for z in p]) for p in out.v]; mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]
    for f in out.f: mb.f.append([k+i for i in f]); mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f]); mb.m.append(BARK_SLOT[name]); mb.sm.append(True)
    return k, out.n

def pl_start(seed):
    """Prepara il pezzo; bark_add nasce dopo questo file, quindi la deviazione per questi tre pezzi si mette al primo uso."""
    global bark_add
    if not getattr(bark_add, "plains", False):
        plain = bark_add; bark_add = lambda mb, v, lod: pl_bark_add(mb, v, lod) if v in PL_BARK else plain(mb, v, lod); bark_add.plains = True
    return MB(), random.Random(seed)

def fallen_trunk(_):
    """Tronco abbattuto dal vento: 3,5 m, capo sottile spezzato, tre rami monchi e le radici scalzate all'altro capo."""
    mb, R = pl_start(281); R.random(); R.random()                                                   # i due tronchetti di prima consumavano un sorteggio ciascuno
    _limb_path(mb, en_path([(1.6, .10, .34), (.70, .03, .365), (-.22, -.05, .40), (-1.05, 0, .35), (-1.9, .05, .30)], 20), [.20, .25, .30, .32, .34])
    for x, d in ((-.9, (.1, -.5, .9)), (.3, (.3, .6, .8)), (1.0, (.5, -.3, .8))): pl_bough(mb, R, (x, 0, .52), d, .75, .085, 1)
    for i in range(7): a = 2*math.pi*i/7; pl_bough(mb, R, (-1.88, .05, .32), (-.6, math.cos(a), math.sin(a)+.25), .65, .10, 0)
    W = random.Random(17); n = L3(13, 6, 3)
    for i in range(n):                                                                              # schegge del capo spezzato, piu' lunghe da un lato
        a = 6.283*i/n+W.uniform(-.25, .25); k = W.uniform(.07, .155); o = Vector((0, math.cos(a), math.sin(a))); p = Vector((1.56, .097, .341))+o*k
        pl_splinter(mb, W, p, p+Vector((.07+.15*max(0, math.sin(a+.5))+W.uniform(0, .06), 0, 0))+o*W.uniform(-.02, .012), W.uniform(.035, .075), o)
    PL["LOD"] = C.lod; PL["rock"](mb, random.Random(3), (-1.97, .05, .31), (.52, .74, .70), (.52, .37, .26), sq=2.3, chips=5, rough=.22, ground=-.1, n=(9, 5, 3), region=TURF)   # terra rimasta fra le radici
    pl_grass(mb, R, 1.7, .55, 20, (.2, .5)); return mb, [((-2.0, -.33, 0), (1.6, .33, .66))]

def old_stump(_):
    """Ceppo spezzato: faccia con gli anelli, sette schegge sul bordo, otto radici che entrano nel terreno."""
    mb, R = pl_start(283); R.random(); flare = lambda z: 1+.62*math.exp(-max(z, 0)/.30)             # il piede svasato lo mette gia' il tubo: il raggio di partenza lo sconta
    P_ = [(.02, 0, .62), (.015, 0, .42), (.01, 0, .22), (.004, 0, .03), (0, 0, -.15), (0, 0, -.35)]; Q = en_path(P_, 15)
    _limb_path(mb, Q, [lerp(.44, .36, min(1, max(0, (q.z+.15)/.77)))/flare(q.z) for q in Q])
    for i in range(7):
        a = R.uniform(0, 6.28); z = .62+R.uniform(.05, .28); R.random(); W = random.Random(i)
        for q in range(L3(3, 1, 1)):                                                                # la scheggia di sempre e, da vicino, due piu' corte ai lati
            g = a+(0, .30, -.27)[q]*W.uniform(.8, 1.2); o = Vector((math.cos(g), math.sin(g), 0)); pl_splinter(mb, W, o*(.24+.03*q)+Vector((0, 0, .58)), o*.29+Vector((0, 0, lerp(.62, z, (1, .6, .4)[q]))), (.10, .075, .06)[q], o)
    for i in range(8):
        a = 2*math.pi*i/8+R.uniform(-.25, .25); c, s_ = math.cos(a), math.sin(a); mid = (c*.55, s_*.55, R.uniform(.05, .20)); R.random()
        _limb_path(mb, en_path([(c*.13, s_*.13, .40), mid, (c+R.uniform(-.2, .2), s_+R.uniform(-.2, .2), -.08)], 10), [.155, .112, .015]); R.random()
    pl_grass(mb, R, .75, .75, 14, (.18, .4)); return mb, box_pl(.8, .8, .65)

def box_pl(w, d, h): return [((-w/2, -d/2, 0), (w/2, d/2, h))]

def root_tangle(_):
    """Groviglio di radici che stringe un masso."""
    mb, R = pl_start(293)
    for i in range(6): a = 2*math.pi*i/6; go = (math.cos(a), math.sin(a), R.uniform(.1, .7)); pl_bough(mb, R, (0, 0, .12), go, R.uniform(.7, 1.1), .11, 1, .55)
    PL["LOD"] = C.lod; PL["rock"](mb, random.Random(R.random()), (0, 0, .12), (.75, .65, .40), (.93, .80, .62), sq=3.0, chips=8, ground=0.0, n=(9, 5, 3))
    pl_grass(mb, R, .8, .8, 12, (.18, .4)); return mb, box_pl(.8, .7, .4)

ALL.update(fallen_trunk=fallen_trunk, old_stump=old_stump, root_tangle=root_tangle)
