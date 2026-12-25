# ---------- alberi unici dei villaggi con la corteccia vera (design/art/cortecce-per-terra.md)
# Il fusto, i rami e le radici di questi pezzi non usano piu' la cella liscia dell'atlante: diventano i tubi di
# tools/blender/trees, con innesti fusi, rilievo inciso nel fusto e la corteccia della loro terra.
# I sorteggi restano gli stessi, quindi chiome, foglie e collisioni non si spostano di un millimetro.
BARK_OF = {"mountain_cliff_pine": "pine_vales", "coast_brim_pine": "pine_coast", "floe_dead_tree": "driftwood"}
BARK_SLOT = {}                                                                                      # nome della corteccia -> superficie, nel gioco M_HP_Bark_<nome>
LIMBS_, NOW = [], {"bark": None}                                                                    # membra raccolte dal pezzo in corso
BARK_SIDES, BARK_THIN = (22, 9, 5), (.0, .03, .06)                                                  # lati del fusto e raggio minimo dei rami, per livello di dettaglio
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
    a = len(mb.f), len(mb.v); keep_ = MB(); keep_.M = mb.M.copy(); state = R.getstate()
    Q = _plain_woody(keep_, R, P_, r0, r1, col, n, groove, twist, 0., tip); R.setstate(state)
    Q = _plain_woody(mb, R, P_, r0, r1, col, n, groove, twist, frost, tip); k, h = len(keep_.f), len(keep_.v)
    del mb.f[a[0]:a[0]+k], mb.uv[a[0]:a[0]+k], mb.m[a[0]:a[0]+k], mb.sm[a[0]:a[0]+k]; del mb.v[a[1]:a[1]+h], mb.c[a[1]:a[1]+h]
    for f in mb.f[a[0]:]: f[:] = [i-h for i in f]
    _limb_of(mb, P_, lambda t: lerp(r0, r1, t**.85), twist*.10)
    return Q

def bark_start(v): LIMBS_.clear(); NOW["bark"] = BARK_OF.get(v)

def bark_add(mb, v, lod):
    """Aggiunge le membra raccolte a mb. Rende (primo vertice, normali) per bark_normals, None se il pezzo non ha corteccia."""
    if not NOW["bark"] or not LIMBS_: return None
    import numpy as np
    mt, br, lj = _tree_tools(); name = NOW["bark"]; coat = br.Bark(mt.BARKS, name); trunk = max(LIMBS_, key=lambda b: b["r"][0]*len(b["p"])); wide = max(trunk["r"])
    B_ = [{"p": np.array(b["p"], float), "r": np.array(b["r"], float), "twist": b["twist"]} for b in [trunk]+[b for b in LIMBS_ if b is not trunk]]; B_[0]["trunk"] = True
    foot = B_[0]["p"][0]; B_[0]["p"] = np.vstack([foot-(0, 0, .45), B_[0]["p"]]); B_[0]["r"] = np.r_[B_[0]["r"][0], B_[0]["r"]]   # il fusto scende sotto terra: su un pendio non si vede il fondo aperto
    top = max(q[2] for b in LIMBS_ for q in b["p"]); joints = lj.Joints(B_, wide); out = mt.Mesh(coat, lod == 0)
    for b in B_:
        r_ = float(b["r"][0])
        if r_ < BARK_THIN[lod]: continue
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
