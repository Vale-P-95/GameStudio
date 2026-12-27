# ---------- chiome dei pezzi del kit fatte di rametti dipinti, come gli alberi di tools/blender/trees (vedi card() e sprays() in make_tree.py)
# La superficie si chiama M_HP_Leaves_<atlante>: KitLibrary le da' tree_<atlante>_leaves.png con storybook_leaves.gdshader.
# Colori dei vertici: R vento, G apertura (0 dentro, 1 fuori), B sorteggio per rametto; le normali escono dalla nuvola.
# Un pezzo chiama spray_crown() mentre si costruisce; le carte aspettano da parte ed entrano nella rete con la corteccia, dopo lean() e tidy(),
# che altrimenti toglierebbero quelle viste solo attraverso i fori delle altre. Lo caricano i file dei pezzi che lo usano.
SPRAYS_, SPRAY_SET, SPRAY_SLOT = [], {}, {}
FULL_VALE, FULL_FLOE = {"cherry": (0, 1), "orchard": (2, 3)}, (0, 1)


def _spray_slot(atlas):
    """Il materiale nasce la prima volta che serve, in coda agli altri."""
    if atlas not in SPRAY_SLOT: MATS.append(MATS[2].copy()); MATS[-1].name = f"M_HP_Leaves_{atlas}"; SPRAY_SLOT[atlas] = len(MATS)-1
    return SPRAY_SLOT[atlas]


def _spray_hooks():
    """Le carte entrano in mb subito prima della corteccia, le loro normali subito dopo quelle della corteccia."""
    g = globals()
    if g.get("_spray_hooked"): return
    g["_spray_hooked"] = True; add_, normals_ = bark_add, bark_normals
    def with_sprays(mb, v, lod):
        SPRAY_SET.clear()
        for card in SPRAYS_:
            b = len(mb.v); mb.v += card["v"]; mb.c += card["c"]
            for i, n in enumerate(card["n"]): SPRAY_SET[b+i] = n
            card["b"] = b
        made = add_(mb, v, lod)                                                                      # vertici prima e facce dopo: bark_normals conta i suoi dalla coda, e la superficie delle foglie resta l'ultima
        for card in SPRAYS_:
            for f in card["f"]: mb.f.append([card["b"]+i for i in f]); mb.uv.append([card["uv"][i] for i in f]); mb.m.append(card["m"]); mb.sm.append(True)
        SPRAYS_.clear(); return made
    def with_normals(o, made):
        normals_(o, made)
        if not SPRAY_SET: return
        me = o.data; L = [tuple(c.vector) for c in me.corner_normals]
        for i, l in enumerate(me.loops):
            n = SPRAY_SET.get(l.vertex_index)
            if n is not None: L[i] = n
        me.normals_split_custom_set(L); SPRAY_SET.clear()
    g["bark_add"], g["bark_normals"] = with_sprays, with_normals


def _spray_side(d, look, roll):
    s = look.cross(d); s = s.normalized() if s.length > .05 else d.orthogonal().normalized(); return Matrix.Rotation(roll, 3, d) @ s


def _spread(K, n, low, wild=.5):
    """n direzioni a passo uguale da z = 1 a z = low, un poco smosse."""
    for i in range(n):
        z = 1-(1-low)*(i+.5)/n; a = 2.39996*i; q = math.sqrt(max(0, 1-z*z)); w = wild*math.sqrt(2*(1-low)/n)
        yield Vector((math.cos(a)*q+K.gauss(0, w), math.sin(a)*q+K.gauss(0, w), z)).normalized()


def spray_crown(name, atlas, cells, pads, size, dens, low=-.75, hang=.55, tufts=.45, core=2, fit=1., sway=.30, far=(1.14, 1.50), keep=(.74, .42), side=.5, lift=(.28, .70), stand=1., arch=.13, sky=.22, sunny=1., room=(0., 0., 0.)):
    """Chioma di rametti su nuvole `pads` = [(centro, (rx, ry, rz))]. size = lato del rametto in metri, dens = rametti a tegola per m2, low = fin dove scendono,
    hang = quanto pendono, tufts = quota di quelli che escono dal contorno, core = rametti in ombra dentro ogni nuvola, fit = misura del contorno, lift = quanto si alzano dalla nuvola, stand < 1 = le carte guardano di fianco invece che in su (di taglio non fanno strisce), arch = curva della carta,
    sky = quanto le normali guardano in su, sunny = apertura massima (sopra .75 lo shader le indora),
    room = quanto le carte lontane possono uscire dalla scatola delle vicine, in quota per asse,
    side = lato di una cella nell'atlante. Il livello 1 e il 2 tengono la quota `keep` degli stessi rametti, piu' larghi di `far`."""
    _spray_hooks(); K = random.Random(zlib.crc32(name.encode()) ^ 0x5A9A); P_ = [(Vector(c), Vector(r)*fit) for c, r in pads]; UP_ = Vector((0, 0, 1))
    weight = sum(r.x*r.y for _, r in P_); mid = sum((c*(r.x*r.y) for c, r in P_), Vector())/weight
    ext = Vector([max(abs((c-mid)[k])+r[k] for c, r in P_) for k in range(3)]); tall = max(c.z+r.z for c, r in P_); over = lambda p, q: Vector((p.x/q.x, p.y/q.y, p.z/q.z))
    out, inner = [], []
    def put_(kind, at, d, look, roll, L, c, r, open_=1.):
        out_ = inner if kind == "core" else out; out_.append(dict(at=at, d=d, s=_spray_side(d, look, roll), size=L, c=c, r=r, held=.92 if kind == "tuft" else .62, open=open_, tone=K.random(), cell=K.choice(cells), mirror=K.choice((-1, 1))))
    for c, r in P_:
        area = 6.2832*(1-low)*((r.x*r.y)**1.6/3+2*((r.x+r.y)/2*r.z)**1.6/3)**.625; n = max(5, round(area*dens)); away = over(c-mid, ext)
        for d in _spread(K, n, low):
            L = size*K.uniform(.82, 1.20); p = c+Vector((d.x*r.x, d.y*r.y, d.z*r.z))*K.uniform(.74, .90); roll = K.gauss(0, .38); up_ = K.uniform(*lift); noise_ = Vector([K.gauss(0, .40) for _ in range(3)])
            if any(o is not c and over(p-o, e).length < .74 for o, e in P_): continue
            nn = over(d, r).normalized(); down = Vector((d.x*.75, d.y*.75, -hang))+noise_+away*.3; down = down-nn*down.dot(nn); down = down.normalized() if down.length > .05 else nn.orthogonal().normalized()
            go = (down*.82+nn*up_).normalized(); put_("tile", p-go*L*.45, go, nn if stand == 1. else Vector((nn.x, nn.y, nn.z*stand)).normalized(), roll, L, c, r)
        for d in _spread(K, max(4, round(n*tufts)), -.45, .7):
            L = size*K.uniform(.66, .92); tip = c+Vector((d.x*r.x, d.y*r.y, d.z*r.z)); go = (d+Vector([K.gauss(0, .28) for _ in range(3)])+UP_*(.12-hang*.25)).normalized(); roll = K.uniform(-1.2, 1.2)
            if any(o is not c and over(tip-o, e).length < .96 for o, e in P_): continue
            put_("tuft", tip-go*L*.94, go, UP_ if stand == 1. else Vector((d.x, d.y, .5)).normalized(), roll*(1. if stand == 1. else .5), L, c, r)
        for i in range(core):
            a = 2.4*i+K.uniform(0, 6.28); look = Vector((math.cos(a), math.sin(a), K.uniform(-.4, .4))).normalized(); go = (look.cross(Vector([K.gauss(0, 1) for _ in range(3)]))).normalized(); L = size*K.uniform(1.0, 1.25)
            put_("core", c+Vector((look.x*r.x, look.y*r.y, look.z*r.z))*.25-go*L*.5, go, look, 0., L, c, r, .40)
    share, grow = L3(1., *keep), L3(1., *far); slot = _spray_slot(atlas); K.shuffle(out); o_ = []
    # Si tengono quelli piu' lontani fra loro: la chioma si sfoltisce uguale dappertutto.
    if share < 1:
        want = round(len(out)*share); mids = [s["at"]+s["d"]*s["size"]*.5 for s in out]; near = [9e9]*len(out); k = 0
        for _ in range(want):
            o_.append(out[k]); near[k] = -1; near = [min(q, (m-mids[k]).length) if q >= 0 else -1 for q, m in zip(near, mids)]; k = max(range(len(out)), key=lambda i: near[i])
    else: o_ = out
    def build(q, grow, lod):
        rows = ((0., .42), (.5, .5), (1., .5)) if lod == 0 else ((0., .5), (1., .5)); cols = ((-1, 0.), (0, arch), (1, 0.)) if lod < 2 else ((-1, 0.), (1, 0.))
        L = q["size"]*grow; d, s_ = q["d"], q["s"]; up = d.cross(s_); at = q["at"]-d*q["size"]*q["held"]*(grow-1); cx, cy = q["cell"] % round(1/side)*side, q["cell"]//round(1/side)*side; V, N, U, S_ = [], [], [], []
        for t, half in rows:
            for x, rise in cols:
                h = x*half; rise = rise if lod < 2 else .11*(1 if x*(t-.5) > 0 else -1); p = at+d*L*t+s_*L*h+up*L*rise-(up*.12+UP_*.09)*L*(t*t-.3*t)
                rel = over(p-q["c"], q["r"]); far_ = over(p-mid, ext); cn = over(rel, q["r"]).normalized(); n = (cn*.62+over(far_, ext).normalized()*.45+UP_*sky).normalized()
                g = min(1., max(0., .18+.46*min(1.25, rel.length)+.42*(far_.length-.55)))*(.80+.20*min(1., max(0., cn.z*.8+.6)))*q["open"]; g = min(g, sunny)
                V.append(p); N.append(tuple(n)); U.append((min(cx+side, max(cx, cx+(h*q["mirror"]+.5)*side)), 1-(cy+side)+t*side)); S_.append((sway*min(1., max(0., p.z/tall))**1.4*(.6+.4*t), g, q["tone"]))
        w = len(cols); return dict(v=V, n=N, uv=U, c=S_, m=slot, f=[(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(len(rows)-1) for j in range(w-1)])
    far_cards = [build(q, grow, C.lod) for q in o_+(inner if C.lod < 2 else inner[::2])]
    if C.lod:                                                                                       # le carte larghe rientrano nella scatola del livello vicino: il contorno non cresce
        near_ = [p for q in out+inner for p in build(q, 1., 0)["v"]]; box = [(lo-(hi-lo)*room[k], hi+(hi-lo)*room[k]) for k in range(3) for lo, hi in ((min(p[k] for p in near_), max(p[k] for p in near_)),)]
        for c_ in far_cards:
            move = Vector([max(0., lo-min(p[k] for p in c_["v"]))-max(0., max(p[k] for p in c_["v"])-hi) for k, (lo, hi) in enumerate(box)]); c_["v"] = [p+move for p in c_["v"]]
    SPRAYS_.extend(far_cards)
