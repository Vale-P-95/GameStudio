# ---------- alberi unici dei villaggi con la corteccia vera (design/art/cortecce-per-terra.md)
# Il fusto, i rami e le radici di questi pezzi non usano piu' la cella liscia dell'atlante: diventano i tubi di
# tools/blender/trees, con innesti fusi, rilievo inciso nel fusto e la corteccia della loro terra.
# I sorteggi restano gli stessi, quindi chiome, foglie e collisioni non si spostano di un millimetro.
BARK_OF = {"mountain_cliff_pine": "pine_vales", "coast_brim_pine": "pine_coast", "floe_dead_tree": "driftwood",
           "mountain_blossom_tree": "cherry_vales", "mountain_cherry_a": "cherry_vales", "mountain_cherry_b": "cherry_vales",
           "mountain_mulberry": "ginkgo_vales", "mountain_mulberry_tree": "ginkgo_vales", "mountain_orchard_tree": "maple_gorge",
           "mountain_ruin_wall_tree": "thorn_plains", "mountain_wishing_tree": "maple_bent",
           "floe_bell_tree": "driftwood", "floe_willow_red": "driftwood", "floe_birch_gold": "birch_ice",
           "hold_arch_garden_tree": "linden_city", "marsh_wish_willow": "willow_marsh", "dead_tree": "oak_dry"}
WOOD_OF = {"#8A6644", "#54403A", "#8E6E4E", "#765640", "#5E4438", "#A8936F", "#9A8566", "#66472F", "#5E412C", "#4E3626", "#523826", "#704E34",   # tinte del legno vivo: con questi
           "#6A563E", "#DED8C8", "#96846A", "#6E5F4E", "#7A5A40"}                                                                             # colori un tubo e' un ramo, con gli altri resta un oggetto
MARKS_OF = {"#35231A", "#2E2A28", "#9A7856"}                                                        # venature, segni e nodi dipinti sul legno liscio: la corteccia vera li ha gia'
SEED_AT.update({"floe_bell_tree": 788, "floe_birch_gold": 860, "floe_willow_red": 859, "hold_arch_garden_tree": 742, "marsh_wish_willow": 511})   # i semi con cui questi pezzi stanno nel gioco
BARK_LOGS = {"hold_arch_garden_tree": {"#7A5A40"}}                                                   # pezzi in cui anche i tronchetti dritti di log() sono rami: tinte da prendere, None = tutte
for f_ in sorted(__import__("glob").glob(f"{HERE}/bark_of_*.py")): exec(compile(open(f_).read(), os.path.basename(f_), "exec"), globals())   # ceppi e tronchi caduti: un file per terra, che aggiunge voci a BARK_OF, BARK_LOGS, WOOD_OF
BARK_SLOT = {}                                                                                      # nome della corteccia -> superficie, nel gioco M_HP_Bark_<nome>
LIMBS_, NOW = [], {"bark": None, "piece": ""}                                                                    # membra raccolte dal pezzo in corso
BARK_SLIM = {"mountain_wishing_tree": .88}                                                         # legno piu' stretto dove nastri, targhe e corde gli girano attorno; senza piede svasato
BARK_SIDES, BARK_THIN = (22, 9, 5), (.0, .02, .045)                                                  # lati del fusto e raggio minimo dei rami, per livello di dettaglio
for n_ in sorted(set(BARK_OF.values())): MATS.append(MATS[2].copy()); MATS[-1].name = f"M_HP_Bark_{n_}"; BARK_SLOT[n_] = len(MATS)-1

def _tree_tools():
    import importlib
    d_ = os.path.join(HERE, "..", "trees"); sys.path.insert(0, d_) if d_ not in sys.path else None
    return importlib.import_module("make_tree"), importlib.import_module("bark_relief"), importlib.import_module("limb_joint")

def _limb_of(mb, P_, radius, twist=0.):
    """Mette da parte un tubo: punti fitti sulla stessa curva del pezzo, raggio in funzione di t (0 alla base, 1 in punta)."""
    M = getattr(mb, "M", None); Q = catmull(P_, (len(P_)-1)*5); LIMBS_.append({"p": [tuple(M @ q) if M else tuple(q) for q in Q], "r": [max(.004, radius(i/(len(Q)-1))) for i in range(len(Q))], "twist": twist})

_plain_root = root
def root(mb, R, P_, r0, r1, col='#A0603F', w=1.1):
    """Come sempre, ma nei pezzi di BARK_OF il tubo va fra le membra con la corteccia."""
    if not NOW["bark"]: return _plain_root(mb, R, P_, r0, r1, col, w)
    sd = R.uniform(0, 90); m = (len(P_)-1)*5                                                       # stesso sorteggio e stesso storto del tubo semplice
    Q = [q+Vector([n3((i*.31, h*7, sd), 1.)*r0*w for h in range(3)]) for i, q in enumerate(catmull(P_, m))]
    LIMBS_.append({"p": [tuple(mb.M @ q) for q in Q], "r": [lerp(r0, r1, (i/m)**.8)*(1+.10*n3((i*.55, sd, 1), 1.)) for i in range(m+1)], "twist": 0.})

_plain_woody = woody
def woody(mb, R, P_, r0, r1, col=DEAD, n=12, groove=.20, twist=1.4, frost=0., tip=True):
    """Il tronco contorto della Floe: neve e ghiaccioli come prima, il legno passa alla corteccia e ne segue la torsione."""
    if not NOW["bark"]: return _plain_woody(mb, R, P_, r0, r1, col, n, groove, twist, frost, tip)
    a = len(mb.f), len(mb.v); keep_ = MB(); keep_.M = mb.M.copy(); state = R.getstate(); bark = NOW["bark"]; NOW["bark"] = None   # woody usa limb: senza questa pausa ogni ramo verrebbe raccolto tre volte
    Q = _plain_woody(keep_, R, P_, r0, r1, col, n, groove, twist, 0., tip); R.setstate(state)
    Q = _plain_woody(mb, R, P_, r0, r1, col, n, groove, twist, frost, tip); NOW["bark"] = bark; k, h = len(keep_.f), len(keep_.v)
    del mb.f[a[0]:a[0]+k], mb.uv[a[0]:a[0]+k], mb.m[a[0]:a[0]+k], mb.sm[a[0]:a[0]+k]; del mb.v[a[1]:a[1]+h], mb.c[a[1]:a[1]+h]
    for f in mb.f[a[0]:]: f[:] = [i-h for i in f]
    _limb_of(mb, P_, lambda t: lerp(r0, r1, t**.85), twist*.10)
    return Q

def _limb_path(mb, Q, radii, twist=0.):
    """Mette da parte un tubo gia' campionato: raggi dati lungo i punti di partenza, uno per punto o meno."""
    M, m, n = getattr(mb, "M", None), len(Q)-1, len(radii)-1; r_ = []
    for i in range(m+1): x = i/m*n; j = min(int(x), n-1); r_.append(max(.004, lerp(radii[j], radii[j+1], x-j)))
    LIMBS_.append({"p": [tuple(M @ q) if M else tuple(q) for q in Q], "r": r_, "twist": twist})

_plain_en_bark = en_bark
def en_bark(mb, R, P_, rad, *a, **k):
    if not NOW["bark"]: return _plain_en_bark(mb, R, P_, rad, *a, **k)
    keep_ = MB(); Q = _plain_en_bark(keep_, R, P_, rad, *a, **k)                                     # stesso sorteggio, geometria scartata
    _limb_path(mb, en_path(P_, (len(P_)-1)*5), list(rad)); return Q

_plain_es_tube = es_tube
def es_tube(mb, pts, rad, col, *a, **k):
    if not NOW["bark"] or col not in WOOD_OF | MARKS_OF: return _plain_es_tube(mb, pts, rad, col, *a, **k)
    if col in WOOD_OF: _limb_path(mb, en_path(pts, max(4, (len(pts)-1)*(4 if len(pts) < 8 else 1))), list(rad) if isinstance(rad, (list, tuple)) else [rad, rad])

_plain_es_dome = es_dome
def es_dome(mb, c, r, col, *a, **k): return None if NOW["bark"] and col in MARKS_OF else _plain_es_dome(mb, c, r, col, *a, **k)

_plain_cord = cord
def cord(mb, pts, r, col='#C49A5C', *a, **k): return None if NOW["bark"] and col in MARKS_OF else _plain_cord(mb, pts, r, col, *a, **k)

_plain_limb = limb
def limb(mb, R, P_, rad, col, *a, **k):
    if not NOW["bark"] or col not in WOOD_OF: return _plain_limb(mb, R, P_, rad, col, *a, **k)
    keep_ = MB(); Q = _plain_limb(keep_, R, P_, rad, col, *a, **k); _limb_of(mb, P_, rad); return Q

_plain_log = log
def log(mb, R, a, b, r0, r1=None, *q, **k):
    """I tronchetti dritti di fila diventano un ramo solo."""
    take = BARK_LOGS.get(NOW["piece"], ()) if NOW["bark"] else ()
    if take is not None and getattr(mb, "t", None) not in [hx(c) for c in take]: return _plain_log(mb, R, a, b, r0, r1, *q, **k)
    keep_ = MB(); out = _plain_log(keep_, R, a, b, r0, r1, *q, **k); a, b = tuple(mb.M @ Vector(a)), tuple(mb.M @ Vector(b)); last = LIMBS_[-1] if LIMBS_ else None
    if last and (Vector(last["p"][-1])-Vector(a)).length < .01: last["p"].append(b); last["r"].append(r1 or r0)
    else: LIMBS_.append({"p": [a, b], "r": [r0, r1 or r0], "twist": 0.})
    return out

def plains_dead_tree(_):
    """Albero secco delle Pianure (tavola 119): stesso scheletro e stesso seme di sempre, con la corteccia spaccata dal sole."""
    mb, R = MB(), random.Random(277); bit = R.random                                                # ogni pezzo di legno di prima consumava un sorteggio
    def bough(start, direction, length, radius, depth, spread=.7, along=None):
        """Il primo figlio prosegue il ramo del padre senza interruzione, gli altri si innestano sul fianco."""
        p, d, r = Vector(start), Vector(direction).normalized(), radius; P_, W_ = along or ([p], [r])
        for _k in range(3): d = (d+Vector((R.uniform(-.35, .35), R.uniform(-.35, .35), R.uniform(-.12, .30)))).normalized(); p = p+d*length/3; r *= .84; bit(); P_.append(p); W_.append(r)
        if depth <= (1 if C.lod == 2 else 0): bit(); P_.append(p+d*length*.35); W_.append(.006); _limb_path(mb, en_path(P_, len(P_)*3), W_); return
        for _k in range(R.choice((2, 2, 3))):
            side = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.1, .8))).normalized(); go = d*(1-spread)+side*spread; reach = length*R.uniform(.62, .8)
            bough(p, go, reach, r*(.95 if _k == 0 else .72), depth-1, spread, (P_, W_) if _k == 0 else None)
    bit(); bit(); _limb_path(mb, en_path([(0, 0, -.2), (.08, .03, .7), (.12, .05, 1.5), (-.08, -.04, 2.6)], 16), [.46, .39, .33, .24])
    bough((-.08, -.04, 2.55), (-.7, 0, .8), 1.9, .22, 2); bough((-.02, 0, 2.3), (.8, .2, .6), 1.8, .20, 2); bough((.10, .04, 1.6), (.3, -.9, .5), 1.3, .14, 1)
    for i in range(7):
        a = 2*math.pi*i/7+R.uniform(-.25, .25); c, s_ = math.cos(a), math.sin(a); mid = (c*.82, s_*.82, R.uniform(.05, .20)); bit()
        _limb_path(mb, en_path([(c*.2, s_*.2, .52), mid, (c*1.5+R.uniform(-.2, .2), s_*1.5+R.uniform(-.2, .2), -.08)], 10), [.22, .128, .015]); bit()
    for _k in range(6):
        s_ = R.uniform(.12, .30)
        with tint(mb, R.choice(('#A39C8C', '#8F8878'))): boulder(mb, R, (R.uniform(-.9, .9), R.uniform(-.9, .9), 0), (s_*1.2, s_, s_*.7))
    tufts(mb, R, [(.75*math.cos(a), .75*math.sin(a)) for a in (6.283*i/14+R.uniform(-.3, .3) for i in range(14))], 1.2)
    return mb, [((-.275, -.275, 0), (.275, .275, 2.6))]
ALL["dead_tree"] = plains_dead_tree

def bark_start(v): LIMBS_.clear(); NOW.update(bark=BARK_OF.get(v), piece=v)

def bark_add(mb, v, lod):
    """Aggiunge le membra raccolte a mb. Rende (primo vertice, normali) per bark_normals, None se il pezzo non ha corteccia."""
    if not NOW["bark"] or not LIMBS_: return None
    import numpy as np
    mt, br, lj = _tree_tools(); name = NOW["bark"]; coat = br.Bark(mt.BARKS, name); trunk = max(LIMBS_, key=lambda b: b["r"][0]*len(b["p"])); wide = max(trunk["r"])
    B_ = [{"p": np.array(b["p"], float), "r": np.array(b["r"], float), "twist": b["twist"]} for b in [trunk]+[b for b in LIMBS_ if b is not trunk]]; B_[0]["trunk"] = True
    if v in BARK_SLIM:
        for b in B_: b["r"] = b["r"]*BARK_SLIM[v]
        B_[0]["aloft"] = True
    for b in B_[1:]:                                                                                 # punta chiusa: un ramo troncato non deve mostrare l'interno
        if b["r"][-1] > .012: d_ = b["p"][-1]-b["p"][-2]; d_ = d_/max(1e-6, float(np.linalg.norm(d_))); e_, w_ = b["p"][-1], float(b["r"][-1]); b["p"] = np.vstack([b["p"], e_+d_*w_*.45, e_+d_*w_*.7]); b["r"] = np.r_[b["r"], w_*.72, .004]
    thin = min(BARK_THIN[lod], wide*.25)
    foot = B_[0]["p"][0]; B_[0]["p"] = np.vstack([foot-(0, 0, .45), B_[0]["p"]]); B_[0]["r"] = np.r_[B_[0]["r"][0], B_[0]["r"]]   # il fusto scende sotto terra: su un pendio non si vede il fondo aperto
    top = max(q[2] for b in LIMBS_ for q in b["p"]); joints = lj.Joints(B_, wide); out = mt.Mesh(coat, lod == 0)
    for b in B_:
        r_ = float(b["r"][0])
        if r_ < thin: continue
        sides = BARK_SIDES[lod] if b.get("trunk") else max(3, round(BARK_SIDES[lod]*min(1., .35+r_*2.2))); mt.tube(out, b, sides, (1, 2, 3)[lod], top, None, joints=joints, times=2 if lod == 0 and r_ > .06 and not b.get("trunk") else 1)
    k = len(mb.v); mb.v += [Vector([float(z) for z in p]) for p in out.v]; mb.c += [(0., float(c[1]), float(c[2])) for c in out.c]   # rosso 0: niente vento, le chiome dei villaggi stanno ferme
    for f in out.f: mb.f.append([k+i for i in f]); mb.uv.append([tuple(float(z) for z in out.uv[i]) for i in f]); mb.m.append(BARK_SLOT[name]); mb.sm.append(True)
    return k, out.n

def bark_normals(o, made):
    """Il rilievo sta gia' nella normal map: le membra tengono le normali del fusto liscio, il resto le proprie."""
    if not made: return
    me = o.data; k, N = made; L = [tuple(c.vector) for c in me.corner_normals]
    for i, l in enumerate(me.loops):
        if l.vertex_index >= k: L[i] = tuple(float(z) for z in N[l.vertex_index-k])
    me.normals_split_custom_set(L)
