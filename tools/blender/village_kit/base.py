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
        grass = set(q for f, a in zip(m.f, m.m) if a for q in f)
        for q, p in enumerate(m.v):
            p = M @ p; mb.v.append(p); c = m.c[q]; w = (1, 1, 1) if q in grass else soil(p) if q in pl else tuple(1+.12*n3(p, .6, 45) for _ in range(3)) if skin else tuple(a*s_ for a, s_ in zip(age(p, moss), t)); mb.c.append(tuple(min(1.6, a*s_) for a, s_ in zip(c, w)))
        mb.f += [[b+q for q in f] for f in m.f]; mb.uv += m.uv; mb.m += m.m; mb.sm += m.sm
    F = face_sides(-L/2, L/2, -DEP/2, DEP/2)
    for q, roots, top in VINES[v]:
        x, y, rz, l = F[q]
        with put(mb, x, y, 0, rz): vines(mb, random.Random(8100+i*7+q), roots, top, d=.20, lim=(.15, l-.15))
    extra = []; box = ((-L/2, -DEP/2, -.8), (L/2, DEP/2, EAVE))
    if v != 'house_ruin': DOORS.append((None, (-L/2+door_+1, -DEP/2, 0))); extra = clutter(mb, v, 300+i, box, sides=(1, 2, 3)); DOORS.clear()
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
