import numpy as np
# ---------- legni di mare e ceppi dei Narrows con la corteccia vera (design/art/cortecce-per-terra.md)
# I tronchi a terra non sono alberi in piedi: niente fusto che scende sotto terra e niente piede svasato. Qui ogni legno e' un tubo
# con il rilievo inciso; il capo rotto mostra il legno chiaro a schegge, il ramo sottile finisce a punta. Rocce, corde, erba e collisioni restano quelle.
NR_PIECES = {"coast_driftlog": "cedar_salt", "coast_driftroot": "cedar_salt", "coast_ruin_arch": "cedar_salt", "coast_late_tideline": "cedar_salt", "coast_stump": "pine_coast"}   # cortecce gia' indossate dai cedri e dai pini del ciglio
BARK_OF.update(NR_PIECES); BARK_LOGS["coast_late_tideline"] = {"#C9B08E"}
SEED_AT.update({"coast_ruin_arch": 511, "coast_driftlog": 512, "coast_driftroot": 513, "coast_stump": 514})   # i semi con cui i pezzi stanno nel gioco (pezzi nuovi in lista li avevano spostati): sassi, erba e radici restano dove sono
NR_LIMBS = []                                                                                       # legni del pezzo in corso: punti, raggi, tipo dei due capi
NR_SIDES, NR_WOOD = ((26, 14, 6), (11, 6, 3)), "#C7A67C"                                             # lati di tronco e rami per livello, tinta del legno rotto
NR_CUT = {"coast_driftlog": 6200, "coast_driftroot": 6500, "coast_ruin_arch": 1800, "coast_late_tideline": 2600, "coast_stump": 7600}   # triangoli del rilievo inciso nel tronco

_nr_silver_log = silver_log
def silver_log(mb, R, pts, r0, r1, col=DRIFT_P):
    """Stessi sorteggi di sempre; nei pezzi di NR_PIECES il legno va fra i tubi con la corteccia."""
    if NOW["piece"] not in NR_PIECES or not NOW["bark"]: return _nr_silver_log(mb, R, pts, r0, r1, col)
    _nr_hook(); was = NOW["bark"]; NOW["bark"] = None
    try: _nr_silver_log(MB(), R, pts, r0, r1, col)
    finally: NOW["bark"] = was
    NR_LIMBS.append({"p": [tuple(mb.M @ Vector(p)) for p in pts], "r": [lerp(r0, r1, i/(len(pts)-1)) for i in range(len(pts))], "ends": ["break" if r >= .05 else "tip" for r in (r0, r1)]})

_nr_lathe = lathe
def lathe(mb, prof, *a, **k):
    """Il corpo del ceppo cavo diventa un tronco; la cavita' e' il suo capo di sopra."""
    if NOW["piece"] != "coast_stump" or not NOW["bark"] or getattr(mb, "t", None) != hx("#9A7A58"): return _nr_lathe(mb, prof, *a, **k)
    _nr_hook(); NR_LIMBS.append({"p": [(0, 0, z) for z in (-.22, 0, .08, .16, .3, .5, .7, .86)], "r": [.58, .52, .455, .40, .35, .33, .335, .345], "ends": ["open", "hollow"], "straight": True})
    if C.lod:                                                                                       # da lontano i quattro giri di corda sono una fascia sola, cosi' non spariscono
        with tint(mb, ROPE): _nr_lathe(mb, [(.33, .45, .7), (.385, .475, .95), (.385, .56, 1.05), (.385, .645, 1.05), (.33, .67, .8)], PLASTER, n=L3(0, 14, 7))

def _nr_path(limb, lod):
    """Curva del legno con i nodi: punti e raggi fitti; la punta si chiude da sola."""
    step = (.045, .16, .42)[lod]; P_ = [Vector(p) for p in limb["p"]]; long = sum((b-a).length for a, b in zip(P_, P_[1:])); thick = max(limb["r"])
    m = max((6, 3, 2)[lod], round(long/(step*(1. if thick > .15 else .9)))); Q = np.array([tuple(q) for q in (P_ if limb.get("straight") and lod == 2 else en_path(P_, m))]); r = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(P_)), limb["r"])
    if limb.get("straight"): r = np.interp(Q[:, 2], [p.z for p in P_], limb["r"])
    if limb.get("straight") and lod: r = r*(1-.12*np.exp(-((Q[:, 2]-.56)/.14)**2))                    # da lontano la corda ha pochi lati: il ceppo si stringe perche' non la inghiotta
    if NOW["piece"] == "coast_driftlog" and thick > .15:                                             # sotto le tre corde il tronco e' piu' stretto e centrato: la fune resta fuori
        near = np.exp(-((Q[:, 0]-.6)/.24)**2); Q[:, 1] *= 1-near; Q[:, 2] += (.25-Q[:, 2])*near; r = r*(1-.10*near)
    sd = Q[0][0]*5.1+Q[-1][1]*3.7
    if lod == 0: r = r*[1+.07*n3((i*step*4.1, sd, 2), 1.) for i in range(len(r))]
    for e, kind in enumerate(limb["ends"]):
        if kind not in ("tip", "dome"): continue
        i = -e; d = Q[i]-Q[1 if e == 0 else -2]; d = d/np.linalg.norm(d); prof = ((.55, .72), (1.6, .34), (2.6, .02)) if kind == "tip" else ((.24, .88), (.36, .55), (.40, .02))
        prof = prof if lod == 0 else prof[-1:]; tail = [Q[i]+d*r[i]*a for a, _ in prof]; thin = [r[i]*b for _, b in prof]
        Q, r = (np.vstack([Q, tail]), np.r_[r, thin]) if e else (np.vstack([tail[::-1], Q]), np.r_[thin[::-1], r])
    return Q, r

def _nr_break(mb, c, d, a, b, r, lod, sd, kind, lump):
    """Capo rotto: corona di schegge di legno chiaro dentro il bordo della corteccia, oppure la cavita' del ceppo."""
    rg = random.Random(sd); full = 40 if kind == "hollow" else 28; n = (full if r > .12 else 14, 12 if kind == "hollow" else 8 if r > .12 else 5, 6 if kind == "hollow" else 4)[lod]
    jag = [(rg.uniform(.25, .55)+.75*rg.random()**4 if (i+(i//7)) % 2 else rg.uniform(0, .22))*(.65+.35*math.sin(i*.9+sd)) for i in range(full)]   # una scheggia ogni due punti
    # (raggio, distanza dal bordo, quanto pesano le schegge, tinta)
    if kind == "hollow": rows = ((.84, -.12, 0, .75), (.88, -.012, .055, 1.10), (.80, -.03, .085, 1.18), (.70, -.09, .03, .78), (.62, -.30, 0, .46), (.50, -.38, 0, .34), (0, -.36, 0, .30)); s = 1.
    elif kind == "dome": rows = ((.88, .0, 0, .55), (.73, .50, .38, 1.02), (.56, .44, .08, .66), (.43, .54, .55, 1.14), (.33, .44, .08, .70), (.17, .54, .45, 1.10), (0, .46, 0, .72)); s = r   # cuore spaccato della ceppaia, in mezzo alle radici
    else: rows = ((.84, -.45, 0, .60), (.87, -.04, .80, 1.12), (.77, -.06, .10, .62), (.62, .06, 1.15, 1.16), (.50, -.02, .10, .66), (.28, .10, .95, 1.10), (0, .05, 0, .70)); s = r
    if lod == 1 and kind != "hollow": rows = [rows[i] for i in (0, 1, 2, 3, 6)]
    if lod == 2: rows = [rows[i] for i in ((0, 1, 3, 6) if kind == "hollow" else (0, 1, 6))]
    vs, us, cs = [], [], []
    for q, (k, off, j, sh) in enumerate(rows):
        for i in range(n+1):
            g = 2*math.pi*(i % n)/n; w = jag[int((i % n)*full/n+q*6) % full]; o = off*s+j*w*s; p = c+d*o+(a*math.cos(g)+b*math.sin(g))*r*k*lump(g)*(1-.10*w*(q == 2))
            vs.append(p); us.append(uv(PLASTER, .1+.25*tri_wave(i/n*2), .1+.6*k)); cs.append(sh*(.80+.35*w)*(1+.10*rg.uniform(-1, 1)))
    m = n+1
    with tint(mb, NR_WOOD): mb.add(vs, [(q*m+i, q*m+i+1, (q+1)*m+i+1, (q+1)*m+i) for q in range(len(rows)-1) for i in range(n)], us, cs, smooth=False)

def _nr_tube(mb, out, limb, lod, joints, br, budget):
    """Un legno: griglia di anelli con il bordo della corteccia strappato, poi il rilievo inciso."""
    Q, r = limb["p"], limb["r"]; big = limb.get("trunk"); sides = NR_SIDES[0 if big else 1][lod]; coat = out.coat; rows = len(Q); sd = int(abs(Q[0][0]*911+Q[-1][1]*577+Q[-1][0]*353))
    girth = math.tau*float(np.mean(r)); tiles = max(1, round(girth/coat.wide)); tall = 2*max(girth/tiles, .3*coat.wide); s_, at = None, 0.; v, n, u, c = [], [], [], []
    dome = limb["ends"][1] == "dome"; lump_ = lambda g, q: 1+(.05*math.cos(3*g+sd+q*1.7)+.035*math.cos(2*g-sd*.7+q*2.9) if big and lod < 2 else 0.)
    for i in range(rows):
        d = Vector(Q[min(i+1, rows-1)]-Q[max(i-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)).normalized() if s_ else d.orthogonal().normalized(); t = d.cross(s_); at += float(np.linalg.norm(Q[i]-Q[i-1])) if i else 0.
        rim = 0. if lod == 2 else (-1. if i == 0 else 1.)*(limb["ends"][0 if i == 0 else 1] in ("break", "hollow")) if i in (0, rows-1) else 0.
        for k in range(sides+1):
            g = math.tau*k/sides; o = s_*math.cos(g)+t*math.sin(g); lump = lump_(g, at)
            torn = rim*min(.09, r[i]*.45)*(n3((math.cos(g)*2.6, math.sin(g)*2.6, sd % 50), 1.)-.15); p = Vector(Q[i])+o*r[i]*lump+d*torn
            v.append(tuple(p)); n.append(tuple((o*(r[i]/r[-4 if lod == 0 else -2])+d*(1-r[i]/r[-4 if lod == 0 else -2])).normalized() if dome and i > rows-(4 if lod == 0 else 2) else o)); u.append((k/sides*tiles+limb.get("twist", 0.)*at, (at+torn)/tall)); c.append((0., min(1., .60+.22*(o.z+1)+.25*min(1., max(0., p.z))), min(1., max(0., p.z/1.2)), 1.))
        for e, kind in enumerate(limb["ends"]):
            if i == e*(rows-4 if lod == 0 else rows-2) and kind == "dome": _nr_break(mb, Vector(Q[i]), d, s_, t, float(r[i]), lod, sd+e, kind, lambda g: 1.)
            if i == e*(rows-1) and kind in ("break", "hollow"): _nr_break(mb, Vector(Q[i]), d if e else -d, s_, t if e else -t, float(r[i]), lod, sd+e, kind, lambda g, q=at, flip=e: lump_(g if flip else -g, q))
    w = sides+1; f = [(i*w+k, i*w+k+1, (i+1)*w+k+1, (i+1)*w+k) for i in range(rows-1) for k in range(sides)]; v, n = np.array(v), np.array(n); cut = lod == 0 and budget
    if not cut: v, n, _ = joints.join(limb, v, n)
    start = len(out.v); out.add(v, n, u, c, f)
    if cut: br.roughen(out, start, rows, sides, coat, budget, 1e3, max(.011, girth/170), lambda p, m: joints.join(limb, p, m))

def _nr_add(mb, v, lod):
    """Come bark_add, per i legni a terra."""
    mt, br, lj = _tree_tools(); name = NOW["bark"]; coat = br.Bark(mt.BARKS, name); limbs = NR_LIMBS+[{"p": b["p"], "r": b["r"], "ends": ["open", "tip"]} for b in LIMBS_]; NR_LIMBS.clear(); LIMBS_.clear()
    if v == "coast_driftroot": limbs[0]["ends"][1] = "dome"; [b.update(ends=["open", "tip"]) for b in limbs[1:]]
    if v == "coast_stump": [b.update(ends=["open", "tip"]) for b in limbs[1:]]
    if v == "coast_driftlog": [b.update(ends=["open", "tip"]) for b in limbs[1:]]
    if v == "coast_driftroot":                                                                       # le radici partono in cerchio dalla ceppaia, non tutte dal suo centro
        limbs[0].update(p=[(-1.0, 0, .22), (-.5, 0, .28), (-.02, 0, .37), (.35, 0, .51)], r=[.22, .235, .27, .315])   # stesso tronco, senza il ginocchio prima della ceppaia
        for b in limbs[1:]: p, q = Vector(b["p"][0]), Vector(b["p"][1]); o = Vector((0, q.y-p.y, q.z-p.z)).normalized(); b["p"][0] = tuple(p+o*.15-Vector((.05, 0, .02)))
    elif v != "coast_stump":                                                                         # un ramo nasce dentro il tronco: il fondo aperto non esce dall'altro lato
        axis = [np.array(q) for q in limbs[0]["p"]]
        for b in limbs[1:]:
            q = np.array(b["p"][0]); near = min((a+(e-a)*np.clip((q-a)@(e-a)/((e-a)@(e-a)), 0, 1) for a, e in zip(axis, axis[1:])), key=lambda z: np.linalg.norm(z-q)); b["p"][0] = tuple(near); b["r"][0] *= .9
    limbs[0]["trunk"] = True; limbs[0]["twist"] = .10 if name == "cedar_salt" else 0.
    for b in limbs: b["p"], b["r"] = _nr_path(b, lod)
    joints = lj.Joints(limbs, float(max(limbs[0]["r"]))); joints.web *= .72 if v == "coast_driftroot" else 1.; out = mt.Mesh(coat, lod == 0)
    for b in limbs: _nr_tube(mb, out, b, lod, joints, br, NR_CUT[v] if b.get("trunk") else round(5200*float(np.mean(b["r"]))) if max(b["r"]) >= .08 else 0)
    k = len(mb.v); mb.v += [Vector([float(z) for z in p]) for p in out.v]; mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]   # rosso 0: niente vento
    for f in out.f: mb.f.append([k+i for i in f]); mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f]); mb.m.append(BARK_SLOT[name]); mb.sm.append(True)
    return k, out.n

def _nr_hook():
    """bark_add nasce dopo questo file: si avvolge al primo legno raccolto."""
    global bark_add
    if getattr(bark_add, "narrows", False): return
    plain = bark_add
    def bark_add(mb, v, lod): return _nr_add(mb, v, lod) if v in NR_PIECES and NR_LIMBS else plain(mb, v, lod)
    bark_add.narrows = True
