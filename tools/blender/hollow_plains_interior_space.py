# Misura delle stanze su Wren (1,70 m, corpo largo 0,70 m): allarga il guscio e lascia i mobili della loro taglia. Eseguito da hollow_plains_interiors.py.
SPACE = {n: (1.3, 1.15) for n in ROOMS if n.startswith('marsh_')} | dict(floe_outpost_room=(1.3, 1.2), floe_ice_cellar=(1.3, 1.2)) | dict(
    bakery=(1.25, 1.12), bakery_loft=(1.25, 1.12), bakery_cellar=(1.25, 1.1), smithy=(1.25, 1.12), dyer=(1.25, 1.12), dyer_attic=(1.25, 1.12), potter=(1.3, 1.15), potter_cellar=(1.3, 1.12),
    herbalist=(1.25, 1.12), herbalist_cellar=(1.25, 1.1), cartwright=(1.25, 1.12), inn_common=(1.2, 1.1), inn_landing=(1.2, 1.1), inn_guest=(1.2, 1.1), inn_attic=(1.2, 1.1), inn_cellar=(1.2, 1.1),
    barn_cellar=(1.3, 1.), cooperage=(1.3, 1.15), gate_room=(1.3, 1.1), bell_base=(1.25, 1.1), bell_ringer=(1.25, 1.1), keep_archive=(1.25, 1.1), elders_hall=(1.15, 1.08), elders_cellar=(1.3, 1.1),
    tower_house=(1.35, 1.12), tower_top=(1.35, 1.12), tower_cellar=(1.35, 1.15), house_hill=(1.3, 1.15), house_twin=(1.3, 1.15), house_aframe=(1.4, 1.2), house_stepped=(1.4, 1.2),
    house_courtyard=(1.3, 1.12), house_bridge=(1.25, 1.12), house_wavy=(1.3, 1.15),
    ev_water_mill=(1.18, 1.08), ev_pavilion_room=(1.12, 1.06),
    ev_slope_house=(1.15, 1.05), ev_weaver_house=(1.15, 1.05))                                                                                      # stanza: (pianta, altezza) del guscio; la casa vista da fuori cresce uguale
# secondo allargamento delle stanze piu' strette: si applica sopra SPACE, cosi' gli arredi posati nelle misure finali restano al loro posto lungo i muri
WIDER = dict(ev_elders_house=(1.16, 1.04), tower_house=(1.14, 1.04), ev_mill_loft=(1.18, 1.05), marsh_cobbler_cabin=(1.14, 1.04), marsh_whistle_cabin=(1.14, 1.04), marsh_duck_cabin=(1.14, 1.04), marsh_watch_room=(1.14, 1.04),
    marsh_wash_home=(1.10, 1.03), marsh_candle_cabin=(1.12, 1.03), marsh_fisher_cabin=(1.12, 1.03), cd_stilt_hut=(1.16, 1.05), house_hill=(1.12, 1.04), nr_hull_cabin=(1.12, 1.04), bell_ringer=(1.12, 1.04))
WREN_R, WALL_BAND = .35, .75                                                                    # raggio del corpo nel gioco; fascia lungo i muri che non si stira
SHIFT = dict(elders_cellar={'weights_table': (-.45, -.1), 'stool': (-.3, 0)}, potter={'stool': (-.45, .1), 'clay_table': (-.40, 0)}, barn_cellar={'crate 5': (1.05, .1)}, dyer={'dye_tub': (-.40, 0), 'bucket': (-.40, 0)}, gate_room={'table': (1.1, 0), 'stool': (1.1, 0)},
             house_aframe={'table': (.15, .35), 'bench': (.15, .35), 'carver_bench': (-.05, -.12)}, house_stepped={'round_table': (1.3, -.3)})                                                                                      # stanza: {'arredo n': (dx, dy)} in metri, dopo l'allargamento; senza n vale per tutti gli arredi con quel nome
_put_room = Room.put
def _put_piece(s, piece, x, y, rz=0, z=0., g='Base', solid=True, sc=1.):
    """Come Room.put, e ricorda quali vertici, scatole, fuochi e oggetti sono di questo arredo."""
    G = 'Lamps' if getattr(piece, 'hung', False) else g; m = s.g[G]; a = [len(m.v), len(s.col), len(getattr(m, 'fires', [])), len(getattr(m, 'props', []))]; _put_room(s, piece, x, y, rz, z, g, solid, sc)
    b = [len(m.v), len(s.col), len(getattr(m, 'fires', [])), len(getattr(m, 'props', []))]
    if b[0] > a[0] or b[3] > a[3]: s.pieces = getattr(s, 'pieces', [])+[dict(g=G, a=a, b=b, at=Vector((x, y, z)), wall=g.startswith('Wall'), up=g == 'Ceiling' or G == 'Lamps', shell=getattr(piece, 'shell', False), span=getattr(piece, 'span', False), nome=getattr(piece, 'nome', '-'))]
Room.put = _put_piece
def _tagged(fn, **k):
    def f(*a, **q):
        m = fn(*a, **q); [setattr(m, n, v) for n, v in k.items()]; return m
    f.__doc__ = fn.__doc__; return f
p_stairs = _tagged(p_stairs, shell=True); p_curved_bench = _tagged(p_curved_bench, span=True)
for _n in [n for n in globals() if n.startswith('p_') and callable(globals()[n])]: globals()[_n] = _tagged(globals()[_n], nome=_n[2:])
def grow(rm, k, kv):
    """Il guscio (muri, pavimento, tetto, porte, finestre) cresce di k in pianta e di kv in altezza; gli arredi restano a misura, i muri se li portano dietro e il centro si apre."""
    if k == kv == 1: return
    K = Vector((k, k, kv)); by = lambda v: Vector((v[0]*k, v[1]*k, v[2]*kv)); mean = (k*k*kv)**(1/3)
    HX, HY = rm.info['size'][0]/2, rm.info['size'][1]/2
    def ax(u, H): d = H-abs(u); return math.copysign(k*H-d, u) if d < WALL_BAND else u*(k*H-WALL_BAND)/(H-WALL_BAND)
    P = getattr(rm, 'pieces', []); own = {g: [None]*len(rm.g[g].v) for g in rm.g}
    for p in P:
        V = rm.g[p['g']].v[p['a'][0]:p['b'][0]]; own[p['g']][p['a'][0]:p['b'][0]] = [p]*len(V); V = V or [p['at']]
        p['lo'] = [min(v[i] for v in V) for i in range(3)]; p['hi'] = [max(v[i] for v in V) for i in range(3)]; c = p['at']
        if abs(c.x) < .02 and abs(c.y) < .02 and max((p['hi'][0]-p['lo'][0])/HX, (p['hi'][1]-p['lo'][1])/HY) > .5 and max(abs(q) for q in p['lo'][:2]+p['hi'][:2]) > .5: p['span'] = True
    sills = [(W.translation.x, W.translation.y, W.translation.z) for W, w, h in rm.windows]
    for i, p in enumerate(P):
        c = p['at']; z = c.z
        if p['shell'] or p['span']: p['d'] = None; continue
        under = [q for q in P[:i] if not q['up'] and q.get('d') is not None and q['lo'][0]-.03 < c.x < q['hi'][0]+.03 and q['lo'][1]-.03 < c.y < q['hi'][1]+.03 and -.12 < z-q['lo'][2] and z < q['hi'][2]+.12] if .06 < z and not p['up'] and not p['wall'] else []
        if under: p['d'] = min(under, key=lambda q: abs(q['hi'][2]-z))['d'].copy(); continue
        dz = z*(kv-1) if p['up'] or z > (2.0 if p['wall'] else .3) else 0.; x, y = ax(c.x, HX), ax(c.y, HY)
        for sx, sy, sz in sills:
            if p['wall'] and abs(z-sz) < .14 and math.hypot(sx-c.x, sy-c.y) < .42: dz = sz*(kv-1); x, y = (k*c.x, y) if abs(abs(c.y)-HY) < abs(abs(c.x)-HX) else (x, k*c.y)
        t = p['nome'], sum(q['nome'] == p['nome'] for q in P[:i]); u = SHIFT.get(rm.name, {}).get('%s %d' % t, SHIFT.get(rm.name, {}).get(t[0], (0, 0)))
        p['d'] = Vector((x-c.x+u[0], y-c.y+u[1], dz))
    def move(v, p):
        if p is None or p['shell']: return by(v)
        if p['span']: return Vector((ax(v.x, HX), ax(v.y, HY), v.z*kv if p['up'] or p['at'].z > 1.9 or p['lo'][2] > 1.6 else v.z)) if not hasattr(rm, 'round') and p['at'].length < .02 else Vector((v.x*k, v.y*k, v.z))
        z = v.z; top = p['hi'][2]
        if top > rm.tall*.93 and not p['up'] and p['lo'][2] < 1.2 and z > 1.5: z = 1.5+(z-1.5)*(top*kv-1.5)/(top-1.5)        # canne fumarie e pali arrivano ancora al tetto
        return Vector((v.x+p['d'].x, v.y+p['d'].y, z+p['d'].z))
    rm.tall = min([rm.info['size'][2]]+[b[2] for M, a, b in rm.col if b[2] > 1.9 and max(b[0]-a[0], b[1]-a[1]) > 2.5]); L = {}
    for g, m in rm.g.items():
        m.v = [move(v, p) for v, p in zip(m.v, own[g])]
        for key, j in (('fires', 2), ('props', 3)):
            Q = getattr(m, key, []); who = [None]*len(Q)
            for p in P:
                if p['g'] == g: who[p['a'][j]:p['b'][j]] = [p]*(p['b'][j]-p['a'][j])
            if key == 'fires': m.fires = [(move(q, p), h*(1 if p else kv), w*(1 if p else k)) for (q, h, w), p in zip(Q, who)]
            else:
                out = []
                for (n, M), p in zip(Q, who): M = M.copy(); M.translation = move(M.translation, p); out.append((n, M))
                m.props = out
    who = [None]*len(rm.col)
    for p in P: who[p['a'][1]:p['b'][1]] = [p]*(p['b'][1]-p['a'][1])
    col = []
    for (M, a, b), p in zip(rm.col, who):
        M = M.copy()
        if p is None or p['shell'] or p['span']: M.translation = by(M.translation); a, b = by(a), by(b)
        else: M.translation = M.translation+p['d']
        col.append((M, a, b))
    rm.col = col; S = lambda M: Matrix.LocRotScale(by(M.to_translation()), M.to_quaternion(), M.to_scale()); rm.windows = [(S(M), w*k, h*kv) for M, w, h in rm.windows]
    if getattr(rm, 'open', None): rm.open = [(S(M), w*k, h*kv) for M, w, h in rm.open]
    for l in rm.lights:
        q = Vector((l['pos'][0], -l['pos'][2], l['pos'][1])); D = [(sum(max(p['lo'][i]-q[i], 0, q[i]-p['hi'][i])**2 for i in range(3))**.5-(.12 if p['up'] else 0), n, p) for n, p in enumerate(P) if p.get('d') is not None and max(p['hi'][i]-p['lo'][i] for i in range(3)) < 3.4]; t = min(D)[2] if D and min(D)[0] < .40 else None
        q = q+t['d'] if t else Vector((ax(q.x, HX), ax(q.y, HY), q.z*kv if q.z > 1.3 else q.z)); l['pos'] = [round(q.x, 3), round(q.z, 3), round(-q.y, 3)]; l['energy'] *= mean**1.6; l['range'] *= mean**.8
    for e in rm.exits: e['at'] = [e['at'][0]*k, e['at'][1]*kv, e['at'][2]*k]
    rm.ampia = True; i = rm.info; i['size'] = [round(q*u, 2) for q, u in zip(i['size'], K)]; i['spawn'] = [i['spawn'][0]*k, (i['spawn'][1]-.05)*kv+.05, i['spawn'][2]*k]
    for key in ('ramp', 'stair'):
        if key in i: p, q, w = i[key]; i[key] = [list(by(p)), list(by(q)), w*k]
