# Quinta revisione delle stanze, gruppo E (eseguito da hollow_plains_interiors.py): sala dei capifamiglia, stanza sopra il portale, archivio sotto il mastio.
# Le posizioni passate a place_at sono quelle della stanza gia' allargata.
THEMES.update(e43_sala=('bowl books rag bowl'.split(), 'straw leaves'.split()), e43_guardia=(['bottle'], 'straw pebbles logs'.split()), e43_archivio=('books sheets rag'.split(), 'leaves pebbles'.split()))
THEME_OF.update(elders_hall='e43_sala', gate_room='e43_guardia', keep_archive='e43_archivio')
def e43_base(name, **sw):
    """Costruisce la stanza di partenza con alcuni pezzi cambiati: sw = nome della funzione -> f(vecchia) che ritorna la nuova."""
    base = ROOMS[name]
    def f(R):
        G = globals(); old = {k: G[k] for k in sw}; G.update({k: v(old[k]) for k, v in sw.items()})
        try: return base(R)
        finally: G.update(old)
    ROOMS[name] = f
def e43_fermo(fn):
    """Lo stesso pezzo, ma con le candele che restano parte del mobile (non si raccolgono)."""
    def f(*a, **k):
        FIXED.insert(0, True)
        try: return fn(*a, **k)
        finally: FIXED.pop(0)
    return f
def e43_pezzo(rm, nome, k=0): return [p for p in rm.pieces if p['nome'] == nome][k]
def e43_muovi(rm, nome, k, X, Y, rz=0.):
    """Porta il k-esimo arredo con quel nome in (X, Y) finali e lo gira di rz; con X None lo toglie."""
    p = e43_pezzo(rm, nome, k); m = rm.g[p['g']]; a, b = p['a'], p['b']
    if X is None:
        K = [i for i, f in enumerate(m.f) if not a[0] <= f[0] < b[0]]
        for q in ('f', 'uv', 'm', 'sm'): setattr(m, q, [getattr(m, q)[i] for i in K])
        for i in range(a[0], b[0]): m.v[i] = Vector((p['at'].x, p['at'].y, p['at'].z))
        for i in range(a[1], b[1]): M, lo, hi = rm.col[i]; rm.col[i] = (M, [0, 0, -9], [0, 0, -9])
        return
    u = SHIFT.get(rm.name, {}).get(nome, (0, 0)); x, y = grown_xy(rm, X-u[0], Y-u[1]); D = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Translation((-p['at'].x, -p['at'].y, 0))
    for i in range(a[0], b[0]): m.v[i] = D @ m.v[i]
    for i in range(a[1], b[1]): M, lo, hi = rm.col[i]; rm.col[i] = (D @ M, lo, hi)
    for i in range(a[2], b[2]): q, h, w = m.fires[i]; m.fires[i] = (D @ q, h, w)
    for i in range(a[3], b[3]): n, M = m.props[i]; m.props[i] = (n, D @ M)
    p['at'] = D @ p['at']
def e43_ferma(rm, *boxes, rz=0):
    """Ingombri fatti a mano per l'ultimo pezzo posato: (min, max) nelle sue coordinate."""
    p = rm.pieces[-1]; M = Matrix.Translation((p['at'].x, p['at'].y, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z'); rm.col += [(M, list(a), list(b)) for a, b in boxes]; p['b'][1] = len(rm.col)
def e43_catena(mb, pts, s=.06, t=.011, col=IRONC):
    """Catena leggera lungo una spezzata: maglie ovali, una di piatto e una di taglio."""
    k = 0
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); v = b-a; n = max(1, round(v.length/(s*1.45))); Q = v.to_track_quat('X', 'Z').to_matrix().to_4x4()
        for i in range(n):
            o = mb.M.copy(); mb.M = o @ Matrix.Translation(a+v*(i+.5)/n) @ Q @ Matrix.Rotation(math.pi/2*(k % 2), 4, 'X'); k += 1; c = [(s*math.cos(6.2832*j/8), s*.62*math.sin(6.2832*j/8), math.cos(6.2832*j/8), math.sin(6.2832*j/8)) for j in range(8)]
            with tint(mb, col): mb.add([(x+t*u*math.cos(g), y+t*w*math.cos(g), t*math.sin(g)) for x, y, u, w in c for g in (6.2832*q/5 for q in range(5))], [(5*j+q, 5*((j+1) % 8)+q, 5*((j+1) % 8)+(q+1) % 5, 5*j+(q+1) % 5) for j in range(8) for q in range(5)], [uv(PLASTER, .38+.004*j, .38+.006*q) for j in range(8) for q in range(5)], [.75+.25*math.sin(6.2832*q/5) for _ in range(8) for q in range(5)])
            mb.M = o
def e43_fascia(mb, r0, r1, t, col, n=48, z=0.):
    """Anello piatto di metallo o legno attorno a Z."""
    turn(mb, [(r0, z-t, .75), (r1, z-t, .85), (r1, z+t, 1), (r0, z+t, .95), (r0, z-t, .75)], col, reg=PLASTER, n=n)
# ---------- stanza sopra il portale: la grata alzata sta qui dentro, l'argano la tiene
E43_BUCHI = ((-1.22, 1.22, -2.21, -1.89), (1.48, 2.42, -1.33, -.61))                              # feritoia della grata e botola di guardia (x0, x1, y0, y1), misure finali
def e43_meno(P, h):
    """Rettangolo (x0, x1, y0, y1) meno il buco h."""
    x0, x1, y0, y1 = P; a, b, c, d = max(x0, h[0]), min(x1, h[1]), max(y0, h[2]), min(y1, h[3])
    if a >= b or c >= d: return [P]
    return [q for q in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c), (a, b, d, y1)) if q[1]-q[0] > .012 and q[3]-q[2] > .012]
def e43_assi(old):
    """Assito vero, bucato dove passa la grata e dove si guarda chi e' sotto."""
    H = [tuple(q/1.3 for q in h) for h in E43_BUCHI]
    def f(mb, R, B, w, cols, along='y', z=0., L=(1.4, 2.6)):
        X, Y = max(p[0] for p in B), max(p[1] for p in B); cut = lambda P: [q for p in e43_meno(P, H[0]) for q in e43_meno(p, H[1])]
        for x0, x1, y0, y1 in cut((-X, X, -Y, Y)): under(mb, rect_poly(x0, x1, y0, y1), '#3A2A20', z-.025)
        a = -Y
        while a < Y:
            b = min(Y, a+w*R.uniform(.82, 1.15)); t = -X-R.uniform(0, 1.5)
            while t < X:
                l = R.uniform(*L); c = R.choice(cols); [tile(mb, R, rect_poly(*q), c, W_PAINT, z, bev=.010, gap=.003, wood=True, var=.16) for q in cut((max(t, -X), min(t+l, X), a, b)) if q[1] > q[0]]; t += l
            a = b
    return f
def e43_ossatura(old):
    """Ritti spostati ai lati delle finestre: prima due cadevano in mezzo ai vetri."""
    def f(mb, R, w, h, z0=0., n=3, col=HONEY, t=.16, **k):
        back = mb.M.translation.y > 0; xs = (0, 1.97, 3.62, 4.42, w) if back else (0, 1.02, 2.18, 4.32, 5.48, w); box(mb, R, (w/2, -.04, z0+h-.08), (w, .20, .18), col, bev=.025); box(mb, R, (w/2, -.03, z0+.06), (w, .13, .12), col, bev=.018)
        for x in xs: x_ = min(max(x, t/2), w-t/2); box(mb, R, (x_, -.03, z0+h/2), (t, .16, h), col, 2, bev=.02)
        for x, sg in ([(0, 1), (1.97, -1), (3.62, -1), (4.42, 1), (w, -1)] if back else [(0, 1), (2.18, 1), (4.32, -1), (w, -1)]): curve_seg(mb, R, (x+sg*t*.4, -.045, h-.70), (x+sg*.10, -.045, h-.28), (x+sg*.46, -.045, h-.13), (.10, .10), col, 5)
    return f
e43_base('gate_room', fl_planks=e43_assi, frame_in=e43_ossatura, candle=e43_fermo, cup=e43_fermo)
def p_e43_androne(R, y0=-1.18, y1=1.05, x0=-2.35, x1=2.25, zb=-2.05):
    """L'androne sotto il pavimento: selciato, muri, travi del solaio e una torcia; si vede dalla feritoia e dalla botola. Origine a (.6, -1.4)."""
    mb = MB(); sc = ('#C9AC7E', '#BFA072', '#D2B68A')
    with put(mb, 0, 0, zb): fl_slabs(mb, R, rect_poly(x0, x1, y0, y1), .36, ('#A8977E', '#9A8A72', '#B5A48A'), .3, .014); under(mb, rect_poly(x0, x1, y0, y1), '#5A4E40')
    for x, y, rz, w in ((x0, y0, 90, y1-y0), (x1, y1, -90, y1-y0)):
        with put(mb, x, y, zb, rz): block_wall(mb, R, w, -zb-.05, sc, (), .42, .22, .03)
    with tint(mb, '#4A3A2E'): [quad(mb, [(a, y, zb), (b, y, zb), (b, y, -.05), (a, y, -.05)], PLASTER, .35) for a, b, y in ((x0, x1, y1), (x1, x0, y0))]
    with put(mb, x0, y0-.03, zb, 0): block_wall(mb, R, x1-x0, -zb-.02, sc, [(1.75, 0, 2.3, 1.85, 1.15)], .42, .22, .03)
    with put(mb, x0+1.75, y0-.03, zb): arch_ring(mb, R, 2.3, 1.85, 1.15, 0, sc, .16, -.05, dep=.12)
    with put(mb, x1+.03, y0, zb, 90): block_wall(mb, R, y1-y0, -zb-.02, sc, (), .42, .22, .03)
    for hx0, hx1, hy0, hy1 in E43_BUCHI:                                                           # cassa di quercia attorno a ogni buco
        a, b, c, d = hx0-.6, hx1-.6, hy0+1.4, hy1+1.4; [box(mb, R, p, s, '#6E4A30', l_, bev=.008) for p, s, l_ in (((a-.05, (c+d)/2, -.15), (.10, d-c+.2, .30), 1), ((b+.05, (c+d)/2, -.15), (.10, d-c+.2, .30), 1), (((a+b)/2, c-.05, -.15), (b-a, .10, .30), 0), (((a+b)/2, d+.05, -.15), (b-a, .10, .30), 0))]
    tx, ty, tz = x1-.03, .42, -.98; seg(mb, R, (tx, ty, tz-.20), (tx-.20, ty, tz), (.05, .05), IRONC, .008); rod(mb, (tx-.10, ty, tz-.28), (tx-.22, ty, tz+.10), .026, '#7A5230', .034, 9, W_PAINT[1]); turn(mb, [(.036, 0, .7), (.052, .02, .9), (.050, .09, 1), (0, .10, .5)], '#3A2E28', (tx-.225, ty, tz+.09), PLASTER, 10)
    with put(mb, tx-.225, ty, tz+.17): flame(mb, R, .26, .09)
    return mb
def p_e43_grata(R, up=1.62, dn=-1.05):
    """La grata del portone alzata nella stanza: feritoia bordata, ritti scanalati, architrave con le due carrucole, catene fino al tamburo."""
    mb = MB(); w = '#7A4E30'; dk = '#5E3E28'; oak = ('#8A6240', '#7E5636', '#946A46')
    for y in (-.215, .215): box(mb, R, (0, y, .035), (2.70, .10, .10), w, 0, bev=.014)
    for sx in (-1, 1): box(mb, R, (sx*1.30, 0, .035), (.16, .34, .10), w, 1, bev=.014)
    for sx in (-1, 1):                                                                             # ritti con la scanalatura dove scorre la grata
        [box(mb, R, (sx*1.40, y, 1.22), (.20, .12, 2.44), w, 2, bev=.018) for y in (-.115, .115)]; box(mb, R, (sx*1.45, 0, 1.22), (.10, .14, 2.40), dk, 2, bev=.006)
        [box(mb, R, (sx*1.40, 0, z), (.225, .375, .055), IRONC, 0, bev=.006) for z in (.42, 1.92)]; [soft(mb, (sx*1.40+q, -.192, z-.012), (.028, .022, .028), '#77757C', 2, 0, 7, 5) for q in (-.06, .06) for z in (.42, 1.92)]; [soft(mb, (sx*1.40+q, .192, z-.012), (.028, .022, .028), '#77757C', 2, 0, 7, 5) for q in (-.06, .06) for z in (.42, 1.92)]
        box(mb, R, (sx*1.40, .10, 2.50), (.24, .66, .16), w, 1, bev=.02); curve_seg(mb, R, (sx*1.30, .10, 1.92), (sx*1.24, .10, 2.44), (sx*.92, .16, 2.56), (.10, .10), dk, 5)
    box(mb, R, (0, .17, 2.665), (3.30, .22, .20), '#8A5A38', 0, bev=.028)
    n, k = 8, 8; xs = [lerp(-1.13, 1.13, i/(n-1)) for i in range(n)]; zs = [up-.09-i*.335 for i in range(k)]
    for i, x in enumerate(xs): box(mb, R, (x, 0, (up+dn)/2), (.078, .058, up-dn), oak[i % 3], 2, bev=.010); turn(mb, [(.050, 0, .8), (.046, .10, .9), (.050, .13, 1)][::1], IRONC, (x, 0, dn-.03), PLASTER, 4); turn(mb, [(0, -.20, .8), (.052, -.02, 1), (.040, .0, .9)], '#54525A', (x, 0, dn), PLASTER, 4)
    for j, z in enumerate(zs):
        box(mb, R, (0, -.045 if j else 0, z), (2.36, .040 if j else .115, .078 if j else .15), oak[(j+1) % 3], 0, bev=.010); j and [soft(mb, (x, -.072, z-.017), (.036, .024, .036), '#77757C', 2, 0, 6, 4) for x in xs]
    for sx in (-1, 1):
        x = sx*.56; box(mb, R, (x, 0, up+.005), (.12, .135, .19), IRONC, 2, bev=.008); ring_rod(mb, (x, 0, up+.135), .045, .013, IRONC, 10, 'x')
        z = 2.30; r = .17; [box(mb, R, (x+q*.065, .17, z+.12), (.022, .085, .40), IRONC, 2, bev=.005) for q in (-1, 1)]; rod(mb, (x-.09, .17, z), (x+.09, .17, z), .018, '#54525A', n=8)
        with put(mb, x, .17, z, 90, 90): turn(mb, [(0, -.040, .8), (r+.012, -.040, .9), (r-.018, -.012, .8), (r-.018, .012, .8), (r+.012, .040, 1), (0, .040, .95)], '#9A6A40', reg=W_PAINT[1], n=22)
        e43_catena(mb, [(x, 0, up+.16), (x, 0, z)]+[(x, .17-r*math.cos(a), z+r*math.sin(a)) for a in (.7, 1.35, 2.0, 2.6)]+[(x, .17+r*.98, z-.05), (x, .575, 1.10)], .052, .0125)
    prop(mb, 'bell', 'e43_viandante', lambda m, Q: e43_campanella(m, Q), 1.66, .06, 1.22, 90); tube(mb, [(1.52, .06, 1.50), (1.60, .06, 1.56), (1.66, .06, 1.53)], .011, col=IRONC, n=6, reg=PLASTER); tube(mb, [(1.66, .06, 1.53), (1.66, .06, 1.46)], .006, col='#A8453A', n=5, reg=PLASTER, k=1); return mb
def e43_campanella(m, R):
    """Campanella dei viandanti: chi sta sotto tira la cordicella e chi e' di turno guarda giu'."""
    turn(m, [(.066, .055, .6), (.074, .058, .9), (.066, .080, 1), (.050, .115, .95), (.046, .165, 1), (.036, .190, .95), (0, .200, .9)], BRONZE, reg=PLASTER, n=20); turn(m, [(.064, .056, .5), (.044, .115, .25), (0, .17, .15)][::-1], '#5A4630', reg=PLASTER, n=20); ring_rod(m, (0, 0, .215), .018, .005, BRONZE, 10, 'x'); turn(m, [(.0665, .083, .8), (.0705, .087, 1), (.0645, .091, .8)], '#C99A3E', reg=PLASTER, n=20)
    rod(m, (0, 0, .15), (0, 0, .035), .004, IRONC, n=6); soft(m, (0, 0, .022), (.026, .026, .026), IRONC, 2, 0, 8, 6); tube(m, [(0, 0, .024), (.004, 0, .010), (0, .002, .0)], .004, col='#A8453A', n=5, reg=PLASTER)
def p_e43_argano(R):
    """Argano della grata: tamburo con due avvolgimenti, ruota a denti col nottolino che la tiene, stanghe ai due capi. Asse lungo X."""
    mb = MB(); w = '#7A4E30'; z = .94; r = .165
    for sx in (-1, 1):
        for y in (-.36, .36): seg(mb, R, (sx*.90, y, 0), (sx*.90, y*.20, z+.13), (.12, .12), w, .016)
        box(mb, R, (sx*.90, 0, .07), (.15, .94, .13), w, 1, bev=.016); box(mb, R, (sx*.90, 0, .46), (.10, .50, .10), '#6A422A', 1, bev=.012); box(mb, R, (sx*.90, 0, z), (.18, .26, .25), '#5E3E28', 2, bev=.024); [box(mb, R, (sx*.90, y, z), (.19, .020, .20), IRONC, 2, bev=.004) for y in (-.115, .115)]
    box(mb, R, (0, .36, .10), (1.70, .10, .12), w, 0, bev=.014)
    with put(mb, 0, 0, z, 90, 90):
        turn(mb, [(0, -1.16, .8), (.062, -1.16, .9), (.062, -.80, 1), (r, -.79, .9), (r, .79, 1), (.062, .80, .9), (.062, 1.16, 1), (0, 1.16, .9)], '#A06E42', reg=W_PAINT[1], n=20)
        for x in (-.78, -.34, .34, .74): turn(mb, [(r, x-.025, .7), (r+.115, x-.025, .9), (r+.115, x+.025, 1), (r, x+.025, .8)], '#8A5A38', reg=W_PAINT[1], n=24)
        for x in (-1.10, 1.10): turn(mb, [(.062, x-.07, .7), (.115, x-.07, .9), (.115, x+.07, 1), (.062, x+.07, .8)], '#5E3E28', reg=W_PAINT[1], n=14)
    for sx in (-1, 1):                                                                             # la catena avvolta: maglie strette, un giro accanto all'altro
        n = 58; P = [(sx*.56+lerp(-.15, .15, i/n), (r+.022)*math.cos(6.2832*i/13), z+(r+.022)*math.sin(6.2832*i/13)) for i in range(n+1)]; e43_catena(mb, P, .052, .0125)
        for k in range(4): a = math.pi*k/2+(.35 if sx > 0 else .62); c, s = math.cos(a), math.sin(a); rod(mb, (sx*1.10, .05*c, z+.05*s), (sx*1.10, .54*c, z+.54*s), .024, '#A8764A', .019, 8, W_PAINT[1]); soft(mb, (sx*1.10, .55*c, z+.55*s-.030), (.060, .060, .060), '#6E4630', 2, 0, 10, 7)
    m = 16; q = .285; zx = .0                                                                       # ruota a denti di sega e nottolino di ferro
    P = [((q+(.045 if j else 0))*math.cos(-6.2832*(i+(.06 if j else 0))/m), (q+(.045 if j else 0))*math.sin(-6.2832*(i+(.06 if j else 0))/m)) for i in range(m) for j in (0, 1)]; k = len(P)
    with tint(mb, IRONC): mb.add([(zx+d, y, z+v) for d in (-.022, .022) for y, v in P], [tuple(range(k)), tuple(range(k, 2*k))[::-1]]+[(i, k+i, k+(i+1) % k, (i+1) % k) for i in range(k)], [uv(PLASTER, .4, .4)]*2*k, [.9]*k+[1.]*k, smooth=False)
    [soft(mb, (zx+d, .20*math.cos(a), z+.20*math.sin(a)-.015), (.018, .032, .032), '#77757C', 2, 0, 7, 5) for d in (-.026, .026) for a in (6.2832*i/6 for i in range(6))]
    box(mb, R, (zx, .40, .44), (.10, .09, .62), w, 2, bev=.012); seg(mb, R, (zx, .43, .77), (zx, .285, z+.075), (.035, .045), '#54525A', .006); rod(mb, (zx-.07, .40, .76), (zx+.07, .40, .76), .014, '#77757C', n=8); soft(mb, (zx, .455, .725), (.05, .06, .06), '#A8453A', 2, 0, 10, 7); return mb
def p_e43_botola(R):
    """Botola di guardia: telaio e grata di ferro a filo del pavimento, sotto si vede davvero il selciato dell'androne."""
    mb = MB(); w, d = .94, .72; [box(mb, R, (x, y, .012), (a, b, .040), IRONC, 0 if a > b else 1, bev=.007) for x, y, a, b in ((0, -d/2, w+.10, .07), (0, d/2, w+.10, .07), (-w/2, 0, .07, d), (w/2, 0, .07, d))]
    [box(mb, R, (lerp(-w/2, w/2, (i+1)/7), 0, .004), (.028, d, .026), '#54525A', 1, bev=.005) for i in range(6)]; [box(mb, R, (0, lerp(-d/2, d/2, (i+1)/5), .012), (w, .028, .024), IRONC, 0, bev=.005) for i in range(4)]; [box(mb, R, (x, d/2+.055, .012), (.10, .12, .030), IRONC, 1, bev=.006) for x in (-.30, .30)]; ring_rod(mb, (0, -d/2-.012, .040), .050, .009, '#77757C', 14); return mb
def e43_carretto(m, R):
    """Carretto intagliato nelle notti di guardia: tre ruote ci sono, la quarta e' ancora da fare."""
    c = '#D6AC70'; box(m, R, (0, 0, .052), (.17, .085, .014), c, 0, bev=.003); [box(m, R, (0, s*.040, .074), (.17, .008, .036), '#C99A5E', 0, bev=.002) for s in (-1, 1)]; [box(m, R, (s*.082, 0, .074), (.008, .080, .036), '#C99A5E', 1, bev=.002) for s in (-1, 1)]
    for x in (-.050, .055): rod(m, (x, -.062, .034), (x, .062, .034), .005, '#8A5A38', n=7)
    for x, y in ((-.050, -.056), (.055, -.056), (-.050, .056)):
        with put(m, x, y, .034): turn_disc(m, .034, .012, '#B47A44'); [rod(m, (0, s*.008, 0), (.026*math.cos(a), s*.008, .026*math.sin(a)), .003, '#7A4A2A', n=5) for s in (-1, 1) for a in (6.2832*i/6 for i in range(6))]
    seg(m, R, (.085, -.02, .052), (.170, -.02, .028), (.009, .009), c, .002); seg(m, R, (.085, .02, .052), (.170, .02, .028), (.009, .009), c, .002); [soft(m, (x, y, .058), (.034, .030, .040), q, 2.4, .05, 10, 7) for x, y, q in ((-.045, .010, '#E2CDA0'), (-.005, -.010, '#C9B088'), (.040, .008, '#E2CDA0'))]
def e43_passaggi(m, R):
    """Tavola dei passaggi: a sinistra chi e' entrato, a destra chi e' uscito; un piolo per ogni carro, un tondino per ogni viandante."""
    w, h = .78, .60; [box(m, R, (0, 0, h*(i+.5)/3), (w, .024, h/3-.004), ('#A8764A', '#B5834F', '#9E6E42')[i], 0, bev=.004) for i in range(3)]; [box(m, R, (0, -.010, z), (w+.05, .036, .045), '#6E4630', 0, bev=.007) for z in (.012, h-.012)]; [box(m, R, (s*w/2, -.010, h/2), (.045, .036, h), '#6E4630', 2, bev=.007) for s in (-1, 1)]
    P = [(-.085, .14), (-.085, .36)]+[(-.085*math.cos(a), .36+.10*math.sin(a)) for a in (.5, 1.05, 1.57, 2.09, 2.64)]+[(.085, .36), (.085, .14)]; tube(m, [(x, -.018, z) for x, z in P], .013, col='#E6D2A4', n=6, reg=PLASTER, k=1); [rod(m, (x, -.018, .145), (x, -.018, .40), .005, '#4A3A30', n=5) for x in (-.045, 0, .045)]; [rod(m, (-.08, -.020, z), (.08, -.020, z), .005, '#4A3A30', n=5) for z in (.20, .27, .34)]
    for sx, k in ((-1, (5, 3, 4)), (1, (4, 3, 1))):
        [seg(m, R, (sx*(.245+.045*q), -.016, .520), (sx*.245, -.016, .552 if sx*q != 9 else 0), (.012, .008), '#E6D2A4', .002) for q in (-1, 1)]
        for j, n in enumerate(k):
            for i in range(5):
                x, z = sx*.245+(i-2)*.056, .415-.125*j; soft(m, (x, -.013, z-.008), (.014, .006, .014), '#4A3224', 2, 0, 6, 4)
                if i < n: rod(m, (x, -.008, z), (x, -.045, z+.006), .008, ('#A8453A', '#E0CFA0', '#5F7A42')[j], n=8); j == 0 and ring_rod(m, (x, -.034, z), .020, .004, '#D9B878', 10, 'y')
def e43_chiave(m, R):
    """La chiave della grata: lunga una spanna, lucida dove l'hanno tenuta in tanti."""
    ring_rod(m, (-.085, 0, .010), .032, .008, '#77757C', 16, 'z'); [soft(m, (-.085+.032*math.cos(a), .032*math.sin(a), .001), (.022, .022, .018), '#77757C', 2, 0, 8, 5) for a in (1.57, -1.57)]; rod(m, (-.053, 0, .010), (.105, 0, .010), .0085, '#77757C', n=10); [turn_x(m, (x, 0, .010), .014, .007, '#54525A') for x in (-.045, .045)]
    [box(m, R, (x, .028, .010), (.012, l_, .009), '#77757C', 1, bev=.0015) for x, l_ in ((.070, .042), (.086, .030), (.100, .042))]; tube(m, [(-.115, .008, .006), (-.17, .03, .005), (-.20, -.01, .005), (-.15, -.035, .005), (-.112, -.012, .006)], .005, col='#A8453A', n=6, reg=PLASTER)
def e43_mele(m, R):
    """Fettine di mela secca infilate su uno spago, la merenda del turno di notte."""
    for i in range(11): a = .5*i; x, y = .062*math.cos(a)*(1+.02*i), .055*math.sin(a)*(1+.02*i); t = R.uniform(-.5, .5); o = m.M.copy(); m.M = o @ Matrix.Translation((x, y, .010+.0022*i)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(.35+t*.4, 4, 'Y'); turn(m, [(.008, -.003, .8), (.030, -.003, .85), (.032, 0, 1), (.029, .0035, 1.02), (.008, .003, .9), (.008, -.003, .8)], ('#E6C27A', '#DDB064', '#EBD09A')[i % 3], reg=PLASTER, n=12, wob=.05); m.M = o
def p_e43_tavolo(R):
    """Tavolo del turno: la partita lasciata a meta', il carretto da finire, la lanterna schermata, due boccali."""
    mb = p_table(R, 1.30, .80, .74, '#A8764A'); h = .74; lantern_on(mb, R, -.44, .20, h, .8); box(mb, R, (.02, -.04, h+.012), (.34, .34, .024), '#7A4A2E', 0, bev=.006)
    for q in (.145, .095, .045): P = [(-q, -q), (0, -q), (q, -q), (q, 0), (q, q), (0, q), (-q, q), (-q, 0)]; [rod(mb, (.02+a[0], -.04+a[1], h+.0245), (.02+b_[0], -.04+b_[1], h+.0245), .0028, '#E2C690', n=4) for a, b_ in zip(P, P[1:]+P[:1])]
    [rod(mb, (.02+.045*x, -.04+.045*y, h+.0245), (.02+.145*x, -.04+.145*y, h+.0245), .0028, '#E2C690', n=4) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for i, (x, y) in enumerate(((-.145, -.145), (0, -.095), (.145, 0), (.045, .045), (-.095, .095), (0, .145), (.095, -.095), (-.145, 0), (.045, -.045), (-.045, 0), (.145, .145))): soft(mb, (.02+x, -.04+y, h+.024), (.030, .028, .014), ('#EADDBE', '#6E4A3A')[i % 2], 2, .08, 10, 6)
    [soft(mb, (.25+R.uniform(-.03, .03), .10+R.uniform(-.04, .04), h), (.028, .026, .013), q, 2, .08, 10, 6) for q in ('#6E4A3A', '#6E4A3A', '#EADDBE')]
    prop(mb, 'tankard', 'e43_a', lambda m, Q: mug(m, 0, 0, 0, '#8A5A3A', 1.1), -.20, -.27, h, 40); prop(mb, 'tankard', 'e43_b', lambda m, Q: mug(m, 0, 0, 0, '#5F7A42', 1.1), .30, .27, h, 210); prop(mb, 'toy', 'e43_carretto', e43_carretto, .47, -.10, h, 28); prop(mb, 'dried', 'e43_mele', e43_mele, -.12, .27, h, 15); candle(mb, R, -.50, -.24, h, .10); curls(mb, R, .46, -.13, h, .20, 14); knife(mb, R, .44, -.29, h, 14); return mb
def p_e43_lastra(R, w=1.16, d=1.25):
    """Focolare di lastre sotto la stufa, sporgente davanti: la brace che cade non trova legno. Origine sotto la stufa."""
    mb = MB(); q = '#8E8478'
    for j in range(3):
        for i in range(2+j % 2): n = 2+j % 2; e43_pietra(mb, (lerp(-w/2, w/2, (i+.5)/n), -.74+d*(j+.5)/3, .026), (w/n-.008, d/3-.008, .060), tuple_hex(q, R.uniform(.88, 1.10)), .012)
    return mb
def p_e43_braccio(R):
    """Braccio di ferro sull'architrave della grata: tiene la lanterna sopra il tamburo dell'argano. Origine sotto il centro dell'architrave."""
    mb = MB(); z = 2.60; box(mb, R, (0, .118, z-.03), (.09, .022, .26), IRONC, 2, bev=.005); seg(mb, R, (0, .11, z), (0, .92, z), (.034, .034), IRONC, .006); curve_seg(mb, R, (0, .12, z-.14), (0, .30, z-.10), (0, .46, z-.01), (.026, .026), IRONC, 6)
    ring_rod(mb, (0, .90, z-.045), .030, .007, IRONC, 12, 'x'); ring_rod(mb, (0, .90, z-.095), .030, .007, IRONC, 12, 'y'); ship_lantern(mb, R, 0, .90, z-.575, 1.32, **RUSTL); return mb
@enrich('gate_room')
def _(rm, R, F):
    for n in ('windlass', 'table', 'floor_grate', 'notice_board'): e43_muovi(rm, n, 0, None, 0)
    mb = rm.g['Base']; rm.lights = []
    place_at(rm, p_e43_androne(R), .6, -1.4, solid=False); place_at(rm, p_e43_grata(R), 0, -2.05, solid=False); e43_ferma(rm, ((-1.62, -.62, 0), (1.62, .26, 1.8))); place_at(rm, p_e43_argano(R), 0, -1.29, solid=False); e43_ferma(rm, ((-1.17, -.40, 0), (1.17, .42, 1.45))); place_at(rm, p_e43_botola(R), 1.95, -.97, solid=False)
    place_at(rm, p_e43_tavolo(R), -2.62, 1.50, 4); e43_muovi(rm, 'rug', 0, -2.40, .98, 8); [e43_muovi(rm, 'stool', k, x, y, a) for k, (x, y, a) in enumerate(((-2.95, .72, 0), (-1.55, 1.62, 40), (2.05, -1.80, 0)))]
    e43_muovi(rm, 'shelf', 0, -3.50, -2.665+.078, 0); e43_muovi(rm, 'horn', 0, 3.25, -1.72, 170)
    p = e43_pezzo(rm, 'iron_stove'); e43_muovi(rm, 'iron_stove', 0, -.24, 2.08); g = rm.g[p['g']]
    for i in range(p['a'][0], p['b'][0]): g.v[i] = g.v[i]+Vector((0, 0, .055))                      # la stufa sale sulla sua lastra
    q = hx('#F08A2A', 1., 1.); [g.c.__setitem__(i, hx('#B83C08', 1., 1.)) for i in range(p['a'][0], p['b'][0]) if max(abs(u-v) for u, v in zip(g.c[i], q)) < .02]
    place_at(rm, p_e43_lastra(R), -.24, 2.02, solid=False); e43_muovi(rm, 'logs', 0, -1.42, 2.47); e43_muovi(rm, 'bucket', 0, .30, 2.34, 20); e43_muovi(rm, 'pole_rack', 0, 1.26, 2.665-.05); place_at(rm, p_e43_braccio(R), 0, -1.88, solid=False)
    m = MB(); prop(m, 'chart', 'e43_passaggi', e43_passaggi, 0, -.016, 0); place_at(rm, m, 3.52, -2.665+.05, 180, 1.12, 'WallFront', False)
    x, y = e43_pezzo(rm, 'desk')['at'][:2]; m = MB(); prop(m, 'key', 'e43_grata', e43_chiave, 0, 0, 0); rm.put(m, x+.02, y+.17, 12, .771, solid=False)
    for X, Y, z, e, r, fl in ((-.24, 1.58, .42, 1.1, 3.0, True), (0, -.98, 1.98, 1.7, 4.2, False), (-3.0, 1.62, 1.42, 1.1, 3.6, False), (-3.82, .05, 1.62, 1.3, 3.8, False), (0, -2.36, 1.62, .9, 4.6, False), (3.80, .20, 1.62, 1.1, 3.6, False), (2.45, -.98, -.78, 1.5, 2.8, True)): warm_at(rm, X, Y, z, '#FF7020' if fl and z > 0 else '#FF8A3A' if z < 1 else '#FFB45E', e, r, fl)
# ---------- sala dei capifamiglia: qui si vota mettendo il proprio peso su un piatto della bilancia
E43_CASE = ('#A8432F', '#4E6A8A', '#7E8A4A', '#C9973E', '#8A4258', '#4F7F78', '#B8673A', '#5E7F96', '#A34B38', '#D0A654', '#6A7F4A', '#7A4668')   # i colori dei dodici seggi
E43_VUOTE = (4, 5, 7, 8)                                                                       # seggi coperti: nessuno viene piu'
e43_seggio = lambda i, r: (r*math.cos(math.radians(lerp(-46, 226, i/11))), r*math.sin(math.radians(lerp(-46, 226, i/11))))
def e43_peso(m, R, col):
    """Il peso di una famiglia: tutti uguali sulla bilancia, ognuno col suo colore."""
    turn(m, [(0, 0, .7), (.027, 0, .75), (.029, .006, .95), (.024, .014, .85), (.021, .030, .95), (.027, .040, 1), (.027, .048, 1), (.014, .054, .85), (.012, .062, .95), (.017, .070, 1), (.012, .079, 1.05), (0, .081, 1)], '#C48F56', reg=W_PAINT[1], n=16); turn(m, [(.0235, .015, .85), (.0245, .022, 1), (.0225, .029, .95)], col, reg=PLASTER, n=16); turn(m, [(.0272, .041, .8), (.0285, .044, 1), (.0272, .047, .9)], BRASS, reg=PLASTER, n=16)
def e43_ruota_acqua(m, R):
    """La ruota dei turni dell'acqua: otto spicchi, una lancetta di legno; la famiglia indicata apre la chiusa questa settimana."""
    turn(m, [(0, 0, .6), (.165, 0, .7), (.172, .008, .95), (.168, .018, 1), (0, .018, 1)], '#B07C46', reg=W_PAINT[1], n=40); C_ = [E43_CASE[i] for i in range(12) if i not in E43_VUOTE]
    for i, c in enumerate(C_):
        a0, a1 = 6.2832*i/8+.05, 6.2832*(i+1)/8-.05; P = [(.045*math.cos(a), .045*math.sin(a), .0188) for a in (a0+.10, a1-.10)][::-1]; Q = [(.148*math.cos(lerp(a0, a1, k/5)), .148*math.sin(lerp(a0, a1, k/5)), .0188) for k in range(6)]
        with tint(m, c): m.add(Q+P, [tuple(range(8))], [uv(PLASTER, .3+x, .3+y) for x, y, _ in Q+P], [1.]*8, smooth=False)
        a = (a0+a1)/2; tube(m, [((.085+.012*k)*math.cos(a+.10*(-1)**k), (.085+.012*k)*math.sin(a+.10*(-1)**k), .0195) for k in range(5)], .0026, col='#E8DCC0', n=4, reg=PLASTER, k=3)
    seg(m, R, (-.035, -.030, .026), (.095, .075, .026), (.014, .007), '#6E4430', .002); soft(m, (0, 0, .020), (.030, .030, .016), BRASS, 2, 0, 12, 7); soft(m, (.098, .078, .0215), (.024, .024, .010), '#5E8CA6', 2, 0, 10, 6)
def e43_campanello(m, R):
    """Campanello di chi da' la parola: manico consumato, un colpo per cominciare e uno per finire."""
    turn(m, [(.050, 0, .6), (.056, .002, .9), (.050, .018, 1), (.036, .048, .95), (.032, .078, 1), (.018, .090, .95), (0, .092, .9)], BRASS, reg=PLASTER, n=22); turn(m, [(.010, .090, .7), (.012, .100, .9), (.017, .118, 1), (.012, .142, .9), (.016, .165, 1), (.012, .180, 1.05), (0, .183, 1)], '#6E4430', reg=W_PAINT[1], n=14); turn(m, [(.0505, .019, .8), (.053, .023, 1), (.047, .027, .85)], '#A9793C', reg=PLASTER, n=22)
def e43_casetta(m, R):
    """Casetta segnaposto della mappa: gira di mano in mano per dire di quale campo si parla."""
    box(m, R, (0, 0, .032), (.105, .080, .064), '#D8BE90', 0, bev=.004); P = [(-.040, .064), (.040, .064), (0, .104)]
    for x in (-.050, .050):
        with tint(m, '#D8BE90'): m.add([(x, y, z) for y, z in P], [(0, 1, 2) if x > 0 else (2, 1, 0)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)
    [box(m, R, (0, s*.026, .084), (.128, .066, .009), '#4E6A8A', 0, Matrix.Rotation(-s*.785, 4, 'X'), .003) for s in (-1, 1)]; box(m, R, (.030, .014, .112), (.016, .016, .034), '#A8583E', 2, bev=.002); box(m, R, (.004, -.041, .021), (.022, .005, .042), '#6E3E2C', 2, bev=.002); [box(m, R, (x, -.041, .038), (.017, .005, .017), '#4A3A30', bev=.001) for x in (-.030, .036)]
def p_e43_consiglio(R, r0=1.12, r1=1.78, h=.80, a0=-52, a1=232):
    """Tavolo a ferro di cavallo dei dodici: davanti a ogni seggio una losanga del colore di casa, grigia dove non viene piu' nessuno."""
    mb = MB(); n = 26; on = lambda a, r_: (r_*math.cos(math.radians(a)), r_*math.sin(math.radians(a))); P3 = lambda a, r_, z: (*on(a, r_), z)
    for i in range(n):
        a, b = (lerp(a0, a1, q/n)+(.10 if q == i else -.10) for q in (i, i+1)); m = (r0+r1)/2+R.uniform(-.04, .04); c = R.choice(('#A06C3A', '#96622F', '#AC7842', '#8C5A30'))
        for ra, rb in ((r0, m-.003), (m+.003, r1)): tile(mb, R, [on(a, ra), on(a, rb), on(b, rb), on(b, ra)], c, W_PAINT, h, bev=.010, h=.07, gap=.001, wood=True)
    with tint(mb, '#6E4428'):
        for r_, fl in ((r0+.05, True), (r1-.05, False), (r1-.09, True), (r0+.09, False)): sheet(mb, lambda u, v: Vector(P3(lerp(a0+1, a1-1, u), r_, h-.20+.14*v)), 44, 1, W_PAINT[1], .8, lambda u, v: (tri_wave(u*5), .2+.4*v), flip=fl)
        sheet(mb, lambda u, v: Vector(P3(lerp(a0, a1, u), lerp(r0, r1, v), h-.066)), 44, 1, W_PAINT[1], .5, lambda u, v: (tri_wave(u*5), v))
    for r_ in (r0+.055, r1-.055): tube(mb, [P3(lerp(a0+.8, a1-.8, i/60), r_, h-.0005) for i in range(61)], .0055, col='#5E3A24', n=4, reg=PLASTER, k=1)
    for i in range(9):
        a = lerp(a0+4, a1-4, i/8); [turn(mb, [(.045, 0, .7), (.060, .05, 1), (.036, .11, .8), (.052, .32, 1), (.034, .48, .8), (.056, .56, 1), (.050, h-.08, .8)], '#8A5836', P3(a, r_, 0), W_PAINT[1], 12) for r_ in (r0+.12, r1-.13)]; seg(mb, R, P3(a, r0+.12, .17), P3(a, r1-.13, .17), (.06, .06), '#7E5030')
    for i, c in enumerate(E43_CASE):
        a = lerp(-46, 226, i/11); x, y = on(a, 1.60); s_ = .075; c = '#9A9284' if i in E43_VUOTE else c
        with put(mb, x, y, h, a): [mb_quad(mb, [(-q*1.25, 0, z), (0, -q, z), (q*1.25, 0, z), (0, q, z)], k_) for q, z, k_ in ((s_, .0052, '#E2C690'), (s_*.80, .0062, c), (s_*.28, .0072, '#E2C690'))]
    for a in (-33, 32, 148, 213): x, y = on(a, 1.40); turn(mb, [(0, 0, .7), (.075, 0, .8), (.080, .02, 1), (.022, .05, .8), (.030, .12, 1), (.018, .16, .8), (.050, .21, 1), (.045, .225, .9), (0, .22, .8)], '#5E5650', (x, y, h), PLASTER, 14); candle(mb, R, x, y, h+.215, .15)
    for a, r_, f, c in ((10, 1.38, '#D8AE52', '#8A5636'), (72, 1.66, '#E6D6A8', '#9A4E3A'), (165, 1.36, '#A8652E', '#A8794A'), (196, 1.36, '#8E9A5A', '#6E4A34')): bowl(mb, *on(a, r_), h, .105, c, f)
    for k, (i, da, r_) in enumerate(((0, 6, 1.60), (1, -6, 1.62), (2, 7, 1.62), (3, -6, 1.61), (6, -7, 1.64), (9, 7, 1.62), (10, -7, 1.62), (11, 6, 1.60))): c = ('#A9583A', '#8E6A4A', '#5E6E7A', '#B98A4E')[k % 4]; prop(mb, 'tankard', f'e43_t{k % 4}', lambda m, Q, c=c: mug(m, 0, 0, 0, c, 1.1), *on(lerp(-46, 226, i/11)+da, r_), h, 70*k)
    x, y = e43_seggio(9, 1.44); prop(mb, 'keepsake', 'e43_peso', lambda m, Q: e43_peso(m, Q, E43_CASE[9]), x, y, h+.007, 20); prop(mb, 'bell', 'e43_parola', e43_campanello, *on(105, 1.40), h, 0); prop(mb, 'chart', 'e43_acqua', e43_ruota_acqua, *on(-12, 1.42), h, 40); prop(mb, 'honeypot', 'e43_sala', lambda m, Q: jar(m, 0, 0, 0, '#D0963C', .13, .055, .72, '#E6D6B4'), *on(47, 1.36), h, 0); prop(mb, 'candle', 'e43_scorta', lambda m, Q: _cd(m, Q, 0, 0, 0, .10), *on(-46, 1.36), h, 0)
    return mb
def p_e43_bilancia(R, y0=1.38, zb=2.42, L=.82, tilt=5.5):
    """La bilancia del consiglio: colonna di quercia che attraversa il tavolo, giogo dipinto, due piatti di rame. Origine al centro del tavolo."""
    mb = MB(); h = .80; w = '#7A4A2E'; box(mb, R, (0, y0, h/2-.01), (.17, .17, h-.02), '#5E3A28', 2, bev=.02); box(mb, R, (0, y0, h+.045), (.30, .26, .09), w, 0, bev=.022); box(mb, R, (0, y0, h+.105), (.22, .19, .04), BRASS, 0, bev=.010)
    turn(mb, [(.085, .12, .8), (.092, .16, 1), (.062, .22, .85), (.072, .60, 1), (.060, 1.00, .95), (.080, 1.05, 1), (.080, 1.10, 1), (.060, 1.15, .85), (.056, 1.62, 1), (.088, 1.70, .95), (.098, 1.76, 1), (.098, 1.82, 1), (0, 1.82, .9)], '#8A5836', (0, y0, h), W_PAINT[1], 20)
    P = [(.072*math.cos(t*2.4)*1.02, y0+.072*math.sin(t*2.4)*1.02, h+.30+.105*t) for t in (i*.32 for i in range(21))]; tube(mb, P, .010, col='#D2A64A', n=5, reg=PLASTER, k=2)
    th = math.radians(tilt); c, s = math.cos(th), math.sin(th); yp = y0-.13; e = lambda q, z=0.: Vector((q*c-z*s, yp, zb+q*s+z*c)); rod(mb, (0, y0, zb), (0, yp-.045, zb), .030, BRASS, n=14); soft(mb, (0, yp-.050, zb-.045), (.09, .035, .09), BRASS, 2, 0, 16, 8)
    for sg in (-1, 1):                                                                             # giogo: due bracci che si assottigliano, punta arricciata
        K = [e(sg*L*k/6, .035*math.sin(math.pi*k/6)) for k in range(7)]; [seg(mb, R, tuple(a-(b-a)*.05), tuple(b+(b-a)*.05), (.036, lerp(.095, .052, k/5)), '#A8432F', .010) for k, (a, b) in enumerate(zip(K, K[1:]))]; tube(mb, [e(sg*q, .050+.035*math.sin(math.pi*q/L)-.010*q/L) for q in (.05, .25, .45, .65, .80)], .0075, col='#D8A840', n=5, reg=PLASTER); tube(mb, [e(sg*(L-.02), .0), e(sg*(L+.06), .02), e(sg*(L+.075), .085), e(sg*(L+.02), .095), e(sg*(L+.015), .055)], .017, .010, '#D8A840', 7, PLASTER)
        p = e(sg*L, -.02); zp = p.z-1.24; r = .225; ring_rod(mb, tuple(p-Vector((0, 0, .03))), .028, .007, IRONC, 10, 'y'); T = Vector((p.x, yp, p.z-.06)); col = COPPER
        for a in (1.571, 3.665, 5.76): e43_catena(mb, [T, (p.x+r*.96*math.cos(a), yp+r*.96*math.sin(a), zp+.055)], .024, .0058, BRASS)
        turn(mb, [(0, 0, .6), (.10, .003, .75), (.17, .020, .9), (r, .055, 1), (r+.010, .062, 1.1), (r-.006, .062, .95), (.165, .030, .75), (.10, .013, .7), (0, .010, .72)], col, (p.x, yp, zp), PLASTER, 32); turn(mb, [(.03, -.018, .7), (.045, .001, 1)], BRASS, (p.x, yp, zp), PLASTER, 14)
        V = ((0, 1, 3, 10) if sg < 0 else (2, 6, 11))
        for k, i in enumerate(V):
            a = 6.2832*k/len(V)+.5
            with put(mb, p.x+.075*math.cos(a), yp+.075*math.sin(a), zp+.010): e43_peso(mb, R, E43_CASE[i])
    for i in range(5): a = 1.571+(i-2)*.13; rod(mb, (.30*math.cos(a), yp-.004, zb+.30*math.sin(a)), (.335*math.cos(a), yp-.004, zb+.335*math.sin(a)), .005 if i != 2 else .008, BRASS, n=6)
    tube(mb, [(.318*math.cos(1.571+q), y0-.09, zb+.318*math.sin(1.571+q)) for q in (-.32, -.16, 0, .16, .32)], .008, col=BRASS, n=5, reg=PLASTER); rod(mb, e(0, .03), e(0, .29), .009, '#D8A840', .003, 7)
    zt = h+1.82; turn(mb, [(.090, 0, .7), (.066, .10, .9), (.050, .20, 1), (.075, .32, .9), (.12, .44, .85), (0, .46, .7)], '#D2A645', (0, y0, zt), THATCH, 14); turn(mb, [(.054, .165, .8), (.068, .20, 1), (.054, .235, .85)], '#A8432F', (0, y0, zt), PLASTER, 14)
    for i in range(34): q = .115*math.sqrt((i+.5)/34); a = 2.4*i; b = Vector((q*math.cos(a), y0+q*math.sin(a), zt+.42)); d = Vector((q*3.4*math.cos(a), q*3.4*math.sin(a), 1-1.6*q)); wheat_ear(mb, R, b, d, .13+.09*(1-q/.115)); t = b+d.normalized()*(.20+.09*(1-q/.115)); soft(mb, (t.x, t.y, t.z-.03), (.034, .034, .085), ('#E2BC58', '#D8A840', '#EBCB74')[i % 3], 2, .1, 7, 5)
    A = [c_ for i, c_ in enumerate(E43_CASE) if i not in E43_VUOTE]                                 # un nastro per ogni casa che siede ancora
    for i, c_ in enumerate(A):
        a = 6.2832*(i+.5)/8; o = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-o.y, o.x, 0)); l_ = .50+.13*((i*3) % 4)/3
        with tint(mb, c_): both_sheet(mb, lambda u, v: Vector((0, y0, zt+.20))+o*(.066+.10*math.sin(min(1, v*2.2)*1.571)+.018*math.sin(v*8+i))+t*((u-.5)*.046+.016*math.sin(v*6+2*i))-Vector((0, 0, l_*v**1.25)), 2, 9)
    return mb
def e43_pietra(mb, c, s, col, b=.02):
    """Blocco di pietra liscia con gli spigoli smussati (box() disegna sempre legno)."""
    (x, y, z), (a, d, h) = c, (q/2 for q in s); b = min(b, h*.4); L = [[(x+u*(a-k), y+v*(d-k), z+w) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, w in ((b, -h), (0, b-h), (0, h-b), (b, h))]
    with tint(mb, col): [quad(mb, [L[j][i], L[j][(i+1) % 4], L[j+1][(i+1) % 4], L[j+1][i]], PLASTER, (.70, .92, 1.)[j]) for j in range(3) for i in range(4)]; quad(mb, L[3], PLASTER, 1.); quad(mb, L[0][::-1], PLASTER, .6)
def p_e43_misure(R, w=1.72, d=.52, h=.88):
    """La pietra delle misure: quattro coppe scavate, dalla sacca al pugno; si riempie, si rade col regolo e si toglie il tappo sotto."""
    mb = MB(); st = '#D6C6A2'; pits = ((-.56, .215, .150), (-.09, .165, .120), (.29, .125, .092), (.60, .090, .068)); yc = -d/2-.01
    def f(u, v):
        x, y = w*(u-.5), -d*(1-v)-.01; z = h+.004*math.sin(x*5+1)
        for px, r, dp in pits: q = math.hypot(x-px, y-yc)/r; z += -dp*(1-q**3.2) if q < 1 else .010*max(0, 1-(q-1)/.16)
        return Vector((x, y, z))
    sh = lambda u, v: .62 if any(math.hypot(w*(u-.5)-px, -d*(1-v)-.01-yc) < r*.93 for px, r, _ in pits) else 1.
    with tint(mb, st):
        sheet(mb, f, 74, 22, S_PAINT[0], sh, lambda u, v: (tri_wave(u*2), v))
        for P in ([(-w/2, -d-.01), (w/2, -d-.01)], [(w/2, -d-.01), (w/2, 0)], [(-w/2, 0), (-w/2, -d-.01)]): (a, b), (c, e) = P; quad(mb, [(a, b, h-.20), (c, e, h-.20), (c, e, h+.003), (a, b, h+.003)], PLASTER, .92)
    e43_pietra(mb, (0, -d/2-.01, h-.205), (w-.03, d-.02, .045), '#C9B68E')
    for sx in (-1, 1):
        e43_pietra(mb, (sx*.60, -d/2, .335), (.34, d-.10, .65), '#CDBB94'); e43_pietra(mb, (sx*.60, -d/2, .04), (.42, d-.03, .09), '#BFAC84'); [tube(mb, [(sx*.60+q*.02, -d+.042, .16), (sx*.60+q*.035, -d+.040, .34), (sx*.60+q*.095, -d+.042, .50)], .012, .006, '#E8DCBC', 5, PLASTER, 3) for q in (-1, 0, 1)]
        [soft(mb, (sx*.60+q*.095+k*.020, -d+.042, .44+.030*j), (.030, .020, .044), '#E8DCBC', 2, 0, 7, 5) for q in (-1, 0, 1) for j in range(3) for k in (-1, 1)]
    for i, (px, r, dp) in enumerate(pits): turn_y(mb, (px, -d-.018, h-.125), .036-.004*i, .018, BRASS); soft(mb, (px, -d-.055, h-.143), (.036, .055, .036), '#7A4A2E', 2.4, 0, 10, 7); ring_rod(mb, (px, yc, h+.006), r+.012, .006, BRASS, 28)
    turn(mb, [(0, -.018, 1), (.10, -.017, 1), (.196, -.020, .92)][::-1], '#DDB454', (pits[0][0], yc, h), PLASTER, 26); [soft(mb, (pits[0][0]+.18*math.sqrt(q)*math.cos(9.7*q*40), yc+.18*math.sqrt(q)*math.sin(9.7*q*40), h-.022), (.013, .009, .010), ('#E6C46E', '#C99A3E')[k % 2], 2, 0, 5, 4) for k, q in ((k, (k+.5)/60) for k in range(60))]
    crumbs(mb, R, -.40, yc-.10, h+.004, .5, .18, 24, '#E0BC5E'); prop(mb, 'tool', 'e43_regolo', lambda m, Q: (rod(m, (-.27, 0, .017), (.27, 0, .017), .017, '#B98A56', n=12, reg=W_PAINT[1]), [turn_x(m, (x, 0, .017), .0185, .012, '#A8432F') for x in (-.23, .23)]), -.06, -.085, h+.012, 4)
    prop(mb, 'scoop', 'e43_misurino', lambda m, Q: (turn(m, [(0, 0, .6), (.052, 0, .75), (.055, .004, .9), (.055, .078, 1), (.058, .082, 1.1), (.051, .082, .8), (.049, .008, .4), (0, .008, .4)], COPPER, reg=PLASTER, n=22), tube(m, [(.054, 0, .066), (.115, 0, .074), (.150, 0, .070)], .0065, col=COPPER, n=6, reg=PLASTER)), .45, yc-.13, h+.004, -30)
    m = MB(); tied_sack(m, R, 0, 0, .95, '#A8432F'); merge(mb, m, -.22, -d*.52, 0); m = p_basket(R, .17, .20); soft(m, (0, 0, .07), (.28, .28, .13), '#D8AE52', 3, .05, 14, 7); merge(mb, m, .20, -d*.56, 0); return mb
def p_e43_passo(R, L=2.0):
    """Il passo comune murato nel pavimento: una stecca d'ottone con le tacche, per misurare tela, corda e pertiche davanti a tutti."""
    mb = MB(); n = 4; [e43_pietra(mb, (0, lerp(-L/2-.16, L/2+.16, (i+.5)/n), .003), (.40, (L+.32)/n-.006, .022), tuple_hex('#4E5866', (1., .92, 1.06, .96)[i]), .006) for i in range(n)]; box(mb, R, (0, 0, .016), (.085, L, .018), BRASS, 1, bev=.004)
    [box(mb, R, (0, lerp(-L/2, L/2, i/8), .0175), (.30 if i in (0, 4, 8) else .18, .026, .019), COPPER if i % 4 else '#E0B85C', 0, bev=.003) for i in range(9)]
    for s_ in (-1, 1): turn(mb, [(0, .027, 1), (.058, .026, 1), (.066, .014, .8)][::-1], BRASS, (0, s_*(L/2+.080), 0), PLASTER, 20); star(mb, Vector((0, s_*(L/2+.080), .0285)), .043, '#7A4A2E')
    return mb
def p_e43_trecce(R, ys):
    """La spiga dell'ultimo raccolto di ogni casa, intrecciata e appesa al ballatoio col nastro del suo colore; quattro sono scolorite."""
    mb = MB()
    for i, x in enumerate(ys):
        old = i in E43_VUOTE; g = ('#B5A684', '#A89A78', '#BFB08E') if old else ('#DDB04E', '#CFA040', '#E6C066'); c = '#A39B8C' if old else E43_CASE[i]; ring_rod(mb, (x, -.015, .02), .050, .008, g[1], 12, 'x', THATCH)
        for j in range(3): tube(mb, [(x+.022*math.sin(k*1.05+2.094*j), -.055+.014*math.cos(k*2.1+4.19*j), -.03-.036*k) for k in range(9)], .0135, col=g[j], n=5, reg=THATCH, k=2)
        turn(mb, [(.026, -.018, .8), (.036, 0, 1), (.026, .018, .9)], c, (x, -.055, -.335), PLASTER, 10); [wheat_ear(mb, R, (x+.012*q, -.055-.006*(q % 2), -.33), (q*.13, -.03, -1), .17+.03*(3-abs(q))*.6, g[(q+3) % 3]) for q in range(-3, 4)]; [soft(mb, (x+.012*q+q*.13*l_, -.055-.03*l_, -.33-l_-.055), (.032, .032, .125), g[(q+3) % 3], 2, .16, 7, 6) for q in range(-3, 4) for l_ in (.17+.018*(3-abs(q)),)]
        with tint(mb, c): [both_sheet(mb, lambda u, v, s_=s_: Vector((x+s_*(.012+.055*v)+(u-.5)*.030, -.092-.012*math.sin(v*6+i), -.335-.25*v)), 1, 6, .003) for s_ in (-1, 1)]
    return mb
def e43_zoccolo(mb, R, w, h=1.02, col='#B98A45', gaps=()):
    """Zoccolo della sala: riquadri dipinti di verde salvia dentro telai color miele."""
    X = [0]+[q for g in sorted(gaps) for q in g]+[w]
    for x0, x1 in zip(X[::2], X[1::2]):
        if x1-x0 < .12: continue
        n = max(1, round((x1-x0)/.52)); c = (x0+x1)/2; k = (x1-x0)/n; box(mb, R, (c, -.045, h/2), (x1-x0, .05, h), '#4E6644', 0, bev=.004)
        for z, t, d in ((.07, .14, .11), (h-.03, .08, .15), (h-.13, .10, .09)): box(mb, R, (c, -.05-d/4, z), (x1-x0, d, t), col, bev=.012)
        for i in range(n+1): box(mb, R, (min(x1-.05, max(x0+.05, lerp(x0, x1, i/n))), -.075, h/2), (.10, .06, h-.10), R.choice((col, '#AC7E3E')), 2, bev=.010)
        for i in range(n): box(mb, R, (x0+k*(i+.5), -.078, .49), (k-.20, .024, .50), R.choice(('#66805A', '#5E7852', '#6E8860')), 2, bev=.012)
def p_e43_arazzo(R, f=0, w=.86, h=1.62):
    """Arazzo di lana appeso a un'asta: covone (f = 0) o ruota del mulino (f = 1) color miele su campo verde, bordo a denti e frangia. Origine all'asta, muro y = 0."""
    mb = MB(); nu, nv = 28, 46
    def c(u, v):
        x, z = (u-.5)*w, v*h; e = min(w/2-abs(x), z, h-z)
        if e < .035: return '#B98A3A'
        if e < .085: return '#E0B85C' if (int((x+9)/.043)+int(z/.043)) % 2 else '#3E5A3A'
        if e < .105: return '#8A4A2E'
        q = z-h*.50; r = math.hypot(x, q)
        if f:
            a = math.atan2(q, x) % (math.pi/4)
            if .215 < r < .262 or r < .055 or (r < .22 and min(a, math.pi/4-a)*r < .015) or (.262 <= r < .300 and abs(a-math.pi/8) > .22): return '#E0B45A' if r < .262 else '#C98A3A'
            if z < .36 and abs(z-.24+.025*math.sin(x*22)) < .017 or abs(z-.17+.025*math.sin(x*22+1)) < .013: return '#8FB4B0'
        else:
            k = abs(x)/(.045+abs(q)*.62)
            if abs(q) < .032 and abs(x) < .075: return '#A8432F'
            if -.36 < q < .25 and k < 1: return '#E0B45A' if int(x/(.05+abs(q)*.62)*9+20) % 2 else '#C08A34'
            if .25 <= q < .44 and any(((x-m*.075)/.030)**2+((q-.335+abs(m)*.022)/.070)**2 < 1 for m in (-2, -1, 0, 1, 2)): return '#F0CE78'
        return '#567448' if (int(x/.024+90)+int(z/.024)) % 2 else '#5E7E50'
    P = lambda u, v: Vector(((u-.5)*w, -.045-.016*math.sin(u*19)*(1.1-v)-.010*(1-v), -h*(1-v))); o, mb.t = getattr(mb, 't', None), None; oc = getattr(mb, 'cls', None); mb.cls = CLOTH_
    sheet(mb, P, nu, nv, PLASTER, lambda u, v: tuple(q*(.90+.14*math.sin(u*19+1.2)) for q in hx(c(u, v))), lambda u, v: (.2+.3*u, .2+.3*v), flip=False); mb.cls, mb.t = oc, o
    rod(mb, (-w/2-.09, -.045, .018), (w/2+.09, -.045, .018), .019, '#8A5A34', n=10, reg=W_PAINT[1]); [soft(mb, (s*(w/2+.10), -.045, -.010), (.055, .055, .055), '#C9973E', 2, 0, 10, 7) for s in (-1, 1)]; [rod(mb, (s*w*.40, 0, .03), (s*w*.40, -.07, .034), .010, IRONC, n=6) for s in (-1, 1)]
    [rod(mb, tuple(P((i+.5)/18, 0)), tuple(P((i+.5)/18, 0)+Vector((R.uniform(-.008, .008), 0, -.075))), .008, '#D9B060', .004, 4) for i in range(18)]; return mb
e43_base('elders_hall', p_council_table=lambda old: p_e43_consiglio, candle=e43_fermo, wainscot=lambda old: e43_zoccolo)
@enrich('elders_hall')
def _(rm, R, F):
    X, Y = 5.75, 4.255; cx, cy = 1.235, .214; [e43_muovi(rm, n, 0, None, 0) for n in ('bench', 'tossed_cloak')]
    K = [i for i, (M, a, b) in enumerate(rm.col) if abs(b[2]-.82) < 1e-6 and abs(b[0]-a[0]-.48) < 1e-6]    # l'ingombro del tavolo torna quello vero
    for i in K: M, a, b = rm.col[i]; rm.col[i] = (M, [0, 0, -9], [0, 0, -9])
    place_at(rm, p_e43_bilancia(R), cx, cy, solid=False); A = [math.radians(lerp(-47, 227, i/21)) for i in range(22)]; e43_ferma(rm, *(((1.45*math.cos(a)-.20, 1.45*math.sin(a)-.20, 0), (1.45*math.cos(a)+.20, 1.45*math.sin(a)+.20, .82)) for a in A))
    e43_muovi(rm, 'armchair', 0, -4.02, 1.42)                                                       # la poltrona accanto al fuoco, contro lo stipo dei semi: libera il passaggio
    e43_muovi(rm, 'candle_stand', 1, 5.27, 3.08)
    m = MB(); prop(m, 'toy', 'e43_casetta', e43_casetta, 0, 0, 0); place_at(rm, m, cx+.16, cy-.62, 25, .030, solid=False)
    place_at(rm, p_e43_misure(R), X-.13, .02, -90); place_at(rm, p_e43_passo(R), X-1.35, .02, 0, solid=False)
    place_at(rm, p_e43_trecce(R, [y for y in (-3.85, -2.15, -1.55, -.95, -.35, .30, .90, 1.50, 2.10, 2.70, 3.25, 3.80)]), -4.575, 0, 90, 4.03, 'WallLeft', False)
    for sx, g in ((-1, 'WallLeft'), (1, 'WallRight')):                                              # spigoli: chiudono la fessura di luce tra un muro e l'altro
        for sy in (-1, 1): m = MB(); e43_pietra(m, (0, 0, 1.95), (.10, .10, 3.9), '#A08A60'); place_at(rm, m, sx*(X+.02), sy*(Y+.02), 0, 0, g, False)
    for l in rm.lights[2:]:
        if l['pos'][1] > 1.7: l['energy'] *= .72
    rm.lights[1]['energy'] *= .55; rm.lights[1]['range'] *= .85; rm.lights[3]['energy'] *= .8                    # il fuoco resta il centro di luce; lontano la sala scende in penombra
    [place_at(rm, p_e43_arazzo(R, i), X-.02, y, -90, 2.92, 'WallRight', False) for i, y in enumerate((.80, -.80))]
# ---------- archivio sotto il mastio: chi tiene in ordine il cielo e i raccolti
def e43_volta(a, v, k=.985):
    """Punto sull'interno della cupola gia' allargata: a in gradi, v da 0 (cornice) a 1 (colmo)."""
    r = 3.75/math.cos(math.radians((a+22.5) % 45-22.5)); q = v*math.pi/2; return Vector((r*k*math.cos(q)*math.cos(math.radians(a)), r*k*math.cos(q)*math.sin(math.radians(a)), 2.695+1.925*k*math.sin(q)))
def p_e43_costellazioni(R, figs):
    """Le figure del cielo contadino dipinte e dorate sulla cupola: ogni figura = (gradi, punti (dg, quota), lati)."""
    mb = MB(); c0 = Vector((0, 0, 2.6))
    for a, P, L in figs:
        Q = [e43_volta(a-da, v) for da, v in P]
        for i, j in L:
            (da, va), (db, vb) = P[i], P[j]; K = [e43_volta(a-lerp(da, db, t), lerp(va, vb, t), .984) for t in (.10, .5, .90)]; tube(mb, K, .010, col='#D8A840', n=4, reg=PLASTER, k=3)
        for i, q in enumerate(Q): n = (c0-q).normalized(); star(mb, q+n*.012, (.105, .080, .090)[i % 3], '#F2D27A', n)
    return mb
E43_CIELO = dict(covone=(((0, .37), (-13, .60), (-6.5, .66), (0, .68), (6.5, .66), (13, .60), (-6, .20), (6, .20)), ((0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7))), falce=(((-9, .16), (-3, .30), (4, .46), (-3, .57), (-12, .58), (-19, .50)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5))), aratro=(((-15, .36), (-7, .33), (2, .32), (9, .36), (14, .46), (18, .56), (2, .19), (-8, .22)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 1))),
    ruota=(((0, .40), (0, .56), (12, .48), (10, .31), (0, .24), (-10, .31), (-12, .48)), ((0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1))), secchio=(((-8, .42), (8, .42), (6, .22), (-6, .22), (0, .60)), ((0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (4, 1))), casa=(((-9, .20), (9, .20), (9, .38), (0, .55), (-9, .38)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (2, 4))))
def p_e43_sfera(R, zc=-1.62):
    """La sfera del raccolto: gli anelli del cielo attorno a un sole di vetro, e fuori l'anello delle stagioni con i lavori dei campi. Origine alla carrucola."""
    mb = MB(); g = BRASS; dk = '#A9793C'; r = .72
    turn(mb, [(0, -.10, .8), (.05, -.09, .9), (.06, -.02, 1), (.03, 0, 1)], dk, reg=PLASTER, n=14); e43_catena(mb, [(0, 0, -.08), (0, 0, zc+r+.17)], .036, .008, dk); ring_rod(mb, (0, 0, zc+r+.105), .050, .011, g, 14, 'y'); turn(mb, [(0, r-.02, .8), (.040, r-.01, .9), (.050, r+.02, 1), (.020, r+.055, 1), (0, r+.06, 1)], g, (0, 0, zc), PLASTER, 14)
    with put(mb, 0, 0, zc, 28, 90): e43_fascia(mb, r-.045, r, .014, g, 56)
    with put(mb, 0, 0, zc, 28):                                                                    # asse del mondo, colurí, equatore, tropici, eclittica
        with put(mb, 0, 0, 0, 0, 0, 38):
            rod(mb, (0, 0, -r-.03), (0, 0, -.13), .010, dk, n=8); rod(mb, (0, 0, .13), (0, 0, r+.03), .010, dk, n=8); [soft(mb, (0, 0, s*(r+.03)-.024), (.048, .048, .048), g, 2, 0, 10, 7) for s in (-1, 1)]
            for a in (0, 90):
                with put(mb, 0, 0, 0, a, 90): e43_fascia(mb, r-.105, r-.080, .008, dk, 48)
            with put(mb, 0, 0, 0): turn(mb, [(r-.085, -.020, .75), (r-.068, -.020, .9), (r-.068, .020, 1), (r-.085, .020, .95), (r-.085, -.020, .75)], g, reg=PLASTER, n=48)
            for s in (-1, 1): e43_fascia(mb, .560, .580, .007, dk, 40, s*.262); e43_fascia(mb, .235, .255, .007, dk, 28, s*.585)
            with put(mb, 0, 0, 0, 0, 23.4):
                turn(mb, [(r-.125, -.042, .75), (r-.112, -.042, .9), (r-.112, .042, 1), (r-.125, .042, .95), (r-.125, -.042, .75)], '#34487A', reg=PLASTER, n=48); [turn(mb, [(r-.127, z-.006, .8), (r-.106, z-.006, .9), (r-.106, z+.006, 1), (r-.127, z+.006, .9)], '#D8A840', reg=PLASTER, n=48) for z in (-.042, .042)]
                for i in range(12): a = 6.2832*i/12; n = Vector((math.cos(a), math.sin(a), 0)); star(mb, n*(r-.108), .030, '#F2D27A', n); star(mb, n*(r-.129), .030, '#F2D27A', -n)
            for i, (rr, c, s) in enumerate(((.27, '#C9D2D6', .052), (.40, '#C4602E', .062))): a = 1.1+2.4*i; ring_rod(mb, (0, 0, 0), rr, .005, dk, 40); soft(mb, (rr*math.cos(a), rr*math.sin(a), -s/2), (s, s, s), c, 2, 0, 14, 9)
    r0, r1 = r+.015, r+.165                                                                        # anello delle stagioni: verde, oro, ruggine, azzurro
    for i, c in enumerate(('#6E9A4A', '#E0B24A', '#B4552E', '#7FA6C4')):
        with tint(mb, c): [sheet(mb, lambda u, v: (lambda t: Vector((lerp(r0, r1, v)*math.cos(t), lerp(r0, r1, v)*math.sin(t), zc+(.011 if s > 0 else -.011))))(math.radians(90*i+45-90*u)), 14, 1, W_PAINT[1], 1., lambda u, v: (tri_wave(u*1.2), .2+.5*v), flip=s < 0) for s in (-1, 1)]
        a = math.radians(90*i); x, y = (r0+r1)/2*math.cos(a), (r0+r1)/2*math.sin(a); b = math.radians(90*i+45); box(mb, R, ((r0+r1)/2*math.cos(b), (r0+r1)/2*math.sin(b), zc), (r1-r0, .022, .034), g, 0, Matrix.Rotation(b, 4, 'Z'), .004)
        if i == 0: [soft(mb, (x+q*.028, y, zc+.045+.018*(q == 0)), (.050, .022, .070), '#5E8A3C', 2, 0, 9, 6) for q in (-1, 0, 1)]; rod(mb, (x, y, zc), (x, y, zc+.07), .006, '#5E8A3C', n=6)
        elif i == 1: tiny_sheaf(mb, R, x, y, zc+.150)
        elif i == 2: soft(mb, (x, y, zc+.010), (.080, .080, .074), '#C8481E', 2.1, .02, 14, 9); rod(mb, (x, y, zc+.075), (x+.010, y, zc+.105), .005, '#5E3A24', n=5); soft(mb, (x+.028, y, zc+.088), (.040, .020, .012), '#7E9A4A', 2, 0, 8, 5)
        else: [rod(mb, (x-.045*math.cos(t), y, zc+.062-.045*math.sin(t)), (x+.045*math.cos(t), y, zc+.062+.045*math.sin(t)), .006, '#EEF2F2', n=5) for t in (0, 1.047, 2.094)]
    for rr in (r0, r1): e43_fascia(mb, rr-.009, rr+.009, .017, g, 56, zc)
    [rod(mb, (r*math.cos(a), r*math.sin(a), zc-.018), ((r0+.02)*math.cos(a), (r0+.02)*math.sin(a), zc-.018), .010, g, n=6) for a in (math.radians(q) for q in (28, 118, 208, 298))]; return mb
def p_e43_sole(R):
    """Il sole della sfera: globo di vetro ambrato che chiude la fiamma, in una gabbietta d'ottone. Origine al centro."""
    mb = MB()
    with glow(mb, '#FFFFFF'):
        mb.t = None; Z = ((-.095, .020, '#B9520F'), (-.075, .062, '#EE8420'), (-.035, .092, '#FFC65A'), (.010, .098, '#FFE9A6'), (.055, .080, '#FFC65A'), (.085, .045, '#EE8420'), (.098, .016, '#B9520F')); n = 18
        mb.add([(q*math.cos(6.2832*i/n), q*math.sin(6.2832*i/n), z) for z, q, _ in Z for i in range(n)], [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(len(Z)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*len(Z)), [hx(c) for _, _, c in Z for _ in range(n)])
    [tube(mb, [(q*math.cos(a), q*math.sin(a), z) for q, z in ((.02, -.115), (.085, -.075), (.108, .008), (.085, .080), (.02, .115))], .0045, col=BRASS, n=5, reg=PLASTER, k=2) for a in (6.2832*i/6 for i in range(6))]; [turn(mb, [(0, s*.135, .9), (.018, s*.125, 1), (.028, s*.108, 1), (0, s*.100, .8)][::s], BRASS, reg=PLASTER, n=12) for s in (-1, 1)]; return mb
def p_e43_fune(R, a=292.5):
    """La fune che cala la sfera per riempire il lume: corre lungo il costolone e si lega alla galloccia accanto alla breccia. Coordinate della stanza, y spostata di .1."""
    mb = MB(); s = Vector((0, -.1, 0)); d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); P = [d*.05+Vector((0, 0, 4.50))]+[e43_volta(a, v, .955) for v in (.93, .8, .65, .5, .35, .22)]+[d*3.70+Vector((0, 0, 2.75)), d*3.695+Vector((0, 0, 1.44))]
    tube(mb, [p+s for p in P], .011, col='#C9A468', n=6, reg=PLASTER, k=3); c = d*3.72+s+Vector((0, 0, 1.40)); t = Vector((-d.y, d.x, 0)); seg(mb, R, tuple(c-t*.085-d*.045), tuple(c+t*.085-d*.045), (.030, .030), '#7A4A2E', .008); seg(mb, R, tuple(c-d*.05), tuple(c+d*.14), (.045, .06), '#7A4A2E', .008)
    tube(mb, [c-d*.075+t*(.055*math.sin(q*1.571))+Vector((0, 0, .028*math.sin(q*3.1416)+.004*q)) for q in (i*.25 for i in range(17))], .010, col='#C9A468', n=5, reg=PLASTER, k=2); [tube(mb, [c-d*.085+t*(.045*math.cos(q+j))+Vector((0, 0, -.16-.13*math.sin(q+j)*(1 if math.sin(q+j) > 0 else 1)-.012*j)) for q in (i*.785 for i in range(9))], .010, col='#C9A468', n=5, reg=PLASTER, k=2) for j in range(3)]; return mb
@contextmanager
def e43_vetro(mb):
    """Superficie liscia come vetro bagnato."""
    o = getattr(mb, 'cls', None); mb.cls = (0., .04)
    try: yield
    finally: mb.cls = o
def p_e43_lume_acqua(R):
    """Lume da lettura: la fiamma sta chiusa nel vetro, una boccia d'acqua ne raccoglie la luce sulla pagina."""
    mb = MB(); g = BRASS; turn(mb, [(0, 0, .6), (.060, 0, .7), (.064, .012, 1), (.030, .024, .9), (.011, .05, .9), (.010, .40, 1), (.016, .41, 1), (0, .43, 1)], g, reg=PLASTER, n=18); tube(mb, [(0, 0, .19), (.05, 0, .165), (.085, 0, .20)], .007, col=g, n=6, reg=PLASTER); tube(mb, [(0, 0, .39), (-.05, .0, .42), (-.17, 0, .40), (-.185, 0, .345)], .007, col=g, n=6, reg=PLASTER)
    turn(mb, [(0, .195, .8), (.036, .20, .9), (.040, .225, 1), (0, .228, .8)], g, (.085, 0, 0), PLASTER, 14); turn(mb, [(.022, .335, .8), (.030, .345, 1), (.012, .372, 1), (0, .375, .9)], g, (.085, 0, 0), PLASTER, 12)
    with glow(mb, '#FFFFFF'):
        mb.t = None
        for (cx, z0), Z in (((.085, 0), ((.228, .024, '#C8600E'), (.250, .034, '#FFC65A'), (.285, .036, '#FFE9A6'), (.315, .028, '#FFBE4A'), (.338, .020, '#B9520F'))),):
            n = 18; mb.add([(cx+q*math.cos(6.2832*i/n), q*math.sin(6.2832*i/n), z) for z, q, _ in Z for i in range(n)], [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(len(Z)-1) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*len(Z)), [tuple(v*(1.0 if cx > 0 else lerp(.72, 1.05, max(0, math.cos(6.2832*i/n)))) for v in hx(c)) for _, _, c in Z for i in range(n)])
    with e43_vetro(mb): turn(mb, [(.004, .165, 1.25), (.034, .172, 1.15), (.058, .190, .80), (.078, .222, .66), (.082, .258, .74), (.067, .290, .98), (.038, .315, 1.15), (.020, .330, 1.)], '#B9AE8C', (-.185, 0, 0), PLASTER, 24, sm=1)
    with glow(mb, '#F6E2A8'):                                                                       # l'acqua e' chiara: si vede il buio dietro, la fiamma capovolta in basso e un filo di luce sul bordo
        for a in range(4): t = math.radians(90*a+20); q = Vector((math.cos(t), math.sin(t), 0)); s = Vector((-q.y, q.x, 0)); o = Vector((-.185, 0, 0)); tube(mb, [o+q*.0665*math.cos(u)+s*(-.048)+Vector((0, 0, .245+.066*math.sin(u))) for u in (-.5, -.1, .3, .7)], .0022, .0010, '#F6E2A8', 4, PLASTER, 2); soft(mb, tuple(o+q*.066+Vector((0, 0, .198))), (.020, .020, .026), '#F6C060', 2, 0, 8, 6)
    turn(mb, [(.020, .326, .8), (.026, .332, 1), (.022, .352, 1), (0, .356, .9)], g, (-.185, 0, 0), PLASTER, 12); return mb
def p_e43_cunicolo(R):
    """Oltre la breccia: tre gradini rotti che salgono, massi, e in fondo il chiarore freddo che scende dal sotterraneo. Origine sulla parete, y positiva verso fuori."""
    mb = MB(); C_ = ('#8E9CB2', '#7E8CA2', '#9CA8BC')
    with put(mb, -.76, 1.07, 0): block_wall(mb, R, 1.52, 2.14, ('#76849A', '#6A788E', '#8290A6'), (), .36, .24, .04, back='#3A424E')
    for k, (y, z) in enumerate(((.38, .17), (.62, .35), (.86, .53))): [e43_pietra(mb, (x, y+.14, z/2), (w, .34, z), C_[(k+j) % 3], .024) for j, (x, w) in enumerate(((-.40+.06*k, .62-.05*k), (.22+.03*k, .60-.07*k)))]
    for x, y, z, a, b, h in ((-.60, .30, 0, .34, .30, .30), (.62, .34, 0, .36, .34, .42), (-.62, .66, .15, .32, .34, .56), (.66, .74, .30, .30, .32, .46), (.40, .16, 0, .19, .17, .13), (-.30, .20, 0, .13, .15, .09), (-.58, .92, .55, .34, .26, .50)): soft(mb, (x, y, z), (a, b, h), R.choice(C_), 3.6, .22, 11, 8, S_PAINT[0])
    return mb
def e43_carta_cielo(m, R):
    """La carta del cielo di questa stagione, dipinta per meta': il blu si ferma a un dito dal covone."""
    a, b = .56, .40; f = lambda u, v: Vector((a*(u-.5), b*(v-.5), .004+.020*abs(2*u-1)**9))
    with tint(m, '#EBDDB6'): sheet(m, f, 16, 5, PLASTER, 1., lambda u, v: (.1+.5*u, .1+.4*v)); sheet(m, lambda u, v: f(u, v)-Vector((0, 0, .003)), 16, 5, PLASTER, .7, lambda u, v: (.1+.5*u, .1+.4*v), flip=True)
    n = 40; r = .165; P = [(r*math.cos(6.2832*i/n), r*math.sin(6.2832*i/n)) for i in range(n)]; z = .0055
    with tint(m, '#34508A'): m.add([(x, y, z) for x, y in P if x < .042]+[(.045, y, z) for y in (-.158, -.10, -.03, .05, .11, .158)], [tuple(range(len([1 for x, _ in P if x < .042])))], [uv(PLASTER, .3+x, .3+y) for x, y in P if x < .042]+[uv(PLASTER, .3, .3)]*6, [1.]*(len([1 for x, _ in P if x < .042])+6), smooth=False)
    tube(m, [(x, y, z) for x, y in P+P[:1]], .0022, col='#A9793C', n=4, reg=PLASTER, k=1); S = [(-.09, .07), (-.05, .10), (-.12, -.01), (-.03, .02), (-.07, -.07), (.00, -.11), (.02, .09), (.085, .03), (.11, -.05), (.07, -.09), (.10, .08)]
    [star(m, Vector((x, y, z+.0018)), .013, '#F2D27A' if x < .04 else '#8A6A3A') for x, y in S]; [rod(m, (*S[i], z+.0008), (*S[j], z+.0008), .0012, '#E8C25E' if S[j][0] < .04 else '#8A6A3A', n=4) for i, j in ((0, 1), (0, 2), (2, 4), (3, 0), (4, 5), (7, 8), (8, 9), (7, 10))]
    [soft(m, (sx*.235, sy*.150, .006), (.040, .034, .020), q, 2, .12, 9, 6) for (sx, sy), q in zip(((-1, -1), (-1, 1), (1, -1), (1, 1)), ('#8A8478', '#A89C88', '#77746E', '#9A8E7A'))]
def e43_quadrante(m, R):
    """Quadrante di legno d'arancio: si mira la stella lungo il bordo e il filo a piombo dice quanto e' alta."""
    r = .20; n = 14; A = [math.pi/2*i/n for i in range(n+1)]; P = [(0, 0)]+[(r*math.cos(a), r*math.sin(a)) for a in A]; k = len(P)
    with tint(m, '#C99A5E'): m.add([(x, y, z) for z in (.004, .016) for x, y in P], [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], [uv(W_PAINT[1], .3+x, .3+y) for x, y in P]*2, [.8]*k+[1.]*k, smooth=False)
    tube(m, [(r*.93*math.cos(a), r*.93*math.sin(a), .0165) for a in A], .003, col=BRASS, n=5, reg=PLASTER, k=1); [rod(m, (r*.80*math.cos(a), r*.80*math.sin(a), .0165), (r*(.93 if i % 3 else .72)*math.cos(a), r*(.93 if i % 3 else .72)*math.sin(a), .0165), .0014, '#5E3A24', n=4) for i, a in enumerate(math.pi/2*j/12 for j in range(13))]
    [box(m, R, (x, .008, .022), (.014, .012, .020), BRASS, bev=.002) for x in (.03, .18)]; tube(m, [(.006, .006, .019), (.09, .10, .0185), (.150, .185, .010)], .0016, col='#A8453A', n=4, reg=PLASTER, k=3); soft(m, (.155, .192, 0), (.022, .022, .020), '#77757C', 2, 0, 9, 6); star(m, Vector((.052, .052, .0168)), .026, BRASS)
def e43_registro(m, R):
    """Registro del raccolto aperto: una spiga schiacciata per anno e quadretti dipinti, tanti quanti i sacchi."""
    box(m, R, (0, 0, .006), (.37, .25, .011), '#3F6E4A', 0, bev=.003)
    for s in (-1, 1):
        f = lambda u, v, s=s: Vector((s*.172*u, .235*(v-.5), .013+.020*math.sin(min(1, u*1.25)*math.pi)**.8*(1-.35*u)))
        with tint(m, '#EFE2C0'): sheet(m, f, 9, 2, PLASTER, lambda u, v: lerp(.72, 1., min(1, u*4)), lambda u, v: (.1+.3*u, .1+.4*v), flip=s < 0)
        z = lambda x: f(abs(x)/.172, .5).z+.0012
        if s < 0: wheat_ear(m, R, (-.115, -.085, z(.115)+.002), (.10, 1, .02), .075); [leaf_to(m, R, Vector((-.112, -.05, z(.112)+.002)), Vector((-.112+q*.035, -.012, z(.1)+.005)), ('#A89A54',)) for q in (-1, 1)]
        else: [mb_quad(m, [(x-.007, y-.007, z(x-.007)), (x+.007, y-.007, z(x+.007)), (x+.007, y+.007, z(x+.007)), (x-.007, y+.007, z(x-.007))], c) for j, (c, n) in enumerate((('#C9973E', 6), ('#A8432F', 4), ('#4E6A8A', 5), ('#6E8450', 3))) for i in range(n) for x, y in ((.045+.019*i, .075-.046*j),)]
    tube(m, [(.004, .115, .020), (.012, .0, .018), (.006, -.13, .014), (.020, -.165, .003)], .003, col='#A8432F', n=5, reg=PLASTER)
E43_ANNATE = (.62, .80, .48, .30, .58, .72, .90, .66)
def e43_provetta(mb, x, y, z, q, c, ribbon, h=.46):
    """Un tubo di vetro col grano di un anno: il livello dice quanto ne venne, il colore com'era."""
    o = getattr(mb, 'cls', None); turn(mb, [(0, .006, .6), (.020, .010, .8), (.0235, .026, 1), (.0235, .026+(h-.04)*q, 1), (.012, .034+(h-.04)*q, 1.05), (0, .036+(h-.04)*q, 1.05)], c, (x, y, z), PLASTER, 12); mb.cls = GLAZE
    turn(mb, [(.0235, .028+(h-.04)*q, .7), (.024, h-.02, .95), (.020, h, 1.05)], '#B9CCC8', (x, y, z), PLASTER, 12); mb.cls = o; turn(mb, [(.0215, h-.006, .8), (.022, h+.016, 1), (0, h+.020, 1)], '#C9A06A', (x, y, z), PLASTER, 12); turn(mb, [(.0245, h-.052, .8), (.0265, h-.045, 1), (.0245, h-.038, .9)], ribbon, (x, y, z), PLASTER, 12)
def p_e43_annate(R, w=.80):
    """Le annate: un tubo di grano per ogni raccolto, in fila; sotto, i fasci di bastoncini intaccati dei sacchi contati. Un posto e' vuoto: il tubo e' sul ripiano."""
    mb = MB(); c = '#7A5034'; [box(mb, R, (-w/2+w*(i+.5)/4, -.016, .47), (w/4-.004, .030, .94), ('#8A5E3C', '#94683F')[i % 2], 2, bev=.005) for i in range(4)]; [box(mb, R, (s*(w/2), -.065, .47), (.040, .13, 1.0), c, 2, bev=.010) for s in (-1, 1)]; [box(mb, R, (0, -.075, z), (w, .15, .034), c, 0, bev=.008) for z in (.02, .335)]; box(mb, R, (0, -.070, .955), (w+.10, .17, .045), c, 0, bev=.014)
    box(mb, R, (0, -.105, .70), (w-.04, .022, .030), '#C99A5E', 0, bev=.005); star(mb, Vector((0, -.158, .955)), .030, BRASS, (0, -1, 0)); C_ = ('#D8AE52', '#E2BC58', '#B98A46', '#8E7046', '#C99A4A', '#DDB454', '#EBCB74', '#D2A248'); N_ = ('#A8432F', '#4E6A8A', '#7E8A4A', '#8E8A80', '#C9973E', '#4F7F78', '#B8673A', '#5E7F96')
    [e43_provetta(mb, -w/2+.075+.093*i*w/.92*1.06, -.070, .352, E43_ANNATE[i], C_[i], N_[i]) for i in range(8) if i != 6]
    prop(mb, 'keepsake', 'e43_annata', lambda m, Q: e43_provetta(m, 0, 0, 0, .90, '#EBCB74', '#B8673A', .26), .315, -.105, .037, 0)
    for j, x in enumerate((-.30, -.145, .01, .165)):
        for i in range(7): a = 6.2832*i/6; q = 0 if i == 6 else .024; h = .20+.02*((i*3+j) % 3); X, Y = x+q*math.cos(a), -.080+q*math.sin(a); box(mb, R, (X, Y, .037+h/2), (.017, .013, h), R.choice(('#D2B078', '#C09A62', '#DEC08C')), 2, bev=.002); i > 2 and [box(mb, R, (X, Y-.0075, .037+h-.022-.017*k), (.018, .004, .005), '#5E3A24', 0, bev=.0008) for k in range(3+(i+j) % 4)]
        turn(mb, [(.036, .10, .8), (.040, .108, 1), (.036, .116, .9)], N_[(j*2+1) % 8], (x, -.080, .037), PLASTER, 12)
    return mb
def p_e43_carte(R, w=.90, d=.54, h=.90):
    """Mobile delle carte del cielo: sei cassetti bassi e larghi, blu notte; sul piano la carta che si sta dipingendo."""
    mb = MB(); c = '#7A5034'; box(mb, R, (0, -d/2, h/2), (w-.04, d-.04, h-.06), '#4A3020', 2, bev=.006); box(mb, R, (0, -d/2-.01, h-.022), (w+.07, d+.06, .044), '#94683F', 0, bev=.014); box(mb, R, (0, -d/2, .05), (w+.03, d+.02, .10), c, 0, bev=.014); [box(mb, R, (s*(w/2-.015), -d+.01, h/2), (.050, .050, h-.10), c, 2, bev=.010) for s in (-1, 1)]
    for j in range(6):
        z = .165+.122*j; o_ = .10 if j == 3 else 0; box(mb, R, (0, -d-.006-o_, z), (w-.10, .030, .110), ('#34487A', '#3A5088')[j % 2], 0, bev=.007); [ring_rod(mb, (s*.22, -d-.034-o_, z-.012), .020, .0045, BRASS, 12, 'y') for s in (-1, 1)]; [soft(mb, (s*.22, -d-.026-o_, z+.004), (.016, .020, .016), BRASS, 2, 0, 8, 5) for s in (-1, 1)]; star(mb, Vector((0, -d-.0225-o_, z)), .026+.004*(j % 2), '#D8A840', (0, -1, 0))
        if o_: box(mb, R, (0, -d+.02-o_/2, z-.03), (w-.14, o_+.03, .010), '#8A6040', 0, bev=.002); [box(mb, R, (s*(w/2-.065), -d+.02-o_/2, z), (.014, o_+.03, .085), '#8A6040', 1, bev=.002) for s in (-1, 1)]; [scroll(mb, R, (0, -d+.012-.030*k, z+.018), .62, .017, 'x') for k in (0, 1, 2)]
    prop(mb, 'chart', 'e43_cielo', e43_carta_cielo, -.12, -.29, h, 3); prop(mb, 'instrument', 'e43_quadrante', e43_quadrante, .185, -.50, h, 8); prop(mb, 'quill', 'e43_penna', lambda m, Q: quill(m, Q, 0, 0, 0), .30, -.10, h, 0)
    for k, (x, c_) in enumerate(((.385, '#34508A'), (.385, '#D8A840'), (.385, '#8E3E34'))): y = -.11-.075*k; turn(mb, [(0, 0, .7), (.024, 0, .8), (.030, .018, 1), (.028, .020, .95), (0, .012, .9)], '#E6DCC4', (x, y, h), PLASTER, 14); soft(mb, (x, y, h+.009), (.046, .046, .010), c_, 2, 0, 12, 5)
    rod(mb, (.10, -.075, h+.006), (.245, -.060, h+.006), .0045, '#A8764A', .0035, 7); soft(mb, (.082, -.077, h+.001), (.036, .012, .011), '#34508A', 2, 0, 8, 5); return mb
e43_base('keep_archive', candle=e43_fermo, cup=e43_fermo)
def e43_terra(foro=False):
    """Terra scura dietro il muro: chiude le fessure tra conci e nicchie. Con foro lascia libero il cunicolo della breccia."""
    mb = MB(); h = 2.72; F_ = lambda y, *q: quad(mb, [(x, y, z) for x, z in q], PLASTER, .8)
    with tint(mb, '#3E322A'):
        if not foro: F_(.47, (-1.75, 0), (1.75, 0), (1.75, h), (-1.75, h)); return mb
        z_ = lambda x: 1.40+.60*math.sqrt(max(0, 1-(x/.70)**2)); K = [-.70+.14*i for i in range(11)]; F_(.12, (-1.55, 0), (-.70, 0), (-.70, h), (-1.55, h)); F_(.12, (.70, 0), (1.55, 0), (1.55, h), (.70, h)); [F_(.12, (a, z_(a)), (b, z_(b)), (b, h), (a, h)) for a, b in zip(K, K[1:])]
    return mb
@enrich('keep_archive')
def _(rm, R, F):
    e43_muovi(rm, 'trunk', 0, None, 0); C_ = E43_CIELO; at = lambda p, deg, inset, side, z=0., g='Base', solid=True: (lambda t, q: place_at(rm, p, q*math.cos(t)+side*math.sin(t), q*math.sin(t)-side*math.cos(t), deg-90, z, g, solid))(math.radians(deg), 3.75-inset)
    fig = lambda *q: [(a, *C_[n]) for a, n in q]
    for g, m in (('WallBack', p_e43_costellazioni(R, fig((90, 'covone'), (45, 'falce'), (135, 'aratro'), (12, 'secchio'), (168, 'ruota')))), ('Ceiling', p_e43_costellazioni(R, fig((225, 'casa'), (315, 'ruota'), (270, 'falce'))))): m.v = [v-Vector((0, .1, 0)) for v in m.v]; place_at(rm, m, 0, .1, 0, 0, g, False)
    place_at(rm, p_e43_sfera(R), 0, .20, 0, 4.50, 'Ceiling', False); m = p_e43_sole(R); m.hung = True; place_at(rm, m, 0, .20, 0, 2.88, 'Ceiling', False); place_at(rm, p_e43_fune(R), 0, .1, 0, 0, 'Ceiling', False)
    rm.put(p_e43_lume_acqua(R), .37*math.cos(2.2), .15+.37*math.sin(2.2), -54, .866, solid=False); m = MB(); prop(m, 'book', 'e43_registro', e43_registro, 0, 0, 0); rm.put(m, .98*math.cos(.9), .15+.98*math.sin(.9), -38, .462, solid=False); m = MB(); prop(m, 'cushion', 'e43_archivio', lambda m, Q: soft(m, (0, 0, 0), (.36, .34, .11), '#C9973E', 4.5, .04, 20, 9), 0, 0, 0); rm.put(m, .98*math.cos(2.35), .15+.98*math.sin(2.35), 20, .455, solid=False)
    at(p_e43_cunicolo(R), 270, 0, 0, 0, 'WallFront', False); at(p_e43_carte(R), 225, .10, -1.02); at(p_e43_annate(R), 315, .06, 1.01, .92, 'WallFront', False)
    [at(e43_terra(d == 270), d, 0, 0, 0, 'WallBack' if d <= 180 else 'WallFront', False) for d in range(0, 360, 45)]
    m = p_bucket(R, .15, .27, '#CDB48A'); at(m, 315, .24, 1.22)
    m = MB(); [prop(m, 'book', f'e43_{k}', lambda q, Q, c=c, s=s: book(q, Q, 0, 0, 0, c, s), .02*k, .01*k, z, a) for k, (c, s, z, a) in enumerate((('#34507E', (.25, .19, .050), 0, 6), ('#8E3E34', (.22, .16, .040), .052, -14)))]; place_at(rm, m, 2.80, 1.86, 34, 1.528, solid=False)
    rm.lights[3].update(pos=[0, 2.88/1.1, -.15], energy=.90, flicker=True); warm_at(rm, .12, -4.42, 1.78, '#7FA8D8', 1.0, 2.6); [warm_at(rm, 3.12*math.cos(a), 3.12*math.sin(a), 1.80, '#FFB45E', .95, 3.6) for a in (math.radians(45), math.radians(135))]
    rm.cool = True                                                                                  # tiene il chiarore freddo del cunicolo; il sole della sfera e' piu' debole dei lumi, cosi' resta fuori dalle quattro luci con ombra e gli anelli non rigano la cupola
