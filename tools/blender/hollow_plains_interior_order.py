"""Oggetti piccoli con un motivo (Valerio, 27/12/2026: niente oggetti a caso). Eseguito da hollow_plains_interiors.py dopo gli arredi.
Prima settle() spargeva a sorte chiavi, corde, stivali, libri e stracci su ogni piano e sul pavimento di ogni stanza.
Ora ogni piano libero riceve al massimo una scena: gli oggetti di un solo gesto (scrivere, mangiare, pestare le erbe), nel verso di chi
lo compie, dal lato da cui ci si arriva. A terra restano solo stivali accanto alla porta di casa e ceppi accanto al fuoco.
Farina, trucioli, paglia e briciole continuano a cadere dove si lavora."""
# scena: (larghezza, profondita', oggetti (nome, lungo il bordo, verso il fondo, giro)). Origine al centro del bordo dalla parte di chi la usa.
SCENES = dict(
    pasto=((.52, .30), (('plate', 0, .15, 0), ('spoon', .165, .15, 90), ('knife', -.165, .15, 90), ('tankard', .20, .31, 30))),
    bevuta=((.50, .32), (('jug', 0, .27, 200), ('tankard', -.17, .13, 200), ('tankard', .16, .14, -20))),
    scrivere=((.66, .34), (('sheets', 0, .16, 0), ('quill', .20, .24, 0), ('books', .30, .20, 0), ('candle', -.23, .25, 0))),
    leggere=((.44, .28), (('books', 0, .15, 0), ('candle', .21, .23, 0))),
    conti=((.60, .30), (('books', -.12, .15, 0), ('coins', .07, .12, 0), ('coins', .13, .18, 40), ('quill', .24, .21, 0), ('stub', -.29, .22, 0))),
    cucina=((.62, .36), (('bowl', 0, .15, 0), ('knife', .17, .15, 90), ('veg', -.23, .17, 0), ('jar', .12, .32, 0), ('jar', -.05, .33, 0))),
    impasto=((.60, .36), (('flour', 0, .16, 0), ('loaf', .0, .17, 12), ('bowl', -.27, .20, 0), ('jug', .26, .24, 20))),
    erbe=((.64, .34), (('mortar', 0, .16, 0), ('herbs', -.21, .16, 15), ('bottle', .20, .26, 0), ('bowl', .24, .10, 0))),
    legno=((.58, .32), (('sheets', -.16, .16, 0), ('mallet', .13, .22, 0), ('chisel', .13, .08, 0), ('stub', -.02, .28, 0))),
    creta=((.56, .32), (('bowl', 0, .14, 0), ('jar', .20, .22, 0), ('rag', -.22, .16, 0))),
    tinta=((.60, .32), (('folded', -.18, .17, 0), ('bowl', .08, .15, 0), ('bottle', .26, .20, 0))),
    vasi=((.52, .16), (('jar', -.18, .08, 0), ('jar', 0, .08, 0), ('jar', .18, .08, 0))),
    bottiglie=((.44, .16), (('bottle', -.13, .08, 0), ('bottle', .13, .08, 0))),
    ciotole=((.50, .22), (('bowl', -.12, .11, 0), ('bowl', .12, .11, 0))),
    libri=((.28, .18), (('books', 0, .09, 0),)),
    panni=((.32, .26), (('folded', 0, .13, 0),)),
    boccali=((.44, .16), (('tankard', -.13, .08, 60), ('tankard', .02, .08, 60), ('tankard', .17, .08, 60))),
    lume=((.20, .18), (('candle', 0, .09, 0),)),
)
# tema: (scene da tavolo, scene da mensola). Le altre stanze hanno gia' oggetti scelti a mano: ricevono solo la polvere del lavoro.
WORK = dict(bakery=('impasto cucina', 'vasi ciotole'), store=('conti cucina', 'vasi bottiglie ciotole'), inn=('pasto bevuta', 'boccali bottiglie ciotole'), bed=('leggere bevuta', 'libri panni lume'),
    herbs=('erbe scrivere', 'bottiglie vasi libri'), wood=('legno', 'vasi lume'), clay=('creta', 'ciotole vasi'), dye=('tinta', 'panni bottiglie'), scribe=('scrivere leggere', 'libri lume'), guard=('bevuta conti', 'boccali lume'))
DUST = {'flour', 'straw', 'crumbs', 'shavings', 'nails', 'pebbles', 'leaves'}
DIRTY = {'store', 'wood', 'clay', 'herbs'}                                                          # paglia, ghiaia e foglie secche solo dove si lavora o si conserva
_spargi, OLD_THEMES, SCELTE = settle, dict(THEMES), 9                                              # SCELTE: scene al massimo in una stanza
def _surfaces(T, bx, top, low=.50, step=.07):
    """Piani orizzontali liberi: [(quota, celle)], celle vicine alla stessa altezza e con aria sopra."""
    dn, up, layers = Vector((0, 0, -1)), Vector((0, 0, 1)), {}
    for i in range(int((bx[1]-bx[0])/step)+1):
        for j in range(int((bx[3]-bx[2])/step)+1):
            x, y, z = bx[0]+i*step, bx[2]+j*step, top
            for _ in range(9):
                hit = T.ray_cast(Vector((x, y, z)), dn, 12.)
                if hit[0] is None: break
                p, n = hit[0], hit[1]; z = p.z-.02
                if n.z > .985 and low < p.z < 1.62:
                    air = T.ray_cast(p+up*.012, up, .7)[3]
                    if air is None or air > .20: layers.setdefault((i, j), []).append((p.z, air or .7))
    todo = {(k, a) for k, v in layers.items() for a in range(len(v))}; out = []
    while todo:
        s = todo.pop(); group, front = [s], [s]
        while front:
            (i, j), a = front.pop(); z = layers[i, j][a][0]
            for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                for b, (w, _a) in enumerate(layers.get(q, ())):
                    if (q, b) in todo and abs(w-z) < .008: todo.remove((q, b)); group.append((q, b)); front.append((q, b))
        if len(group) >= 8: zs = sorted(layers[k][a][0] for k, a in group); out.append((zs[len(zs)//2], [Vector((bx[0]+k[0]*step, bx[2]+k[1]*step)) for k, _a in group], sorted(layers[k][a][1] for k, a in group)[len(group)//3]))
    return sorted(out, key=lambda g: (-len(g[1]), g[0], g[1][0].x, g[1][0].y))
def _frame(cells, step=.07):
    """Rettangolo piu' stretto attorno alle celle: (centro, asse lungo, lunghezza, profondita', quanto e' pieno)."""
    best = None
    for k in range(18):
        a = math.radians(k*5); u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a))); U, V = [c.dot(u) for c in cells], [c.dot(v) for c in cells]; L, D = max(U)-min(U)+step, max(V)-min(V)+step
        if best is None or L*D < best[0]-1e-4: best = (L*D, u*(max(U)+min(U))/2+v*(max(V)+min(V))/2, u, v, L, D)
    A, c, u, v, L, D = best
    if D > L: u, v, L, D = v, -u, D, L
    return c, u, L, D, len(cells)*step*step/A
def _steps(spots):
    """Quali piani sono gradini: [(centro, asse lungo, lunghezza, profondita', quota)] -> indici. Un gradino ne ha un altro uguale, piu' alto o piu' basso di un'alzata
    e spostato di una pedata; le mensole invece stanno una sopra l'altra."""
    out = set()
    for i, (c, u, L, D, z) in enumerate(spots):
        for k, (c2, u2, L2, D2, z2) in enumerate(spots):
            d = c2-c
            if k != i and abs(L-L2) < .16 and D < .46 and D2 < .46 and .11 < abs(z-z2) < .40 and .09 < d.length < .46 and abs(d.dot(u)) < .22: out |= {i, k}
    return out
def settle(rm, R, tops=26, floors=20):
    """Una scena per piano, poi la polvere del mestiere. Ritorna quanti oggetti ha posato (sui piani, a terra)."""
    from mathutils.bvhtree import BVHTree
    gather(rm); theme = THEME_OF.get(rm.name, 'store'); work = None if rm.name in FEW else WORK.get(theme); placed = [0, 0]
    if work:
        vs, fs = [], []
        for g in GROUPS:
            m = rm.g[g]; k = len(vs); vs += m.v; fs += [[k+i for i in f] for f in m.f]
        T = BVHTree.FromPolygons(vs, fs); dn, up = Vector((0, 0, -1)), Vector((0, 0, 1)); X = [v.x for v in vs]; Y = [v.y for v in vs]; bx = (max(min(X), -9), min(max(X), 9), max(min(Y), -9), min(max(Y), 9)); done = []
        fires = [q for g in GROUPS for q, h, w in getattr(rm.g[g], 'fires', [])]; panes = [(W @ Vector((0, 0, h/2))) for W, w, h in ((q[0], q[1], q[2]) for q in rm.windows)]; mine = [M.translation.copy() for _n, M, _a, _b in rm.loose_items]
        gates = [(e['to'], Vector((e['at'][0], -e['at'][2], e['at'][1]))) for e in rm.exits]
        def free(p, r, h):
            if any((p.to_2d()-q.to_2d()).length < r+s and abs(p.z-q.z) < .3 for q, s in done): return False
            for i in range(10):
                a = .6283*i; o = p+Vector((r*math.cos(a), r*math.sin(a), 0)); hit = T.ray_cast(o+up*.05, dn, .09)
                if hit[0] is None or abs(hit[0].z-p.z) > .007 or T.ray_cast(o+up*.012, up, h)[0] is not None: return False
                for z in (.02, h*.6):
                    if T.ray_cast(p+up*z, (o-p).normalized(), r+.008)[0] is not None: return False
            return T.ray_cast(p+up*.012, up, h)[0] is None
        def lay(name, p, turn):
            fn, r, h = _T[name]; m = rm.g['Base']; n = len(getattr(m, 'props', [])); at = p.copy(); hit = T.ray_cast(at+up*.05, dn, .1); at.z = hit[0].z if hit[0] is not None else at.z
            fn(m, R, at.x, at.y, at.z); new = getattr(m, 'props', [])
            for i in range(n, len(new)):                                                            # il giro lo decide la scena, non il caso; i libri impilati restano un po' storti
                k, M = new[i]; new[i] = (k, Matrix.Translation(M.translation) @ Matrix.Rotation(turn+math.radians((i-n)*9), 4, 'Z'))
            done.append((at, r)); return len(new)-n
        pools = [w.split() for w in work]; used = [0, 0]; most = SCELTE; scenes = 0; last = {}; used_sill = False
        planes = _surfaces(T, bx, rm.info.get('size', [4, 4, 3])[2]+2., .36); frames = [_frame(cells) for _z, cells, _a in planes]; stairs = _steps([(*f[:4], planes[i][0]) for i, f in enumerate(frames)])
        for i_, (z, cells, air) in enumerate(planes):
            if scenes >= most: break
            if i_ in stairs or z < .50: continue                                                    # sui gradini si passa: restano vuoti
            c, u, L, D, full = frames[i_]; mid = Vector((c.x, c.y, z)); low = z < .62
            if low or L < .34 or any((q.to_2d()-c).length < max(.75, L*.5) for q in fires): continue
            if sum(1 for q in mine if abs(q.z-z) < .05 and abs((q.to_2d()-c).dot(u)) < L/2 and (q.to_2d()-c).length < max(L, D)*.75) >= 2: continue      # piano gia' composto a mano
            sill = any((q-mid).length < .75 for q in panes) and D < .34; table = D >= .42 and L >= .58 and full > .70 and air > .45 and z < 1.12
            if not table and (D > .42 or D < .14 or full < .6): continue
            v = Vector((-u.y, u.x)); away = [T.ray_cast(mid+up*.10+(s*v*(D/2+.03)).to_3d(), (s*v).to_3d(), 3.)[3] or 3. for s in (1, -1)]
            sides = [(-1 if d is away[0] else 1) for d in sorted(away, reverse=True) if d > .55]    # fondo = dal lato opposto a quello da cui si arriva
            if not sides: continue
            if table and min(away) > .55 and L < .9 and full < .84: sides = sides[:1]
            pool = pools[0 if table else 1]; sort_ = (['vasi'] if not used_sill else []) if sill else pool[used[not table] % len(pool):]+pool[:used[not table] % len(pool)]; put_ = False
            for name in sort_:
                (sw, sd), things = SCENES[name]
                if last.get(name, 0) >= (3 if name == 'pasto' else 2) or sw > L+.02 or sd > D+.05: continue
                spots = sorted((abs(a)*(1 if table else .3)+b*.8, a, b, s) for s in sides for a in [(-(L-sw)/2)+.05*i for i in range(int((L-sw)/.05)+1)] for b in ((.03, .07, .12, .18) if table else (.0, .03, .06)))
                for _k, a, b, s in spots:
                    f = v*s; g = Vector((f.y, -f.x)); edge = c-f*(D/2)+g*a+f*b; P = [(n_, Vector((*(edge+g*dx+f*dy), z)), t_) for n_, dx, dy, t_ in things]
                    if all(free(p, _T[n_][1]*(.55 if n_ in ('spoon', 'knife', 'chisel', 'mallet', 'flour', 'sheets') else .9), _T[n_][2]) for n_, p, _t in P):
                        for n_, p, t_ in P:
                            got = lay(n_, p, math.atan2(g.y, g.x)+math.radians(t_)); placed[0] += got
                        put_ = True; used_sill |= sill; break
                if put_: last[name] = last.get(name, 0)+1; used[not table] += 1; scenes += 1; break
        have = [n for n, *_r in rm.loose_items]
        def by_wall(near, lo, hi, name, k=1):
            """Il posto libero piu' vicino a `near`, a terra e contro una parete."""
            r, h = _T[name][1:]; best = None
            for i in range(48):
                a = i*.1309
                for d in (lo+q*.12 for q in range(int((hi-lo)/.12)+1)):
                    p = Vector((near.x+d*math.cos(a), near.y+d*math.sin(a), 0)); hit = T.ray_cast(p+up*.5, dn, .7)
                    if hit[0] is None or hit[0].z > .08: continue
                    p.z = hit[0].z; w = min((T.ray_cast(p+up*.18, Vector((math.cos(q), math.sin(q), 0)), 1.)[3] or 9., q) for q in (.3927*j for j in range(16)))
                    if w[0] < r+.12 and (best is None or d < best[0]) and free(p, r*.9, h) and all((p-g).to_2d().length > 1.05 for _t, g in gates): best = (d, p, w[1])
            if best: placed[1] += lay(name, best[1], best[2]+math.pi/2)
        home = [g for t, g in gates if t == 'outside']
        if home and theme in ('bed', 'inn', 'herbs', 'scribe', 'guard') and not any(n.startswith('boots') for n in have): by_wall(home[0], 1.05, 2.2, 'boots')
        if fires and not any(n.startswith('logs') for n in have) and theme not in ('bakery', 'clay'): by_wall(min(fires, key=lambda q: q.z), .55, 1.5, 'logs')
        gather(rm)
    A, B = OLD_THEMES.get(theme) or THEMES[theme]; keep = lambda q: [n for n in q if n in DUST and (n not in ('straw', 'pebbles', 'leaves') or not work or theme in DIRTY)] or ['nulla']
    was = THEMES.get(theme); THEMES[theme] = (keep(A), keep(B))
    try: dust = _spargi(rm, R, 0, 0)
    finally: THEMES[theme] = was
    rm.info['small_props'] = sum(placed)+sum(dust); gather(rm); return [placed[0]+dust[0], placed[1]+dust[1]]
_T['nulla'] = (lambda *a: None, .1, .1)
def reorder(rm, old):
    """Solo gli oggetti sciolti di una stanza gia' cotta (SOLO_OGGETTI=1): la luce che ricevono viene dalla griglia salvata con la stanza."""
    pr = old['probes']; o, st, n = (np.array(pr[k], float) for k in ('origin', 'step', 'count')); n = n.astype(int); G = np.array(pr['data'], float).reshape(n[1], n[2], n[0], 6)
    def light(p):
        q = np.clip((np.array(p)-o)/st, 0, n-1); lo = np.floor(q).astype(int); s, t = np.zeros(6), 0.
        for c in range(8):
            d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); e = np.minimum(lo+d, n-1); w = 1-abs(e-q); g = G[e[1], e[2], e[0]]; w = max(w[0]*w[1]*w[2], 1e-3)*(.01 if np.linalg.norm(g[:3]+g[3:]) < .004 else 1); s += g*w; t += w
        return s/t
    rm.loose_items = [i for i in rm.loose_items]; G6 = np.zeros((max([b for *_q, b in rm.loose_items] or [0]), 6)); keep = {(p['name'], *(round(q, 2) for q in p['pos'])): p for p in old['props']}; same = 0
    rm.probe = {}; Gp = np.zeros((36, 6)); lit(rm, G6, Gp); out = []
    for p in rm.prop_data:
        a = keep.get((p['name'], *(round(q, 2) for q in p['pos'])))
        if a: out.append(a); same += 1
        else: g = light([p['pos'][0], p['pos'][1]+.1, p['pos'][2]]); out.append({**p, 'fire': [round(float(q), 3) for q in g[:3]], 'day': [round(float(q), 3) for q in g[3:]]})
    print(f"OGGETTI {rm.name}: {len(old['props'])} -> {len(out)}, rimasti {same}"); return out
