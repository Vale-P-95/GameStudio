"""Oggetti che si spostano, si raccolgono o si esaminano negli interni (D-055, zero crediti). Eseguito da hollow_plains_interiors.py.
Ogni oggetto e' un modello a parte in interiors/props/, con l'origine alla base: la stanza ne salva solo posto, giro e luce ricevuta.
Partecipa al calcolo della luce e delle ombre di contatto, ma non finisce nella mesh della stanza ne' nella sua collisione."""
import fcntl
LIB, FIXED = {}, [False]                                                                            # nome -> dict(kind, mb); FIXED: dentro un arredo che tiene i suoi pezzi
# tipo: (azione, item_id (concordato con l'inventario), forma di collisione, ferma chi cammina)
KINDS = dict(tankard=('move', '', 'cylinder', False), plate=('move', '', 'cylinder', False), bowl=('move', '', 'cylinder', False), jug=('move', '', 'cylinder', False), jar=('move', '', 'cylinder', False), bottle=('move', '', 'cylinder', False), candle=('take', 'beeswax', 'cylinder', False), stub=('take', 'beeswax', 'cylinder', False), apple=('move', '', 'cylinder', False), grapes=('move', '', 'box', False), loaf=('move', '', 'box', False), veg=('move', '', 'box', False), herbs=('take', 'herbs', 'box', False), coins=('take', 'coin', 'cylinder', False), key=('examine', '', 'box', False), knife=('move', '', 'box', False), spoon=('move', '', 'box', False),
    book=('examine', '', 'box', False), sheets=('examine', '', 'box', False), quill=('take', 'common_ink', 'cylinder', False), folded=('move', '', 'box', False), rag=('move', '', 'box', False), mallet=('move', '', 'box', False), chisel=('move', '', 'box', False), coil=('move', '', 'cylinder', False), mortar=('move', '', 'cylinder', False), boots=('move', '', 'box', False), logs=('move', '', 'box', False), bucket=('move', '', 'cylinder', True), basket=('move', '', 'cylinder', True), stool=('move', '', 'cylinder', True),
    toy=('examine', '', 'box', False), picture=('examine', '', 'box', False), chart=('examine', '', 'box', False), keepsake=('examine', '', 'box', False), shell=('examine', '', 'box', False), bell=('examine', '', 'cylinder', False), instrument=('examine', '', 'box', False),
    lantern=('move', '', 'cylinder', False), scoop=('move', '', 'box', False), tool=('move', '', 'box', False), hat=('move', '', 'cylinder', False), cushion=('move', '', 'box', False), ball=('move', '', 'cylinder', False), sack=('move', '', 'cylinder', True), box=('move', '', 'box', True),
    honeypot=('take', 'honey', 'cylinder', False), papers=('take', 'paper', 'cylinder', False), spool=('take', 'waxed_thread', 'cylinder', False), linen=('take', 'linen', 'cylinder', False), dried=('take', 'dried_food', 'cylinder', False), claylump=('take', 'clay', 'cylinder', False), feather=('take', 'heron_feather', 'cylinder', False), ingot=('take', 'iron', 'cylinder', False), resin=('take', 'cedar_resin', 'cylinder', False), broth=('take', 'warming_broth', 'cylinder', False), remedy=('take', 'herbal_remedy', 'cylinder', False))
_merge1 = merge
def merge(mb, o, x=0, y=0, z=0, rz=0, s=1.):
    _merge1(mb, o, x, y, z, rz, s); W = mb.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4); mb.props = getattr(mb, 'props', [])+[(n, W @ M) for n, M in getattr(o, 'props', [])]
def crc(*a): return '%03x' % (__import__('zlib').crc32(repr(a).encode()) & 0xfff)
def prop(mb, kind, key, build, x, y, z, rz=0):
    """Mette nel posto (x, y, z) l'oggetto kind_key; build(mb, R) lo modella attorno all'origine."""
    if FIXED[0] or not LIVE_FIRE[0]:
        with put(mb, x, y, z, rz): FIXED.insert(0, True); build(mb, random.Random(f'{kind}{key}')); FIXED.pop(0)
        return
    n = f'{kind}_{key}'
    if n not in LIB: m = MB(); FIXED.insert(0, True); build(m, random.Random(f'{kind}{key}')); FIXED.pop(0); LIB[n] = dict(kind=kind, mb=m)
    mb.props = getattr(mb, 'props', [])+[(n, mb.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'))]
def _fixed(fn):
    def f(*a, **k):
        FIXED.insert(0, True)
        try: return fn(*a, **k)
        finally: FIXED.pop(0)
    return f
p_chandelier, p_candle_stand = _fixed(p_chandelier), _fixed(p_candle_stand)
_tk, _pl, _jg, _cd, _st, _kn, _sp, _fe = tankard, plate, jug, candle, stub, knife, spoon, feast
def tankard(mb, R, x, y, z, a=0, foam=True, s=1.): pew = R.random() < .62; prop(mb, 'tankard', ('pewter' if pew else 'staves')+('_ale' if foam else ''), lambda m, Q: _tk(m, Q, 0, 0, 0, 0, foam, 1., pew), x, y, z, a)
def plate(mb, R, x, y, z, r=.11, col=PEWTER, food=None): r = .11; prop(mb, 'plate', f"{food or 'empty'}_{crc(col)}", lambda m, Q: _pl(m, Q, 0, 0, 0, r, col, food), x, y, z, R.uniform(0, 360))
def jug(mb, R, x, y, z, col='#6E4A34', h=.24, a=0): h = .20 if h < .22 else .24; prop(mb, 'jug', crc(col, h), lambda m, Q: _jg(m, Q, 0, 0, 0, col, h, 0), x, y, z, a)
def candle(mb, R, x, y, z, h=.12): h = .10 if h < .115 else .15; prop(mb, 'candle', f'{int(h*100)}', lambda m, Q: _cd(m, Q, 0, 0, 0, h), x, y, z, R.uniform(0, 360) if R else 0)
def stub(mb, R, x, y, z, h=.07, r=.020, lit=True): h = min((.04, .07, .10), key=lambda q: abs(q-h)); prop(mb, 'stub', f'{int(h*100)}', lambda m, Q: _st(m, Q, 0, 0, 0, h, .020), x, y, z, R.uniform(0, 360))
def knife(mb, R, x, y, z, a=0): prop(mb, 'knife', 'table', lambda m, Q: _kn(m, Q, 0, 0, 0, 0), x, y, z, a)
def spoon(mb, R, x, y, z, a=0, col='#9A6E46'): prop(mb, 'spoon', 'wood', lambda m, Q: _sp(m, Q, 0, 0, 0, 0), x, y, z, a)
def cup(mb, x, y, z, col='#8C9296', s=1.):
    if s < 1.2: prop(mb, 'tankard', f'mug_{crc(col)}', lambda m, Q: mug(m, 0, 0, 0, col, 1.15), x, y, z, (x*911+y*377) % 360)
    else: prop(mb, 'tankard', 'pewter', lambda m, Q: _tk(m, Q, 0, 0, 0, 0, False, 1., True), x, y, z, (x*911+y*377) % 360)
def feast(mb, R, h, items):
    for it in items:
        k, x, y = it[:3]
        if k == 'loaf': v = R.randrange(2); crumbs(mb, R, x, y-.13, h, .28, .08, 18); prop(mb, 'loaf', f'board{v}', lambda m, Q: _fe(m, Q, 0, (('loaf', 0, 0, 0),)), x, y, h, it[3] if len(it) > 3 else 0)
        elif k in ('apple', 'grapes'): v = R.randrange(3); prop(mb, k, str(v), lambda m, Q: _fe(m, Q, 0, ((k, 0, 0),)), x, y, h, R.uniform(0, 360))
        elif k == 'coins': prop(mb, 'coins', str(R.randrange(2)), lambda m, Q: coins(m, Q, 0, 0, 0), x, y, h, R.uniform(0, 360))
        else: _fe(mb, R, h, (it,))
def _movable(kind, fn):
    """Arredo piccolo che si puo' spostare: stessi parametri, stesso modello."""
    def f(R, *a, **k):
        FIXED.insert(0, True)
        try: m = fn(random.Random(f'{kind}{a}{sorted(k.items())}'), *a, **k)
        finally: FIXED.pop(0)
        m.movable = (kind, crc(a, sorted(k.items()))); return m
    f.__doc__ = fn.__doc__; return f
p_stool, p_bucket, p_basket = _movable('stool', p_stool), _movable('bucket', p_bucket), _movable('basket', p_basket)
_put0 = Room.put
def _room_put(s, piece, x, y, rz=0, z=0., g='Base', solid=True, sc=1.):
    q = getattr(piece, 'movable', None)
    if not q or not LIVE_FIRE[0] or abs(sc-1) > .03: _put0(s, piece, x, y, rz, z, g, solid, sc); return
    prop(s.g['Base'], *q, lambda m, Q: merge(m, piece), x, y, z, rz); k = len(s.col); e = MB(); e.v = piece.v; _put0_col(s, e, x, y, rz, z, solid); s.loose = getattr(s, 'loose', set()) | set(range(k, len(s.col)))
def _put0_col(s, piece, x, y, rz, z, solid):
    lo = [min(v[i] for v in piece.v) for i in range(3)]; hi = [max(v[i] for v in piece.v) for i in range(3)]
    if solid and lo[2]+z < 1.5 and hi[2]+z > .28: s.col.append((Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'), lo, hi))
def _slim_put(s, piece, x, y, rz=0, z=0., g='Base', solid=True, sc=1.):
    """solid tra 0 e 1: ingombro ridotto attorno al centro, per i pezzi tondi o sporgenti che altrimenti chiudono il passaggio."""
    k = len(s.col); _room_put(s, piece, x, y, rz, z, g, bool(solid), sc)
    if isinstance(solid, float):
        for i in range(k, len(s.col)): M, a, b = s.col[i]; c = [(a[j]+b[j])/2 for j in (0, 1)]; s.col[i] = (M, [c[0]+(a[0]-c[0])*solid, c[1]+(a[1]-c[1])*solid, a[2]], [c[0]+(b[0]-c[0])*solid, c[1]+(b[1]-c[1])*solid, b[2]])
Room.put = _slim_put
# i piccoli oggetti posati da settle() diventano pezzi sciolti, in poche varianti
for _k, _n in (('knife', 0), ('spoon', 0), ('sheets', 3), ('quill', 2), ('folded', 3), ('rag', 2), ('mallet', 1), ('chisel', 1), ('coil', 2), ('veg', 3), ('herbs', 3), ('mortar', 1), ('bottle', 3), ('jar', 4), ('bowl', 3), ('boots', 2), ('logs', 1), ('key', 1), ('coins', 2)):
    if _n: _f, _r, _h = _T[_k]; _T[_k] = ((lambda f, k, n: lambda m, R, x, y, z: prop(m, k, str(R.randrange(n)), lambda o, Q: f(o, Q, 0, 0, 0), x, y, z, R.uniform(0, 360)))(_f, _k, _n), _r, _h)
_T['bucket'] = (lambda m, R, x, y, z: prop(m, 'bucket', 'small%d' % R.randrange(2), lambda o, Q: merge(o, p_bucket(Q, .14, .25, Q.choice((None, '#8FB0B8')))), x, y, z, R.uniform(0, 360)), .18, .42); _T['sack'] = (lambda m, R, x, y, z: prop(m, 'basket', 'small', lambda o, Q: merge(o, p_basket(Q, .16, .18, None)), x, y, z), .19, .30); _T['apple'] = (lambda m, R, x, y, z: feast(m, R, z, (('apple', x, y), ('apple', x+.08, y+.02))), .10, .09)
def _books(m, R, x, y, z):
    h = 0.
    for i in range(R.choice((1, 2, 3))): v = R.randrange(4); t = (.045, .038, .032, .050)[v]; prop(m, 'book', str(v), lambda o, Q, v=v, t=t: book(o, Q, 0, 0, 0, ('#6E3A34', '#3E5A6E', '#5E6A3E', '#8A6A34')[v], ((.21, .20, .17, .23)[v], .15, t)), x, y, z+h, R.uniform(-28, 28)); h += t+.002
_T['books'] = (_books, .15, .17)
def gather(rm):
    """Raccoglie gli oggetti di tutti i gruppi, ne mette una copia nel gruppo Props (solo per luce e ombre) e tiene i loro vertici."""
    P = rm.g['Props']; P.v.clear(); P.f.clear(); P.uv.clear(); P.c.clear(); P.m.clear(); P.sm.clear(); P.s = []; rm.loose_items = []
    for g in GROUPS:
        for n, M in getattr(rm.g[g], 'props', []) if g != 'Props' else []: k = len(P.v); P.M = M.copy(); _merge1(P, LIB[n]['mb']); rm.loose_items.append((n, M, k, len(P.v)))
    P.M = Matrix(); P.fires = []
def probes(rm, step=.8):
    """Griglia di piccoli ottaedri: la luce che raccolgono serve al gioco per illuminare cio' che si muove (personaggi, oggetti spostati)."""
    w, d, h = rm.info['size']; nx, ny, nz = max(2, round(w/step)), max(2, round(d/step)), 3; V = lambda i, j, k: (-w/2+w*(i+.5)/nx, -d/2+d*(j+.5)/ny, (.35, 1.1, min(2.1, h-.25))[k]); m = MB(); e = .014
    for k in range(nz):
        for j in range(ny):
            for i in range(nx): x, y, z = V(i, j, k); m.add([(x+e, y, z), (x, y+e, z), (x-e, y, z), (x, y-e, z), (x, y, z+e), (x, y, z-e)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], [uv(PLASTER, .4, .4)]*6, [.7]*6)
    rm.probe = dict(origin=[round(-w/2+w*.5/nx, 3), .35, round(-(-d/2+d*.5/ny), 3)], count=[nx, nz, ny], step=[round(w/nx, 3), round((min(2.1, h-.25)-.35)/2, 3), round(-d/ny, 3)]); return m
def lit(rm, G, Gp):
    """Scrive in rm la luce ricevuta da ogni oggetto e dalla griglia. G, Gp: luce dei vertici di Props e delle sonde."""
    rd = lambda v: [round(float(q), 3) for q in v]; out = []
    for n, M, a, b in rm.loose_items:
        g = np.minimum(G[a:b], 3).mean(0)*1.25; q = M.to_quaternion(); t = M.translation; out.append(dict(name=n, pos=[round(t.x, 3), round(t.z, 3), round(-t.y, 3)], quat=[round(q.x, 4), round(q.z, 4), round(-q.y, 4), round(q.w, 4)], fire=rd(g[:3]), day=rd(g[3:])))
    hole = getattr(rm, 'hole', None)                                                          # niente oggetti sciolti nel vano della scala
    if hole: out = [q for q in out if not (hole[0] < q['pos'][0] < hole[1] and hole[2] < -q['pos'][2] < hole[3])]
    out = [q for q in out if q['pos'][1] < rm.info['size'][2]+.3]         # sopra il soffitto non arriva nessuno: erano i boccali di un piano tolto
    try: plan = json.load(open(os.path.join(os.path.dirname(HERE), 'art', 'interior_sweep.json'))).get(rm.name, {})
    except FileNotFoundError: plan = {}
    out = [q for q in out if not any(all(b[i]-1e-3 <= q['pos'][i] <= b[i+3]+1e-3 for i in range(3)) for b in plan.get('take', []))]      # cio' che ingombra: interior_sweep.py toglie i pezzi fissi, qui gli oggetti
    rm.prop_data = out; rm.probe['data'] = [round(float(v), 3) for v in np.minimum(Gp.reshape(-1, 6, 6).mean(1), 3).ravel()]
def write_props(export):
    """Esporta i modelli degli oggetti usati e aggiorna props.json."""
    os.makedirs(f"{OUT}/props", exist_ok=True); new = {}
    for n, e in LIB.items():
        rm = Room(n); rm.g['Base'] = e['mb']; occlude(rm, .22, depth=.6); o = finish(rm, ('Base',), False)[0]; o.name = n; bpy.context.view_layer.update(); act, item, shape, solid = KINDS[e['kind']]; vs = e['mb'].v; lo, hi = ([f(v[i] for v in vs) for i in range(3)] for f in (min, max))
        p = f"{OUT}/props/{n}.{os.getpid()}.glb"; t = sum(export([o], p).values()); os.replace(p, f"{OUT}/props/{n}.glb"); new[n] = dict(kind=e['kind'], action=act, shape=shape, solid=solid, size=[round(hi[i]-lo[i], 3) for i in (0, 2, 1)], center=[round((lo[0]+hi[0])/2, 3), round((lo[2]+hi[2])/2, 3), round(-(lo[1]+hi[1])/2, 3)], triangles=t, **(dict(item_id=item, amount=5 if e['kind'] == 'coins' else 1) if item else {}))
    return new
