# Quarta revisione delle stanze, gruppo J (eseguito da hollow_plains_interiors.py).
# Erborista con la serra, bottega del vasaio, pianerottolo della locanda.
THEMES.update(j47_erbe=(['bowl', 'crumbs'], ['leaves']), j47_creta=(['bowl'], ['pebbles']), j47_scale=(['h46_nulla'], ['leaves']))
THEME_OF.update(herbalist='j47_erbe', potter='j47_creta', inn_landing='j47_scale')
# ---------- togliere e spostare cio' che c'era
def j47_pick(rm, nome, which=None): Q = [p for p in rm.pieces if p['nome'] == nome]; return Q if which is None else [Q[i] for i in which]
def j47_cut(rm, nome, which=None):
    """Toglie arredi gia' posati: vertici, facce, scatole di collisione, fuochi e oggetti."""
    for p in j47_pick(rm, nome, which):
        g = p['g']; m = rm.g[g]; a, b = list(p['a']), list(p['b']); rm.pieces = [q for q in rm.pieces if q is not p]; n = b[0]-a[0]; m.s += [(0., .8)]*(len(m.v)-len(m.s))
        if n:
            K = [i for i, f in enumerate(m.f) if not a[0] <= f[0] < b[0]]; m.f = [[v-n if v >= b[0] else v for v in m.f[i]] for i in K]; m.uv, m.m, m.sm = ([L[i] for i in K] for L in (m.uv, m.m, m.sm))
            for L in (m.v, m.c, m.s): del L[a[0]:b[0]]
        del rm.col[a[1]:b[1]]; rm.loose = {i-(b[1]-a[1])*(i >= b[1]) for i in getattr(rm, 'loose', set()) if not a[1] <= i < b[1]}
        if b[2] > a[2]: del m.fires[a[2]:b[2]]
        if b[3] > a[3]: del m.props[a[3]:b[3]]
        for q in rm.pieces:
            for j in range(4):
                if q['a'][j] >= b[j] and (j == 1 or q['g'] == g): d = b[j]-a[j]; q['a'][j] -= d; q['b'][j] -= d
def j47_move(rm, nome, i, X, Y, rz=0):
    """Rimette altrove un arredo gia' posato, con le misure della stanza allargata; rz = giro in piu'."""
    p = j47_pick(rm, nome, [i])[0]; m = rm.g[p['g']]; a, b = p['a'], p['b']; o = p['at']; n = Vector((*grown_xy(rm, X, Y), o.z)); D = Matrix.Translation(n) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Translation(-o); p['at'] = n
    m.v[a[0]:b[0]] = [D @ v for v in m.v[a[0]:b[0]]]; rm.col[a[1]:b[1]] = [(D @ M, lo, hi) for M, lo, hi in rm.col[a[1]:b[1]]]
    if b[2] > a[2]: m.fires[a[2]:b[2]] = [(D @ q, h, w) for q, h, w in m.fires[a[2]:b[2]]]
    if b[3] > a[3]: m.props[a[3]:b[3]] = [(k, D @ M) for k, M in m.props[a[3]:b[3]]]
def j47_wipe(rm, g, test):
    """Toglie facce del guscio (non degli arredi): test(centro della faccia, classe di superficie, materiale)."""
    m = rm.g[g]; own = bytearray(len(m.v)); m.s += [(0., .8)]*(len(m.v)-len(m.s))
    for p in rm.pieces:
        if p['g'] == g: own[p['a'][0]:p['b'][0]] = b'\1'*(p['b'][0]-p['a'][0])
    K = [i for i, f in enumerate(m.f) if own[f[0]] or not test(sum((Vector(m.v[v]) for v in f), Vector())/len(f), m.s[f[0]], m.m[i])]; m.f, m.uv, m.m, m.sm = ([L[i] for i in K] for L in (m.f, m.uv, m.m, m.sm))
@contextmanager
def j47_final(rm, g):
    """Guscio modellato con le misure della stanza gia' allargata."""
    mb = rm.g[g]; k, kv = SPACE.get(rm.name, (1, 1)); o = mb.M.copy(); mb.M = o @ Matrix.Diagonal((1/k, 1/k, 1/kv, 1))
    try: yield mb
    finally: mb.M = o
@contextmanager
def j47_cls(mb, c):
    o = getattr(mb, 'cls', None); mb.cls = c
    try: yield
    finally: mb.cls = o
@contextmanager
def j47_clay(mb):
    """I pezzi aggiunti qui dentro diventano terracotta liscia invece di legno."""
    n = len(mb.uv); yield
    for i in range(n, len(mb.uv)): mb.uv[i] = [uv(PLASTER, *q) for q in mb.uv[i]]
def j47_disc(mb, x, y, z, rx, ry, col, n=14, wob=.12, sd=0., rz=0., q=1.):
    """Macchia, foglio o pozza bassa dal bordo mosso."""
    c, s = math.cos(rz), math.sin(rz); P = [(lambda r, a: (r*rx*math.cos(a), r*ry*math.sin(a)))(1+wob*2*n3((math.cos(6.2832*i/n)*2, math.sin(6.2832*i/n)*2, sd), 1.), 6.2832*i/n) for i in range(n)]
    with tint(mb, col): mb.add([(x+u*c-v*s, y+u*s+v*c, z) for u, v in P], [tuple(range(n))], [uv(PLASTER, .4+.1*u, .4+.1*v) for u, v in P], [q]*n, smooth=False)
# ---------- piante
J47_GR = ('#6E9A44', '#5C8A3A', '#84AC50'); J47_SAGE = ('#8FA27C', '#A3B48E', '#7C9270')
def j47_blade(mb, p, d, L, w, col, droop=.25, q=(.62, .95, 1.)):
    """Foglia lunga in tre tratti, piegata verso terra."""
    p, d = Vector(p), Vector(d).normalized(); t = d.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > .05 else Vector((1, 0, 0)); g = lambda k: p+d*L*k-Vector((0, 0, droop*L*k*k)); a, b = g(.30), g(.68)
    with tint(mb, col): mb.add([p, a+t*w*.42, a-t*w*.42, b+t*w*.40, b-t*w*.40, g(1.)], [(0, 1, 2), (1, 3, 4, 2), (3, 5, 4)], [uv(PLASTER, .3+.03*i, .4) for i in range(6)], [q[0], q[1], q[1], q[2], q[2], q[2]], mat=1, smooth=False)
def j47_bloom(mb, R, p, d, r, col, eye='#C98A2A', k=9):
    """Fiore a petali aperti rivolto verso d."""
    p, d = Vector(p), Vector(d).normalized(); t = d.orthogonal().normalized(); s = d.cross(t); a0 = R.uniform(0, 6.28)
    with tint(mb, col): mb.add([p]+[p+(t*math.cos(a0+math.pi*i/k)+s*math.sin(a0+math.pi*i/k))*r*(1 if i % 2 else .55)+d*r*(.10 if i % 2 else .02) for i in range(2*k)], [(0, 1+i, 1+(i+1) % (2*k)) for i in range(2*k)], [uv(PLASTER, .4, .4)]*(2*k+1), [.7]+[1.]*(2*k), mat=1, smooth=False)
    soft(mb, tuple(p+d*r*.02-Vector((0, 0, r*.12))), (r*.62, r*.62, r*.34), eye, 2, 0, 7, 4)
def j47_herb(mb, R, kind, s=1.):
    """Pianta viva, terra a z = 0: bush, sage, lavender, bell, sun, fern, aloe, vine."""
    U = lambda e0, e1: (lambda a, e: Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))(R.uniform(0, 6.283), R.uniform(e0, e1))
    if kind in ('bush', 'sage'):
        C_ = J47_GR if kind == 'bush' else J47_SAGE
        for _ in range(11):
            d = U(.7, 1.45); L = s*R.uniform(.16, .30); e = d*L; rod(mb, (0, 0, -.01), e, .004*s, '#6A6E3A', .002, 4)
            for k in range(8): t = .30+.70*k/7; v = U(-.1, .7); j47_blade(mb, d*L*t, v, s*R.uniform(.055, .085), s*.042, R.choice(C_), .3)
    elif kind in ('lavender', 'bell'):
        for _ in range(13 if kind == 'lavender' else 5):
            d = U(1.05, 1.5); L = s*(R.uniform(.26, .38) if kind == 'lavender' else R.uniform(.45, .68)); rod(mb, (0, 0, -.01), d*L, .0035*s, '#7E9054', .002, 4)
            if kind == 'lavender': [j47_blade(mb, d*L*(.62+.035*k), U(.3, 1.2), .032*s, .020*s, R.choice(('#8A5CC0', '#A47AD2', '#7448A8')), 0) for k in range(12)]
            else:
                for k in range(9): q = d*L*(.45+.06*k); a = k*2.2; v = Vector((math.cos(a), math.sin(a), -.55)); j = q+v*.030*s; turn(mb, [(.006*s, .030*s, .7), (.014*s, .018*s, .9), (.020*s, 0, 1.05)], ('#C4588E', '#D77CA6')[k % 2], tuple(j+Vector((0, 0, -.02*s))), n=6)
        for _ in range(12): j47_blade(mb, (0, 0, 0), U(.2, .9), s*R.uniform(.13, .22), s*(.016 if kind == 'lavender' else .060), R.choice(J47_SAGE if kind == 'lavender' else J47_GR), .5)
    elif kind == 'sun':
        for i in range(8): d = U(.85, 1.45); L = s*R.uniform(.20, .32); rod(mb, (0, 0, -.01), d*L, .004*s, '#7E9054', .003, 4); j47_bloom(mb, R, d*L, d+Vector((0, 0, .6)), .042*s, R.choice(('#F09A2A', '#F2B23A', '#E8842A')), '#A8601E'); [j47_blade(mb, d*L*t, U(-.1, .6), .08*s, .026*s, R.choice(J47_GR)) for t in (.3, .5, .7)]
    elif kind == 'fern':
        for i in range(11):
            a = 6.283*i/11+R.uniform(-.2, .2); L = s*R.uniform(.34, .50); u = Vector((math.cos(a), math.sin(a), 0)); f = lambda t: u*L*t*.95+Vector((0, 0, L*(1.15*t-1.05*t*t))); w = Vector((-u.y, u.x, 0)); tube(mb, [f(t) for t in (0, .33, .66, 1)], .004*s, .0015*s, '#6E8A3E', 4, PLASTER, 2)
            for k in range(11): t = .16+.80*k/10; [j47_blade(mb, f(t), w*g+u*.45-Vector((0, 0, .12)), s*.105*math.sin(math.pi*(t*.80+.16)), .024*s, J47_GR[(i+k) % 3], .2) for g in (-1, 1)]
    elif kind == 'aloe':
        for i in range(16): d = U(.35, 1.25); j47_blade(mb, d*.01, d, s*R.uniform(.20, .30), s*.050, R.choice(('#7FA88A', '#94B898', '#6E9A7E')), -.12)
def j47_pot(mb, R, r=.10, h=.17, col='#C06C40', x=0, y=0, z=0):
    """Vaso da serra col bordo grosso e la terra dentro; ritorna la quota della terra."""
    turn(mb, [(0, 0, .5), (r*.68, 0, .6), (r*.72, .010, .8), (r*.94, h*.72, .95), (r*1.10, h*.74, .75), (r*1.13, h*.78, 1), (r*1.13, h*.97, 1.05), (r*1.04, h, 1.05), (r*.96, h*.96, .7), (r*.94, h*.86, .5)], col, (x, y, z), PLASTER, 16); turn(mb, [(r*.96, h*.86, .7), (r*.5, h*.90, .9), (0, h*.89, 1)], '#4A3426', (x, y, z), PLASTER, 12); return z+h*.88
def j47_potted(mb, R, kind, x, y, z, s=1., col='#C06C40', r=.10):
    t = j47_pot(mb, R, r, r*1.65, col, x, y, z)
    with put(mb, x, y, t): j47_herb(mb, R, kind, s)
def j47_trail(mb, R, P, k=16, s=.075, cols=J47_GR):
    """Rampicante lungo i punti P: fusto sottile e foglie ai lati."""
    P = [Vector(p) for p in P]; tube(mb, P, .006, .003, '#6E7A3A', 4, PLASTER, 3)
    for i in range(k): t = (i+.5)/k*(len(P)-1); j = min(len(P)-2, int(t)); a = R.uniform(0, 6.28); j47_blade(mb, P[j].lerp(P[j+1], t-j), (math.cos(a), math.sin(a), R.uniform(-.6, .4)), s*R.uniform(.7, 1.2), s*.62, R.choice(cols), .4)
def j47_bunch(mb, R, x, y, z, kind, L=.52):
    """Mazzo fitto legato e appeso a testa in giu', diverso per erba."""
    C_ = dict(lav=('#8A5CC0', '#A47AD2', '#6E44A0'), oro=('#E2AE34', '#F0C450', '#C98E22'), bia=('#F2EAD2', '#E6DAB8', '#FFF6E2'), sal=J47_SAGE, ros=('#C4402E', '#D8603C', '#A83226'), men=J47_GR, rsa=('#D98AA0', '#E8A8B4', '#C46A86'))[kind]; w = .125
    tube(mb, [(x, y, z), (x+.012, y, z-.05), (x, y, z-.09)], .005, col='#C9A46A', n=5, reg=PLASTER, k=2); turn(mb, [(.024, -.135, .7), (.034, -.118, 1), (.026, -.10, .85)], '#C9A46A', (x, y, z), PLASTER, 9)
    for i in range(12): a = 6.283*i/12; rod(mb, (x+.018*math.cos(a), y+.018*math.sin(a), z-.03-.02*(i % 3)), (x+w*.62*math.cos(a), y+w*.62*math.sin(a), z-L*.62), .0045, ('#8A7A44', '#7A7A3C')[i % 2], .003, 4)
    for i in range(86):
        t = ((i+.5)/86)**.8; a = i*2.399; q = w*(.38+.80*math.sin(math.pi*min(1., .16+.80*t)))*R.uniform(.80, 1.08); p = Vector((x+q*math.cos(a), y+q*math.sin(a), z-.20-(L-.24)*t)); d = Vector((math.cos(a)*.75, math.sin(a)*.75, -1+.9*(1-t)))
        if kind in ('bia', 'ros', 'oro') and i % 3 == 0: soft(mb, tuple(p), (.034, .034, .030), R.choice(C_), 2, 0, 6, 4)
        else: j47_blade(mb, p-d*.02, d, R.uniform(.055, .085), .026 if kind == 'lav' else .040, R.choice(C_ if t > .28 or kind in ('sal', 'men') else ('#8A9A54', '#76884A')), .1)
# ---------- erborista: la serra aperta sulla stanza
def j47_pane(mb, w, h, v0=0., v1=1., seed=.3, lit=True):
    """Vetro di cielo: v0..v1 e' la fetta di paesaggio che si vede (sopra .5 solo cielo); lit = registra la finestra per i raggi."""
    if lit: WINDOWS.append((mb.M.copy(), w, h))
    o = getattr(mb, 'sky', False); mb.sky = True; n = 5
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(-w/2+w*i/n, 0, h*j/n) for j in range(n+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], [(0, 0)]*(n+1)**2, [(i/n, lerp(v0, v1, j/n), seed) for j in range(n+1) for i in range(n+1)], smooth=False)
    mb.sky = o
def j47_glasshouse(rm, R):
    """Serra addossata alla faccia destra: muro aperto, vetri veri che fanno luce, gradoni di vasi, banco da rinvaso, cancelletto. Misure finali."""
    ap = 3.1*math.cos(math.pi/8); W0 = 2*3.1*math.sin(math.pi/8); w, d, zr, ze, zo = 2.30, 1.62, 2.62, 1.86, 2.30; g = '#6E8A45'; g2 = '#86A254'; k, kv = SPACE['herbalist']
    j47_wipe(rm, 'WallBack', lambda c, s, m: m == 0 and abs(c.x-ap) < .17 and abs(c.y) < W0/2-.14 and c.z < zo/kv+.04)
    with j47_final(rm, 'WallBack') as mb, put(mb, ap*k, 0, 0, -90):                                                 # spalle rifatte ai lati del varco
        W = W0*k; s_ = (W-w)/2
        for x0 in (-W/2, w/2):
            with put(mb, x0, 0, 0): wall_plaster_in(mb, R, s_, zo+.06, '#E2CDA2', .82)
        for sx in (-1, 1): box(mb, R, (sx*(w/2+.01), .02, zo/2), (.17, .26, zo), g, 2, bev=.03); seg(mb, R, (sx*(w/2-.06), -.03, zo-.42), (sx*(w/2-.42), -.03, zo-.03), (.10, .10), g2, .02)
        box(mb, R, (0, .01, zo+.02), (w+.34, .28, .20), g, 0, bev=.035)
    with j47_final(rm, 'Base') as mb, put(mb, ap*k, 0, 0, -90):
        with tint(mb, '#3E342C'): quad(mb, [(-w/2, -.10, -.03), (w/2, -.10, -.03), (w/2, d, -.03), (-w/2, d, -.03)], PLASTER, .8)
        for i in range(5):
            for j in range(4): x = -w/2+w*i/5; y = -.12+(d+.12)*j/4; tile(mb, R, rect_poly(x+.005, x+w/5-.005, y+.005, y+(d+.12)/4-.005), R.choice(('#A89A82', '#B8A88C', '#988C78', '#A8946E')), S_PAINT, .006, h=.05, bev=.02)
        zb = .58; zs = lambda y: lerp(zr, ze, y/d); L = math.hypot(d, zr-ze); a = math.degrees(math.atan2(d, zr-ze))
        with put(mb, 0, d, zb): j47_pane(mb, w, ze-zb)
        for sx in (-1, 1):                                                                                         # fianchi: vetro a trapezio
            with put(mb, sx*w/2, d/2, zb, -90*sx): j47_pane(mb, d, ze-zb, seed=.6)
            o = getattr(mb, 'sky', False); mb.sky = True
            with glow(mb, '#FFFFFF'): mb.t = None; P = [(sx*w/2, 0, ze), (sx*w/2, d, ze), (sx*w/2, 0, zr)]; mb.add(P if sx < 0 else P[::-1], [(0, 1, 2)], [(0, 0)]*3, [(.5, .9, .6)]*3, smooth=False)
            mb.sky = o
        with put(mb, 0, d, ze, 0, a): j47_pane(mb, w, L, .62, 1.)
        for x in (-w/2, -w/6, w/6, w/2): box(mb, R, (x, d-.02, ze/2 if abs(x) > 1 else (zb+ze)/2), (.075, .085, ze if abs(x) > 1 else ze-zb), g, 2, bev=.015); seg(mb, R, (x, d+.06, ze-.02), (x, -.02, zr+.02), (.060, .075), g, .012)
        for q in (.36, .70): y = d*q; box(mb, R, (0, y, zs(y)-.03), (w, .05, .045), g2, 0, bev=.01)
        box(mb, R, (0, d-.02, ze), (w+.12, .10, .10), g, 0, bev=.02); box(mb, R, (0, d-.03, zb), (w, .12, .07), g, 0, bev=.015); box(mb, R, (0, d-.02, (zb+ze)/2+.05), (w, .045, .04), g2, 0, bev=.008)
        for sx in (-1, 1):
            box(mb, R, (sx*(w/2-.01), d/2, ze), (.075, d, .075), g, 1, bev=.015); box(mb, R, (sx*(w/2-.01), d/2, zb), (.10, d, .07), g, 1, bev=.015); box(mb, R, (sx*(w/2-.01), d*.5, (zb+zr)/2-.12), (.055, .065, zr-zb-.25), g, 2, bev=.01)
            for i in range(6): box(mb, R, (sx*(w/2-.005), d*(i+.5)/6, zb/2), (.05, d/6-.008, zb), ('#8E7450', '#7E6644')[i % 2], 2, bev=.008)
        for i in range(8): box(mb, R, (-w/2+w*(i+.5)/8, d-.01, zb/2), (w/8-.008, .05, zb), ('#8E7450', '#7E6644')[i % 2], 2, bev=.008)
        # gradoni in fondo a sinistra e lungo il vetro
        for y, z, dp in ((d-.62, .42, .30), (d-.34, .74, .28)): [box(mb, R, (-.36, y+(q-.5)*dp/2, z-.02), (1.44, dp/2-.012, .035), '#94744A', 0, bev=.008) for q in (0, 1)]; [box(mb, R, (x, y, z/2-.02), (.05, dp-.04, z-.04), '#7E6240', 2, bev=.01) for x in (-1.02, -.36, .30)]
        box(mb, R, (0, d-.13, 1.22), (w-.10, .17, .03), '#94744A', 0, bev=.008)
        for i, (kd, x, y, z, s, c, r) in enumerate((('aloe', -.92, d-.62, .42, .95, '#C06C40', .10), ('sun', -.62, d-.64, .42, 1.0, '#4F8A8B', .10), ('sage', -.30, d-.60, .42, 1.0, '#C06C40', .11), ('lavender', .06, d-.62, .42, 1.0, '#D9C49A', .11), ('bush', -.90, d-.34, .74, 1.05, '#D9C49A', .11), ('bell', -.52, d-.33, .74, 1.0, '#C06C40', .12), ('sun', -.14, d-.34, .74, 1.05, '#B65E38', .10), ('lavender', .20, d-.32, .74, .95, '#C06C40', .10))): j47_potted(mb, R, kd, x, y, z, s, c, r)
        for x, kd, c in ((-.98, 'bush', '#C06C40'), (-.70, 'lavender', '#C98A5A'), (.02, 'aloe', '#4F8A8B'), (.34, 'bush', '#C06C40'), (.66, 'sun', '#C98A5A'), (.96, 'sage', '#C06C40')): j47_potted(mb, R, kd, x, d-.13, 1.235, .62, c, .062)
        j47_potted(mb, R, 'fern', .80, d-.42, .0, 1.55, '#A85A34', .19); j47_potted(mb, R, 'bell', 1.00, .62, .0, 1.35, '#C06C40', .13)
        for x, y, kd in ((.62, .62, 'fern'), (-.60, .62, 'fern')):                                                 # felci appese alla traversa
            z = 1.62; j47_pot(mb, R, .12, .15, '#7E5638', x, y, z); [rod(mb, (x+.12*math.cos(q), y+.12*math.sin(q), z+.14), (x, y, zs(y)-.05), .003, '#C9A46A', n=4) for q in (0, 2.1, 4.2)]
            with put(mb, x, y, z+.13): j47_herb(mb, R, kd, .80)
            [j47_trail(mb, R, [(x+.10*math.cos(q), y+.10*math.sin(q), z+.13), (x+.17*math.cos(q), y+.17*math.sin(q), z+.02), (x+.18*math.cos(q), y+.15*math.sin(q), z-R.uniform(.22, .40))], 10, .050) for q in (.6, 2.7, 4.6)]
        for x in (-1.06, 1.06): j47_trail(mb, R, [(x, .16, .4), (x*.985, .12, 1.1), (x*.97, .10, 1.8), (x*.80, .22, 2.30), (x*.35, .30, 2.36)], 46, .10)
        # banco da rinvaso a sinistra del varco
        with put(mb, -.52, .14, 0):
            for i in range(3): box(mb, R, (0, -.17+.17*i, .80), (1.16, .165, .05), ('#A07A4C', '#8E6A40', '#A88254')[i], 0, bev=.012)
            [box(mb, R, (sx*.50, sy*.18, .39), (.07, .07, .78), '#7E6240', 2, bev=.012) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, .0, .24), (1.02, .40, .03), '#8E6A40', 0, bev=.008); box(mb, R, (0, .27, .87), (1.16, .03, .12), '#8E6A40', 0, bev=.008)
            soft(mb, (.12, .06, .815), (.40, .28, .16), '#4A3426', 1.9, .16, 16, 8); [soft(mb, (.12+R.gauss(0, .13), R.uniform(-.18, .12), .824), (q, q, q*.7), '#54402E', 2, .1, 5, 3) for q in (R.uniform(.012, .030) for _ in range(16))]
            [j47_pot(mb, R, .075, .125, '#C06C40', -.42, -.02, .825+.045*i) for i in range(4)]                       # vasi vuoti impilati
            for i in range(3): j47_potted(mb, R, 'bush', -.23+.0*i, -.10+.12*i, .825, .36, '#C98A5A', .048)
            for x, c in ((-.30, '#C9B088'), (.03, '#B79C70')):
                with put(mb, x, 0, .255): sack(mb, R, 0, 0, .70, c)
            j47_potted(mb, R, 'sage', .36, .02, .255, .5, '#C06C40', .09); prop(mb, 'tool', 'j47_paletta', j47_trowel, .30, -.13, .826, 205); prop(mb, 'keepsake', 'j47_semi', j47_seedbox, .42, .05, .826, -8)
        with put(mb, .62, -.03, 0):                                                                                  # cancelletto: tiene le galline fuori dai vasi
            for i in range(5): box(mb, R, (-.38+.19*i, 0, .43+.035*math.sin(math.pi*i/4)), (.085, .025, .72+.07*math.sin(math.pi*i/4)), g2, 2, bev=.010)
            [box(mb, R, (0, .024, z), (.90, .025, .075), g, 0, bev=.008) for z in (.22, .66)]; seg(mb, R, (-.40, .026, .24), (.40, .026, .64), (.06, .022), g, .006); rod(mb, (-.42, -.02, .70), (-.52, -.01, .70), .010); [box(mb, R, (.44, -.004, z), (.10, .035, .05), IRONC, 0, bev=.004) for z in (.22, .66)]
def j47_trowel(m, Q):
    rod(m, (-.17, 0, .018), (-.05, 0, .018), .014, '#8E4E2A', .011, 10, W_PAINT[1]); rod(m, (-.055, 0, .018), (.0, 0, .012), .006, STEEL); f = lambda u, v: Vector((.15*u, .036*(2*v-1)*math.sin(math.pi*min(1, .30+.70*u))**.7, .006+.016*(2*v-1)**2))
    with tint(m, STEEL): both_sheet(m, f, 8, 6, .002)
def j47_seedbox(m, Q):
    """Cassettina dei semi: dodici scomparti, ognuno di un colore; l'ultimo e' vuoto."""
    w, d = .30, .22; box(m, Q, (0, 0, .008), (w, d, .016), '#7A4A2E', 0, bev=.003); [box(m, Q, (sx*w/2, 0, .028), (.012, d+.012, .056), '#8E5A38', 1, bev=.003) for sx in (-1, 1)]; [box(m, Q, (0, sy*d/2, .028), (w, .012, .056), '#8E5A38', 0, bev=.003) for sy in (-1, 1)]
    [box(m, Q, (-w/2+w*i/4, 0, .024), (.006, d-.01, .036), '#A87446', 1, bev=.001) for i in (1, 2, 3)]; [box(m, Q, (0, -d/2+d*i/3, .024), (w-.01, .006, .036), '#A87446', 0, bev=.001) for i in (1, 2)]
    for i, c in enumerate(('#2E2622', '#D9A23A', '#8E3A2A', '#E6D8B4', '#6E7A3A', '#A8602E', '#C9B07A', '#4A3A52', '#D8743A', '#B9A48A', '#5A3426')): x, y = -w/2+w*(i % 4+.5)/4, d/2-d*(i//4+.5)/3; soft(m, (x, y, .014), (.056, .054, .020), c, 3, .05, 9, 4); [soft(m, (x+Q.uniform(-.02, .02), y+Q.uniform(-.02, .02), .030), (.010, .007, .007), c, 2, 0, 5, 3) for _ in range(5)]
def p_j47_herbwheel(R, top=2.35, to=(0, 0)):
    """La ruota delle erbe: vecchia ruota di carro appesa al colmo, con i mazzi per colore. Una corda la cala fino alle mani e si lega al palo. Origine nel mozzo; to = verso il palo."""
    mb = MB(); r = 1.12; wd = ('#8E6238', '#A07244', '#7E5430'); n = 16
    for i in range(n): a = 6.2832*(i+.5)/n; box(mb, R, (r*math.cos(a), r*math.sin(a), 0), (.085, 2*math.pi*r/n+.012, .085), wd[i//2 % 3], 1, Matrix.Rotation(a, 4, 'Z'), .014)
    ring_rod(mb, (0, 0, 0), r+.050, .010, IRONC, 40); turn(mb, [(0, -.13, .6), (.075, -.13, .8), (.095, -.08, 1), (.125, -.05, 1), (.125, .05, 1), (.095, .08, .9), (.075, .15, 1), (0, .15, .9)], '#7E5430', n=16, reg=W_PAINT[1]); [ring_rod(mb, (0, 0, z), .100, .009, IRONC, 14) for z in (-.085, .085)]
    for i in range(8): a = math.pi*i/4; c, s = math.cos(a), math.sin(a); rod(mb, (c*.11, s*.11, 0), (c*(r-.03), s*(r-.03), 0), .026, wd[i % 2], .019, 8, W_PAINT[1])
    ring_rod(mb, (0, 0, -.030), .60, .012, '#A07244', 26, reg=W_PAINT[1]); K = ('lav', 'oro', 'bia', 'sal', 'ros', 'men', 'rsa', 'lav')
    for i in range(16): a = 6.2832*(i+.5)/16; j47_bunch(mb, R, r*math.cos(a), r*math.sin(a), -.035, K[i//2], R.uniform(.46, .60))
    for i in range(7): a = 6.2832*i/7+.2; j47_bunch(mb, R, .60*math.cos(a), .60*math.sin(a), -.035, ('men', 'lav', 'sal', 'oro', 'men', 'bia', 'lav')[i], .44)
    for i in range(4): a = math.pi/2*i+.39; rope(mb, (r*.98*math.cos(a), r*.98*math.sin(a), .03), (0, 0, .92), '#C9A46A', .011, 12); ring_rod(mb, (r*.99*math.cos(a), r*.99*math.sin(a), 0), .066, .010, '#C9A46A', 10, 'y' if i % 2 else 'x')
    ring_rod(mb, (0, 0, .95), .034, .009, IRONC, 12, 'y'); rope(mb, (0, 0, .97), (0, 0, top-.10), '#C9A46A', .013, 9)
    turn_y_at(mb, (0, .03, top), .085, .045, '#7E5430'); [box(mb, R, (0, sy*.050, top+.03), (.075, .018, .26), IRONC, 2, bev=.004) for sy in (-1, 1)]
    tx, ty, z0, z1 = to; q = Vector((tx, ty, 0)); rope(mb, (0, 0, top+.07), (tx, ty, z0), '#C9A46A', .013, 9); rope(mb, (tx, ty, z0), (tx, ty, z1), '#C9A46A', .013, 9); u = q.normalized(); s = Vector((-u.y, u.x, 0)); c = Vector((tx, ty, z1))
    ring_rod(mb, (tx, ty, z0), .032, .009, IRONC, 10, 'x'); seg(mb, R, c-s*.13, c+s*.13, (.030, .034), '#7E5430', .008); rod(mb, c, c+u*.10, .017, '#7E5430'); [tube(mb, [c-s*.07*g+Vector((0, 0, .035)), c-u*.035, c+s*.07*g-Vector((0, 0, .035)), c+s*.07*g-Vector((0, 0, -.01))], .013, col='#C9A46A', n=6, reg=PLASTER, k=3) for g in (-1, 1)]
    for i in range(3): m = c-u*.03-Vector((0, 0, .02)); tube(mb, [m, m+s*(.07+.02*i)-Vector((0, 0, .17)), m-Vector((0, 0, .32+.03*i)), m-s*(.07+.02*i)-Vector((0, 0, .17)), m], .011, col='#C9A46A', n=6, reg=PLASTER, k=4)
    return mb
def j47_petals(mb, R, r, cols, z, k=60, s=.030):
    for _ in range(k): a, q = R.uniform(0, 6.28), r*R.random()**.5; j47_blade(mb, (q*math.cos(a), q*math.sin(a), z), (math.cos(a*3), math.sin(a*3), R.uniform(0, .6)), s*R.uniform(.7, 1.3), s*.7, R.choice(cols), .3)
def j47_sieve(mb, R, x, y, z, r, cols, tilt=0):
    """Setaccio di faggio con petali o foglie a seccare."""
    with put(mb, x, y, z, 0, tilt):
        for q, s_ in ((r, 1), (r-.012, -1)): turn(mb, [(q, 0, .8), (q, .062, 1.05)][::s_], '#C9995E', n=26, reg=W_PAINT[2])
        turn(mb, [(r-.012, .062, 1), (r, .062, 1.1)], '#D9AE74', n=26); turn(mb, [(r-.01, .012, .7), (0, .013, .8)], '#D9C49A', n=20, reg=WICK); turn(mb, [(r-.02, .014, .7), (r*.6, .030, .95), (0, .034, 1)], cols[0], n=18); j47_petals(mb, R, r*.86, cols, .032, 54)
def p_j47_trays(R, w=1.62):
    """Il seccatoio sotto la finestra: due piani di setacci, dai petali di ieri alle foglie gia' croccanti."""
    mb = MB(); c = '#8E6238'; d = .50
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.04), -d/2+sy*(d/2-.04), .42), (.055, .055, .84), c, 2, bev=.010) for sy in (-1, 1)]; [box(mb, R, (sx*(w/2-.04), -d/2, z), (.045, d, .045), c, 1, bev=.008) for z in (.28, .72)]
    for z in (.31, .75): [box(mb, R, (0, -.07-.115*i, z), (w, .035, .025), '#A87A4A', 0, bev=.006) for i in range(4)]
    for i, C_ in enumerate((('#F09A2A', '#F2B23A', '#E8842A'), ('#E0A0AC', '#D9808E', '#F0C4C4'), ('#8FA27C', '#A3B48E', '#7C9270'))): j47_sieve(mb, R, -w/2+w*(i+.5)/3, -d/2, .765, .235, C_)
    for x, C_ in ((-.42, ('#F2EAD2', '#E6DAB8', '#D9B24A')), (.16, ('#8A5CC0', '#A47AD2', '#6E44A0'))): j47_sieve(mb, R, x, -d/2, .325, .22, C_)
    [soft(mb, (.58+.03*i, -d/2, .325+.05*i), (.30, .24, .055), ('#D9C49A', '#E6D8B8', '#CDB488')[i], 6, .03, 14, 6) for i in range(3)]
    return mb
def j47_pressed(m, Q, kind, w, h, y=0.):
    """Pianta pressata sotto vetro su carta chiara, cornice sottile. Schiena su y = 0, centro nell'origine."""
    box(m, Q, (0, -.008+y, 0), (w, .014, h), '#EADCB8', 2, bev=.002)
    for sx in (-1, 1): box(m, Q, (sx*w/2, -.014+y, 0), (.026, .028, h+.026), '#7A4A2E', 2, bev=.005); box(m, Q, (0, -.014+y, sx*h/2), (w, .028, .026), '#7A4A2E', 0, bev=.005)
    Y = -.018+y; k = h*.40; st = lambda a, b, r=.0028, c='#6E6A3A': rod(m, (a[0], Y, a[1]), (b[0], Y, b[1]), r, c, r*.6, 4)
    def lf(x, z, a, L, wd, c): t, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); P = [(x, z), (x+t[0]*L*.4+s[0]*wd, z+t[1]*L*.4+s[1]*wd), (x+t[0]*L, z+t[1]*L), (x+t[0]*L*.4-s[0]*wd, z+t[1]*L*.4-s[1]*wd)]; tuple(mb_quad(m, [(u, Y-.0015, v) for u, v in P][::g], c) for g in (1, -1))
    if kind == 0: st((0, -k), (0, k*.5)); [lf(0, -k*.7+k*.28*i, g*1.0, w*.30*(1-.10*i), w*.07, ('#7A8A4A', '#8C9A58')[i % 2]) for i in range(5) for g in (-1, 1)]; lf(0, k*.5, 0, k*.4, w*.06, '#8C9A58')
    elif kind == 1:
        for g in (-.35, 0, .35): st((0, -k), (g*w*.75, k*.55)); [lf(g*w*.75*(.62+.075*j), -k+k*1.55*(.62+.075*j), g*1.2+(.7 if j % 2 else -.7), w*.09, w*.022, ('#7448A8', '#8A5CC0')[j % 2]) for j in range(7)]; lf(g*w*.2, -k*.5, g*2+.5, w*.26, w*.018, '#8FA27C')
    elif kind == 2: st((0, -k), (0, k*.25)); [lf(0, k*.42, 6.283*i/9, w*.24, w*.045, ('#D98A2A', '#E2A23A')[i % 2]) for i in range(9)]; [lf(0, -k*.6+k*.25*i, (-1)**i*1.0, w*.30, w*.06, '#7A8A4A') for i in range(3)]; soft(m, (0, Y-.002, k*.42-w*.04), (w*.10, .006, w*.10), '#7E4A1E', 2, 0, 9, 5)
    elif kind == 3: st((0, -k), (0, k)); [lf(0, -k+2*k*(.12+.085*i), g*1.25, w*.40*math.sin(math.pi*(.16+.082*i)), w*.030, ('#6E8A3E', '#829A4C')[i % 2]) for i in range(10) for g in (-1, 1)]
    elif kind == 4: [lf(w*.17*math.cos(1.571*i+.785), k*.25+w*.17*math.sin(1.571*i+.785), math.pi/2-(1.571*i+.785), -w*.18, w*.10, ('#6E8A3E', '#7E9A48')[i % 2]) for i in range(4)]; st((0, -k), (0, k*.25))
    else: st((0, -k), (w*.08, k*.5)); [soft(m, (w*(.08+.10*math.cos(a)), Y-.002, k*.5+w*.10*math.sin(a)), (w*.12, .006, w*.12), ('#B5382A', '#C95038')[i % 2], 2, 0, 8, 5) for i, a in enumerate((0, 1.25, 2.5, 3.8, 5.0))]; [lf(0, -k*.6+k*.3*i, (-1)**i*1.1, w*.28, w*.07, '#7A8A4A') for i in range(3)]
def p_j47_herbarium(R):
    """L'erbario di casa: piante pressate in cornice. Al sesto chiodo resta il segno chiaro sull'intonaco: quel quadretto ora sta sulla mensola del camino."""
    mb = MB(); w, h = .32, .42; Q = [(-.42, .26, 0), (0, .30, 1), (.42, .26, None), (-.42, -.24, 2), (0, -.20, 3), (.42, -.24, 5)]
    for x, z, k in Q:
        if k is None:
            with tint(mb, '#F4E8CC'): quad(mb, [(x-.13, -.007, z-.17), (x+.13, -.007, z-.17), (x+.13, -.007, z+.17), (x-.13, -.007, z+.17)], PLASTER, 1.)
        else:
            with put(mb, x, -.005, z, 0, 0, R.uniform(-1.5, 1.5)): j47_pressed(mb, R, k, w, h)
        soft(mb, (x, -.02, z+h/2+.035), (.018, .018, .018), IRONC, 2, 0, 6, 4)
    return mb
def j47_clover(m, S):
    """Il quadrifoglio di casa in cornice, appoggiato inclinato: base a z = 0."""
    with put(m, 0, 0, .125, 0, -10): j47_pressed(m, S, 4, .19, .23)
def p_j47_counter(R):
    """Il banco a mezzaluna, ora vissuto anche dietro: cassettini, sacchetti pronti, un mazzo da finire di legare e il libro delle erbe aperto."""
    mb = p_herbal_counter(R); c = '#7E4E32'; z = .85; y0 = .25
    box(mb, R, (0, y0+.09, .10), (1.72, .20, .05), c, 0, bev=.010); box(mb, R, (0, y0+.09, .47), (1.72, .20, .03), c, 0, bev=.008); box(mb, R, (0, y0+.09, .79), (1.72, .20, .03), c, 0, bev=.008); [box(mb, R, (x, y0+.09, .45), (.035, .20, .70), c, 2, bev=.008) for x in (-.85, -.28, .28, .85)]
    for i in range(6):
        for k in range(2): x = -.85+.283*(i+.5)+.0; zc = .555+.150*k; box(mb, R, (x, y0+.185, zc), (.255, .030, .135), ('#A4683E', '#94603C', '#B0764A')[(i+k) % 3], 0, bev=.010); soft(mb, (x, y0+.212, zc-.014), (.030, .030, .030), BRASS, 2, 0, 8, 5)
    for i, (x, cl) in enumerate(((-.70, '#E2D2AE'), (-.52, '#D9C49A'), (-.38, '#E6D8B8'), (.40, '#D9C49A'), (.58, '#E2D2AE'), (.73, '#CDB488'))): j47_sack(mb, R, x, y0+.09, .125, .40, cl, ('#B0463A', '#6E8A45')[i % 2])
    [bottle(mb, x, y0+.10, .125, cl, .22, .045) for x, cl in ((-.12, '#5E8A4A'), (0, '#A9682A'), (.12, '#4F7A9A'))]
    with put(mb, -.10, .02, z, 20):                                                                                   # mazzo legato a meta'
        for i in range(13): a = R.uniform(-.16, .16); rod(mb, (-.17, a*.12, .010+.004*(i % 3)), (.06, a*.35, .014+.004*(i % 3)), .003, '#7E9054', n=4); [j47_blade(mb, (.02+.03*k, a*(.3+.15*k), .016+.004*(i % 3)), (1, a*3+R.uniform(-.8, .8), R.uniform(0, .5)), .040, .020, R.choice(('#8A5CC0', '#A47AD2', '#7448A8')), .1) for k in range(5)]
        tube(mb, [(-.05, -.03, .006), (-.05, -.01, .034), (-.05, .03, .020), (-.02, .07, .004), (.08, .11, .004)], .0028, col='#C9A46A', n=5, reg=PLASTER)
    j47_twine_at(mb, R, .06, .15, z); prop(mb, 'book', 'j47_erbario', j47_herbal, .785, -.03, z, 40); prop(mb, 'remedy', 'j47_unguento', j47_salve, -.66, .13, z, 0)
    j47_oil(mb, R, -.86, .02, z)
    with put(mb, -.43, -.41, z, -28): j47_alembic(mb, R)
    return mb
def j47_sack(mb, R, x, y, z, s, col, tie):
    """Sacchetto di tela legato: pancia, strozzatura, ciuffo aperto."""
    turn(mb, [(0, 0, .5), (.17*s, 0, .55), (.225*s, .12*s, .9), (.215*s, .28*s, 1), (.14*s, .41*s, .9), (.062*s, .46*s, .6), (.105*s, .54*s, 1.05), (.085*s, .55*s, .9), (0, .50*s, .4)], col, (x, y, z), PLASTER, 12, 1, wob=.10, seed=x*20); ring_rod(mb, (x, y, z+.455*s), .068*s, .016*s, tie, 9)
def j47_twine_at(mb, R, x, y, z):
    turn(mb, [(0, 0, .6), (.030, .002, .8), (.034, .03, 1), (.030, .062, .95), (0, .064, .8)], '#C9A46A', (x, y, z), PLASTER, 14, 1); [ring_rod(mb, (x, y, z+.012+.012*i), .034, .0035, ('#D9B87A', '#B8925A')[i % 2], 14) for i in range(4)]
def j47_oil(mb, R, x, y, z, s=1.):
    """Lume a olio d'ottone con vetro a goccia e fiammella."""
    with put(mb, x, y, z, s=s):
        turn(mb, [(0, 0, .6), (.062, 0, .7), (.066, .010, 1), (.030, .022, .9), (.018, .05, .9), (.046, .075, 1), (.054, .10, 1), (.044, .125, 1), (.020, .135, .9), (.020, .15, 1), (0, .15, .9)], BRASS, reg=PLASTER, n=20); tube(mb, [(-.050, 0, .10), (-.095, 0, .115), (-.098, 0, .065), (-.055, 0, .06)], .006, col=BRASS, n=7, reg=PLASTER, k=4); wick_flame(mb, 0, 0, .152, 1.3)
        for i in range(3): a = 2.094*i; tube(mb, [(.020*math.cos(a), .020*math.sin(a), .145), (.045*math.cos(a), .045*math.sin(a), .19), (.034*math.cos(a), .034*math.sin(a), .245), (0, 0, .27)], .0028, col=BRASS, n=5, reg=PLASTER, k=4)
def j47_salve(m, Q):
    """Vasetto d'unguento pronto da ritirare: coperchio di stoffa a quadretti e spago."""
    turn(m, [(0, 0, .5), (.034, 0, .7), (.040, .008, .9), (.041, .050, 1), (.035, .060, 1), (0, .062, .9)], '#E6D6B4', reg=PLASTER, n=20); turn(m, [(.050, .048, .75), (.044, .058, .95), (.038, .066, 1), (0, .070, 1.05)], '#6E9A5A', reg=PLASTER, n=22, wob=.12); ring_rod(m, (0, 0, .056), .042, .003, '#B0463A', 18)
def j47_herbal(m, Q):
    """Libro delle erbe aperto: a sinistra una pianta dipinta, a destra il suo fiore. Nessuna scritta."""
    j47_herbal_base(m, Q, '#5E4A2E')
    def bl(x, y, a, L, w, c): z = .0445; mb_quad(m, [(x, y, z), (x+L*.4*math.cos(a)+w*math.sin(a), y+L*.4*math.sin(a)-w*math.cos(a), z), (x+L*math.cos(a), y+L*math.sin(a), z), (x+L*.4*math.cos(a)-w*math.sin(a), y+L*.4*math.sin(a)+w*math.cos(a), z)], c)
    bl(-.10, -.09, 1.57, .19, .003, '#5E6A3A'); [bl(-.10, -.07+.026*i, 1.57+g*.95, .055-.004*i, .010, ('#5E8A3A', '#7A9A4A')[i % 2]) for i in range(6) for g in (-1, 1)]; [bl(.10, .03, 6.283*i/8, .048, .011, ('#8A5CC0', '#A47AD2')[i % 2]) for i in range(8)]; [bl(.10, .03, 6.283*i/6, .012, .008, '#E2AE34') for i in range(6)]; [bl(.10, -.095, 1.57+g, .06, .009, '#7A9A4A') for g in (-.5, .5)]
    tube(m, [(.03, .124, .042), (.035, -.10, .046), (.05, -.150, .02), (.055, -.175, .004)], .0035, col='#B0463A', n=5, reg=PLASTER)
def p_j47_arrive(R):
    """Accanto alla porta: la panchetta dove posa il raccolto del mattino. Cesta piatta di lavanda appena tagliata, roncola, cappello e stivali di chi cammina nei campi."""
    mb = MB(); w = 1.10; c = '#8E6238'; [box(mb, R, (0, -.10-.15*i, .43), (w, .14, .045), (c, '#A07244')[i], 0, bev=.012) for i in range(2)]; [box(mb, R, (sx*(w/2-.10), -.175, .205), (.06, .28, .41), '#7E5430', 2, bev=.014) for sx in (-1, 1)]; seg(mb, R, (-w/2+.1, -.175, .16), (w/2-.1, -.175, .16), (.05, .035), '#7E5430', .008)
    with put(mb, -.20, -.18, .455):
        f = lambda u, v: Vector((.29*(2*u-1), .16*(2*v-1), .012+.075*max(abs(2*u-1)**3, abs(2*v-1)**4)))
        with tint(mb, '#C29A62', False): both_sheet(mb, f, 12, 8, .006)
        tube(mb, [(-.02, -.16, .06), (-.02, -.12, .24), (-.02, 0, .30), (-.02, .12, .24), (-.02, .16, .06)], .010, col='#A87E48', n=7, reg=WICK)
        for i in range(24):
            y = R.uniform(-.09, .09); z = .035+.045*R.random(); rod(mb, (-.24, y*.5, z), (.12, y, z+.01), .0035, '#7E9A54', n=4); [j47_blade(mb, (.10+.028*k, y+R.uniform(-.008, .008), z+.012), (1, R.uniform(-1, 1), R.uniform(-.2, .9)), .042, .024, R.choice(('#8A5CC0', '#A47AD2', '#7448A8')), .1) for k in range(6)]
    prop(mb, 'hat', 'j47_paglia', j47_hat, .33, -.18, .455, 20); prop(mb, 'boots', 'j47_campi', lambda m, Q: boots(m, Q, 0, 0, 0, '#6E5638', 0), .26, -.20, 0, 172); return mb
def j47_hat(m, Q):
    turn(m, [(.185, .012, .6), (.190, .020, 1), (.140, .018, .95), (.098, .022, .85), (.092, .070, .95), (.075, .100, 1), (0, .108, 1)], '#D8B35A', reg=THATCH, n=26, wob=.02); turn(m, [(.185, .010, .5), (0, .010, .4)], '#A8853E', reg=THATCH, n=20); turn(m, [(.099, .026, .8), (.099, .046, 1)], '#6E8A45', reg=PLASTER, n=24)
def p_j47_mantel(R):
    """Sulla mensola del camino: tinture a riposo al caldo, ognuna del suo colore, col panno legato."""
    mb = MB()
    for i, (x, c, h) in enumerate(((-.50, '#A9682A', .17), (-.35, '#8E3A2A', .20), (-.20, '#C99A3E', .16), (.22, '#5E7E3E', .19), (.38, '#7A4A6E', .15))):
        r = .052; jar(mb, x, 0, 0, c, h, r*1.15, .74); turn(mb, [(r*1.02, h*.90, .75), (r*.90, h*.99, 1), (0, h*1.04, 1.05)], ('#E6D8B8', '#D9A2A0', '#C9D2B0')[i % 3], (x, 0, 0), PLASTER, 14, wob=.10); ring_rod(mb, (x, 0, h*.94), r*.93, .003, '#B0463A', 12)
    prop(mb, 'picture', 'j47_quadrifoglio', j47_clover, .01, .075, 0); return mb
def p_j47_chimney(R, w=.80, d=.27, z0=1.13, z1=2.76, col='#B9A689'):
    """Canna di pietra dalla mensola al tetto, e la bocca del camino annerita dalla fuliggine. Schiena sul muro, y = 0."""
    mb = MB()
    with tint(mb, '#5E5246'): quad(mb, [(-w/2, -d, z0), (w/2, -d, z0), (w/2, -d, z1), (-w/2, -d, z1)], PLASTER, .6); [quad(mb, [(g*w/2, -d, z0), (g*w/2, .05, z0), (g*w/2, .05, z1), (g*w/2, -d, z1)][::g], PLASTER, .6) for g in (-1, 1)]
    with put(mb, -w/2, -d+.02, 0), tint(mb, col): stone_field(mb, R, 0, w, z0, z1, .07, row=(.18, .25), wd=(.22, .42))
    for x, y, a in ((-w/2+.02, .02, -90), (w/2-.02, -d-.02, 90)):
        with put(mb, x, y, 0, a), tint(mb, col): stone_field(mb, R, 0, d+.04, z0, z1, .07, row=(.18, .25), wd=(.16, .28))
    with tint(mb, '#2A211C'): sheet(mb, lambda u, v: Vector((-.335+.67*u, -.165-.16*max(0, v-.75), .02+.84*v)), 8, 8, PLASTER, lambda u, v: .62+1.1*max(0, 1-math.hypot((u-.5)*2.4, v*1.9))+.12*n3((u*4, v*4, 1.), 1.)); [sheet(mb, lambda u, v, g=g: Vector((g*.300, -.46+.41*u, .02+.80*v)), 5, 6, PLASTER, lambda u, v: .95-.45*v, flip=g > 0) for g in (-1, 1)]; sheet(mb, lambda u, v: Vector((-.31+.62*u, -.50+.45*v, .775)), 4, 4, PLASTER, .5, flip=True)
    return mb
def p_j47_backboard(R, w=1.66, z0=1.30, z1=2.30):
    """Schienale dritto dell'armadio delle bottiglie, davanti alla curva del muro."""
    mb = MB(); n = 6; [box(mb, R, (-w/2+w*(i+.5)/n, 0, (z0+z1)/2), (w/n-.004, .018, z1-z0), ('#6A4230', '#744A34')[i % 2], 2, bev=.004) for i in range(n)]; return mb
def j47_alembic(mb, R):
    """Alambicco di rame da banco: fornellino di coccio, caldaia, cappello a pera, collo di cigno e ampolla che raccoglie l'olio."""
    c, c2 = '#D07A42', '#E09A5E'; turn(mb, [(0, 0, .5), (.078, 0, .7), (.084, .012, 1), (.070, .055, .95), (.074, .068, 1), (.050, .070, .6), (0, .060, .4)], '#A8583A', (0, 0, 0), PLASTER, 18)
    turn(mb, [(0, .062, .5), (.050, .064, .6), (.084, .088, .85), (.092, .125, 1), (.082, .162, 1), (.046, .186, .9), (.040, .200, .8)], c, (0, 0, 0), PLASTER, 22, 1); [ring_rod(mb, (0, 0, z), r_, .0050, c2, 20, reg=PLASTER) for z, r_ in ((.125, .093), (.196, .043))]
    turn(mb, [(.038, .198, .8), (.058, .232, 1), (.060, .262, 1.05), (.040, .300, 1.05), (.020, .322, 1)], c2, (0, 0, 0), PLASTER, 20, 1); tube(mb, [(0, 0, .315), (.008, 0, .352), (.050, 0, .368), (.110, 0, .335), (.190, 0, .215), (.236, 0, .150)], .016, .0065, c, 10, PLASTER, 5)
    turn(mb, [(0, 0, .5), (.036, 0, .7), (.046, .024, .95), (.040, .052, 1), (.016, .078, 1), (.015, .118, 1), (.021, .124, 1.1), (.012, .124, .7), (.011, .080, .5), (0, .06, .5)], '#A9C4B4', (.246, 0, .030), PLASTER, 18); turn(mb, [(.043, .008, .8), (.046, .024, 1), (.043, .034, 1), (0, .035, 1.1)], '#D9B23A', (.246, 0, .032), PLASTER, 16); turn(mb, [(0, 0, .6), (.060, 0, .7), (.060, .030, 1), (0, .030, .95)], '#8A5A36', (.246, 0, 0), W_PAINT[1], 18)
    for s_ in (-1, 1): tube(mb, [(-.02*s_, s_*.085, .105), (-.02*s_, s_*.122, .120), (.02*s_, s_*.122, .120), (.02*s_, s_*.085, .105)], .0055, col=BRASS, n=6, reg=PLASTER, k=3)
@enrich('herbalist')
def _(rm, R, F):
    ap = 3.1*math.cos(math.pi/8)*1.25; b = rm.g['Base']; rm.lights[0]['energy'] = 1.14                                # il camino bruciava le pietre
    for n, w in (('greenhouse', None), ('straw', None), ('shelf', None), ('herbal_counter', None), ('basket', None), ('stool', None), ('-', None)): j47_cut(rm, n, w)
    j47_wipe(rm, 'Base', lambda c, s, m: s == CLOTH_ and c.z < .05 and c.length < 1.6); j47_glasshouse(rm, R)
    def at(p, deg, inset, side=0., z=0., g=None, solid=True, rz=0): t = math.radians(deg); q = ap-inset; place_at(rm, p, q*math.cos(t)+side*math.sin(t), q*math.sin(t)-side*math.cos(t), deg-90+rz, z, g or ('Base' if z < .3 else 'WallBack' if deg <= 180 else 'WallFront'), solid)
    j47_wipe(rm, 'Base', lambda c, s, m: math.hypot(c.x, c.y) < .97 and c.z > -.02)                                       # il tondo liscio al centro diventa un rosone di tavole
    with j47_final(rm, 'Base') as mb:
        for r0, r1, n, C_ in ((0, .30, 8, ('#A87446', '#8A5636')), (.30, .74, 16, ('#8E5C3A', '#A06E46')), (.74, 1.262, 16, ('#7E4E30', '#99663F'))):
            for i in range(n): a0, a1 = (6.2832*(i+q+(.5 if r0 > .5 else 0))/n for q in (0, 1)); am = (a0+a1)/2; tile(mb, R, [(r*math.cos(a), r*math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, am), (r1, a1), (r0, a1), (r0, am))][1 if not r0 else 0:5 if not r0 else 6], C_[i % 2], W_PAINT, bev=.010, gap=.003, wood=True, var=.10)
    place_at(rm, p_rug_round(R, 1.22, ('#5E8A4A', '#7E9A4E', '#4E7A5A', '#C9B26A', '#6E9058')), .60, .12, 0, .004, solid=False); place_at(rm, p_j47_counter(R), .60, .30)
    t = math.radians(67.5); q = 3.66; place_at(rm, p_j47_herbwheel(R, 2.30, (q*math.cos(t)/1.25, q*math.sin(t)/1.25, 2.50-2.73, 1.30-2.73)), 0, 0, 0, 3.06/1.12, solid=False)
    at(p_shelf(R, 1.75, 4, .24, .37, '#7E4E32', fill_bottles), 45, .02, 0, .62, 'WallBack'); at(p_j47_trays(R), 135, .03); at(p_j47_herbarium(R), 225, .03, -.05, 1.66, 'WallFront', False); at(p_j47_arrive(R), 315, .04, .15)
    place_at(rm, p_j47_mantel(R), -3.10, .02, 90, 1.13, solid=False); at(p_j47_chimney(R), 180, 0, g='WallBack', solid=False); q = j47_pick(rm, 'apothecary')[0]; k = slice(q['a'][1], q['b'][1]); c = rm.col[k]; j47_move(rm, 'apothecary', 0, 0, ap-.09); rm.col[k] = c; at(p_j47_backboard(R), 90, .135, g='WallBack', solid=False)
    place_at(rm, p_rug_oval(R, .72, .46, ('#7E9A4E', '#D9C49A', '#A8653E')), -1.95, -.35, 60, .006, solid=False)
    m = MB(); j47_potted(m, R, 'bell', 0, 0, 0, 1.5, '#C06C40', .15); at(m, 292.5, .28, 0, solid=False); m = MB(); j47_potted(m, R, 'fern', 0, 0, 0, 1.25, '#4F8A8B', .16); at(m, 112.5, .30, 0, solid=False); m = MB(); j47_potted(m, R, 'sage', 0, 0, 0, 1.3, '#C98A5A', .15); at(m, 202.5, .30, 0, solid=False)
    m = MB(); [j47_blade(m, (x, y, .012), (math.cos(x*9), math.sin(y*7), .1), R.uniform(.03, .05), .022, R.choice(('#8A5CC0', '#E2AE34', '#E6DAB8', '#8FA27C', '#C4402E')), .1) for x, y in ((R.gauss(0, .75), R.gauss(0, .75)) for _ in range(110)) if .2 < math.hypot(x, y) < 1.9]; place_at(rm, m, 0, 0, 0, 0, solid=False)
    warm_at(rm, -.26, .32, 1.12, '#FFB968', .9, 3.4)
# ---------- vasaio: l'argilla cambia colore a ogni fase
J47_WET, J47_LEATHER, J47_DRY, J47_BISQ = '#6E6862', '#958D84', '#D2CABC', '#CE7E56'
J47_FORMS = dict(vase=((.42, 0), (.46, .03), (.92, .34), (1., .50), (.82, .72), (.42, .86), (.40, .92), (.56, 1.)), amph=((.30, 0), (.36, .03), (.80, .40), (1., .66), (.74, .82), (.34, .90), (.33, .95), (.50, 1.)), pitch=((.66, 0), (.70, .03), (1., .30), (.96, .48), (.62, .74), (.56, .86), (.62, .95), (.70, 1.)), cyl=((.80, 0), (.84, .04), (.90, .30), (.92, .60), (.93, .85), (.97, .93), (1., .97), (1., 1.)), bowl=((.40, 0), (.44, .08), (.42, .14), (.72, .36), (.90, .62), (.98, .88), (1., .96), (1., 1.)), jug=((.55, 0), (.58, .03), (.98, .28), (1., .42), (.72, .68), (.52, .78), (.54, .92), (.62, 1.)))
def j47_vessel(mb, R, form, x, y, z, h, r, col, wet=.85, glaze=None, line=.55, rz=0, n=16):
    """Vaso al tornio; wet = ruvidita' della creta; glaze = smalto dalla quota line in su, con l'orlo colato. Manici se la forma li vuole."""
    P = J47_FORMS[form]; f = lambda q: next((lerp(a[0], b[0], (q-a[1])/(b[1]-a[1])) for a, b in zip(P, P[1:]) if a[1] <= q <= b[1]), P[-1][0])
    with put(mb, x, y, z, rz), j47_cls(mb, (0., wet)):
        turn(mb, [(0, 0, .5)]+[(r*a, h*q, .66+.38*min(1, q*2)) for a, q in P]+[(r*P[-1][0]*.86, h*.995, .9), (r*P[-1][0]*.80, h*.90, .40), (r*P[-2][0]*.60, h*.72, .24), (0, h*(.18 if form == 'bowl' else .60), .20)], col, reg=PLASTER, n=n)
        if form in ('pitch', 'jug', 'amph'):
            q0, q1 = (.93, .42) if form != 'amph' else (.93, .72)
            for g in ((1,) if form != 'amph' else (1, -1)): a, b = r*f(q0), r*f(q1); tube(mb, [(g*a*.94, 0, h*q0), (g*(a+r*.42), 0, h*(q0+.01)), (g*(max(a, b)+r*.46), 0, h*(q0*.55+q1*.45)), (g*b*.96, 0, h*q1)], r*.105, r*.085, glaze or col, 7, PLASTER, 4)
    if glaze:
        with put(mb, x, y, z, rz), j47_cls(mb, GLAZE), tint(mb, glaze):
            sd = R.uniform(0, 9); e = lambda a: line-.055*(1+math.sin(a*3+sd)+.6*math.sin(a*7+sd*2)); N = 24; M = 7
            sheet(mb, lambda u, v: (lambda a: (lambda q: Vector(((r*f(q)+.0035)*math.cos(a), (r*f(q)+.0035)*math.sin(a), h*q)))(lerp(max(.02, e(a)), .998, v)))(6.2832*u), N, M, PLASTER, lambda u, v: lerp(1.18, .96, min(1, v*2)), lambda u, v: (.2+.6*abs(2*u-1), .2+.5*v))
def j47_bricks(mb, R, x, y, z, k, col='#B9603C', s=(.21, .105, .075)):
    with j47_clay(mb): [box(mb, R, (x+R.uniform(-.008, .008), y+R.uniform(-.008, .008), z+s[2]*(i+.5)), (s[0], s[1], s[2]-.004), tuple_hex(col, R.uniform(.85, 1.12)), 0, Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z'), .010) for i in range(k)]
def p_j47_kiln(R, top=2.68):
    """Il forno grande, il giorno dopo la cotta: la bocca si smura un mattone alla volta e dentro i vasi sono ancora rossi. Camera sopra, fuoco sotto, cerchi di ferro, camino fino al tetto."""
    mb = MB(); cy = -.80; H = ((1.12, 0), (1.13, .10), (1.12, .50), (1.17, .535), (1.17, .60), (1.06, .64), (1.05, .90), (1.00, 1.25), (.86, 1.58), (.62, 1.86), (.40, 2.02), (.29, 2.13), (.27, 2.30), (.27, top)); rad = lambda z: next(lerp(a[0], b[0], (z-a[1])/(b[1]-a[1])) for a, b in zip(H, H[1:]) if a[1] <= z <= b[1]+1e-6); Z = [0, .06, .12, .18, .24, .30, .36, .42, .47, .50, .535, .60, .64]+[.64+.0545*i for i in range(1, 28)]+[2.18, 2.34, 2.50, top]; n = 72
    A1 = lambda x, z: abs(x) < .43 and .70 < z and (z < 1.05 or math.hypot(x, z-1.05) < .43); A2 = lambda x, z: abs(x) < .27 and .05 < z and (z < .24 or math.hypot(x, z-.24) < .27)
    def soot(x, z, a): f = a < 0; k = max(0., 1-math.hypot(x*1.25, max(0, z-1.42)*.85)/.62)*(z > 1.30)+max(0., 1-math.hypot(x*1.6, (z-.52)*2.2)/.60)*(.36 < z < .74); return min(.86, k*1.15)*f
    vs, cs, us = [], [], []; B0, S0 = hx('#C9784E'), hx('#3A2820')
    for z in Z:
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n-math.pi/2; r = rad(z)+.016*n3((math.cos(a)*2.2, math.sin(a)*2.2, z*2.2), 1.2)+.006*math.sin(z*62)*(z > .64); x, y = r*math.cos(a), r*math.sin(a); q = soot(x, z, y)*(.75+.5*n3((x*4, y*4, z*4), 1.)); g = .93+.20*n3((x*2, y*2, z*2+5), 1.); vs.append((x, cy+y, z)); cs.append(tuple(lerp(b*g, s, max(0, q)) for b, s in zip(B0, S0))); us.append(uv(PLASTER, tri_wave(i/n*2.6), tri_wave(z/2.4)))
    F = []
    for j in range(len(Z)-1):
        for i in range(n):
            c = [sum(vs[k][q] for k in (j*(n+1)+i, (j+1)*(n+1)+i+1))/2 for q in range(3)]
            if c[1] < cy and (A1(c[0], c[2]) or A2(c[0], c[2])): continue
            F.append((j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i))
    mb.add(vs, F, us, cs)
    for z in (.76, 1.50):                                                                                            # cerchi di ferro: il forno si dilata
        m = 40; a0 = math.pi*.30 if z < 1.2 else 0; [seg(mb, R, *[((rad(z)+.022)*math.cos(t), cy+(rad(z)+.022)*math.sin(t), z) for t in (-math.pi/2+a0+(2*math.pi-2*a0)*k/m, -math.pi/2+a0+(2*math.pi-2*a0)*(k+1)/m)], (.012, .050), IRONC, .003) for k in range(m)]
    box(mb, R, (0, cy-rad(1.50)-.05, 1.50), (.16, .055, .075), '#54525A', 0, bev=.010); rod(mb, (-.13, cy-rad(1.50)-.055, 1.50), (.13, cy-rad(1.50)-.055, 1.50), .012, '#77757C')
    for z, r_ in ((2.10, .33), (2.62, .30)): turn(mb, [(r_-.05, z-.03, .7), (r_, z-.02, .9), (r_+.01, z+.01, 1), (r_-.02, z+.035, 1), (r_-.06, z+.04, .8)], '#B9683F', (0, cy, 0), PLASTER, 26)
    for r, zc, z0, k, dp in ((.43, 1.05, .70, 13, .24), (.27, .24, .05, 9, .22)):                                     # archi di mattoni a cuneo
        yf = cy-math.sqrt(max(.01, rad(zc+.1)**2-(r+.06)**2))-.02
        for i in range(k):
            a = math.pi*(i+.5)/k; x, z = (r+.075)*math.cos(a), zc+(r+.075)*math.sin(a); y = cy-math.sqrt(max(.01, rad(min(top, z))**2-x*x))
            with put(mb, x, y+dp*.36, z, 0, 0, 90-math.degrees(a)), j47_clay(mb): box(mb, R, (0, 0, 0), (math.pi*(r+.06)/k-.006, dp, .155), tuple_hex('#B9603C', R.uniform(.78, 1.12)), 2, bev=.013)
        m = max(1, round((zc-z0)/.088))
        for i in range(m):
            with j47_clay(mb):
                for g in (-1, 1): x = g*(r+.070); z = z0+(zc-z0)*(i+.5)/m; box(mb, R, (x, cy-math.sqrt(rad(z)**2-x*x)+dp*.36, z), (.150, dp, (zc-z0)/m-.006), tuple_hex('#B9603C', R.uniform(.78, 1.12)), 0, bev=.013)
    # camera: pareti roventi, ripiani, vasi ancora rossi
    def shade(z, a, lo, hi): t = min(1, max(0, (1.55-z)/.95))*(.70+.30*math.sin(a)); return tuple(lerp(p, q, t) for p, q in zip(lo, hi))
    lo, hi = (tuple(.42*q for q in hx(c, 1., 1.)) for c in ('#3A1408', '#D9551A')); m = 18; G = [(.84*math.cos(math.pi*i/m), .74*math.sin(math.pi*i/m)) for i in range(m+1)]
    with glow(mb, '#FFFFFF'):
        mb.t = None; W = [(x, cy-.18+y, z) for z in (.66, .85, 1.05, 1.25, 1.56) for x, y in G]; mb.add(W, [(j*(m+1)+i+1, j*(m+1)+i, (j+1)*(m+1)+i, (j+1)*(m+1)+i+1) for j in range(4) for i in range(m)], [uv(PLASTER, .4, .4)]*len(W), [shade(z, math.pi*i/m, lo, hi) for z in (.66, .85, 1.05, 1.25, 1.56) for i in range(m+1)], smooth=False); mb.add([(.80*math.cos(.2618*i), cy+.80*math.sin(.2618*i), 1.56) for i in range(24)], [tuple(range(24))[::-1]], [uv(PLASTER, .4, .4)]*24, [lo]*24, smooth=False)
    with tint(mb, '#8A4A32'): mb.add([(1.0*math.cos(.2618*i), cy+1.0*math.sin(.2618*i), .705) for i in range(24)], [tuple(range(24))], [uv(PLASTER, .4, .4)]*24, [.35]*24, smooth=False)
    def hot(form, x, y, z, h, r, c):
        P = J47_FORMS[form]; k = len(mb.v); o = mb.M.inverted()
        with glow(mb, c): lathe(mb, [(0, 0, .5)]+[(r*a, h*q, .62+.38*(1-q)) for a, q in P]+[(0, h*.8, .25)], PLASTER, (x, y, z), n=14)
        for i in range(k, len(mb.c)): v = o @ mb.v[i]; t = math.atan2(v.y-y, v.x-x); g = (.09+.36*(.5+.5*math.cos(t+.55))**1.7)*(1.15-.45*min(1, max(0, (v.z-z)/h))); mb.c[i] = tuple(q*g*w for q, w in zip(mb.c[i], (1.12, .74, .60)))      # la bocca li prende da destra e da sotto
    for z in (.715, 1.13):
        if z > 1: box(mb, R, (0, cy-.30, z-.022), (1.36, .66, .034), '#4A2418', 0, bev=.006); [box(mb, R, (x, y, (z+.70)/2-.01), (.07, .07, z-.74), '#5A2A1A', 2, bev=.008) for x, y in ((-.36, cy-.56), (.36, cy-.56), (0, cy-.06))]
        for i, (fm, x, y, h, r) in enumerate((('vase', -.27, -.45, .30, .115), ('bowl', .02, -.52, .11, .13), ('pitch', .24, -.44, .27, .10), ('amph', -.02, -.20, .33, .11), ('jug', -.42, -.18, .28, .11), ('vase', .42, -.18, .32, .12)) if z < 1 else (('cyl', -.24, -.46, .17, .075), ('cyl', -.05, -.47, .15, .075), ('vase', .19, -.42, .25, .10), ('bowl', -.14, -.20, .12, .14))): hot(fm, x, cy+y, z, h, r, ('#E8601A', '#F07A26', '#D94E16', '#C8440F')[i % 4])
    # muretto smontato a meta' e mattoni gia' tolti
    for j in range(4):
        z = .705+.088*(j+.5); X = [-.33+.215*i+(.10 if j % 2 else 0) for i in range(4)]
        for i, x in enumerate(X):
            if abs(x) > .40 or (j == 3 and i > 0) or (j == 2 and i > 1) or (j == 1 and i > 2): continue
            with j47_clay(mb): box(mb, R, (x, cy-math.sqrt(rad(z)**2-x*x)+.10, z), (.205, .11, .082), tuple_hex('#A8583A', R.uniform(.75, 1.05)), 0, Matrix.Rotation(-x*.9, 4, 'Z'), .012)
    # focolare in basso
    with put(mb, 0, cy-.62, .02):
        quad(mb, [(-.34, -.42, .035), (.34, -.42, .035), (.34, .45, .035), (-.34, .45, .035)], PLASTER, .22); quad(mb, [(-.36, .45, 0), (.36, .45, 0), (.36, .45, .60), (-.36, .45, .60)], PLASTER, .10); [quad(mb, [(g*.36, -.44, 0), (g*.36, .45, 0), (g*.36, .45, .60), (g*.36, -.44, .60)][::-g], PLASTER, .14) for g in (-1, 1)]; quad(mb, [(-.4, .45, .56), (.4, .45, .56), (.4, -.44, .56), (-.4, -.44, .56)], PLASTER, .10)
        with put(mb, 0, -.10, .05): embers(mb, R, .50, .44, 30, .065, .85); flame(mb, R, .30, .30, 4)
        for a, y in ((14, -.14), (-20, -.02)):
            with put(mb, 0, y, .07, a): log(mb, R, (-.20, 0, .02), (.20, 0, .03), .042, wob=.2)
    # sulla spalla calda e per terra: appena sfornati, guanti, pala per la cenere
    for i, (fm, a, h, r) in enumerate((('vase', -.98, .22, .085), ('jug', -.72, .20, .080), ('bowl', -2.28, .085, .10), ('vase', -2.55, .24, .085))): rr = 1.115; j47_vessel(mb, R, fm, rr*math.cos(a), cy+rr*math.sin(a), .602, h, r*.8, tuple_hex(J47_BISQ, R.uniform(.92, 1.08)), .85, rz=i*50, n=14)
    j47_bricks(mb, R, .86, cy-1.02, 0, 3); j47_bricks(mb, R, 1.09, cy-.92, 0, 2); j47_bricks(mb, R, .70, cy-1.16, 0, 1); return mb
def p_j47_apron(R):
    """Mattoni refrattari a ventaglio davanti al forno, scheggiati e neri di cenere al centro. Sta a filo del pavimento."""
    mb = MB()
    for j in range(4):
        r0 = .06+.215*j; r1 = r0+.21; n = 5+4*j
        for i in range(n):
            a0, a1 = math.pi+math.pi*i/n, math.pi+math.pi*(i+1)/n; k = 1-.50*max(0, 1-math.hypot((r0+.1)*math.cos((a0+a1)/2)*1.4, (r0+.1)*math.sin((a0+a1)/2)+.25)/.55); tile(mb, R, [(1.35*r*math.cos(a), .92*r*math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, (a0+a1)/2), (r1, a1), (r0, a1), (r0, (a0+a1)/2))], tuple_hex(('#B0603E', '#A4563A', '#BC6C46')[(i+j) % 3], k), PLASTER, .014, bev=.010, h=.02, gap=.005)
    for i in range(4): j47_disc(mb, R.uniform(-.5, .5), R.uniform(-.6, -.15), .0205+.0006*i, R.uniform(.10, .22), R.uniform(.05, .10), ('#8A7E76', '#6A5E58')[i % 2], 14, .22, i*2.1)
    return mb
def p_j47_soak(R, w=2.35, d=.80, h=.44):
    """La vasca dell'ammollo: a sinistra le zolle secche si sciolgono nell'acqua della gronda, a destra la barbottina gia' liscia, col setaccio e la pala. Schiena su y = 0."""
    mb = MB(); T = .14; c = '#C98A62'
    def wall(x0, x1, y0, y1): m = max(1, round((x1-x0)/.42)) if x1-x0 > y1-y0 else 1; k = 1 if m > 1 else max(1, round((y1-y0)/.42)); [box(mb, R, (lerp(x0, x1, (i+.5)/m), lerp(y0, y1, (j+.5)/k), h/2-.02), ((x1-x0)/m-.004, (y1-y0)/k-.004, h-.05), tuple_hex(c, R.uniform(.90, 1.05)), 0, bev=.030) for i in range(m) for j in range(k)]; [box(mb, R, (lerp(x0, x1, (i+.5)/m), lerp(y0, y1, (j+.5)/k), h-.02), ((x1-x0)/m+.012, (y1-y0)/k+.012, .055), tuple_hex('#B5623E', R.uniform(.88, 1.1)), 0, bev=.014) for i in range(m) for j in range(k)]
    with j47_clay(mb): wall(-w/2, w/2, -d, -d+T); wall(-w/2, w/2, -T, 0); wall(-w/2, -w/2+T, -d+T, -T); wall(w/2-T, w/2, -d+T, -T); wall(.06, .06+T*.8, -d+T, -T)
    for x0, x1, col, z in ((-w/2+T-.02, .08, '#8A7A6C', .31), (.15, w/2-T+.02, '#9A8E84', .34)):
        with j47_cls(mb, (0., .16)), tint(mb, col): sheet(mb, lambda u, v: Vector((lerp(x0, x1, u), lerp(-d+T-.02, -T+.02, v), z+.006*math.sin(7*u+9*v*u)+(.010*math.sin(16*math.hypot(u-.45, (v-.5)*.6)) if x0 > 0 else 0))), 16, 8, PLASTER, lambda u, v: .92+.14*math.sin(16*math.hypot(u-.45, (v-.5)*.6)), lambda u, v: (.2+.5*u, .2+.3*v))
    for _ in range(15): x, y, q = R.uniform(-.98, -.02), R.uniform(-.60, -.20), R.uniform(.09, .19); j47_clod(mb, R, x, y, .265, q, J47_LEATHER if R.random() < .5 else '#A89C8C')
    [box(mb, R, (x, -d/2, h+.022), (.045, d-.02, .032), '#A07244', 1, bev=.007) for x in (.48, .80)]                  # setaccio su due regoli a cavallo dei bordi
    for q, s_ in ((.215, 1), (.200, -1)): turn(mb, [(q, .040, .8), (q, .135, 1.05)][::s_], '#C9995E', (.64, -d/2, h), n=26, reg=W_PAINT[2])
    turn(mb, [(.200, .135, 1), (.215, .135, 1.1)], '#D9AE74', (.64, -d/2, h), n=26); turn(mb, [(.200, .052, .7), (0, .050, .8)], '#8A8076', (.64, -d/2, h), n=20, reg=WICK); [j47_clod(mb, R, .64+R.uniform(-.10, .10), -d/2+R.uniform(-.10, .10), h+.045, q, J47_WET) for q in (.05, .06, .04, .045)]
    tube(mb, [(-.28, -.40, .24), (-.52, -.28, .72), (-.78, -.13, 1.26)], .019, col='#A07244', reg=W_PAINT[1], k=3); box(mb, R, (-.235, -.42, .22), (.05, .20, .30), '#8E6A46', 2, Matrix.Rotation(.45, 4, 'Y'), .012)
    with put(mb, .98, -d-.005, h+.012): towel(mb, .36, .34, '#B8A88C', over=.30)
    box(mb, R, (-.90, -.10, 1.00), (.12, .30, .09), '#7E5A3A', 1, Matrix.Rotation(-.18, 4, 'X'), .010); box(mb, R, (-.90, -.10, 1.038), (.075, .31, .03), '#3E2E24', 1, Matrix.Rotation(-.18, 4, 'X'), .003)
    with j47_cls(mb, (0., .08)): tube(mb, [(-.90, -.245, 1.00), (-.90, -.275, .92), (-.90, -.285, .60), (-.90, -.285, .31)], .011, .007, '#A8BCC0', 7, PLASTER, 4)
    [ring_rod(mb, (-.90, -.285, .315), q, .004, '#B4B0A8', 16) for q in (.045, .085)]; return mb
def j47_clod(mb, R, x, y, z, s, col):
    with put(mb, x, y, z, R.uniform(0, 360)), j47_cls(mb, (0., .88)): soft(mb, (0, 0, 0), (s, s*R.uniform(.7, .95), s*R.uniform(.6, .85)), col, R.uniform(2.6, 4.5), .22, 8, 5)
def p_j47_wedge(R, w=1.25, d=.74, h=.80):
    """Il banco dell'impasto: piano di gesso, argilla battuta a testa d'ariete, filo teso per tagliarla, pani pronti sotto il panno umido."""
    mb = MB(); c = '#7E5638'; [box(mb, R, (sx*(w/2-.10), sy*(d/2-.10), h/2-.04), (.13, .13, h-.08), c, 2, bev=.022) for sx in (-1, 1) for sy in (-1, 1)]; [box(mb, R, (0, sy*(d/2-.10), .62), (w-.22, .05, .12), c, 0, bev=.010) for sy in (-1, 1)]; [box(mb, R, (0, -d/2+.14+.155*i, .20), (w-.10, .145, .035), '#946842', 0, bev=.010) for i in range(4)]
    box(mb, R, (0, 0, h-.05), (w+.06, d+.06, .07), c, 0, bev=.016); box(mb, R, (-.04, 0, h), (w-.16, d-.10, .055), '#DCD2C2', 0, bev=.014); z = h+.028
    for i in range(6): j47_disc(mb, R.uniform(-.45, .35), R.uniform(-.24, .24), z+.0012+.0005*i, R.uniform(.06, .16), R.uniform(.03, .08), ('#A89C90', '#8E8478')[i % 2], 14, .3, i*1.7)
    f = lambda t: (.155*(1-.80*t)*math.cos(t*10.5), .155*(1-.80*t)*math.sin(t*10.5))                                    # spirale dell'impasto
    with j47_cls(mb, (0., .45)): soft(mb, (-.10, -.02, z), (.40, .34, .17), J47_WET, 2.4, .05, 20, 10); tube(mb, [(-.10+f(t)[0], -.02+f(t)[1]*.85, z+.115+.055*t) for t in (i/14 for i in range(15))], .038, .020, '#7A736C', 8, PLASTER, 3)
    for i, (x, y, k) in enumerate(((-.36, 0, 0), (-.09, .02, 0), (.18, -.01, 0), (-.22, .01, 1), (.05, .0, 1))): soft(mb, (x, y, .22+.155*k), (.25, .36, .155), (J47_WET, '#7C746C')[i % 2], 6, .03, 14, 7)
    with put(mb, .05, -.19, .53): towel(mb, .50, .22, '#C9BCA4', over=.36, folds=2, seed=2)
    rod(mb, (w/2-.10, .26, h-.02), (w/2-.10, .26, h+.40), .018, '#A07244', reg=W_PAINT[1]); rod(mb, (w/2-.10, .26, h+.375), (.20, -.33, z+.004), .0022, '#C9C2B4', n=5); soft(mb, (w/2-.10, .26, h+.39), (.050, .050, .045), BRASS, 2, 0, 9, 6)
    prop(mb, 'claylump', 'j47_pane', j47_loaf, .28, -.10, z, 20); prop(mb, 'tool', 'j47_stecche', j47_ribs, .36, .16, z, 60); bowl(mb, .10, .24, z, .085, '#B5653E', '#8A7A6C'); return mb
def j47_loaf(m, Q): soft(m, (0, 0, 0), (.17, .13, .105), J47_WET, 5, .04, 14, 8); tube(m, [(-.02, -.068, .02), (-.02, -.068, .085), (-.02, 0, .108), (-.02, .068, .085), (-.02, .068, .02)], .0025, col='#C9A46A', n=5, reg=PLASTER)
def j47_ribs(m, Q):
    f = lambda i: 3.1416*i/9
    for k, (c, s, x) in enumerate((('#B98A56', 1., 0), ('#A06A3E', .8, .055))):
        P = [(x+.045*s*math.sin(f(i)), -.055*s*math.cos(f(i))) for i in range(10)]
        with tint(m, c): m.add([(u, v, .002) for u, v in P]+[(u, v, .010) for u, v in P], [tuple(range(10))[::-1], tuple(range(10, 20))]+[(i, (i+1) % 10, 10+(i+1) % 10, 10+i) for i in range(10)], [uv(W_PAINT[1], .4+u, .4+v) for u, v in P]*2, [.8]*10+[1.]*10, smooth=False)
    rod(m, (-.10, -.04, .006), (-.03, .08, .006), .005, '#8E5A34', .003, 6)
def p_j47_wheel(R):
    """Il tornio a pedale: volano di pietra che si spinge col piede, sedile sul telaio, bacinella dell'acqua; sul disco una giara appena alzata, con le righe delle dita. Si siede a -Y."""
    mb = MB(); c, c2 = '#7E5638', '#94683F'; zt = .70
    for sx in (-1, 1):
        [box(mb, R, (sx*.50, y, z/2), (.095, .095, z), c, 2, bev=.016) for y, z in ((.46, .84), (-.38, .72), (-.86, .60))]; box(mb, R, (sx*.50, -.20, .10), (.085, 1.36, .10), c, 1, bev=.014); box(mb, R, (sx*.50, -.20, .56), (.070, 1.30, .11), c2, 1, bev=.014)
    [box(mb, R, (0, y, z), (.94, .07, .11), c2, 0, bev=.014) for y, z in ((.46, .56), (-.38, .56), (-.86, .52), (.46, .10))]
    box(mb, R, (0, -.70, .625), (1.10, .34, .055), '#A07244', 0, bev=.018); soft(mb, (0, -.70, .65), (.42, .30, .075), '#B8A070', 5, .04, 18, 8)
    for i in range(20):                                                                                              # vasca a doghe attorno al disco
        a = 6.2832*(i+.5)/20; box(mb, R, (.43*math.cos(a), .04+.43*math.sin(a), zt+.045), (.028, .140, .14), (c2, '#8A5E38')[i % 2], 2, Matrix.Rotation(a, 4, 'Z'), .006)
    turn(mb, [(.42, zt-.030, .7), (.42, zt, .85), (0, zt+.004, .8)], c2, (0, .04, 0), W_PAINT[2], 24); turn(mb, [(.42, zt-.03, .6), (0, zt-.03, .5)][::-1], c, (0, .04, 0), W_PAINT[2], 20)
    with j47_cls(mb, (0., .25)): turn(mb, [(.41, zt+.010, .8), (.30, zt+.014, .95), (.17, zt+.020, 1)], '#8A7E74', (0, .04, 0), PLASTER, 24, wob=.10)
    rod(mb, (0, .04, .04), (0, .04, zt+.04), .024, IRONC); turn(mb, [(0, .115, .6), (.44, .115, .65), (.46, .13, .9), (.46, .195, 1), (.44, .21, 1), (.10, .215, .92), (.09, .235, 1), (0, .235, 1)], '#9A9288', (0, .04, 0), PLASTER, 34); turn(mb, [(.36, .2115, .7), (.30, .217, .78), (.20, .2155, .8)], '#7E766C', (0, .04, 0), PLASTER, 26)
    turn(mb, [(0, zt+.03, .6), (.165, zt+.03, .7), (.175, zt+.045, 1), (.170, zt+.055, 1), (0, zt+.058, 1)], '#A89A88', (0, .04, 0), PLASTER, 28); z0 = zt+.057
    prof = [(0, 0, .5), (.105, .002, .7), (.118, .02, .85)]                                                             # la giara: anelli lasciati dalle dita
    P = ((.128, .05), (.150, .11), (.158, .17), (.152, .23), (.128, .29), (.098, .335), (.086, .365), (.092, .395), (.108, .415))
    for (a, za), (b, zb) in zip(P, P[1:]): prof += [(lerp(a, b, t)+(.0035 if k % 2 else -.0015), lerp(za, zb, t), .98 if k % 2 else .80) for k, t in enumerate((0, .25, .5, .75))]
    with j47_cls(mb, (0., .30)): turn(mb, prof+[(.108, .415, 1.05), (.100, .420, 1.05), (.092, .405, .7), (.074, .365, .4), (.10, .30, .25), (0, .25, .2)], J47_WET, (0, .04, z0), PLASTER, 30); turn(mb, [(.150, .001, .8), (.128, .012, 1), (.110, .014, .9)], '#8A7E74', (0, .04, z0), PLASTER, 26, wob=.14)
    box(mb, R, (.50, .10, .855), (.20, .46, .035), c2, 1, bev=.010); bowl(mb, .50, -.02, .873, .085, '#B5653E', '#8E8478'); soft(mb, (.50, .16, .873), (.10, .075, .045), '#D9B45E', 2.4, .12, 12, 7); rod(mb, (.45, .24, .880), (.56, .29, .880), .006, '#A07244'); [box(mb, R, (.50, y, .75), (.05, .05, .20), c, 2, bev=.008) for y in (-.08, .28)]
    seg(mb, R, (-.40, -.62, .16), (.40, -.62, .16), (.10, .05), '#A07244', .014); return mb
def p_j47_ceilrack(R, L=2.7):
    """Le assi appese alle travi: il caldo del forno sale e i vasi crudi si asciugano piano, dal grigio bagnato (a sinistra, lontano dal forno) al bianco asciutto. Origine al soffitto."""
    mb = MB(); z = -.98; Y = (-.33, 0, .33); fm = ('vase', 'pitch', 'bowl', 'cyl', 'jug', 'amph', 'vase', 'cyl', 'bowl', 'pitch')
    for x in (-L/2+.25, L/2-.25):
        rod(mb, (x, -.56, z-.035), (x, .56, z-.035), .030, '#7E5638', reg=W_PAINT[1])
        for sy in (-1, 1): rope(mb, (x, sy*.52, z-.035), (x, sy*.52, .10), '#C9A46A', .012, 9); [ring_rod(mb, (x, sy*(.52+q), z-.035), .040, .009, '#C9A46A', 10, 'y') for q in (-.02, 0, .02)]
    a, b, c_ = hx(J47_WET), hx(J47_LEATHER), hx(J47_DRY)
    for j, y in enumerate(Y):
        box(mb, R, (R.uniform(-.04, .04), y, z+.012), (L, .235, .032), ('#A07244', '#94683F', '#AE8250')[j], 0, bev=.008); n = 9
        for i in range(n):
            t = i/(n-1); k = fm[(i*3+j*4) % len(fm)]; h = dict(vase=.27, pitch=.25, bowl=.10, cyl=.15, jug=.24, amph=.30)[k]*R.uniform(.9, 1.08); r = dict(vase=.095, pitch=.085, bowl=.115, cyl=.066, jug=.085, amph=.090)[k]; q = (j47_mix(J47_WET, J47_LEATHER, t*2) if t < .5 else j47_mix(J47_LEATHER, J47_DRY, t*2-1))
            j47_vessel(mb, R, k, -L/2+.15+(L-.30)*t, y, z+.028, h, r, q, lerp(.40, .92, t), rz=R.uniform(0, 360), n=12)
    return mb
def j47_mix(a, b, t): return '#'+''.join('%02X' % round(lerp(int(a[i:i+2], 16), int(b[i:i+2], 16), max(0, min(1, t)))) for i in (1, 3, 5))
def p_j47_rack(R, w=1.12, d=.46, h=1.85):
    """La scala delle assi: cinque ripiani che si sfilano, il biscotto uscito dall'ultima cotta in attesa dello smalto. Schiena su y = 0."""
    mb = MB(); c = '#7E5638'
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.05), -d/2+sy*(d/2-.04), h/2), (.070, .060, h), c, 2, bev=.012) for sy in (-1, 1)]; [box(mb, R, (sx*(w/2-.05), -d/2, z-.040), (.045, d, .045), c, 1, bev=.008) for z in (.28, .68, 1.06, 1.42, 1.76)]
    K = (('amph', 2, .36, .13), ('jug', 4, .26, .095), ('cyl', 6, .16, .062), ('bowl', 4, .12, .115), ('vase', 5, .20, .075))
    for z, (k, n, hh, r) in zip((.28, .68, 1.06, 1.42, 1.76), K):
        box(mb, R, (R.uniform(-.03, .03), -d/2, z), (w+.16, d-.06, .032), ('#A07244', '#94683F')[round(z*10) % 2], 0, bev=.008)
        for i in range(n): j47_vessel(mb, R, k, -w/2+.12+(w-.24)*(i+.5)/n, -d/2+R.uniform(-.04, .04), z+.016, hh*R.uniform(.94, 1.05), r, tuple_hex(J47_BISQ, R.uniform(.86, 1.10)), .85, rz=R.uniform(-60, 60), n=14)
    return mb
def p_j47_glaze(R, w=1.95, d=.52):
    """Il banco degli smalti: tre orci di colore, colate vecchie sul legno e per terra, i vasi appena tuffati che sgocciolano sulla grata. Sopra, le prove: ogni mattonella un fuoco e una ricetta. Schiena su y = 0."""
    mb = MB(); c = '#7E5638'; h = .54; G = ('#3E8E8C', '#E9DDBE', '#C98A2E', '#7E3A2A', '#5E7E4A', '#34507E')
    [box(mb, R, (0, -.09-.145*i, h-.03), (w, .138, .055), ('#8E6238', '#A07244', '#8A5E38')[i], 0, bev=.014) for i in range(3)]; [box(mb, R, (sx*(w/2-.14), -d/2+.02, h/2-.03), (.08, .40, h-.06), c, 2, bev=.016) for sx in (-1, 1)]; box(mb, R, (0, -d/2+.02, .16), (w-.24, .34, .035), '#94683F', 0, bev=.010)
    for i, x in enumerate((-.72, -.34, .04)):
        r, hh = .165, .30; turn(mb, [(0, 0, .5), (r*.80, 0, .6), (r*1.02, hh*.40, .9), (r, hh*.80, 1), (r*.94, hh*.88, .8), (r*1.06, hh*.95, 1.05), (r*1.04, hh, 1.1), (r*.90, hh, .9), (r*.88, hh*.80, .5)], '#B9764E', (x, -.25, h), PLASTER, 24)
        with j47_cls(mb, (0., .08)): turn(mb, [(r*.90, hh*.84, .9), (r*.5, hh*.85, 1), (0, hh*.85, 1.05)], G[i], (x, -.25, h), PLASTER, 20)
        with j47_cls(mb, GLAZE), tint(mb, G[i]): sd = R.uniform(0, 9); sheet(mb, lambda u, v: (lambda a: (lambda q: Vector((x+(r*(1.045 if q > .9 else lerp(1.025, 1.005, abs(q-.5)))+.004)*math.cos(a), -.25+(r*(1.075 if q > .9 else lerp(1.030, 1.01, abs(q-.5)))+.004)*math.sin(a), h+hh*q)))(lerp(.80-.42*max(0, math.sin(a*2+sd))**3-.12*max(0, math.sin(a*5+sd)), 1.0, v)))(6.2832*u), 30, 6, PLASTER, 1., lambda u, v: (.2+.6*abs(2*u-1), .3+.4*v))
        for k in range(3): j47_disc(mb, x+R.uniform(-.14, .14), -.25-.17-R.uniform(0, .05), h-.0010+.0006*k, R.uniform(.02, .05), R.uniform(.015, .03), G[i], 12, .25, k+i*3)
        for k in range(4): j47_disc(mb, x+R.uniform(-.20, .20), -d-R.uniform(-.02, .20), .006+.0006*(k+4*i), R.uniform(.02, .07), R.uniform(.02, .05), G[i], 12, .25, k+i*5)
    rod(mb, (.10, -.30, h+.22), (.16, -.18, h+.50), .009, '#A07244'); rod(mb, (-.66, -.27, h+.22), (-.60, -.14, h+.52), .009, '#A07244')
    [box(mb, R, (.34+.075*i, -.24, h+.022), (.028, .42, .026), '#A87A4A', 1, bev=.005) for i in range(8)]; [box(mb, R, (.60, -.24+sy*.18, h+.004), (.60, .03, .016), c, 0, bev=.003) for sy in (-1, 1)]
    for fm, x, y, hh, r, g in (('vase', .42, -.19, .27, .095, 0), ('bowl', .60, -.32, .11, .11, 2), ('pitch', .78, -.18, .25, .085, 1), ('cyl', .84, -.36, .14, .060, 0)): j47_vessel(mb, R, fm, x, y, h+.036, hh, r, tuple_hex(J47_BISQ, 1.05), .85, G[g], .42, 200)
    for i, (x, q) in enumerate(((-.62, 0), (-.22, 3), (.20, 5), (.58, 4))): jar(mb, x, -.24, .18, G[q], .24, .10, .62, '#C9A06A')
    with put(mb, -.10, 0, 1.62):                                                                                       # tavola delle prove
        box(mb, R, (0, -.018, 0), (1.18, .030, .78), '#8E6238', 0, bev=.010); [box(mb, R, (0, -.040, z), (1.14, .022, .020), '#A87A4A', 0, bev=.004) for z in (-.35, -.105, .14)]
        for j in range(3):
            for i in range(7):
                if (i, j) == (4, 1): continue
                a = G[(i+j) % 6]; b = G[(i*2+j*3+1) % 6]; x, z = -.48+.16*i, -.335+.245*j
                with put(mb, x, -.050, z, 0, -7, R.uniform(-3, 3)): box(mb, R, (0, 0, .092), (.125, .016, .175), J47_BISQ, 2, bev=.004); j47_glazed(mb, .058, .035, .176, j47_mix(a, b, .28*(j+i % 2)), i+j*7); soft(mb, (0, -.012, .166), (.012, .004, .012), '#4A3028', 2, 0, 6, 4)
    prop(mb, 'chart', 'j47_prova', j47_testtile, .065, -.052, 1.62-.105+.010, 0); return mb
def j47_glazed(mb, hw, z0, z1, col, sd, y=-.0098):
    n = 10
    with j47_cls(mb, GLAZE), tint(mb, col): e = [z0+.020*math.sin(i*1.9+sd)+.010*math.sin(i*4.1+sd*2) for i in range(n+1)]; mb.add([(lerp(-hw, hw, i/n), y, (e[i], z1)[k]) for k in (0, 1) for i in range(n+1)], [(i, i+1, n+2+i, n+1+i) for i in range(n)], [uv(PLASTER, .3+.02*i, .4) for _ in (0, 1) for i in range(n+1)], [1.15]*(n+1)+[.95]*(n+1), smooth=False)
def j47_testtile(m, Q):
    """La prova riuscita per caso: il verde che al fuoco e' diventato azzurro."""
    with put(m, 0, 0, 0, 0, -7): box(m, Q, (0, 0, .092), (.125, .016, .175), J47_BISQ, 2, bev=.004); j47_glazed(m, .058, .100, .176, '#6FB8C4', 3); j47_glazed(m, .058, .030, .118, '#2E6EA0', 8, -.0106); soft(m, (0, -.012, .166), (.012, .004, .012), '#4A3028', 2, 0, 6, 4)
def p_j47_stall(R, w=1.18):
    """La vendita, vicino alla porta: tre gradini di vasi finiti e lucidi sulla paglia, la ciotola per i soldi, le tazze ai ganci. Schiena su y = 0."""
    mb = MB(); c = '#7E5638'; S = ((.42, .30, -.36), (.74, .27, -.24) , (1.04, .24, -.12)); G = (TEAL, '#E9DDBE', '#C98A2E', '#3E8E8C', '#A9583A', '#5E7E4A', '#34507E')
    for z, dp, y in S: box(mb, R, (0, y, z-.018), (w, dp-.04, .036), '#A07244', 0, bev=.010)
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.05), y, z/2-.02), (.060, .060, z-.04), c, 2, bev=.010) for z, dp, y in ((.42, 0, -.46), (.74, 0, -.30), (1.04, 0, -.06))]; seg(mb, R, (sx*(w/2-.05), -.44, .16), (sx*(w/2-.05), -.05, .16), (.045, .045), c, .008)
    straw_litter(mb, R, -w/2+.06, w/2-.06, -.46, -.27, 44, .424); K = ('vase', 'pitch', 'bowl', 'jug', 'cyl', 'amph')
    for z, y, n, o, k in ((.42, -.38, 4, 1, 1.), (.74, -.24, 5, 3, 1.), (1.04, -.12, 5, 0, .95)):
        for i in range(n):
            fm = K[(i*2+o+i//3) % 6]; x = -w/2+.13+(w-.26)*i/(n-1)
            if z == .42 and i == n-1: continue
            j47_vessel(mb, R, fm, x, y, z+.002, dict(vase=.25, pitch=.24, bowl=.11, jug=.23, cyl=.14, amph=.28)[fm]*k, dict(vase=.090, pitch=.085, bowl=.105, jug=.085, cyl=.060, amph=.085)[fm], G[(i*3+o) % 7], .24, G[(i*3+o+(2 if i % 2 else 0)) % 7], .50, R.uniform(180, 360))
    bowl(mb, .46, -.38, .42, .085, TEAL); prop(mb, 'coins', 'j47_vasi', lambda m, Q: coins(m, Q, 0, 0, 0), .46, -.38, .42+.022)
    box(mb, R, (0, -.02, 1.68), (w-.06, .040, .085), c, 0, bev=.012)
    for i in range(5):
        x = -.44+.22*i; tube(mb, [(x, -.04, 1.67), (x, -.085, 1.66), (x, -.095, 1.69)], .007, col=IRONC, n=6, reg=PLASTER)
        with put(mb, x, -.085, 1.592, 90, 0, 0), j47_cls(mb, GLAZE): mug(mb, -.066, 0, -.030, G[(i*2) % 7], 1.05)
    return mb
def p_j47_hand(R):
    """La prima mattonella: l'impronta di una mano piccola accanto a una grande, cotta e appesa vicino al tornio. Il fischietto sta sulla mensola."""
    mb = MB(); box(mb, R, (0, -.085, -.24), (1.02, .17, .035), '#7E5638', 0, bev=.010); [seg(mb, R, (x, -.012, -.42), (x, -.145, -.262), (.034, .034), '#7E5638', .006) for x in (-.40, .40)]
    prop(mb, 'keepsake', 'j47_mani', j47_hands, -.20, -.060, -.222, 0); prop(mb, 'instrument', 'j47_ocarina', j47_ocarina, .10, -.100, -.222, 24)
    for i, (x, h, r_, c, a) in enumerate(((.25, .105, .046, '#C98A2E', 7), (.35, .075, .055, '#3E8E8C', -9), (.44, .13, .040, '#7E3A2A', 5))):   # i primi vasetti di chi impara, tutti storti
        with put(mb, x, -.080, -.224, i*70, a): j47_vessel(mb, R, ('cyl', 'bowl', 'vase')[i], 0, 0, 0, h, r_, J47_BISQ, .85, c, .40, i*50, 12)
    return mb
def j47_hands(m, Q):
    with put(m, 0, 0, 0, 0, -9):
        with j47_clay(m): box(m, Q, (0, 0, .150), (.40, .028, .30), '#D29468', 0, bev=.012)
        for x, s, z in ((-.075, 1.25, .070), (.115, .72, .060)):
            o = lambda a, b, rx, rz, g=0: j47_wdisc(m, x+a*s, -.0205, z+b*s, rx*s, rz*s, '#7E4028', g)
            o(0, .040, .036, .042); [o(-.031+.021*i, .100+(0, .013, .015, .004)[i], .0092, .034, (.16, .05, -.05, -.16)[i]) for i in range(4)]; o(.048, .046, .0105, .030, -.80)
def j47_wdisc(mb, x, y, z, rx, rz, col, g=0., n=12):
    c, s = math.cos(g), math.sin(g); P = [(rx*math.cos(6.2832*i/n), rz*math.sin(6.2832*i/n)) for i in range(n)]
    with tint(mb, col): mb.add([(x+u*c-v*s, y, z+u*s+v*c) for u, v in P], [tuple(range(n))], [uv(PLASTER, .4+u, .4+v) for u, v in P], [.9]*n, smooth=False)
def j47_ocarina(m, Q):
    with j47_cls(m, GLAZE): soft(m, (0, 0, 0), (.150, .078, .070), '#4F8A8B', 2.1, .03, 20, 12); tube(m, [(-.030, .028, .036), (-.045, .060, .044), (-.052, .080, .046)], .0125, .009, '#4F8A8B', 9, PLASTER, 3)
    for x, y in ((.030, -.012), (.008, -.016), (.030, .012), (.008, .014)): z = .0355+.034*max(0, 1-(x/.075)**2-(y/.039)**2)**.5; j47_disc(m, x, y, z+.0012, .0062, .0062, '#1E1814', 9, 0)
    tube(m, [(.072, 0, .035), (.090, .01, .030), (.095, .05, .006), (.05, .085, .004), (-.02, .11, .004)], .0028, col='#B0463A', n=5, reg=PLASTER)
def j47_foot(mb, x, y, a, s, col, z, side=1):
    """Orma di piede nudo, bagnata o d'argilla."""
    c, q = math.cos(a), math.sin(a); g = lambda u, v: (x+(u*c-v*q)*s, y+(u*q+v*c)*s)
    j47_disc(mb, *g(-.085, 0), z, .040*s, .034*s, col, 10, .03, 1, a); j47_disc(mb, *g(-.010, .012*side), z+.0003, .060*s, .022*s, col, 10, .03, 2, a); j47_disc(mb, *g(.055, 0), z+.0006, .042*s, .046*s, col, 12, .04, 3, a)
    [j47_disc(mb, *g(.108-.010*i*(i > 0)-.004*i*i*.5, side*(-.030+.018*i)*-1), z+.0009, (.015 if i == 0 else .010)*s, (.013 if i == 0 else .009)*s, col, 8, 0) for i in range(5)]
def p_j47_reedmat(R, w=2.5, d=1.25):
    """Stuoia di canne sotto le assi: raccoglie le gocce dei vasi crudi. Legature di spago, bordo consumato."""
    mb = MB(); n = 58
    with j47_cls(mb, (0., .80)):
        for i in range(n): x = -w/2+w*(i+.5)/n; q = d/2+R.uniform(-.045, .030); box(mb, R, (x, R.uniform(-.012, .012), .010), (w/n*.92, 2*q, .013), ('#C2A25E', '#B08E4C', '#CDB072', '#A88446')[R.randrange(4)], 1, bev=.004)
        for y in (-d*.36, -d*.12, d*.12, d*.36): box(mb, R, (0, y, .018), (w+.02, .016, .008), '#8E5A34', 0, bev=.003)
        for i in range(17): t = R.random(); a, b = R.uniform(.02, .055), R.uniform(.015, .035); j47_disc(mb, w*(t-.5)*.92, R.choice((-.33, 0, .33))+R.uniform(-.06, .06), .0232+.0002*i, a, b, j47_mix(J47_WET, J47_DRY, t), 11, .25, i*1.3)
    return mb
def p_j47_claymarks(R):
    """La strada dell'argilla sul pavimento: schizzi attorno al tornio, colature dal catino, orme d'argilla dalla vasca al banco. Coordinate della stanza allargata."""
    mb = MB(); k = 0
    for cx, cy, rr, n in ((-.40, -.45, .95, 26), (-3.05, -1.62, .80, 13), (-2.3, -2.15, 1.05, 17)):
        for _ in range(n): a, q = R.uniform(0, 6.28), rr*R.uniform(.55, 1.05); k += 1; s = R.uniform(.012, .060); j47_disc(mb, cx+q*math.cos(a), cy+q*math.sin(a), .0060+.00012*k, s*1.3, s, ('#9A9088', '#AEA498', '#8A8078')[k % 3], 11, .25, k*.7, a)
    P = [(-3.10, -1.98), (-2.95, -1.70), (-2.68, -1.72), (-2.42, -1.44), (-2.12, -1.48), (-1.84, -1.18), (-1.55, -1.20), (-1.26, -.92)]
    for i, (x, y) in enumerate(P): q = P[min(i+1, len(P)-1)]; p = P[max(0, i-1)]; j47_foot(mb, x, y, math.atan2(q[1]-p[1], q[0]-p[0]), 1.0-.02*i, j47_mix('#A8967F', '#BCA488', i/8), .0125, 1 if i % 2 else -1)
    return mb
def j47_jamb(rm, R, x=1.0, w=1.0, h=2.0):
    """Porta d'uscita: via le pietre scheggiate, al loro posto conci tondi levigati a mano, uno per uno."""
    m = rm.g['WallFront']; y = -rm.info['size'][1]/2; own = set(i for p in rm.pieces if p['g'] == 'WallFront' for i in range(p['a'][0], p['b'][0])); r_ = w/2; zc = h-r_
    def bad(f):
        if f[0] in own: return False
        c = sum((m.v[i] for i in f), Vector())/len(f); d = abs(c.x-x) if c.z < zc else math.hypot(c.x-x, c.z-zc); return r_-.02 < d < r_+.42 and y+.07 < max(m.v[i].y for i in f) < y+.45      # l'intonaco ondula meno di 5 cm
    h46_cut(m, bad)
    with put(m, x, y+.02, 0, 180):
        for s_ in (-1, 1):
            for i in range(6): soft(m, (s_*(r_+.10+R.uniform(-.012, .012)), -.075, .01+zc*i/6), (R.uniform(.20, .29), .23, zc/6-.010), tuple_hex('#D9B08C', R.uniform(.86, 1.08)), 5.5, .06, 14, 8, dark=.80)
        for i in range(9):
            a = math.pi*(i+.5)/9
            with put(m, (r_+.10)*math.cos(a), -.075, zc+(r_+.10)*math.sin(a), 0, 0, 90-math.degrees(a)): soft(m, (0, 0, -.115), (.205, .23, R.uniform(.22, .28)), tuple_hex('#D9B08C', R.uniform(.86, 1.08)), 5.5, .06, 14, 8, dark=.80)
@enrich('potter')
def _(rm, R, F):
    b = rm.g['Base']
    for n in ('kiln', 'kick_wheel', 'clay_table', 'stool', 'bucket', 'tile_rack', 'table', 'big_jar', '-'): j47_cut(rm, n)
    j47_cut(rm, 'logs', [1]); j47_cut(rm, 'straw')
    j47_wipe(rm, 'Base', lambda c, s, m: .012 < c.z < .45 and any(math.hypot(c.x-x, c.y-y) < r for x, y, r in ((1.6, -.85, .20), (.1, -1.0, .18), (2.25, .25, .42))) or .0045 < c.z < .05 and any(abs(c.x-x) < .46 and abs(c.y-y) < .32 for x, y in ((1.55, .15), (1.0, -1.75))))
    rm.lights = rm.lights[1:]; X, Y = 4.29, 3.12
    place_at(rm, p_j47_kiln(R), 1.50, Y-.02, 0); place_at(rm, p_j47_apron(R), 1.50, 1.20, 0, .001, solid=False); warm_at(rm, 1.50, .88, 1.02, '#FF8A3A', 2.4, 4.6, True); j47_jamb(rm, R)
    place_at(rm, p_logs(R, .85, 4), -1.67, Y-.04, 0); place_at(rm, p_j47_rack(R), -2.72, Y-.05, 0)
    place_at(rm, p_j47_soak(R), -2.10, -Y+.05, 180); place_at(rm, p_j47_wedge(R), -3.86, -1.66, 90); place_at(rm, p_j47_wheel(R), -.45, -.25, 14, solid=.9); place_at(rm, p_j47_ceilrack(R), -1.45, .95, 0, 2.65, solid=False); place_at(rm, p_j47_reedmat(R), -1.45, .98, 0, .004, solid=False)
    place_at(rm, p_j47_glaze(R), X-.02, .55, -90); place_at(rm, p_j47_stall(R), -.33, -Y+.03, 180); place_at(rm, p_j47_claymarks(R), .03, .03, 0, 0, solid=False)
    place_at(rm, p_big_jar(R), 3.78, -.98, 0); place_at(rm, p_j47_hand(R), X-.03, -2.02, -90, 1.41, solid=False)
    place_at(rm, p_bucket(R, .17, .30, '#A8BCC0'), -3.62, -2.66, 0)
# ---------- pianerottolo: tre camere, un bagno solo
J47_PLUM, J47_BLUE, J47_OCRA = '#7A4260', '#3E6A9A', '#C08A32'
def j47_towel(mb, x, y, z, w, h, col, seed=0, stripe=None, h2=None):
    """Asciugamano a cavallo di un'asta: due teli con pieghe morbide e la riga in fondo."""
    for g, L in ((-1, h), (1, h2 or h*.82)):
        f = lambda u, v, g=g, L=L: Vector((x+w*(u-.5)*(1+.05*v), y+g*(.018+.010*v+.009*math.sin(u*11+seed+g)*v), z-L*v+.004*math.sin(u*9)))
        for c, v0, v1 in ((col, 0, .80), (stripe or CREAM, .80, .88), (col, .88, 1.)):
            with j47_cls(mb, CLOTH_), tint(mb, c): both_sheet(mb, lambda u, v, f=f, a=v0, b=v1: f(u, lerp(a, b, v)), 12, 5 if v1-v0 > .5 else 1, .004)
    with j47_cls(mb, CLOTH_), tint(mb, col): both_sheet(mb, lambda u, v: Vector((x+w*(u-.5), y-.018*math.cos(math.pi*v), z+.018*math.sin(math.pi*v))), 12, 5, .004)
def p_j47_geyser(R, top=2.68):
    """Lo scaldabagno della locanda: colonna di rame ribattuta sul focolare di ghisa, rubinetto col secchio sotto, le tre brocche delle camere, gli asciugamani al caldo sul corrimano. L'acqua scende dalla cisterna in soffitta. Schiena su y = 0."""
    mb = MB(); cy = -.42; r = .30; I, I2 = '#4A4442', '#54525A'
    for i in range(3):
        for j in range(3): box(mb, R, (-.40+.40*i, -.16-.29*j, .015), (.392, .282, .035), ('#8E8882', '#9C968E', '#857E78')[(i+j*2) % 3], 0, bev=.010)
    for a in (45, 135, 225, 315): t = math.radians(a); tube(mb, [(.24*math.cos(t), cy+.24*math.sin(t), .20), (.30*math.cos(t), cy+.30*math.sin(t), .10), (.34*math.cos(t), cy+.34*math.sin(t), .034)], .030, .024, I, 8, PLASTER, 3)
    turn(mb, [(0, .14, .5), (.335, .14, .6), (.35, .16, .9), (.335, .185, .9), (.325, .20, 1), (.325, .60, 1), (.345, .615, 1), (.35, .64, 1), (.33, .66, .9), (0, .66, .7)], I, (0, cy, 0), PLASTER, 36)
    yf = cy-.325; n = 9
    for i in range(n): a = math.pi*(i+.5)/n; box(mb, R, (.135*math.cos(a), yf-.012, .40+.135*math.sin(a)), (.040, .050, .062), I2, 2, Matrix.Rotation(math.pi/2-a, 4, 'Y'), .006)
    [box(mb, R, (g*.135, yf-.012, .33), (.040, .050, .15), I2, 2, bev=.006) for g in (-1, 1)]; box(mb, R, (0, yf-.035, .245), (.34, .10, .028), I2, 0, bev=.006)
    with glow(mb, '#FFFFFF'): mb.t = None; P = [(-.115, .265), (.115, .265), (.115, .40)]+[(.115*math.cos(math.pi*i/8), .40+.115*math.sin(math.pi*i/8)) for i in range(1, 8)]+[(-.115, .40)]; mb.add([(x, yf-.006, z) for x, z in P], [tuple(range(len(P)))], [uv(PLASTER, .4, .4)]*len(P), [tuple(lerp(a, b, (z-.265)/.25) for a, b in zip((1., .42, .08), (.36, .08, .02))) for x, z in P], smooth=False)
    with put(mb, 0, yf+.02, .262): flame(mb, R, .16, .12, 3)
    [rod(mb, (x, yf-.020, .262), (x, yf-.020, .40+math.sqrt(max(0, .118**2-x*x))), .0065, I2, n=6) for x in (-.078, -.026, .026, .078)]; rod(mb, (-.118, yf-.022, .37), (.118, yf-.022, .37), .006, I2, n=6)
    # colonna di rame: lastre, fasce d'ottone, ribattini, cupola
    turn(mb, [(r, .655, .7), (r*1.0, .70, .92), (r*1.005, 1.20, 1), (r, 1.70, 1), (r*.97, 1.80, .98), (r*.84, 1.92, .96), (r*.60, 2.01, 1), (r*.36, 2.06, 1), (r*.30, 2.12, .9)], COPPER, (0, cy, 0), PLASTER, 40, 1)
    for z in (.70, 1.18, 1.72): turn(mb, [(r-.002, z-.030, .7), (r+.014, z-.022, .95), (r+.014, z+.022, 1.05), (r-.002, z+.030, .9)], BRASS, (0, cy, 0), PLASTER, 40); [soft(mb, ((r+.013)*math.cos(6.2832*i/20), cy+(r+.013)*math.sin(6.2832*i/20), z-.009), (.018, .018, .018), '#C99A3E', 2, 0, 6, 4) for i in range(20) if math.sin(6.2832*i/20) < .3]
    turn(mb, [(r*.30, 2.10, .8), (.115, 2.12, 1), (.115, 2.16, 1), (.080, 2.18, .9), (.078, top, .9)], '#5E5A5C', (0, cy, 0), PLASTER, 20); [turn(mb, [(.080, z-.02, .8), (.094, z-.01, 1), (.094, z+.02, 1), (.080, z+.03, .9)], I2, (0, cy, 0), PLASTER, 20) for z in (2.36, top-.04)]
    # rubinetto, secchio e pozza
    with put(mb, 0, cy, 0, -52):
        yr = -r; rod(mb, (0, yr+.02, .92), (0, yr-.10, .92), .018, BRASS, n=12); tube(mb, [(0, yr-.09, .92), (0, yr-.13, .915), (0, yr-.145, .87)], .015, .013, BRASS, 10, PLASTER, 4); turn(mb, [(.024, -.012, .8), (.030, 0, 1), (.024, .012, 1)], BRASS, (0, yr-.055, .92), PLASTER, 12); rod(mb, (0, yr-.055, .93), (0, yr-.055, .985), .008, BRASS); rod(mb, (-.050, yr-.055, .985), (.050, yr-.055, .985), .009, BRASS); [soft(mb, (x, yr-.055, .975), (.022, .022, .022), '#E6D6B4', 2, 0, 8, 5) for x in (-.05, .05)]
        with j47_cls(mb, (0., .06)): soft(mb, (0, yr-.146, .835), (.010, .010, .020), '#B8D0D6', 2, 0, 7, 5)
    # corrimano d'ottone con gli asciugamani al caldo
    zr = 1.36; A = [math.radians(-172+164*i/18) for i in range(19)]; q = r+.135; tube(mb, [(q*1.25*math.cos(a), cy+q*math.sin(a), zr) for a in A], .012, col=BRASS, n=9, reg=PLASTER, k=1)
    for a in (A[1], A[9], A[17]): rod(mb, (r*math.cos(a), cy+r*math.sin(a), zr), (q*1.25*math.cos(a), cy+q*math.sin(a), zr), .008, BRASS); soft(mb, (q*1.25*math.cos(a), cy+q*math.sin(a), zr-.015), (.034, .034, .034), BRASS, 2, 0, 9, 6)
    for a, c, s in ((-166, J47_PLUM, 1), (-32, J47_BLUE, 4)):
        t = math.radians(a)
        with put(mb, q*1.25*math.cos(t), cy+q*math.sin(t), zr+.004, a+90): j47_towel(mb, 0, 0, 0, .30, .46, c, s)
    # cassetta delle brocche, una per camera
    with put(mb, .53, -.20, 0): box(mb, R, (0, 0, .30), (.30, .32, .03), '#7A5038', 1, bev=.008); [box(mb, R, (sx*.12, sy*.13, .15), (.04, .04, .28), '#6A4430', 2, bev=.006) for sx in (-1, 1) for sy in (-1, 1)]; [jug(mb, R, x, y, .315, c, .24, a) for x, y, c, a in ((-.02, .07, J47_BLUE, 200), (.02, -.09, J47_PLUM, 160))]
    prop(mb, 'jug', 'j47_ocra', lambda m, Q: jug(m, Q, 0, 0, 0, J47_OCRA, .24, 0), .42, -.66, .034, 210); return mb
def j47_pipe(rm, R):
    """Il tubo dell'acqua: scende dalla cisterna in soffitta nella colonna di rame, poi attraversa il pianerottolo sotto le travi fino al bagno. Misure finali."""
    with j47_final(rm, 'Base') as mb:
        X, yb, z = 2.98, -2.07+.42, 2.50; P = [(X-.20, yb, 1.96), (X-.32, yb, 2.12), (X-.34, yb, 2.44), (X-.34, yb+.10, z), (X-.34, .30, z), (X-.34, 1.72, z), (X-.44, 1.86, z), (1.6, 1.86, z), (.82, 1.86, z), (.72, 1.86, z-.10), (.72, 1.92, 2.36), (.72, 2.10, 2.34)]
        tube(mb, P, .030, col=COPPER, n=12, reg=PLASTER, k=5); tube(mb, [(X+.16, yb, 1.96), (X+.30, yb, 2.08), (X+.32, yb, 2.30), (X+.32, yb, 3.0)], .024, col='#77757C', n=10, reg=PLASTER, k=4)
        for x, y, ax in ((X-.34, -1.0, 'y'), (X-.34, .25, 'y'), (X-.34, 1.35, 'y'), (2.2, 1.86, 'x'), (1.3, 1.86, 'x')): ring_rod(mb, (x, y, z), .036, .008, BRASS, 14, ax); rod(mb, (x, y, z+.03), (x, y, 2.76), .007, IRONC); soft(mb, (x, y, 2.715), (.05, .05, .02), IRONC, 2.4, 0, 9, 5)
        rod(mb, (X+.32, yb, 2.20), (X+.32, yb-.10, 2.20), .010, BRASS); ring_rod(mb, (X+.32, yb-.10, 2.20), .055, .008, '#A83226', 16, 'y'); [rod(mb, (X+.32+.05*math.cos(a), yb-.10, 2.20+.05*math.sin(a)), (X+.32-.05*math.cos(a), yb-.10, 2.20-.05*math.sin(a)), .005, '#A83226', n=5) for a in (.4, 1.97)]
def p_j47_gifts(R, w=1.56, h=1.20):
    """La parete dei ricordi: chi dorme qui lascia una cosa piccola della sua terra. Dodici caselle, una ancora vuota con la candela pronta. Schiena su y = 0, base a z = 0."""
    mb = MB(); c, c2 = '#7A4A2E', '#8E5A38'; d = .17; n, m = 4, 3; cw, ch = w/n, h/m
    for i in range(n):
        for j in range(m): box(mb, R, (-w/2+cw*(i+.5), -.012, ch*(j+.5)), (cw, .024, ch), (J47_PLUM, '#2F5A66', '#B07A34', '#6A3A2E', '#4E6A4A')[(i*2+j*3) % 5], 2, bev=.002)
    for i in range(n+1): box(mb, R, (-w/2+cw*i, -d/2, h/2), (.030 if 0 < i < n else .055, d, h), c if 0 < i < n else c2, 2, bev=.006)
    for j in range(m+1): box(mb, R, (0, -d/2, ch*j), (w+.04, d+(.02 if j in (0, m) else 0), .030 if 0 < j < m else .055), c if 0 < j < m else c2, 0, bev=.006)
    for i in range(7): a = math.pi*(i+.5)/7; box(mb, R, (-w*.40*math.cos(a), -d/2, h+.02+.15*math.sin(a)), (w*.205, d+.03, .040), c2, 0, Matrix.Rotation(-(math.pi/2-a)*.42, 4, 'Y'), .008)
    with tint(mb, J47_PLUM): P = [(w*.44*math.cos(math.pi*i/14), h+.02+.15*math.sin(math.pi*i/14)) for i in range(15)]; mb.add([(x, -d-.004, z) for x, z in P], [tuple(range(15))[::-1], tuple(range(15))], [uv(PLASTER, .5+.3*x, .4) for x, z in P], [1.]*15, smooth=False)
    P = [(.052*math.cos(math.pi*i/10), h+.030+.052*math.sin(math.pi*i/10)) for i in range(11)]; tube(mb, [(x, -d-.016, z) for x, z in P], .010, col=BRASS, n=8, reg=PLASTER, k=1); soft(mb, (0, -d-.012, h+.024), (.085, .018, .062), BRASS, 2, 0, 14, 8); [rod(mb, (.072*math.cos(t), -d-.016, h+.030+.072*math.sin(t)), ((.118+.016*(i % 2))*math.cos(t)*1.2, -d-.016, h+.030+(.095+.016*(i % 2))*math.sin(t)), .0075, BRASS, .003, 7) for i, t in enumerate(math.pi*(k+.5)/9 for k in range(9))]
    at = lambda i, j: (-w/2+cw*(i+.5), -d*.52, ch*j+.016+(.012 if j == 0 else 0))
    x, y, z = at(0, 0); 
    with put(mb, x, y, z, 20): j47_conch(mb, R)
    x, y, z = at(1, 0); [soft(mb, (x+dx, y+dy, z+dz), (q, q*.8, q*.6), k, 2.2, .08, 10, 6) for dx, dy, dz, q, k in ((-.07, .01, 0, .13, '#6E7A80'), (.05, -.01, 0, .12, '#8E8A7E'), (-.01, 0, .070, .10, '#A8B0B2'), (0, .01, .125, .065, '#C9CCC8'))]          # ometto di sassi dei passi alti
    x, y, z = at(2, 0); prop(mb, 'toy', 'j47_barchetta', j47_reedboat, x, y, z, 14)
    x, y, z = at(3, 0); jar(mb, x-.06, y, z, TEAL, .19, .07, .55); [j47_blade(mb, (x-.06, y, z+.18), (math.cos(q)*.5, math.sin(q)*.3, 1), .12, .014, '#D9B45E', .2) for q in (0, 1.2, 2.4, 3.6, 5.)]; soft(mb, (x+.09, y-.02, z), (.07, .07, .06), '#C9683A', 2, .04, 12, 7)
    x, y, z = at(0, 1); 
    with put(mb, x, y, z): j47_cone(mb, R)
    x, y, z = at(1, 1); tube(mb, [(x, y+.05, z+.34), (x, y, z+.29)], .004, col='#C4402E', n=5, reg=PLASTER); j47_knot(mb, R, x, y, z+.215); [tube(mb, [(x+dx, y, z+.145), (x+dx*1.6, y-.01, z+.07), (x+dx*1.8, y, z+.015)], .010, .015, '#C4402E', 7, PLASTER, 3) for dx in (-.016, .016)]                      # nodo di seta
    x, y, z = at(2, 1); [soft(mb, (x+.055*math.cos(a), y, z+.12+.055*math.sin(a)), (.075, .030, .055), '#EDE6D2', 2.4, .03, 12, 7) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]; soft(mb, (x, y-.014, z+.118), (.045, .020, .045), '#4E7E9A', 2, 0, 10, 6); box(mb, R, (x, y, z+.018), (.13, .06, .035), '#6E4630', 0, bev=.006)       # fiore d'osso dei ghiacci
    x, y, z = at(3, 1); [box(mb, R, (x-.045, y, z+.010+.022*k), (.15, .10, .020), q, 0, Matrix.Rotation(.1*k-.1, 4, 'Z'), .004) for k, q in enumerate(('#A8432F', '#34507E', '#C9A050'))]; turn(mb, [(.034, 0, .8), (.036, .010, 1), (.010, .022, 1), (.010, .055, 1), (.020, .070, 1), (0, .080, 1)], BRASS, (x+.085, y, z), PLASTER, 14)
    x, y, z = at(0, 2); bottle(mb, x-.05, y, z, '#4F7A9A', .22, .050); [soft(mb, (x+.07, y+.01, z+.03*k), (.075-.012*k, .075-.012*k, .034), ('#E6D6B4', '#C98A5A', '#8E5A38')[k], 2.4, 0, 12, 6) for k in range(3)]
    x, y, z = at(1, 2); hat_ = [(.120, 0, .7), (.125, .010, 1), (.080, .014, .9), (.075, .060, 1), (.045, .085, 1), (0, .090, 1)]; turn(mb, hat_, '#5E7A4A', (x, y, z), PLASTER, 22); turn(mb, [(.079, .016, .8), (.079, .030, 1)], '#C9973E', (x, y, z), PLASTER, 20); tube(mb, [(x+.07, y-.02, z+.02), (x+.10, y-.03, z+.12), (x+.06, y-.03, z+.21)], .004, .002, '#E6D6B4', 5, PLASTER, 4); [j47_blade(mb, (x+.10, y-.03, z+.10+.022*k), (g*.8, 0, .8), .05, .018, '#C4602E', 0) for k in range(5) for g in (-1, 1)]
    x, y, z = at(2, 2); candle(mb, R, x, y, z, .10)
    x, y, z = at(3, 2); turn(mb, [(0, 0, .5), (.055, 0, .7), (.060, .012, 1), (.020, .030, .9), (.018, .05, .9), (0, .05, .8)], '#6E4630', (x, y, z), PLASTER, 16)
    with j47_cls(mb, (0., .10)): soft(mb, (x, y, z+.048), (.15, .15, .15), '#5E9AA0', 2, 0, 18, 12)
    [ring_rod(mb, (x, y, z+.123), .077, .004, '#C9A46A', 16, ax) for ax in 'xy']; return mb
def j47_conch(m, Q):
    """Conchiglia a spirale dei porti."""
    for i in range(26): t = i/25; a = t*13; r = .058*(1-t)**1.15; q = .066*(1-t)**1.05+.004; soft(m, (r*math.cos(a), .115*t-.03, .056+r*math.sin(a)-q*.5), (q*1.05, q*1.25, q), ('#E8C8A8', '#D9A07E', '#F0DCC4')[i % 3], 2, 0, 9, 6)
    soft(m, (.030, -.062, .012), (.085, .040, .075), '#E8A08E', 2.2, 0, 12, 8)
def j47_reedboat(m, Q):
    """Barchetta di canne della palude, legata con lo spago."""
    for k in range(7): y = -.036+.012*k; e = 1-abs(y)/.075; tube(m, [(-.135, y*.15, .085), (-.085, y*.8, .030), (0, y, .010+.030*(1-e)), (.085, y*.8, .030), (.135, y*.15, .085)], .0085, col=('#C9B06A', '#B89A50', '#D9C484')[k % 3], n=6, reg=THATCH, k=4)
    for x in (-.115, -.055, .055, .115): ring_rod(m, (x, 0, .052 if abs(x) > .1 else .030), .018 if abs(x) > .1 else .038, .0032, '#8A5A34', 12, 'x')
    rod(m, (0, 0, .015), (0, 0, .205), .004, '#8E6A40'); [m.add([(.004, 0, .195), (.004, 0, .060), (.080, .012, .075)][::g], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(hx('#C4602E'))]*3, smooth=False) for g in (1, -1)]
def j47_cone(m, Q):
    """Pigna grande dei cedri, un po' aperta."""
    rod(m, (0, 0, .01), (0, 0, .15), .020, '#6E4630', .008, 8)
    for j in range(11):
        t = j/10; r = .052*math.sin(math.pi*(.20+.74*t))+.006; k = 9
        for i in range(k): a = 6.2832*(i+.5*(j % 2))/k; o = Vector((r*math.cos(a), r*math.sin(a), .012+.150*t)); d = Vector((math.cos(a), math.sin(a), .25+t)).normalized(); s = Vector((-d.y, d.x, 0)).normalized(); q = .026*(1-.35*t); tuple(mb_quad(m, [tuple(o-d*.02-s*q*.4), tuple(o+s*q*.62), tuple(o+d*q*.9+Vector((0, 0, .004))), tuple(o-s*q*.62)][::g], ('#8E5E3A', '#A8744A')[(i+j) % 2], 1. if g > 0 else .6) for g in (1, -1))
def j47_knot(mb, R, x, y, z):
    """Nodo piatto a quattro asole di seta rossa."""
    f = lambda t: (x+.052*math.sin(t)*(1.25+.45*math.cos(4*t)), y-.008*math.cos(8*t), z+.052*math.cos(t)*(1.25+.45*math.cos(4*t))); tube(mb, [f(6.2832*i/40) for i in range(41)], .0095, col='#C4402E', n=7, reg=PLASTER, k=1); [rod(mb, (x-.03, y-.010, z+g*.014), (x+.03, y-.010, z+g*.014), .008, '#D9604A', n=7) for g in (-1, 0, 1)]; [rod(mb, (x+g*.014, y-.002, z-.03), (x+g*.014, y-.002, z+.03), .008, '#A83226', n=7) for g in (-1, 0, 1)]
def p_j47_bells(R, w=1.30):
    """I campanelli del servizio: uno per camera e uno per il bagno, col nastro del colore della porta. Stanno in cima alla scala, cosi' si sentono da sotto. Schiena su y = 0."""
    mb = MB(); box(mb, R, (0, -.018, 0), (w, .036, .11), '#6A4430', 0, bev=.010)
    for i, c in enumerate((J47_PLUM, J47_BLUE, J47_OCRA, '#4E8A7E')):
        x = -w/2+.17+(w-.34)*i/3; P = [(x, -.030, .025), (x, -.10, .055), (x, -.15, .030), (x, -.145, -.02)]; tube(mb, P, .0065, col='#77757C', n=7, reg=PLASTER, k=5); ring_rod(mb, (x, -.045, .030), .022, .006, '#77757C', 12, 'y')
        turn(mb, [(.058, -.125, .8), (.060, -.118, 1), (.046, -.085, .95), (.038, -.050, 1), (.026, -.030, 1), (0, -.024, 1)], BRASS, (x, -.145, 0), PLASTER, 20); turn(mb, [(0, -.045, .3), (.034, -.052, .35), (.056, -.124, .5)], '#5A4028', (x, -.145, 0), PLASTER, 16); soft(mb, (x, -.145, -.145), (.022, .022, .030), '#54525A', 2, 0, 8, 6)
        [j47_blade(mb, (x+g*.006, -.186, -.012), (g*.42, -.06, -1), .165, .034, c, .1) for g in (-1, 1)]; [soft(mb, (x+g*.024, -.186, -.024), (.050, .024, .034), c, 2, .05, 10, 6) for g in (-1, 1)]; soft(mb, (x, -.192, -.018), (.022, .022, .022), c, 2, 0, 8, 5)
        rod(mb, (x, -.030, .05), (x+(.02 if i % 2 else -.02), -.018, .30), .0022, '#8A8476', n=4)
    return mb
def j47_bathdoor(rm, R):
    """La porta gialla e' il bagno: vasca di rame intagliata, disco rosso di occupato, luce sotto la porta. Misure finali."""
    j47_wipe(rm, 'WallBack', lambda c, s, m: abs(c.x-.42) < .13 and 1.36 < c.z < 1.80 and 1.55 < c.y < 1.6465)
    with j47_final(rm, 'WallBack') as mb, put(mb, .42*1.2, 2.10-.150, 0):
        with put(mb, 0, -.004, 1.60, s=1.35):
            soft(mb, (0, 0, -.060), (.30, .030, .150), COPPER, 2.6, 0, 22, 10); box(mb, R, (0, -.004, .082), (.34, .034, .030), BRASS, 0, bev=.008); [soft(mb, (x, 0, -.088), (.040, .026, .045), BRASS, 2, 0, 9, 6) for x in (-.09, .09)]; [(soft(mb, (x, 0, z), (.034, .016, .040), '#5E9AC0', 2, 0, 10, 6), rod(mb, (x, 0, z+.030), (x, 0, z+.060), .010, '#5E9AC0', .001, 8)) for x, z in ((-.08, .125), (.0, .165), (.08, .125))]
        soft(mb, (.27, -.016, 1.29), (.104, .018, .104), '#C4301E', 2, 0, 18, 9); ring_rod(mb, (.27, -.016, 1.34), .050, .006, BRASS, 18, 'y'); rod(mb, (.27, -.004, 1.39), (.27, .012, 1.43), .003, IRONC, n=5)
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(-.49, -.012, .008), (.49, -.012, .008), (.49, -.012, .034), (-.49, -.012, .034)], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [(1., .62, .24)]*2+[(.8, .38, .10)]*2, smooth=False)
def p_j47_waitbench(R, w=1.06):
    """Dove si aspetta il bagno: panca imbottita, tre pioli coi teli delle camere e, sull'assicella, gli anelli colorati nell'ordine di arrivo. Schiena su y = 0."""
    mb = MB(); c = '#6A4430'; [box(mb, R, (sx*(w/2-.06), -.22, .20), (.07, .34, .40), c, 2, bev=.014) for sx in (-1, 1)]; box(mb, R, (0, -.22, .41), (w, .42, .05), '#7A5038', 0, bev=.014); seg(mb, R, (-w/2+.06, -.22, .14), (w/2-.06, -.22, .14), (.06, .035), c, .008); soft(mb, (0, -.22, .432), (w*.97, .40, .10), '#4E6A78', 7, .02, 24, 8)
    [soft(mb, (x, -.22, .518), (.020, .020, .012), '#C9A050', 2, 0, 7, 4) for x in (-.33, -.11, .11, .33)]
    with put(mb, 0, 0, 1.60):
        box(mb, R, (0, -.018, 0), (w, .036, .11), c, 0, bev=.010)
        for x, k, s in ((-.36, J47_OCRA, 2), (.02, J47_BLUE, 5)): tube(mb, [(x, -.03, 0), (x, -.09, .004), (x, -.115, .035)], .010, .008, BRASS, 8, PLASTER, 4); j47_towel(mb, x, -.085, .012, .25, .52, k, s, h2=.40)
        tube(mb, [(.36, -.03, 0), (.36, -.09, .004), (.36, -.115, .035)], .010, .008, BRASS, 8, PLASTER, 4)
    prop(mb, 'keepsake', 'j47_turni', j47_turns, .36, -.012, 1.12, 0)
    for x, a, k in ((-.30, 172, '#8E4A5A'), (.22, 186, '#4E6A78')):                                                    # pantofole sotto la panca
        with put(mb, x, -.24, 0, a): [(soft(mb, (sx*.055, 0, 0), (.085, .23, .022), '#5E4030', 2.6, 0, 14, 5), soft(mb, (sx*.055, -.045, .014), (.086, .13, .060), k, 2.3, 0, 14, 7)) for sx in (-1, 1)]
    with put(mb, .26, -.24, .524): prop(mb, 'folded', 'j47_vestaglia', lambda m, Q: folded(m, Q, 0, 0, 0, .30, .24, 2, (J47_OCRA, CREAM)), 0, 0, 0, 8)
    with put(mb, -.12, -.24, .524, 30): prop(mb, 'book', 'j47_attesa', j47_openbook, 0, 0, 0, 0)
    return mb
def j47_openbook(m, Q):
    """Libro di viaggio lasciato aperto a faccia in su: due vedute dipinte, il nastro a segnare la pagina."""
    j47_herbal_base(m, Q, '#2F5A66')
    for s_, C_ in ((-1, ('#9AC0CC', '#6E9A6A', '#C9A050')), (1, ('#E8B08A', '#7A6A9A', '#4E6A78'))):
        for i, k in enumerate(C_): y0, y1 = .075-.055*i, .075-.055*(i+1); z = .0446+.0003*i; mb_quad(m, [(s_*.098-.065, y1, z), (s_*.098+.065, y1+.012*s_*(i % 2), z), (s_*.098+.065, y0+.014*(i > 0), z), (s_*.098-.065, y0-.010*(i > 0), z)], k)
def j47_turns(m, Q):
    """L'assicella dei turni: un piolo, tre anelli di legno infilati uno sull'altro. Chi arriva mette il suo per ultimo."""
    soft(m, (0, -.008, 0), (.15, .022, .34), '#8E5A38', 6, 0, 18, 10); rod(m, (0, -.010, .085), (0, -.105, .100), .009, '#D9B45E', .008, 8); [soft(m, (0, -.110, .092), (.024, .024, .024), '#D9B45E', 2, 0, 8, 6)]
    for i, k in enumerate((J47_PLUM, J47_BLUE, J47_OCRA)): ring_rod(m, (0, -.030-.026*i, .052-.002*i), .040, .0115, k, 18, 'y')
    soft(m, (0, -.019, .245), (.070, .010, .050), COPPER, 2.4, 0, 14, 7); [soft(m, (x, -.019, .300), (.012, .008, .018), '#8FC0CC', 2, 0, 7, 5) for x in (-.02, .02)]
def p_j47_rollrug(R, w=1.05):
    """L'altra meta' della guida, arrotolata per spazzare sotto: il rotolo, le frange, il legno piu' scuro dove il tappeto non prende sole. Origine all'inizio del rotolo, che va verso +X."""
    mb = MB(); C_ = ('#5E3A58', '#B98A3E', '#7A4260'); r = .115
    f = lambda t: Vector((.115+(r-.0105*t)*math.sin(t*6.2832), 0, r-(r-.0105*t)*math.cos(t*6.2832)))
    with j47_cls(mb, CLOTH_):
        for y0, y1, c in ((-w/2, -w/2+.05, C_[0]), (-w/2+.05, -w/2+.10, C_[1]), (-w/2+.10, w/2-.10, C_[2]), (w/2-.10, w/2-.05, C_[1]), (w/2-.05, w/2, C_[0])):
            with tint(mb, c): both_sheet(mb, lambda u, v: f(4.6*u)+Vector((0, lerp(y0, y1, v), 0)), 64, 1, .006)
    for i in range(12): y = -w/2+.05+(w-.1)*i/11; tube(mb, [(.03, y, .19), (-.02, y+.01, .13), (-.035, y, .07)], .0055, .004, CREAM, 5, PLASTER, 2)
    [tube(mb, [(.115+.122*math.cos(a), y, .115+.122*math.sin(a)) for a in (i*.5236 for i in range(13))], .007, col='#C9A46A', n=6, reg=PLASTER, k=1) for y in (-.30, .30)]
    return mb
def p_j47_maid(R):
    """Le pulizie a meta': scopa appoggiata al muro, paletta col mucchietto di polvere, secchio e straccio. Schiena su y = 0."""
    mb = MB(); rod(mb, (-.24, -.24, .30), (-.18, -.035, 1.62), .014, '#A87A4A', reg=W_PAINT[1])
    d = (Vector((-.24, -.24, .30))-Vector((-.18, -.035, 1.62))).normalized(); o = Vector((-.24, -.24, .30))
    with tint(mb, STRAWC): [log(mb, R, tuple(o-d*.02), tuple(o+d*.30+Vector((R.uniform(-.13, .13), R.uniform(-.045, .045), 0))), .011, .007, seg=1, ends=(0, 0)) for _ in range(34)]
    for k in (.03, .08): soft(mb, tuple(o+d*k-Vector((0, 0, .012))), (.10+.5*k, .060+.2*k, .024), '#A8432F', 3, 0, 12, 5)
    rod(mb, (.02, -.12, .06), (.09, -.030, 1.50), .012, '#8E6A40', reg=W_PAINT[1]); [tube(mb, [(.02, -.12, .10), (.02+.09*math.cos(a), -.12+.06*math.sin(a), .05), (.02+.15*math.cos(a), -.12+.08*math.sin(a), .010)], .013, .009, ('#D9CBB0', '#C4B596')[i % 2], 6, PLASTER, 3) for i, a in enumerate(6.2832*j/14 for j in range(14)) if math.sin(a) < .75]
    return mb
def p_j47_dust(R):
    """Paletta di latta col mucchietto spazzato fin li'."""
    mb = MB(); f = lambda u, v: Vector((.26*(u-.5)*(1-.10*v), -.02+.22*v, .006+.030*v**2+.060*max(0, abs(2*u-1)-.80)/.20*min(1, .25+v*1.4)))
    with j47_cls(mb, (0., .75)), tint(mb, '#4F7A78'): both_sheet(mb, f, 20, 7, .005)
    with j47_cls(mb, (0., .75)): box(mb, R, (0, .200, .066), (.236, .014, .070), '#4F7A78', 0, bev=.004); tube(mb, [(0, .205, .075), (0, .27, .105), (0, .36, .110)], .014, .012, '#A07244', 9, PLASTER, 4)
    for i in range(46): q = R.uniform(.012, .040); a = R.uniform(0, 6.283); d = min(1, abs(R.gauss(0, .5))); soft(mb, (.115*d*math.cos(a), -.115+.070*d*math.sin(a), .001+.030*(1-d)), (q*1.4, q*1.1, q*.8), R.choice(('#8A7A68', '#75685A', '#9A8A76', '#665A50')), 2, .3, 6, 4)
    [j47_blade(mb, (R.gauss(0, .08), -.12+R.gauss(0, .04), .028), (R.uniform(-1, 1), R.uniform(-1, 1), .15), .06, .024, k, .2) for k in ('#B98A3E', '#A85A2E', '#7E8A4A', '#B98A3E')]
    return mb
def j47_herbal_base(m, Q, col):
    box(m, Q, (0, 0, .006), (.40, .27, .012), col, 0, bev=.004)
    for s_ in (-1, 1):
        f = lambda u, v, s_=s_: Vector((s_*(.006+.184*u), .125*(2*v-1), .014+.026*math.sin(math.pi*min(1, .22+.80*u))**.8))
        with tint(m, '#EFE3C4'): sheet(m, f, 9, 4, PLASTER, lambda u, v: .82+.18*min(1, u*4), lambda u, v: (.2+.3*u, .2+.3*v), flip=s_ < 0)
        box(m, Q, (s_*.098, 0, .017), (.176, .250, .014), '#D9C89E', 0, bev=.003)
def p_j47_tray(R):
    """La colazione finita, rimessa fuori dalla porta: vassoio, piatto con le briciole, tazza, un fiore nel bicchiere."""
    mb = MB(); box(mb, R, (0, 0, .012), (.44, .30, .018), '#8E5A38', 0, bev=.005); [box(mb, R, (0, sy*.145, .030), (.44, .014, .030), '#7A4A2E', 0, bev=.004) for sy in (-1, 1)]; [box(mb, R, (sx*.215, 0, .034), (.014, .30, .038), '#7A4A2E', 1, bev=.004) for sx in (-1, 1)]
    turn(mb, [(0, .003, .6), (.06, .001, .7), (.105, .016, 1), (.108, .019, 1.05), (.07, .010, .9), (0, .008, .95)], '#E6D6B4', (-.09, 0, .021), PLASTER, 26); soft(mb, (-.12, .02, .032), (.075, .05, .035), '#C07C36', 2.3, .1, 10, 6); crumbs(mb, R, -.06, -.02, .032, .10, .08, 14); mug(mb, .10, .06, .021, J47_PLUM, 1.0)
    turn(mb, [(0, 0, .6), (.022, .001, .7), (.026, .07, 1), (.022, .07, .8)], '#B8CCC8', (.13, -.07, .021), PLASTER, 14); rod(mb, (.13, -.07, .03), (.15, -.075, .17), .002, '#7E9054', n=4); j47_bloom(mb, R, (.15, -.075, .17), (.3, -.4, 1), .030, '#F2EAD2'); return mb
def j47_top(m, Q):
    """Trottola a fasce, col filo ancora avvolto."""
    with put(m, 0, 0, .078, 0, 58):
        for P, k in ((((0, -.098, .7), (.010, -.088, .8), (.036, -.055, .9)), '#E2C98A'), (((.036, -.055, .9), (.066, -.022, 1)), '#C4402E'), (((.066, -.022, 1), (.084, .004, 1), (.080, .020, 1)), '#EFE3C4'), (((.080, .020, 1), (.062, .036, 1), (.040, .044, 1)), '#2F7E86'), (((.040, .044, 1), (.018, .050, .9), (.011, .060, .9), (.010, .120, 1), (.016, .128, 1), (0, .134, 1)), '#E2C98A')): turn(m, list(P), k, reg=PLASTER, n=28)
    tube(m, [(.05, .02, .006), (.10, .06, .004), (.16, .03, .004), (.14, -.05, .004), (.20, -.09, .004)], .0028, col='#D9C49A', n=5, reg=PLASTER)
def p_j47_mat(R, c, w=.86, d=.50):
    """Scendiletto a righe davanti alla porta, del colore della camera."""
    mb = MB(); C_ = (c, CREAM, j47_mix(c, '#2A2020', .25), c, j47_mix(c, '#E6D6B4', .45), c, CREAM, c); n = 16
    with j47_cls(mb, CLOTH_):
        for i in range(n):
            with tint(mb, C_[i % 8]): sheet(mb, lambda u, v: Vector((-w/2+w*(i+u)/n, d*(v-.5)*(1+.012*math.sin(i*2.3)), .003+.011*math.sin(math.pi*u)**.6)), 3, 6, PLASTER, lambda u, v: .72+.30*math.sin(math.pi*u), lambda u, v: (.2+.1*u, .2+.3*v))
    [tube(mb, [(-w/2+w*(i+.5)/22, g*d/2, .008), (-w/2+w*(i+.5)/22+.006, g*(d/2+.05), .005)], .005, .003, CREAM, 4, PLASTER, 1) for i in range(22) for g in (-1, 1)]; return mb
def p_j47_prints(R):
    """Orme bagnate: dal bagno alla porta blu, sempre piu' asciutte. Coordinate della stanza allargata."""
    mb = MB(); P = [(.40, 1.30), (.12, 1.06), (-.20, 1.12), (-.50, .92), (-.82, 1.02), (-1.08, 1.02)]
    with j47_cls(mb, (0., .10)):
        for i, (x, y) in enumerate(P): q, p = P[min(i+1, len(P)-1)], P[max(0, i-1)]; j47_foot(mb, x, y, math.atan2(q[1]-p[1], q[0]-p[0]), .92, j47_mix('#704828', '#8E6038', i/6), .0065, 1 if i % 2 else -1)
        for i, (x, y, a, b) in enumerate(((.52, 1.62, .22, .09), (.34, 1.50, .06, .04), (.62, 1.46, .05, .03))): j47_disc(mb, x, y, .0062+.0002*i, a, b, ('#744A2A', '#6A4224', '#6A4224')[i], 18, .22, i*3)
    return mb
@enrich('inn_landing')
def _(rm, R, F):
    X, Y = 5.04, 2.10; j47_cut(rm, 'rug'); j47_cut(rm, 'rug_round'); j47_cut(rm, 'cloaks'); j47_cut(rm, 'console', [1]); j47_cut(rm, '-'); j47_cut(rm, 'straw')
    j47_move(rm, 'trunk', 0, -2.32, -1.74); j47_move(rm, 'laundry_cart', 0, 4.69, -1.46, 82); j47_move(rm, 'stick_stand', 0, 3.98, -1.86); q = j47_pick(rm, 'boot_bench')[0]['at']; j47_move(rm, 'boot_bench', 0, X+q.x-rm.info['size'][0]/2+.08, -.36); j47_pipe(rm, R); j47_bathdoor(rm, R)
    place_at(rm, p_j47_geyser(R), 2.98, -Y+.04, 180); warm_at(rm, 2.98, -1.02, .62, '#FF8A3A', 1.5, 3.2, True); place_at(rm, p_bucket(R, .15, .27, '#A8BCC0'), 3.331, -1.365, 0, .034, solid=False)
    place_at(rm, p_j47_waitbench(R), 1.86, -Y+.05, 180); place_at(rm, p_j47_gifts(R), -X+.04, .72, 90, 1.02, 'WallLeft', False); place_at(rm, p_j47_bells(R), -X+.04, .72, 90, 2.56, 'WallLeft', False)
    place_at(rm, p_rug(R, 2.5, 1.05), -1.02, .02, 0, .003, solid=False); place_at(rm, p_j47_rollrug(R), .30, .02, 0, .002, solid=False); place_at(rm, p_j47_dust(R), 1.62, .30, 96, .002, solid=False)
    place_at(rm, p_j47_maid(R), 3.36, Y-.12, 0, solid=False); place_at(rm, p_j47_prints(R), .03, .03, 0, 0, solid=False)
    place_at(rm, p_j47_mat(R, J47_BLUE), -1.14, 1.50, 0, .002, solid=False)
    m = MB(); merge(m, p_j47_tray(R)); place_at(rm, m, -2.92, 1.72, 8, .002, solid=False); prop(rm.g['Base'], 'toy', 'j47_trottola', j47_top, *grown_xy(rm, -1.62, 1.72), .003, 40); prop(rm.g['Base'], 'boots', 'j47_lucidare', lambda m, Q: boots(m, Q, 0, 0, 0, '#5E3E2A', 0), *grown_xy(rm, -.62, 1.80), .002, 8)
    place_at(rm, p_wall_lantern(R), -X+.03, -.42, 90, 1.92, 'WallLeft', False); warm_at(rm, -X+.40, -.42, 1.80, '#FFB45E', 1.8, 3.8)
