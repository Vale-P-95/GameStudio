# Case di base (house_a, house_b, house_long, house_thatch, barn, house_ruin): stessi moduli e stesse misure di hollow_plains_house_kit.py,
# ma ogni modulo ha il suo seme, quindi due muri vicini non sono piu' uguali, e sopra passano usura, tinte, edera e oggetti ai muri.
def _namespace():
    """I moduli usano variabili globali (altezza del tetto, livello di dettaglio): vivono in uno spazio loro, senza toccare quello del villaggio."""
    g = {"__name__": "base", "__file__": __file__, "sys": sys, "os": os, "tempfile": tempfile}; exec(compile(_src[:_src.index("\nFAST = ")], "hollow_plains_house_kit.py", "exec"), g); g["FAST"] = False
    for q in ("parts.py", "forms.py", "wear.py", "craft.py", "keep.py", "levels.py", "tales.py"): exec(compile(open(f"{HERE}/{q}").read(), q, "exec"), g)
    g["WOODS"], g["STONES"] = g["W_NAT"]*2, g["S_NAT"]*2; g["MATS"] = MATS; g["_plaster"] = g["plaster"]
    exec(compile(_BASE_SRC, "base", "exec"), g); exec(compile(_src[_src.index("\nKIT = {"):_src.index("\nstats = {")], "hollow_plains_house_kit.py", "exec"), g); return g
_BASE_SRC = '''
COAT = None
INNER = (.98, .74, .42)
def plank_stone(mb, R, c, size):
    """Concio squadrato e smussato, con la texture di una pietra del muro."""
    x, y, z = c; w, d, h = size; o = mb.M; mb.M = o @ Matrix.Translation((x, y-d/2+.06, z))
    stone(mb, R, -w/2, -h/2, w, h, d-.06); mb.M = o
def inside(mb, R, L, door_, places, barn):
    """Il dentro delle case in cui si entra: soffitto di travi e assi, intelaiatura, focolare, letto, tavolo e scorte. Torna le scatole di collisione."""
    iw, idp, F0, H = L/2-TH, DEP/2-TH, .23, EAVE; dc = -L/2+door_+1; boxes = []
    quad(mb, [(-iw-.1, -idp-.1, .2), (iw+.1, -idp-.1, .2), (iw+.1, idp+.1, .2), (-iw-.1, idp+.1, .2)], DARK, .6)   # sottofondo: chiude le fessure tra assito e muri
    with tint(mb, '#C79B66'):                                                                   # assito a tavole sfalsate, leggibili
        k = int(2*idp/.24)
        for i in range(k):
            y = -idp+(i+.5)*2*idp/k; x = -iw-.02
            while x < iw+.02:
                e = min(iw+.02, x+R.uniform(1.1, 2.0)); e = iw+.02 if iw-e < .35 else e
                plank(mb, R, ((x+e)/2, y, F0-.012), (e-x-.008, 2*idp/k-.008, .04), bev=.006); x = e
    n = int(2*idp/.34)
    for i in range(n): y = -idp+(i+.5)*2*idp/n; plank(mb, R, (0, y, H-.03), (2*iw+.1, 2*idp/n-.012, .04), bev=.008)
    with tint(mb, '#8C6844'):
        k = max(2, round(2*iw/1.05))
        for i in range(1, k): x = -iw+i*2*iw/k; log(mb, R, (x, -idp-.04, H-.13), (x, idp+.04, H-.13), .085, wob=.08, ends=(0, 0))
        log(mb, R, (-iw-.04, 0, H-.16), (iw+.04, 0, H-.16), .11, wob=.06, ends=(0, 0))
        for x in (-iw+.07, iw-.07):
            for y in (-idp+.07, 0, idp-.07): log(mb, R, (x, y, F0-.04), (x, y, H-.1), .085, wob=.07, ends=(0, 0))
        m = max(2, round(2*iw/1.9))
        for i in range(1, m): x = -iw+i*2*iw/m; log(mb, R, (x, idp-.05, F0-.04), (x, idp-.05, H-.1), .075, wob=.08, ends=(0, 0))
        for z in (1.12, H-.21):
            plank(mb, R, (0, idp-.03, z), (2*iw, .06, .11))
            for x in (-iw+.03, iw-.03): plank(mb, R, (x, 0, z), (.06, 2*idp, .11), long=1)
        plank(mb, R, (0, idp-.025, F0+.09), (2*iw, .05, .18))
        for x in (-iw+.025, iw-.025): plank(mb, R, (x, 0, F0+.09), (.05, 2*idp, .18), long=1)
    def box(a, b): boxes.append((a, b))
    if barn:                                                                                    # fienile: casse, botti, fascine e paglia
        for x, y, s_ in ((-iw+.45, idp-.45, .62), (-iw+1.15, idp-.4, .5), (-iw+.5, idp-1.15, .48)):
            with put(mb, x, y, F0): crate(mb, R, s_, s_*.75)
            box((x-s_/2, y-s_/2, F0), (x+s_/2, y+s_/2, F0+s_*.75))
        for x, y in ((iw-.45, idp-.45), (iw-.45, idp-1.15), (iw-1.1, idp-.4)):
            with put(mb, x, y, F0): barrel(mb, R, .30, .78)
            box((x-.3, y-.3, F0), (x+.3, y+.3, F0+.8))
        merge(mb, woodpile(R, 1.4, 5), 0, idp-.02, F0); box((-.72, idp-.68, F0), (.72, idp, F0+.8))
        return boxes
    hx_ = [M.translation.x for k_, M in places if k_ == "chimney"]; hx0 = max(-iw+1.8, min(iw-.75, (hx_[0]-L/2) if hx_ else .5))
    # focolare di pietra con cappa, mensola e paiolo
    with tint(mb, '#B7A992'):                                                                   # conci piccoli: due stipiti, soglia, fondo annerito e cappa
        for sg in (-1, 1):
            for i in range(5): plank_stone(mb, R, (hx0+sg*.56, idp-.19, F0+.1+i*.19), (.24+.03*(i % 2), .34, .175))
        for i in range(4): plank_stone(mb, R, (hx0-.54+i*.36, idp-.30, F0+.04), (.345, .56, .08))
        for j in range(5):
            w_ = 1.3-j*.12
            for i in range(4): plank_stone(mb, R, (hx0-w_/2+(i+.5)*w_/4, idp-.14+.01*(i % 2), 1.44+j*.18), (w_/4-.012, .24, .165))
    with tint(mb, '#3A2E26'): plank(mb, R, (hx0, idp-.08, F0+.45), (.86, .03, .7))
    with tint(mb, '#8C6844'): log(mb, R, (hx0-.82, idp-.24, 1.27), (hx0+.82, idp-.24, 1.27), .10, wob=.06)
    for q in range(3): a = q*2.1; log(mb, R, (hx0-.24*math.cos(a), idp-.26-.13*math.sin(a), F0+.17), (hx0+.24*math.cos(a), idp-.26+.13*math.sin(a), F0+.19), .05, wob=.2)
    lathe(mb, [(.02, .0, .5), (.14, .03, .5), (.18, .14, .5), (.14, .25, .5), (.15, .28, .5)], IRON, (hx0, idp-.26, F0+.28), n=(14, 8, 6)[C.lod])
    merge(mb, pot(R, .7), hx0-.6, idp-.2, 1.35); merge(mb, pot(R, .55, True), hx0+.55, idp-.2, 1.35)
    with tint(mb, '#F2A23E'):                                                                   # brace e fiamme (cella accesa dell'atlante)
        for dx, h_, r_ in ((-.16, .22, .07), (.02, .34, .09), (.18, .18, .06)): lathe(mb, [(r_, .0, 1), (r_*.7, h_*.45, 1), (.008, h_, 1)], FIRE, (hx0+dx, idp-.2, F0+.1), n=6)
    box((hx0-.76, idp-.5, F0), (hx0+.76, idp, F0+1.1))
    # letto lungo il fianco sinistro, con pagliericcio, coperta, cuscino e cassapanca
    bx, by = -iw+.56, idp-1.0
    with tint(mb, '#8C6844'):
        for x in (bx-.44, bx+.44):
            plank(mb, R, (x, by, F0+.30), (.09, 1.9, .16), long=1)
            for y, h_ in ((by-.95, .55), (by+.95, .85)): log(mb, R, (x, y, F0-.02), (x, y, F0+h_), .055, wob=.06)
        for z in (.45, .68): plank(mb, R, (bx, by+.95, F0+z), (.86, .05, .14))
        plank(mb, R, (bx, by-.95, F0+.38), (.86, .05, .16))
    with tint(mb, '#D9C38A'): plank(mb, R, (bx, by, F0+.43), (.84, 1.82, .14), long=1, bev=.05)
    with tint(mb, '#9C4F3C'): plank(mb, R, (bx, by-.3, F0+.515), (.90, 1.18, .07), long=1, bev=.03)
    with tint(mb, '#E9DFC8'): plank(mb, R, (bx, by+.68, F0+.55), (.62, .32, .13), bev=.05)
    box((bx-.5, by-1.0, F0), (bx+.5, idp, F0+.6))
    with put(mb, bx, by-1.25, F0): crate(mb, R, .46, .34)
    # tavolo apparecchiato con due panche, dalla parte opposta alla porta
    tx = -.55 if dc > .5 else min(iw-.85, 1.55); ty = -.42
    with tint(mb, '#A87C50'):
        for i in range(3): plank(mb, R, (tx, ty-.24+i*.24, F0+.74), (1.16, .225, .055))
        for x in (tx-.46, tx+.46):
            for y in (ty-.24, ty+.24): log(mb, R, (x, y, F0-.02), (x, y, F0+.72), .045, wob=.06)
        for y in (ty-.62, ty+.62):
            plank(mb, R, (tx, y, F0+.42), (1.02, .24, .05))
            for x in (tx-.4, tx+.4): plank(mb, R, (x, y, F0+.2), (.07, .2, .42), long=2)
    merge(mb, pot(R, .5), tx-.3, ty+.05, F0+.77); merge(mb, basket(R, .17, .09), tx+.22, ty-.06, F0+.77)
    box((tx-.6, ty-.36, F0), (tx+.6, ty+.36, F0+.77))
    lantern(mb, R, tx, ty, H-.36)
    # mensole con vasi, erbe appese e scorte lungo il fianco destro
    with tint(mb, '#8C6844'):
        for z in (1.32, 1.74):
            plank(mb, R, (iw-.19, .55, z), (.30, 1.25, .045), long=1)
            for y in (.05, 1.05): log(mb, R, (iw-.02, y, z-.2), (iw-.28, y, z-.04), .028, ends=(0, 0))
    for y, s_ in ((.1, .6), (.55, .45), (.98, .65)): merge(mb, pot(R, s_), iw-.19, y, 1.34)
    for y in (.25, .85): merge(mb, basket(R, .13, .14), iw-.19, y, 1.76)
    for x in (tx-.35, tx+.4): herbs(mb, R, x, H-.34, y=.06)
    merge(mb, basket(R, .24, .3), iw-.34, 1.38, F0)
    with put(mb, iw-.36, -idp+.4, F0): barrel(mb, R, .27, .72)
    box((iw-.63, -idp+.13, F0), (iw-.09, -idp+.67, F0+.75))
    return boxes
def plaster(mb, R, x0, x1, z0, z1, hole=None, y=-.075):
    """Intonaco dei moduli: annota dove sta, cosi' lo sporco si calcola a casa montata; sui pannelli liberi cade a pezzi."""
    a = len(mb.v); o = getattr(mb, 't', None); mb.t = hx(COAT); _plaster(mb, R, x0, x1, z0, z1, hole, y); mb.t = o; mb.pl = getattr(mb, 'pl', [])+[(a, len(mb.v))]; W = random.Random(R.random()); sp = []
    surf = lambda x, z: y+.030*n3((x, 0, z), 2.3, 2)*(x0 < x < x1)
    if hole: sp += [(hole[0]*.50, W.uniform(1.15, 2.05), hole[0]*W.uniform(.62, .80), W.uniform(.40, .70))]
    elif x1-x0 >= .9 and z1-z0 > .8: sp += [(lerp(x0, x1, W.uniform(.40, .60)), z0+W.uniform(.42, .60), W.uniform(.42, .62), W.uniform(.40, .62)), (lerp(x0, x1, W.uniform(.3, .7)), z1-.22, W.uniform(.30, .42), .22)]
    v0 = len(mb.v)
    if C.lod < 2:
        mb.t = hx(COAT)
        for q in sp: scar(mb, W, surf, *q, W.choice(('brick', 'brick', 'stone')))
        mb.t = o
def age(p, k):
    """Tempo su pietra e legno: chiazze larghe, piede scuro e umido, muschio a nord e sotto la gronda."""
    big = n3(p, .5, 41); s_ = p.x+p.y*1.3; r, g, b = [1+.13*big+q for q in (.03*big, 0, -.04*big)]; w = max(0, 1-(p.z+.1)/.9)*.30
    m = min(.6, max(0, max(0, 1-p.z/1.6)*.75+.25*(p.y > 1.6)+.9*n3((s_*.9, p.z*1.3, 2), 1., 43)-.18))*k; return (r*(1-w)*(1-.30*m), g*(1-w)*(1-.08*m), b*(1-w)*(1-.48*m))
MOSSY = {'foundation': 1, 'steps': .9, 'chimney': .35, 'gable': .4, 'gable_steep': .4, 'rubble': 1, 'post': .5, 'beams_fallen': .8}
COATS = {'house_a': '#E8D2A6', 'house_b': '#D9C3A0', 'house_long': '#DDA98A', 'house_thatch': '#E3BE78', 'barn': '#D9C3A0', 'house_ruin': '#CFC0A2'}
VINES = {'house_a': ((3, (.5, 1.1), 2.2),), 'house_b': ((1, (2.6, 3.3), 3.0), (2, (.8,), 2.2)), 'house_long': ((2, (1.2, 2.0, 5.6), 2.2),), 'house_thatch': ((3, (2.4, 3.1), 2.6),), 'barn': ((2, (6.4, 7.0), 2.2),), 'house_ruin': ((2, (.5, 1.2), 1.7), (3, (2.6, 3.4), 1.9))}
def compose(v, i, lod):
    """Casa montata: (geometria, scatole in piu' degli oggetti ai muri)."""
    global C, COAT, RISE
    C = LodCfg(lod); C.wide = 1.22 if lod == 0 else 1.
    if lod == 0: C.stone_n, C.blade = 8, .54
    OPEN.clear(); SCARS.clear(); DOORS.clear(); COAT = COATS[v]; L, door_, places = HOUSES[v]; mb = MB(); ctr = Matrix.Translation((-L/2, -DEP/2, 0)); t = TINT[v]
    for j, (k, M) in enumerate(places):
        m = KIT[k](random.Random(7001+i*977+j*31)); M = ctr @ M; pl = set(q for a, b in getattr(m, 'pl', []) for q in range(a, b)); b = len(mb.v); moss = MOSSY.get(k, .8 if k.startswith(('wall_stone', 'wall_half_stone', 'ruin')) else .3); skin = k.startswith(('roof', 'porch', 'grass', 'pot', 'basket'))
        grass = set(q for f, a in zip(m.f, m.m) if a for q in f); inner = set(q for a_, b_ in getattr(m, 'inner', []) for q in range(a_, b_))
        for q, p in enumerate(m.v):
            p = M @ p; mb.v.append(p); c = m.c[q]; w = (1, 1, 1) if q in grass else tuple(1+.10*n3(p, 1.4, 47) for _ in range(3)) if q in inner else soil(p) if q in pl else tuple(1+.12*n3(p, .6, 45) for _ in range(3)) if skin else tuple(a*s_ for a, s_ in zip(age(p, moss), t)); mb.c.append(tuple(min(1.6, a*s_) for a, s_ in zip(c, w)))
        mb.f += [[b+q for q in f] for f in m.f]; mb.uv += m.uv; mb.m += m.m; mb.sm += m.sm
    F = face_sides(-L/2, L/2, -DEP/2, DEP/2)
    for q, roots, top in VINES[v]:
        x, y, rz, l = F[q]
        with put(mb, x, y, 0, rz): vines(mb, random.Random(8100+i*7+q), roots, top, d=.20, lim=(.15, l-.15))
    extra = []; box = ((-L/2, -DEP/2, -.8), (L/2, DEP/2, EAVE))
    if v != 'house_ruin': DOORS.append((None, (-L/2+door_+1, -DEP/2, 0))); extra = clutter(mb, v, 300+i, box, sides=(1, 2, 3)); DOORS.clear()
    if v != 'house_ruin':                                                                       # erba del tetto che entra nella stanza
        def inner_(q): p = mb.v[q]; return abs(p[0]) < L/2-TH+.02 and abs(p[1]) < DEP/2-TH+.02 and .2 < p[2] < EAVE+.05
        def roof_(k): return any(all(r[0]-1e-4 <= u[0] <= r[0]+r[2]+1e-4 and r[1]-1e-4 <= u[1] <= r[1]+r[3]+1e-4 for u in mb.uv[k]) for r in (TURF, THATCH))
        def wide_(q): p = mb.v[q]; return abs(p[0]) < L/2-TH+.12 and abs(p[1]) < DEP/2-TH+.12 and .2 < p[2] < EAVE+.05
        keep = [k for k, f in enumerate(mb.f) if not ((mb.m[k] == 1 and any(inner_(q) for q in f)) or (roof_(k) and any(wide_(q) for q in f)))]
        mb.uv = [mb.uv[k] for k in keep]
        mb.f = [mb.f[k] for k in keep]; mb.m = [mb.m[k] for k in keep]; mb.sm = [mb.sm[k] for k in keep]
    if v != 'house_ruin' and lod == 0: extra = extra+inside(mb, random.Random(5200+i), L, door_, places, v == 'barn')
    skirt(mb, random.Random(77+i), [((-L/2-.13, -DEP/2-.13, 0), (L/2+.13, DEP/2+.13, 2))]); tidy(mb); return mb, extra
def solid(v, extra):
    """Collisione di sempre, centrata, piu' le scatole degli oggetti pesanti."""
    global RISE
    L, door_, places = HOUSES[v]; RISE = RISES.get(v, 1.25)
    try: o = collision(L, door_, places, v+"_col-colonly", bpy.context.scene.collection)
    finally: RISE = 1.25
    o.data.transform(Matrix.Translation((-L/2, -DEP/2, 0))); vs = [tuple(p.co) for p in o.data.vertices]; fs = [tuple(p.vertices) for p in o.data.polygons]
    for a, b in extra: k = len(vs); vs += [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; fs += [tuple(k+q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o.data.clear_geometry(); o.data.from_pydata(vs, [], fs); return o
'''
BASE = ('house_a', 'house_b', 'house_long', 'house_thatch', 'barn', 'house_ruin')
def build_base(only, stats):
    names = [v for v in BASE if v in only]                                                        # solo se richieste: stanno in una cartella di un altro kit
    if not names: return
    g = _namespace()
    for v in names:
        i = BASE.index(v); os.makedirs(f"{OUT}/hollow_plains/{v}", exist_ok=True); e = stats[v] = {"tri": [], "check": []}
        for lod in (0, 1, 2):
            mb, ex = g["compose"](v, i, lod); extra = ex if lod == 0 else extra; o = mb.obj(v+("" if not lod else f"_LOD{lod}"), sc.collection); bpy.context.view_layer.update(); export(o, f"{OUT}/hollow_plains/{v}/{o.name}.glb"); e["tri"].append(tri(o.data)); e["check"].append(check(o.data))
            if lod == 0: d = o.dimensions; e["misure"] = [round(d.x, 2), round(d.y, 2), round(max(c[2] for c in o.bound_box), 2)]
            o.hide_set(True)
        export(g["solid"](v, extra), f"{OUT}/hollow_plains/{v}/{v}_collision.glb", False); print("EDIFICIO", v, e)
