# Quarta revisione delle stanze, gruppo K (eseguito da hollow_plains_interiors.py).
# Granaio su pali (stanza nuova), casa a corte dei limonai, casa onda dei liutai, cima della torre di chi legge il tempo.
# ---------- aiuti
def k48_wall(rm, g, piece, T, z=0., out=0., solid=True):
    """Come on_wall, ma T e z sono misure finali della stanza allargata."""
    X, Y = rm.info['size'][0]/2, rm.info['size'][1]/2; k, kv = SPACE.get(rm.name, (1, 1)); x, y, rz, _ = wall_frames(-X*k, X*k, -Y*k, Y*k)[g]; a = math.radians(rz); k48_at(rm, piece, x+math.cos(a)*T+math.sin(a)*out, y+math.sin(a)*T-math.cos(a)*out, rz, z, g if z > .3 else 'Base', solid)
def k48_at(rm, piece, X, Y, rz=0, z=0., g='Base', solid=True):
    """Posa con le misure finali: compensa quello che grow() aggiunge ai pezzi alti."""
    k, kv = SPACE.get(rm.name, (1, 1)); H = [q/2 for q in rm.info['size'][:2]]; inv = lambda u, h: math.copysign(h-(k*h-abs(u)) if k*h-abs(u) < WALL_BAND else abs(u)*(h-WALL_BAND)/(k*h-WALL_BAND), u)
    lift = g == 'Ceiling' or getattr(piece, 'hung', False) or z/kv > (2.0 if g.startswith('Wall') else .3); rm.put(piece, inv(X, H[0]), inv(Y, H[1]), rz, z/kv if lift else z, g, solid)
def k48_drop(rm, nome, n=0):
    """Toglie il pezzo n con quel nome: vertici, facce, ingombro, fuochi e oggetti sciolti."""
    p = [q for q in rm.pieces if q['nome'] == nome][n]; m = rm.g[p['g']]; a, b = p['a'], p['b']; d = [b[j]-a[j] for j in range(4)]
    keep = [i for i, f in enumerate(m.f) if not a[0] <= f[0] < b[0]]; m.f = [[j-d[0] if j >= b[0] else j for j in m.f[i]] for i in keep]; m.uv, m.m, m.sm = ([q[i] for i in keep] for q in (m.uv, m.m, m.sm)); m.s = getattr(m, 's', []); m.s += [(0., .8)]*(len(m.v)-len(m.s))
    for q in (m.v, m.c, m.s): del q[a[0]:b[0]]
    del rm.col[a[1]:b[1]]; rm.loose = {i-d[1] if i >= b[1] else i for i in getattr(rm, 'loose', set()) if not a[1] <= i < b[1]}
    for key, j in (('fires', 2), ('props', 3)):
        if d[j]: Q = getattr(m, key); del Q[a[j]:b[j]]
    rm.pieces.remove(p)
    for q in rm.pieces:
        for e in (q['a'], q['b']):
            for j in range(4):
                if (j == 1 or q['g'] == p['g']) and e[j] >= b[j]: e[j] -= d[j]
def k48_keep_takes(rm):
    """Restano da raccogliere solo gli oggetti messi apposta (chiave k48): candele e monete di prima diventano ferme."""
    still = []
    for g in GROUPS:
        m = rm.g[g]; Q = getattr(m, 'props', []); bad = [i for i, (n, M) in enumerate(Q) if KINDS[LIB[n]['kind']][0] == 'take' and 'k48' not in n]; still += [(LIB[Q[i][0]]['mb'], Q[i][1].copy()) for i in bad]
        for q in getattr(rm, 'pieces', []):
            if q['g'] == g: q['a'][3], q['b'][3] = (e-sum(i < e for i in bad) for e in (q['a'][3], q['b'][3]))
        if bad: m.props = [q for i, q in enumerate(Q) if i not in bad]
    for mb, M in still: t = M.translation; rm.put(mb, t.x, t.y, math.degrees(M.to_euler().z), t.z, 'Base', False)
def k48_loft(mb, S, col, reg=None, caps=True, sh=None):
    """Solido teso su sezioni chiuse con lo stesso numero di punti."""
    n, k = len(S[0]), len(S); V = [p for s in S for p in s]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(k-1) for j in range(n)]+([tuple(range(n))[::-1], tuple(range((k-1)*n, k*n))] if caps else [])
    with tint(mb, col): mb.add(V, F, [uv(reg or W_PAINT[1], tri_wave(.1+1.6*i/k), .1+.8*abs(2*j/n-1)) for i in range(k) for j in range(n)], [sh(i, j) if sh else 1. for i in range(k) for j in range(n)])
def k48_ribbon(mb, P, w, col, ax=(0, 0, 1), q=.003):
    """Nastro a due facce lungo i punti P, largo w nella direzione ax."""
    P = [Vector(p) for p in P]; A = Vector(ax)*w/2; n = len(P)-1; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, col): both_sheet(mb, lambda u, v: (lambda i, f: P[i].lerp(P[min(n, i+1)], f)+A*(2*v-1))(min(n, int(u*n+1e-6)), u*n-min(n, int(u*n+1e-6))), n, 1, q)
    mb.cls = o
def k48_theme(room, tops, floor): THEMES['k48_'+room] = (tops.split(), floor.split()); THEME_OF[room] = 'k48_'+room
# ---------- granaio su pali: chi veglia il raccolto dorme qui, e i topi restano di sotto
K48_GRAIN = ('#E2B24A', '#D8A23A', '#EBC468', '#CC9432')
def k48_grain(mb, R, x, y, z, r, h, k=70, spill=1.25, e=1.5):
    """Mucchio di chicchi: cono morbido e chicchi rotolati attorno."""
    sd = R.uniform(0, 30); f = lambda u, v: (lambda a, q: Vector((x+q*r*math.cos(a)*(1+.10*n3((math.cos(a), math.sin(a), sd), 1.2)), y+q*r*math.sin(a)*(1+.10*n3((math.cos(a), math.sin(a), sd), 1.2)), z+h*(1-q**e)+.018*n3((q*math.cos(a)*4, q*math.sin(a)*4, sd), 1.7)*(q < .95))))(6.2832*u, 1-v)
    with tint(mb, K48_GRAIN[0]): sheet(mb, f, 26, 9, PLASTER, lambda u, v: .74+.26*v+.12*n3((u*40, v*22, sd), 1.), lambda u, v: (tri_wave(u*6), v*.8))
    for _ in range(k):
        a, q = R.uniform(0, 6.2832), R.uniform(.25, spill); zz = z+(h*(1-q**e) if q < 1 else 0)+.002; s = R.uniform(.010, .017)
        with put(mb, x+q*r*math.cos(a), y+q*r*math.sin(a), zz, R.uniform(0, 360)): soft(mb, (0, 0, 0), (s*2.1, s, s*.9), R.choice(K48_GRAIN), 2, 0, 5, 3)
def k48_seed_jar(mb, R, x, y, z, h, r, base, band, zig, tie='#B0463A'):
    """Giara dei semi: pancia dipinta a fasce, denti di sega, tappo di tela legato perche' non entri l'umido."""
    prof = [(0, 0, .5), (.55, 0, .6), (.68, .08, .8), (.98, .36, 1), (1., .54, 1), (.80, .75, 1), (.52, .88, .95), (.50, .94, .9), (.60, 1., 1)]; o = getattr(mb, 'cls', None); mb.cls = GLAZE; rad = lambda t: next(lerp(a[0], b[0], (t-a[1])/(b[1]-a[1])) for a, b in zip(prof[1:], prof[2:]) if a[1] <= t <= b[1])
    with put(mb, x, y, z, R.uniform(0, 360)):
        turn(mb, [(a*r, b*h, c) for a, b, c in prof], base, reg=PLASTER, n=22, sm=1)
        for t0, t1, c in ((.40, .56, band), (.68, .72, band)): turn(mb, [(r*rad(t0)+.001, h*t0, .9), (r*rad(t0)+.009, h*(t0+.01), 1), (r*rad((t0+t1)/2)+.010, h*(t0+t1)/2, 1.02), (r*rad(t1)+.009, h*(t1-.01), 1), (r*rad(t1)+.001, h*t1, .9)], c, reg=PLASTER, n=22)
        n = 14
        for i in range(n):
            a = 6.2832*i/n; P = lambda da, t, q=.014: (( r*rad(t)+q)*math.cos(a+da), (r*rad(t)+q)*math.sin(a+da), h*t)
            with tint(mb, zig): mb.add([P(-.17, .43), P(.17, .43), P(0, .53)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1., 1., 1.], smooth=False)
        mb.cls = CLOTH_; turn(mb, [(r*.74, h*.93, .7), (r*.70, h*1.0, .95), (r*.60, h*1.035, 1), (0, h*1.05, 1.05)], '#E6D6B4', reg=PLASTER, n=18, wob=.05); mb.cls = o; sh_a_torus(mb, (0, 0, h*.965), r*.66, .012, tie, 16, 5)
def k48_coil_basket(mb, R, x, y, z, r0, r1, h, col='#C08C48', k=7, tie='#8E4A34'):
    """Cesta a cordoni di paglia cuciti, aperta in cima."""
    for i in range(k): q = i/(k-1); r = lerp(r0, r1, q**.7); sh_a_torus(mb, (x, y, z+h*(i+.5)/k), r, h/k*.60, tie if i == k-2 else (col, tuple_hex(col, .86))[i % 2], 26, 6, reg=THATCH)
    turn(mb, [(r1*.96, h*.96, .6), (r0*.92, h*.08, .4), (0, h*.06, .4)], tuple_hex(col, .7), (x, y, z), THATCH, 22); turn(mb, [(r0, 0, .4), (0, 0, .4)][::-1], col, (x, y, z), THATCH, 22)
def k48_sack(mb, R, x, y, z=0., s=1., rz=0, col='#CDB083', grain=True):
    """Sacco aperto col bordo rimboccato, colmo di grano."""
    o = getattr(mb, 'cls', None)
    with put(mb, x, y, z, rz, s=s):
        mb.cls = CLOTH_; turn(mb, [(0, 0, .5), (.19, 0, .55), (.245, .10, .85), (.235, .28, 1), (.205, .42, .95), (.235, .47, .8), (.250, .50, 1), (.235, .545, 1.08), (.200, .53, .7), (.185, .46, .5)], col, reg=PLASTER, n=22, sm=1, wob=.07, seed=R.random()*20); mb.cls = o
        if grain: k48_grain(mb, R, 0, 0, .47, .205, .13, 10, 1.0)
def k48_lid(mb, R, r, wood=('#A8703E', '#9A6236', '#B57C48')):
    """Coperchio tondo della botola, in piedi: assi, due traverse, maniglia di corda. Origine al centro, faccia verso -Y."""
    n = 6; c = lambda x: math.sqrt(max(.0004, r*r-x*x))
    for i in range(n):
        a, b = lerp(-r, r, i/n)+.003, lerp(-r, r, (i+1)/n)-.003; X = [lerp(a, b, q/3) for q in range(4)]; P = [(x, -c(x)) for x in X]+[(x, c(x)) for x in X[::-1]]; cut_solid(mb, P, -.022, .044, wood[i % 3])
    for z in (-.21, .21): box(mb, R, (0, -.045, z), (2*c(abs(z)+.05)-.10, .045, .095), '#7E4E2C', 0, bev=.010); [sh_a_bolt(mb, (sx*q, -.068, z), (0, -1, 0), .011) for sx in (-1, 1) for q in (.10, .27)]
    tube(mb, [(-.09, -.05, 0), (-.05, -.10, -.03), (.05, -.10, -.03), (.09, -.05, 0)], .013, col=ROPE, n=6, reg=PLASTER)
def k48_corn_knot(mb, R):
    """Treccia portafortuna dell'ultimo covone: spirale di steli, un fiocco, le spighe a ventaglio. In piedi sulla base."""
    for q in range(3): tube(mb, [(.050*math.sin(t*1.5)*math.cos(t*2.1+2.1*q)*(1.2-.10*t), .018*math.sin(t*2.1+2.1*q), .10+.030*t) for t in (i*.5 for i in range(13))], .009, .007, K48_GRAIN[(q+1) % 3], 6, THATCH, 2)
    for i in range(9): a = -.9+.225*i; wheat_ear(mb, R, (0, 0, .29), (math.sin(a), .12*(i % 2), math.cos(a)), .06)
    for i in range(7): a = -.5+.167*i; rod(mb, (0, 0, .11), (.10*math.sin(a), .010*(i % 3), .004), .0045, K48_GRAIN[i % 3], n=5)
    turn(mb, [(.016, .098, .8), (.026, .11, 1), (.016, .122, .8)], '#B0463A', reg=PLASTER, n=9); [soft(mb, (s_*.034, -.012, .103), (.052, .016, .034), '#B0463A', 2.2, .05, 9, 6) for s_ in (-1, 1)]
def k48_tally(mb, R):
    """Assicella dei turni di guardia: una fila di tacche per notte, un nodo rosso dove si e' arrivati."""
    box(mb, R, (0, 0, .008), (.40, .17, .016), '#C08C52', 0, bev=.004)
    for j in range(4):
        for i in range(11 if j < 3 else 6): box(mb, R, (-.165+.033*i, .052-.036*j, .0165), (.006, .022, .002), '#4E3220', 1, bev=.0004)
    ring_rod(mb, (.04, -.056, .022), .012, .004, '#B0463A', 9); tube(mb, [(.20, 0, .012), (.225, .02, .010), (.215, .05, .006), (.24, .08, .004)], .004, col=ROPE, n=5, reg=PLASTER)
def k48_mini_barn(mb, R):
    """Giocattolo: un granaio in miniatura sui suoi quattro funghi di pietra, col tetto che si alza."""
    for x, y in ((-.055, -.055), (.055, -.055), (.055, .055), (-.055, .055)): turn(mb, [(.014, 0, .7), (.010, .035, .9), (.026, .036, .7), (.022, .050, 1), (0, .052, 1)], '#A8A094', (x, y, 0), PLASTER, 9)
    turn(mb, [(0, .052, .5), (.095, .052, .6), (.095, .064, 1), (.082, .065, .9), (.082, .145, 1)], '#E6D6B4', reg=PLASTER, n=20); turn(mb, [(.112, .138, .55), (.118, .146, .9), (.060, .200, 1), (.012, .248, 1), (.016, .262, 1), (0, .266, 1)], '#D9AE58', reg=THATCH, n=20); box(mb, R, (0, -.083, .099), (.036, .008, .064), '#8A4A2E', 2, bev=.002)
K48H, K48P = (-1.86, .62, .50), (1.50, 2.52, -1.12, -.22)                                        # botola tonda (x, y, raggio); buca delle assi rotte (x0, x1, y0, y1)
def k48_floor(rm, R, r):
    """Assito lungo Y con la botola tonda e la buca: sotto si vedono travi, pali col fungo di pietra e l'erba."""
    b = rm.g['Base']; w = .235; n = round(2*r/w); hx_, hy, hr = K48H; px0, px1, py0, py1 = K48P; cols = ('#B27C48', '#A56E3C', '#BE8A56', '#99653A', '#AD7644')
    for i in range(n):
        x0, x1 = -r+2*r*i/n, -r+2*r*(i+1)/n; xm = (x0+x1)/2; e = math.sqrt(max(.01, r*r-min(abs(x0), abs(x1))**2)); cuts = []
        if abs(xm-hx_) < hr+.10: q = math.sqrt(max(0, (hr+.015)**2-max(0, abs(xm-hx_)-w*.35)**2)); cuts.append((hy-q, hy+q, 0)) if q else None
        if px0-.02 < xm < px1+.02: cuts.append((py0+R.uniform(-.16, .12), py1+R.uniform(-.12, .16), 1))
        Y = -e
        for c0, c1, br in cuts+[(e, e, 0)]:
            under(b, [p for p in clip(rect_poly(x0-.004, x1+.004, Y, c0), ngon(r, 48))] or rect_poly(0, .01, 0, .01), '#3A2A20', -.036); t = Y-(R.uniform(0, 1.2) if Y == -e else 0)
            while t < c0-.02:
                l = R.uniform(1.5, 2.7); t1 = min(t+l, c0); t1 = c0 if c0-t1 < .35 else t1; jag = br and t1 == c0; k = [R.uniform(-.09, .05) for _ in range(3)] if jag else (0, 0, 0)
                P = clip([(x0, max(t, Y)), (x1, max(t, Y)), (x1, t1+k[0]), (lerp(x0, x1, .62), t1+k[1]), (lerp(x0, x1, .3), t1+k[2]), (x0, t1)] if jag else rect_poly(x0, x1, max(t, Y), t1), ngon(r, 48)); tile(b, R, P, R.choice(cols), W_PAINT, 0., bev=.010, h=.032, gap=.003, wood=True, var=.16); t = t1
            Y = c1
                                                                                                 # sotto il granaio: terra in ombra, sassi, ciuffi secchi verso la luce
    b41_heap(b, lambda u, v: (lambda a, q: Vector((q*math.cos(a), q*math.sin(a), -1.95+.07*n3((q*math.cos(a)*1.3, q*math.sin(a)*1.3, 4), 1.4)+.03*n3((q*math.cos(a)*4, q*math.sin(a)*4, 9), 1.))))(6.2832*u, 2.8*(1-v)+.001), 36, 12, '#5E4A34', '#7E6646')
    for _ in range(14): q = R.choice(((hx_, hy, .75), ((px0+px1)/2, (py0+py1)/2, .85))); x, y, s_ = q[0]+R.uniform(-1, 1)*q[2], q[1]+R.uniform(-1, 1)*q[2], R.uniform(.05, .16); soft(b, (x, y, -1.94), (s_*1.3, s_, s_*.6), R.choice(('#6E665C', '#7E7264', '#5A5048')), 2.4, .15, 8, 5)
    f = rm.g['WallFront']; q = [6.2832*i/26 for i in range(26)]; K_ = ((2.7, '#5A4630'), (3.6, '#6E5A3A'), (4.8, '#B0A256'), (8.5, '#C2B45E'))
    with tint(f, '#FFFFFF'): f.t = None; f.add([(k*math.cos(a), k*math.sin(a), -1.92) for k, _ in K_ for a in q], [(26*j+i, 26*j+26+i, 26*j+26+(i+1) % 26, 26*j+(i+1) % 26) for j in range(3) for i in range(26)], [uv(PLASTER, .3+.02*i, .3+.1*j) for j in range(4) for i in range(26)], [hx(c) for _, c in K_ for _ in q])
    for _ in range(46):
        q = R.choice(((hx_, hy, .8), ((px0+px1)/2, (py0+py1)/2, .9))); x, y = q[0]+R.uniform(-1, 1)*q[2], q[1]+R.uniform(-1, 1)*q[2]; a = R.uniform(0, 6.28); leaf_to(b, R, Vector((x, y, -1.92)), Vector((x+.10*math.cos(a), y+.10*math.sin(a), -1.92+R.uniform(.12, .30))), ('#7E7A42', '#94824A', '#A08A50'))
    for x in (-1.86-.72, -1.86+.72, px0-.10, (px0+px1)/2+.04, px1+.10): box(b, R, (x, 0, -.13), (.13, 2*math.sqrt(r*r-x*x)-.1, .19), '#6E4A2E', 1, bev=.015)
    box(b, R, ((px0+px1)/2, (py0+py1)/2+.12, -.33), (2.2, .20, .22), '#7A5232', 0, bev=.02); box(b, R, (hx_, hy+.86, -.33), (2.0, .20, .22), '#7A5232', 0, bev=.02)
    for x, y in (((px0+px1)/2+.18, (py0+py1)/2+.12), (hx_-.62, hy+.86), (hx_+.60, hy+.86)):                 # palo e disco di pietra: il topo che sale trova il soffitto
        turn(b, [(.10, -1.92, .7), (.085, -.92, 1)], '#7E5636', (x, y, 0), W_PAINT[1], 12); turn(b, [(0, -.94, .5), (.33, -.93, .55), (.37, -.87, .9), (.31, -.79, 1), (.12, -.74, 1), (0, -.74, 1)], '#B4AB9C', (x, y, 0), S_PAINT[0], 18, wob=.04, seed=x); turn(b, [(.10, -.76, .8), (.10, -.42, 1)], '#7E5636', (x, y, 0), W_PAINT[1], 12)
def k48_hatch(rm, R):
    """Botola di carico: anello di legno fasciato di corda, scala che scende nell'erba."""
    m = MB(); r = K48H[2]; n = 16
    for i in range(n):
        a = 6.2832*(i+.5)/n
        with put(m, (r+.055)*math.cos(a), (r+.055)*math.sin(a), .035, math.degrees(a)): box(m, R, (0, 0, 0), (.14, 6.2832*(r+.12)/n-.004, .13), ('#8A5A34', '#96643C')[i % 2], 1, bev=.016)
    for a in (.4, 1.9, 3.3, 5.1): [sh_a_torus(m, ((r+.055)*math.cos(a+.05*k), (r+.055)*math.sin(a+.05*k), .035), .094, .012, ROPE, 12, 5, 'y' if abs(math.cos(a)) > .7 else 'x') for k in range(3)]
    for s_ in (-1, 1): rod(m, (s_*.19, -.10, -1.90), (s_*.17, .34, .62), .030, '#9A6A3E', .026, 9, W_PAINT[1])
    for i in range(9): t = (i+.4)/9; rod(m, (-.23, lerp(-.10, .34, t), lerp(-1.90, .62, t)), (.23, lerp(-.10, .34, t), lerp(-1.90, .62, t)), .017, '#B98A52', n=7, reg=W_PAINT[1])
    rm.put(m, K48H[0], K48H[1], 14, 0, 'Base', False); q = (r+.09)*.76; [rm.col.append((Matrix.Translation((K48H[0], K48H[1], 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-q, -q, 0], [q, q, .95])) for a in (0, 45)]
    m = MB(); k48_lid(m, R, .60); M = MB()
    with put(M, 0, -.20, .60, 0, -11): merge(M, m)
    return M
def k48_mended(rm, R):
    """Le assi rotte: due tavole nuove inchiodate di traverso, tre paletti e una corda, finche' non si ripara."""
    x0, x1, y0, y1 = K48P; m = MB()
    for y, a, c in ((y0+.26, 5, '#D9B078'), (y1-.20, -4, '#CFA468')):
        with put(m, (x0+x1)/2, y, .026, a): box(m, R, (0, 0, 0), (1.62, .20, .040), c, 0, bev=.008); [soft(m, (sx*q, dy, .016), (.022, .022, .012), '#6A6866', 2, 0, 7, 4) for sx in (-1, 1) for q in (.66, .72) for dy in (-.05, .05)]
    P = [(x0-.16, y1+.16), (x0-.16, y0-.16), (x1+.12, y0-.16)]
    for i, (x, y) in enumerate(P): turn(m, [(.075, 0, .7), (.075, .05, .9), (.036, .055, .9), (.034, .80, 1), (.048, .83, 1), (.030, .88, 1), (0, .89, 1)], '#8A5A34', (x, y, 0), W_PAINT[1], 10)
    for a, b in zip(P, P[1:]): tube(m, [(*a, .74), (lerp(a[0], b[0], .3), lerp(a[1], b[1], .3), .60), (lerp(a[0], b[0], .7), lerp(a[1], b[1], .7), .59), (*b, .74)], .014, col=ROPE, n=6, reg=PLASTER, k=4); [k48_ribbon(m, [(lerp(a[0], b[0], t), lerp(a[1], b[1], t)-.004*i, .62-.045*i) for i in range(5)], .05, '#B8432F', (.8, .6, 0)) for t in (.35, .66)]
    for i in range(7): x = lerp(x0, x1, (i+.5)/7); a = R.uniform(-.5, .5); rod(m, (x, y0+R.uniform(.05, .2), .012), (x+.12*a, y0+R.uniform(.25, .4), -.03), .008, '#D2A868', .002, 4, W_PAINT[1])
    rm.put(m, 0, 0, 0, 0, 'Base', False); rm.box((x0-.18, y0-.20, 0), (x1+.45, y1+.18, .95))
def k48_bridge(rm, R, r):
    """Porta aperta sul ponticello: assi, paletti con la corda, il campo dorato e un altro granaio sui pali."""
    f = rm.g['WallFront']; y = -r+.02
    with put(f, 0, y, 0):
        for sx in (-1, 1): box(f, R, (sx*.69, .02, 1.12), (.18, .30, 2.24), '#7E4E2C', 2, bev=.025)
        box(f, R, (0, .02, 2.28), (1.86, .34, .20), '#7E4E2C', 0, bev=.03); box(f, R, (0, -.06, .012), (1.22, .30, .05), '#8A5A34', 0, bev=.012)
        i = 0; t = -.24
        while t > -4.4: w = R.uniform(.15, .21); box(f, R, (R.uniform(-.03, .03), t-w/2, -.03+.03*math.sin(i*2.3)-.02*max(0, -t-1)), (1.24+R.uniform(-.08, .08), w-.012, .045), R.choice(('#B08450', '#A07446', '#BE9460')), 0, bev=.008); t -= w; i += 1
        for sx in (-1, 1):
            box(f, R, (sx*.48, -2.3, -.14), (.09, 4.2, .12), '#6E4A2E', 1, bev=.012); Q = [(sx*.66, -.45-1.25*k) for k in range(4)]
            for x, t in Q: rod(f, (x, t, -1.9), (x, t, .95), .045, '#8A5E38', .038, 9, W_PAINT[1])
            for a, b in zip(Q, Q[1:]): tube(f, [(*a, .86), (a[0], lerp(a[1], b[1], .5), .68), (*b, .86)], .016, col=ROPE, n=6, reg=PLASTER)
    for ang in (0, 52, -52):
        a = math.radians(ang)
        with put(f, 6.2*math.sin(a), -r-1.0-4.4*math.cos(a), -1.95, 180-ang): view(f, 6.4, 6.6, .4+ang); WINDOWS.pop()
    WINDOWS.append((Matrix.Translation((0, y-.05, .05)), 1.15, 2.05)); x, z = 2.05, -.25
    with put(f, x, -r-4.35, z):
        turn(f, [(.95, 0, .6), (.98, .05, 1), (.94, .95, 1)], '#E2D2AE', reg=PLASTER, n=20); turn(f, [(1.22, .84, .5), (1.26, .92, .9), (.66, 1.62, 1), (.10, 2.2, 1), (0, 2.26, 1)], '#C99E48', reg=THATCH, n=22); [rod(f, (.75*math.cos(q), .75*math.sin(q), -1.67), (.75*math.cos(q), .75*math.sin(q), 0), .06, '#7E5636', n=7) for q in (.6, 2.2, 3.8, 5.3)]; [turn(f, [(.0, -.62, .5), (.19, -.60, .8), (.15, -.52, 1), (0, -.50, 1)], '#B4AB9C', (.75*math.cos(q), .75*math.sin(q), 0), PLASTER, 10) for q in (.6, 2.2, 3.8, 5.3)]
    with tint(f, '#C8AE5A'): sheet(f, lambda u, v: Vector((lerp(-6, 6, u), -r-3.7-2.4*v, -1.95+1.93*min(1, v*2.6)**.6+.10*n3((u*9, v*4, 2), 1.)-.5*abs(2*u-1)**2.)), 26, 8, PLASTER, lambda u, v: .80+.25*v+.15*n3((u*14, v*6, 1), 1.), lambda u, v: (tri_wave(u*5), v))        # l'argine dove il ponticello tocca terra
    for _ in range(80): x, y, a = R.uniform(-2.6, 2.6), -r-R.uniform(4.4, 5.4), R.uniform(0, 6.28); abs(x) > .7 and leaf_to(f, R, Vector((x, y, -.12)), Vector((x+.10*math.cos(a), y+.06*math.sin(a), R.uniform(.12, .38))), ('#D8BE66', '#B8A04A', '#C8AE52'))
    m = MB(); [box(m, R, (.135+.225*i, 0, 1.03), (.218, .05, 2.02), ('#9A5E34', '#A86A3C', '#8E5630')[i % 3], 2, bev=.009) for i in range(5)]                        # anta spalancata
    for z in (.38, 1.62): box(m, R, (.56, -.045, z), (1.02, .045, .13), '#7A4A2A', 0, bev=.010); box(m, R, (.30, .034, z), (.62, .014, .055), IRONC, 0, bev=.004)
    seg(m, R, (.10, -.045, .46), (1.02, -.045, 1.54), (.11, .040), '#7A4A2A', .010); box(m, R, (1.0, -.075, 1.02), (.05, .04, .22), '#5E3A24', 2, bev=.010); rm.put(m, -.60, -r+.17, 128, 0, 'WallFront', True)
def k48_hung_basket(R, L=1.0):
    """Cesta della semente appesa alla trave: il disco di legno sulla corda ferma chi scende dal tetto."""
    mb = MB(); tube(mb, [(0, 0, 0), (.004, 0, -L*.5), (0, 0, -L)], .015, col=ROPE, n=7, reg=PLASTER, k=2); turn(mb, [(0, -L*.44, .5), (.21, -L*.44-.045, .6), (.215, -L*.44-.030, 1), (.03, -L*.44+.030, 1), (0, -L*.44+.034, 1)], '#B0703C', reg=W_PAINT[1], n=20)
    for a in (.3, 2.4, 4.5): tube(mb, [(0, 0, -L+.02), (.10*math.cos(a), .10*math.sin(a), -L-.12), (.225*math.cos(a), .225*math.sin(a), -L-.36)], .009, col=ROPE, n=5, reg=PLASTER, k=2)
    k48_coil_basket(mb, R, 0, 0, -L-.62, .16, .24, .27, '#D2A25C', 6); k48_grain(mb, R, 0, 0, -L-.40, .215, .10, 8, .9); [wheat_ear(mb, R, (.05*math.cos(a), .05*math.sin(a), -L-.36), (math.cos(a)*.9, math.sin(a)*.9, 1), .20) for a in (.5*i for i in range(12))]; return mb
def k48_night_bed(R):
    """Il giaciglio di chi e' di guardia: stuoia, coperta a righe, coperta ripiegata, guanciale di pula."""
    mb = MB(); o = getattr(mb, 'cls', None); box(mb, R, (0, 0, .012), (1.62, .72, .022), '#C9A45E', 0, bev=.008); mb.cls = CLOTH_; soft(mb, (0, 0, .02), (1.52, .64, .13), '#E6D6B4', 5, .03, 24, 8)
    f = lambda u, v: (lambda x, y: Vector((x, y, .158+.012*math.sin(x*17+y*6)-.10*max(0, abs(y)-.31)/.08)))(lerp(-.76, .30, u), lerp(-.39, .39, v)); C_ = ('#B8482E', '#E8D8B2', '#B8482E', '#D98A3A', '#E8D8B2', '#B8482E', '#E8D8B2', '#7E2E28', '#E8D8B2', '#B8482E')
    for i, c in enumerate(C_):
        with tint(mb, c): sheet(mb, lambda u, v: f((i+u)/len(C_), v), 2, 10, PLASTER, 1., lambda u, v: (.3+.2*u, .2+.5*v))
    for i in range(3): soft(mb, (.40, 0, .145+.055*i), (.26-.01*i, .66, .062), ('#E8D8B2', '#C9683A', '#7E8A5A')[i], 6, .03, 18, 7)
    soft(mb, (.64, -.02, .12), (.22, .52, .15), '#EBDDBE', 3, .05, 16, 8); mb.cls = o; return mb
def k48_beam_sheaves(R, n=5, L=1.5):
    """Mazzi di spighe da seme legati a una pertica, a testa in giu'."""
    mb = MB(); rod(mb, (-L/2-.08, -.10, 0), (L/2+.08, -.10, 0), .022, '#8A5E38', n=8, reg=W_PAINT[1]); [rod(mb, (s_*L*.42, .02, .06), (s_*L*.42, -.12, -.01), .012, IRONC) for s_ in (-1, 1)]
    for i in range(n):
        x = -L/2+L*(i+.5)/n; h = R.uniform(.30, .42); turn(mb, [(.026, -.05, .8), (.036, -.03, 1), (.026, -.01, .8)], ('#B0463A', '#4E6E8E', '#D98A3A')[i % 3], (x, -.10, 0), PLASTER, 9)
        for k in range(15): a, q = R.uniform(0, 6.28), R.uniform(.02, .11); p = (x+q*math.cos(a), -.11+q*.55*math.sin(a), -h+R.uniform(-.05, .05)); rod(mb, (x+.014*math.cos(a), -.10+.012*math.sin(a), .03), p, .0045, K48_GRAIN[k % 4], n=4); rod(mb, p, (p[0]*1.0+q*.2*math.cos(a), p[1], p[2]-.10), .016, K48_GRAIN[(k+1) % 4], .005, 5)
    return mb
def k48_staddle(R):
    """Fungo di pietra di ricambio: gambo e cappello larghi, il topo non ci gira attorno. Intanto fa da sedile."""
    mb = MB(); turn(mb, [(0, 0, .5), (.19, 0, .6), (.20, .06, .85), (.135, .30, 1), (.13, .36, .7)], '#B0A694', reg=S_PAINT[0], n=16, wob=.05); turn(mb, [(0, .35, .4), (.26, .355, .5), (.31, .40, .9), (.27, .47, 1), (.12, .505, 1.02), (0, .51, 1)], '#BDB3A0', reg=S_PAINT[0], n=20, wob=.05); [soft(mb, (.27*math.cos(a), .27*math.sin(a), .42), (.09, .06, .02), '#8E9A52', 2, .2, 8, 4) for a in (.6, 1.1, 3.9)]; return mb
def k48_winnow(R):
    """Due crivelli e la pala del grano: prima si vaglia, poi si versa nelle giare."""
    mb = MB()
    for x, z, r_, c in ((-.30, 0, .31, '#A8703E'), (.30, .16, .24, '#BE8A56')):
        with evh_face(mb, x, -.045, z): turn(mb, [(r_, -.035, .6), (r_+.012, -.03, .9), (r_+.012, .05, 1), (r_-.004, .052, 1), (r_-.006, 0, .6)], c, reg=W_PAINT[1], n=26); turn(mb, [(r_-.005, .004, .85), (0, .004, .95)], '#D8BE86', reg=THATCH, n=22)
        for i in range(-4, 5): q = i*r_/5; h_ = math.sqrt(r_*r_-q*q)-.01; rod(mb, (x+q, -.052, z-h_), (x+q, -.052, z+h_), .0035, '#8A6A3A', n=4); rod(mb, (x-h_, -.055, z+q), (x+h_, -.055, z+q), .0035, '#8A6A3A', n=4)
        rod(mb, (x, .02, z+r_-.03), (x, -.12, z+r_-.015), .012, '#7A4A2A', n=7)
    with put(mb, .74, -.20, -1.42, 0, -8): rod(mb, (0, 0, .42), (0, 0, 1.62), .020, '#B8854E', .018, 9, W_PAINT[1]); box(mb, R, (0, 0, .24), (.28, .024, .44), '#C08C52', 2, bev=.008); [box(mb, R, (s_*.14, -.022, .24), (.018, .06, .42), '#A8733E', 2, bev=.005) for s_ in (-1, 1)]; box(mb, R, (0, 0, 1.63), (.15, .034, .032), '#A8733E', 0, bev=.010)
    return mb
def k48_cob(mb, R, r, h, a0, a1, col='#7C573A'):
    """Muro di terra cruda: i giunti fra un'alzata e l'altra e la paglia dell'impasto che affiora. Segue la gobba di radial_wall."""
    P = lambda a, z, d=.004: (lambda q: Vector((math.cos(a)*q, math.sin(a)*q, z)))(r-d-.035*n3((math.cos(a)*3, math.sin(a)*3, z/h*3), 1.5)); n = max(3, round((a1-a0)/5))
    for z in (.44, .84, 1.20, 2.10): tube(mb, [P(math.radians(lerp(a0, a1, i/n)), z+.022*math.sin(i*1.7+z*9)) for i in range(n+1)], .013, col=col, n=5, reg=PLASTER, k=1)
    for _ in range(round((a1-a0)*.7)):
        a, z, g, L = math.radians(R.uniform(a0+1, a1-1)), R.uniform(.12, h-.2), R.uniform(-1.2, 1.2), R.uniform(.02, .045); t = Vector((-math.sin(a)*math.cos(g), math.cos(a)*math.cos(g), math.sin(g))); u = Vector((-math.sin(a)*-math.sin(g), math.cos(a)*-math.sin(g), math.cos(g))); p = P(a, z, .010)
        with tint(mb, R.choice(('#D9B470', '#C49A54', '#8A6238'))): quad(mb, [p+t*L-u*.004, p-t*L-u*.004, p-t*L+u*.004, p+t*L+u*.004], PLASTER, 1.)
def k48_hung_sieve(R, H=1.36, r=.37):
    """Il setaccio grande sospeso alla catena del tetto: lo si dondola sopra il mucchio e la pula resta su. Origine sotto la trave, il vaglio pende H piu' in basso."""
    mb = MB(); [tube(mb, [(x, -.13, -.02), (x, -.13, .27), (x, .13, .27), (x, .13, -.02), (x*.4, 0, -.05), (x, -.13, -.02)], .012, col=ROPE, n=5, reg=PLASTER, k=2) for x in (-.03, 0, .03)]; rope(mb, (0, 0, -.02), (0, 0, -H+.62), ROPE, .016); ring_rod(mb, (0, 0, -H+.60), .035, .009, IRONC, 14, 'x')
    with put(mb, 0, 0, -H, 0, 7, 5):
        turn(mb, [(r-.014, -.06, .6), (r+.004, -.055, .85), (r+.006, .055, 1), (r-.008, .062, 1.05), (r-.018, .055, .8), (r-.018, -.05, .5)], '#A8703E', reg=W_PAINT[1], n=32); [ring_rod(mb, (0, 0, z), r+.007, .007, '#7E4E2C', 30) for z in (-.035, .035)]
        for i in range(-6, 7): q = i*r/7; g = math.sqrt(r*r-q*q)-.02; rod(mb, (q, -g, -.045), (q, g, -.045), .0035, '#C9A05A', n=4); rod(mb, (-g, q, -.041), (g, q, -.041), .0035, '#B98A46', n=4)
        k48_grain(mb, R, .03, .02, -.040, .20, .055, 6, 1.0)
    for a in (.5, 2.6, 4.7): tube(mb, [(0, 0, -H+.58), (r*.5*math.cos(a), r*.5*math.sin(a), -H+.33), (r*math.cos(a), r*math.sin(a), -H+.03+.05*math.sin(a))], .009, col=ROPE, n=6, reg=PLASTER, k=2)
    return mb
def k48_heap_shovel(mb, R):
    """La pala di legno piantata nel mucchio, dove l'ha lasciata chi rivolta il grano."""
    with put(mb, 0, 0, 0, 0, -24): rod(mb, (0, 0, .30), (0, 0, 1.22), .019, '#B8854E', .017, 10, W_PAINT[1]); box(mb, R, (0, 0, .10), (.27, .026, .42), '#C99A5E', 2, bev=.008); [box(mb, R, (s_*.135, -.022, .10), (.018, .06, .40), '#A8733E', 2, bev=.005) for s_ in (-1, 1)]; box(mb, R, (0, 0, 1.23), (.15, .034, .032), '#A8733E', 0, bev=.010)
def granary_room(R):
    """Granaio tondo su pali. Il grano sale dalla botola, si asciuga nella cesta grande, si chiude nelle giare."""
    rm = Room('granary_room'); r, h = 3.62, 2.42; b = rm.g['Base']; B = ngon(r, 40); wood = '#8A5A34'; at = ringer(rm, r); lime = '#A98058'; k48_floor(rm, R, r); rim(rm, R, B, wood, t=.24); poly_box(rm, B, 3.); wb, wf = rm.g['WallBack'], rm.g['WallFront']; dg = math.degrees(math.asin(.70/r))
    radial_wall(wb, R, r, h, lime, 0, 180); radial_wall(wf, R, r, h, lime, 180, 270-dg); radial_wall(wf, R, r, h, lime, 270+dg, 360)
    with put(wf, 0, 0, 2.30): radial_wall(wf, R, r, h-2.30, lime, 270-dg-1, 270+dg+1, 1.)
    k48_cob(wb, R, r, h, 0, 180); k48_cob(wf, R, r, h, 180, 270-dg); k48_cob(wf, R, r, h, 270+dg, 360)
    cone_roof(rm, R, r, h, 2.45, n=9)
    for g, a0 in (('WallBack', 0), ('Ceiling', math.pi)):                                          # fodera scura: tra una falda e l'altra non si vede il cielo
        with tint(rm.g[g], '#8A6428'): sheet(rm.g[g], lambda u, v: (lambda a, q: Vector((math.cos(a)*q, math.sin(a)*q, h+.33+2.62*v)))(a0-.03+(math.pi+.06)*u, lerp(r+.22, .02, v)), 24, 4, THATCH, .55, lambda u, v: (tri_wave(u*4), v), flip=True)
    for d in (4, 38, 75, 105, 146, 176):
        with on_in(wb, r-.04, d): box(wb, R, (0, 0, h/2), (.17, .15, h), wood, 2, bev=.02); [curve_seg(wb, R, (s_*.05, -.07, h-.62), (s_*.10, -.10, h-.16), (s_*.52, -.12, h+.02), (.10, .10), '#9A6A3C') for s_ in (-1, 1)]
    for d in (212, 246, 294, 330):
        with on_in(wf, r-.04, d): box(wf, R, (0, 0, h/2), (.17, .15, h), wood, 2, bev=.02)
    z = h+.36; box(wb, R, (0, .06, z), (2*r-.2, .22, .26), '#7E4E2C', 0, bev=.03); turn(wb, [(0, z-.42, .7), (.10, z-.40, .9), (.13, z-.32, 1), (.10, z-.24, .9), (.115, z-.16, 1), (.115, 4.62, 1)], '#7E5232', (0, .06, 0), W_PAINT[1], 16); [seg(wb, R, (s_*1.35, .06, z+.05), (s_*.08, .06, z+1.15), (.12, .13), '#96643C', .02) for s_ in (-1, 1)]     # catena e monaco
    for d, w, hh in ((57, .66, .74), (125, .66, .74)):
        with on_in(wb, r-.02, d): window_in(wb, R, 0, 1.28, w, hh, wood, muntins=(3, 4))
    k48_bridge(rm, R, r); lid = k48_hatch(rm, R); k48_mended(rm, R); at(lid, 165, .02, 0, 'Base', solid=False)
    m = MB(); J = ((-.66, .30, .86, .29, '#B8543A', '#E8D8B2', '#34507E'), (-.10, .32, .98, .31, '#3E5E8A', '#D9713A', '#E8D8B2'), (.48, .31, .80, .27, '#C0603C', '#34507E', '#E8D8B2'), (-.36, .80, .62, .21, '#D9A24A', '#8E2E28', '#E8D8B2'), (.17, .78, .58, .20, '#4E6E9A', '#E8D8B2', '#B8432F'))
    for x, y, h_, r_, c, a, z_ in J: k48_seed_jar(m, R, x, -y, 0, h_, r_, c, a, z_)
    at(m, 90, .04); m = MB(); k48_sack(m, R, 0, 0, 0, 1.12); k48_sack(m, R, .50, .10, 0, 1.0, 30, '#D6BE94'); k48_grain(m, R, .20, -.36, .002, .30, .09, 60, 1.7); at(m, 58, .48)
    m = MB(); k48_coil_basket(m, R, 0, 0, 0, .38, .61, .33, '#C08C48', 7); k48_grain(m, R, 0, 0, .24, .56, .39, 44, 1.03)
    with put(m, -.26, .18, .40, 62): k48_heap_shovel(m, R)
    rm.put(m, .03, .50, 0, 0, 'Base', False); [rm.col.append((Matrix.Translation((.03, .50, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-.42, -.42, 0], [.42, .42, .62])) for a in (0, 45)]; rm.put(k48_hung_sieve(R), .24, .06, 8, z-.13, 'WallBack', False); m = MB(); k48_grain(m, R, 0, 0, .002, .34, .10, 90, 2.0); rm.put(m, .92, 1.22, 0, 0, 'Base', False)       # la cesta grande dove il grano finisce di asciugare
    m = p_table(R, .52, .46, .56, '#A8733E'); at(m, 141, .46); at(k48_night_bed(R), 117, .42, rz=4); at(p_sack_pile(R, (3, 2), '#D6BE94'), 14, .52, rz=6); at(p_crate(R, .56, .40), 337, .44, rz=10)
    at(k48_beam_sheaves(R, 5, 1.5), 90, .04, 2.12, 'WallBack', solid=False); m = k48_hung_basket(R, .52); rm.put(m, 1.62, .06, 0, z-.12, 'WallBack', False); m = k48_hung_basket(R, .40); rm.put(m, -1.45, .06, 0, z-.12, 'WallBack', False)
    m = MB(); [sh_a_torus(m, (.01*i, -.06-.012*i, -.17-.01*i), .15, .013, ROPE, 20, 5, 'y') for i in range(5)]; rod(m, (0, .02, -.01), (0, -.14, .0), .016, wood, reg=W_PAINT[1]); at(m, 318, .02, 1.72, solid=False)
    at(p_wall_lantern(R), 296, .10, 1.80, solid=False); at(p_wall_lantern(R), 146, .13, 1.62, solid=False); at(p_straw(R, 'ring'), 229, .03, 1.65, solid=False)
    m = MB(); box(m, R, (0, -.10, 0), (.80, .20, .035), wood, 0, bev=.010); [curve_seg(m, R, (s_*.30, -.01, -.20), (s_*.30, -.10, -.15), (s_*.30, -.17, -.02), (.04, .04), '#7A4A2A') for s_ in (-1, 1)]; prop(m, 'keepsake', 'k48_treccia', k48_corn_knot, -.20, -.10, .018); prop(m, 'toy', 'k48_granaio', k48_mini_barn, .17, -.10, .018, 20); at(m, 31, .02, 1.20, solid=False)
    m = MB(); t = .56; prop(m, 'lantern', 'k48_guardia', lambda q, Q: lamp(q, Q, 0, 0, .42, 1.0), -.12, .08, t); prop(m, 'chart', 'k48_turni', k48_tally, .04, -.10, t, 12); at(m, 141, .46, 0, 'Base', solid=False)
    def scoop_(q, Q): tube(q, [(-.30, 0, .04), (-.18, 0, .035), (-.08, 0, .03)], .015, col='#8A5A34', n=7, reg=W_PAINT[1]); k48_loft(q, [[(x, w*math.cos(t_), .012+.055*(1+math.sin(t_)*1.0)*(1 if math.sin(t_) < 0 else .02)+.0) for t_ in (3.1416+3.1416*i/8 for i in range(9))]+[(x, w*.86*math.cos(t_), .022+.050*(1+math.sin(t_))) for t_ in (6.2832-3.1416*i/8 for i in range(9))] for x, w in ((-.09, .045), (-.05, .070), (.06, .080), (.13, .078))], '#A8703E')
    def hat_(q, Q): turn(q, [(.20, .004, .7), (.205, .012, 1), (.11, .022, 1), (.10, .10, 1), (.07, .125, 1), (0, .13, 1)], '#DDB65C', reg=THATCH, n=22); turn(q, [(.108, .026, .9), (.112, .030, 1), (.106, .056, 1), (.102, .058, .9)], '#8E3A2E', reg=PLASTER, n=22)
    prop(b, 'scoop', 'k48_paletta', scoop_, .62, 1.42, .004, 205); prop(b, 'boots', 'k48_scarponi', lambda q, Q: boots(q, Q, 0, 0, 0, '#6E4430', 0), -.72, 2.32, .003, 160); prop(b, 'coil', 'k48_corda', lambda q, Q: coil(q, Q, 0, 0, 0, .14), 1.95, .42, .003)
    prop(b, 'sack', 'k48_vuoti', lambda q, Q: [soft(q, (.01*i, .01*(i % 2), .045*i), (.46-.02*i, .36, .055), ('#CDB083', '#D9C49A', '#C2A272')[i], 5, .05, 16, 6) for i in range(3)], 2.62, -1.62, .003, 40); prop(b, 'stool', 'k48_sgabello', lambda q, Q: merge(q, p_stool(Q, .17, .40, '#A8733E')), -1.62, 1.72, .003)
    m = MB(); prop(m, 'dried', 'k48_mele', lambda q, Q: (bowl(q, 0, 0, 0, .11, '#A86A3C'), [sh_a_torus(q, (Q.uniform(-.05, .05), Q.uniform(-.05, .05), .055+.012*i), .026, .010, ('#E2B878', '#D9A25E')[i % 2], 10, 5) for i in range(9)]), 0, 0, .40); at(m, 337, .44, 0, 'Base', solid=False, rz=10)
    m = MB(); prop(m, 'hat', 'k48_paglia', hat_, -.42, -.05, .178, 20); at(m, 117, .42, 0, 'Base', solid=False, rz=4)
    at(k48_winnow(R), 190, .02, 1.46, solid=False); at(k48_staddle(R), 214, .34, solid=.6)
    straw_litter(b, R, -1.1, 1.2, .2, 2.4, 60, .004, K48_GRAIN); straw_litter(b, R, -1.3, 1.2, -3.0, -1.0, 40, .004, K48_GRAIN)
    rm.light('omni', (-2.10, 1.70, 1.20), '#FFB45E', 1.9, 4.2, True); rm.light('omni', (1.36, -2.70, 1.60), '#FFB45E', 1.8, 4.0, True); rm.light('omni', (.4, -.4, -.95), '#FFC27A', 1.1, 3.6)
    rm.exits += [dict(to='outside', at=[0, 0, r-.35])]; rm.info = dict(size=[2*r, 2*r, 4.9], spawn=[0, .05, 2.75], cam='front', sky=2.4); return rm
ROOMS.update(granary_room=granary_room); k48_theme('granary_room', 'rag crumbs bowl', 'straw straw leaves')
# ---------- casa a corte: i limonai
K48_LEMON, K48_LEAF = ('#EBC832', '#E2B92A', '#F0D44A'), ('#4E7E38', '#3E6A32', '#6A9444', '#58863C')
def k48_lemon(mb, R, x, y, z, s=.042):
    """Limone coricato: due punte, buccia lucida; z e' il piano d'appoggio."""
    o = getattr(mb, 'cls', None); mb.cls = WAX
    with put(mb, x, y, z+s*.92, R.uniform(0, 360), R.uniform(70, 110)): turn(mb, [(0, -s*1.42, .7), (s*.26, -s*1.32, .8), (s*.72, -s*.86, .9), (s, 0, 1), (s*.76, s*.84, 1), (s*.30, s*1.24, 1), (s*.16, s*1.46, .95), (0, s*1.52, .9)], R.choice(K48_LEMON), reg=PLASTER, n=9)
    mb.cls = o
def k48_twig(mb, R, p, d, L, k=9, q=.12):
    """Rametto con foglie appuntite alternate."""
    p, d = Vector(p), Vector(d).normalized(); rod(mb, p, p+d*L, .006, '#6E5A36', .002, 4)
    for i in range(k): a = R.uniform(0, 6.28); n = d.orthogonal().normalized(); n = Matrix.Rotation(a, 3, d) @ n; c = p+d*L*(i+1)/k; leaf_to(mb, R, c, c+(n*.8+d*.6).normalized()*q*R.uniform(.8, 1.25), K48_LEAF)
def k48_lemon_tree(R, H=2.72):
    """Il limone di casa sul carretto: di giorno in corte, le notti di gelo dentro, vicino al fuoco."""
    mb = MB(); w = '#8A5A34'; o = getattr(mb, 'cls', None)
    for sx in (-1, 1): box(mb, R, (sx*.30, 0, .165), (.08, 1.02, .08), w, 1, bev=.014); [(turn_x(mb, (sx*.40, y, .115), .115, .055, '#7A4A2A'), turn_x(mb, (sx*.40, y, .115), .035, .075, IRONC)) for y in (-.33, .33)]
    for y in (-.33, .33): rod(mb, (-.44, y, .115), (.44, y, .115), .016, IRONC)
    for i in range(6): box(mb, R, (0, -.44+.176*i, .218), (.80, .168, .034), ('#A8733E', '#B8824A')[i % 2], 0, bev=.008)
    tube(mb, [(-.30, -.50, .17), (-.20, -.66, .10), (.20, -.66, .10), (.30, -.50, .17)], .013, col=ROPE, n=6, reg=PLASTER); z = .235; mb.cls = GLAZE
    turn(mb, [(0, 0, .5), (.25, 0, .6), (.29, .03, .9), (.335, .30, 1), (.355, .50, 1), (.395, .515, .95), (.405, .555, 1.05), (.375, .575, 1), (.345, .55, .6), (.335, .49, .4)], '#EDE4CC', (0, 0, z), PLASTER, 28)
    for a, b in ((.055, .085), (.455, .485)): turn(mb, [(.294+.10*a, a, .9), (.302+.10*a, (a+b)/2, 1), (.294+.105*b, b, .9)], '#3E62A0', (0, 0, z), PLASTER, 28)
    for i in range(8):                                                                             # fregio blu: limoni e foglie a pennello
        a = 6.2832*i/8; P = lambda da, zz, e=.006: ((.300+.105*zz+e)*math.cos(a+da), (.300+.105*zz+e)*math.sin(a+da), z+zz)
        for s_, c in ((1, '#3E62A0'), (-1, '#3E62A0')):
            with tint(mb, c): mb.add([P(0, .15), P(s_*.17, .16), P(s_*.27, .23), P(s_*.10, .215)], [(0, 1, 2, 3) if s_ > 0 else (3, 2, 1, 0)], [uv(PLASTER, .4, .4)]*4, [1.]*4, smooth=False)
        with put(mb, 0, 0, z, math.degrees(a)): soft(mb, (.334, 0, .255), (.022, .085, .115), '#E6BE30', 2, 0, 9, 7)
        with tint(mb, '#3E62A0'): mb.add([P(.34, .38), P(.44, .38), P(.39, .43)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)
    mb.cls = o; turn(mb, [(.345, .52, .7), (.20, .54, .9), (0, .555, 1)], '#5E4230', (0, 0, z), PLASTER, 20, wob=.06); zt = z+.54
    tube(mb, [(0, 0, zt-.05), (.03, .01, zt+.22), (-.02, .02, zt+.48), (.01, 0, zt+.72)], .044, .030, '#7E6A4A', 10, W_PAINT[1], 4, .12); c = Vector((0, 0, H-.72)); Q = []
    for i in range(9):
        a = 6.2832*i/9+R.uniform(-.2, .2); e = (.10, .55, 1.05)[i % 3]; p = Vector((0, 0, zt+.55+.05*(i % 4))); q = c+Vector((math.cos(a)*math.cos(e)*.50, math.sin(a)*math.cos(e)*.50, math.sin(e)*.46-.08)); tube(mb, [p, p.lerp(q, .5)+Vector((0, 0, -.05)), q], .019, .007, '#7E6A4A', 6, W_PAINT[1], 3); Q += [p.lerp(q, .6), p.lerp(q, .8), q]
    soft(mb, (0, 0, c.z-.44), (.86, .86, .86), '#2E4A26', 2.1, .22, 12, 8)                          # cuore scuro della chioma
    for i in range(150):
        t = 1-2*(i+.5)/150; a = 2.39996*i; s_ = math.sqrt(1-t*t); d = Vector((s_*math.cos(a), s_*math.sin(a), t)); r = .47+.14*n3(d, 2.2, 5); p = c+Vector((d.x*r*1.18, d.y*r*1.18, d.z*r)); k48_twig(mb, R, p-d*.10, (d+Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.5, .2)))), .16, 7, .105)
    for i in range(30):
        t = .55-1.45*(i+.5)/30; a = 2.39996*i+.7; s_ = math.sqrt(1-min(1, t*t)); d = Vector((s_*math.cos(a), s_*math.sin(a), t)); p = c+Vector((d.x*.68, d.y*.68, d.z*.56)); o = getattr(mb, 'cls', None); mb.cls = WAX
        with put(mb, *p, 0, 180+R.uniform(-18, 18), R.uniform(-18, 18)): turn(mb, [(0, -.062, .8), (.012, -.056, .9), (.034, -.035, 1), (.046, 0, 1), (.036, .036, .95), (.014, .056, .9), (.006, .070, .8), (0, .072, .7)], R.choice(K48_LEMON), reg=PLASTER, n=9)
        mb.cls = o
    for i in range(22): t, a = R.uniform(-.2, .9), R.uniform(0, 6.28); s_ = math.sqrt(1-t*t); p = c+Vector((s_*math.cos(a)*.70, s_*math.sin(a)*.70, t*.60)); [leaf_to(mb, R, p, p+Vector((.030*math.cos(q), .030*math.sin(q), .012)), ('#F6EEDC',)) for q in (0, 1.26, 2.5, 3.77, 5.03)]
    return mb
def k48_slices(R, L=4.6, sag=.26, n=26):
    """Fette di limone infilate con alloro e cannella: asciugano al caldo del camino. Origine al centro, ai due capi."""
    mb = MB(); f = lambda t: Vector((L*(t-.5), 0, -sag*4*t*(1-t))); tube(mb, [f(i/12) for i in range(13)], .006, col=ROPE, n=5, reg=PLASTER, k=2)
    for i in range(n):
        p = f((i+.5)/n); a = R.uniform(-28, 28)
        if i % 5 == 4: rod(mb, p+Vector((0, 0, .01)), p+Vector((.01, 0, -.13)), .011, '#8A4E2C', n=6); continue
        if i % 5 == 2: [leaf_to(mb, R, p, p+Vector((.03*math.cos(q), .02*math.sin(q), -.10)), ('#7E8A4A', '#94985A')) for q in (0, 2, 4)]; continue
        r = R.uniform(.050, .064); m = 12
        with put(mb, p.x, p.y, p.z-r*.8, 90+a):
            for y, fl in ((-.004, 0), (.004, 1)):
                V = [(0, y, 0)]+[(q*r*math.cos(6.2832*j/m), y, q*r*math.sin(6.2832*j/m)) for q in (.80, .88, 1.) for j in range(m)]; F = [(0, 1+j, 1+(j+1) % m) for j in range(m)]+[(1+k*m+j, 1+k*m+m+j, 1+k*m+m+(j+1) % m, 1+k*m+(j+1) % m) for k in (0, 1) for j in range(m)]; F = [g[::-1] for g in F] if fl else F
                with tint(mb, '#FFFFFF'): mb.t = None; Y_, W_c, K = hx('#E8B83A'), hx('#F6E9BE'), hx('#D29A22'); mb.add(V, F, [uv(PLASTER, .4, .4)]*len(V), [W_c]+[Y_ if j % 2 else tuple(.86*q for q in Y_) for j in range(m)]+[W_c]*m+[K]*m, smooth=False)
    return mb
def k48_wash(R, w=1.25, d=.56, h=.62):
    """Lavatoio di pietra dei limoni: acqua, frutti a galla, spazzola; lo scolo cade nel secchio."""
    mb = MB(); st = ('#C9BA9C', '#BCAC8E', '#D4C6AA'); [stone_box(mb, R, (x, -d/2, .15), (.22, d-.06, .30), st[1], .02) for x in (-w*.33, w*.33)]
    for c, s in (((0, -.045, h-.16), (w, .09, .32)), ((0, -d+.045, h-.16), (w, .09, .32)), ((-w/2+.045, -d/2, h-.16), (.09, d-.18, .32)), ((w/2-.045, -d/2, h-.16), (.09, d-.18, .32)), ((0, -d/2, h-.29), (w-.18, d-.18, .06))): stone_box(mb, R, c, s, R.choice(st), .018)
    o = getattr(mb, 'cls', None); mb.cls = (0., .12)
    with tint(mb, '#7FA8A0'): sheet(mb, lambda u, v: Vector((lerp(-w/2+.09, w/2-.09, u), lerp(-d+.09, -.09, v), h-.075+.004*math.sin(u*19+v*7))), 12, 6, PLASTER, lambda u, v: .85+.15*n3((u*6, v*4, 1), 1.), lambda u, v: (u, v))
    mb.cls = o; [k48_lemon(mb, R, R.uniform(-w/2+.16, w/2-.16), R.uniform(-d+.15, -.15), h-.125, .040) for _ in range(13)]
    rod(mb, (w/2-.02, -d*.5, h-.25), (w/2+.11, -d*.5, h-.28), .020, BRASS, n=10); [k48_lemon(mb, R, -w/2+.10+.09*i, -.05, h, .038) for i in range(3)]; return mb
def k48_jar_gold(mb, R, x, y, z, h=.17, r=.052, cap='#E8DCC0', col='#E08E1C'):
    """Vasetto di marmellata: vetro ambra, cappuccio di tela legato."""
    o = getattr(mb, 'cls', None); mb.cls = GLAZE; turn(mb, [(0, 0, .55), (r*.92, 0, .7), (r, h*.12, .9), (r, h*.62, 1.15), (r*.74, h*.78, 1.1), (r*.74, h*.88, 1)], col, (x, y, z), PLASTER, 12); mb.cls = CLOTH_; turn(mb, [(r*1.02, h*.74, .75), (r*.80, h*.86, .9), (r*.80, h*.96, 1), (0, h, 1.05)], cap, (x, y, z), PLASTER, 12, wob=.07); mb.cls = o; sh_a_torus(mb, (x, y, z+h*.85), r*.80, .005, '#A8432F', 10, 4)
def k48_jam_fill(mb, R, w, k):
    x = -w/2+.08
    while x < w/2-.06: k48_jar_gold(mb, R, x, 0, 0, R.uniform(.15, .20), .050, R.choice(('#E8DCC0', '#C9583E', '#E8DCC0', '#4E72A0')), R.choice(('#E08E1C', '#D9781A', '#EBAE2E'))); x += .122
def k48_jam_bench(R, w=1.9, d=.56, h=.82):
    """Banco della marmellata: paiolo di rame, imbuto, vasetti da chiudere, tagliere coi limoni aperti, vasi vuoti sotto."""
    mb = MB(); tn = '#A8703E'; merge(mb, p_table(R, w, d, h, tn, low=True), 0, -d/2); B = lambda x, y, z=h: (x, y-d/2, z); x, y = -.52, .02
    turn(mb, [(0, 0, .5), (.17, .005, .7), (.215, .06, .95), (.235, .17, 1), (.250, .185, 1.1), (.238, .188, 1), (.215, .16, .6), (.21, .13, .5)], COPPER, B(x, y, h+.012), PLASTER, 26); o = getattr(mb, 'cls', None); mb.cls = (0., .15); turn(mb, [(.214, .135, .9), (.10, .142, 1.05), (0, .143, 1.1)], '#D97E16', B(x, y, h+.012), PLASTER, 22, wob=.03); mb.cls = o
    [ring_rod(mb, B(x+s_*.265, y, h+.155), .045, .009, '#A9793C', 10, 'y') for s_ in (-1, 1)]; tube(mb, [B(x+.05, y, h+.13), B(x+.15, y+.02, h+.28), B(x+.27, y+.05, h+.42)], .012, col='#8A5A34', n=7, reg=W_PAINT[1]); turn(mb, [(.27, 0, .7), (.27, .010, 1), (0, .012, 1)], '#D9C08A', B(x, y), THATCH, 20)
    for i in range(5): k48_jar_gold(mb, R, *B(-.12+.125*i, .15), .18, .050, ('#E8DCC0', '#C9583E')[i % 2])
    for i in range(2): o = getattr(mb, 'cls', None); mb.cls = GLAZE; turn(mb, [(0, 0, .55), (.048, 0, .7), (.050, .02, .9), (.050, .11, 1.15), (.037, .14, 1), (.042, .155, 1), (.034, .15, .7), (.034, .11, .5), (0, .105, .9)], ('#E08E1C', '#C9C8AE')[i], B(-.10+.14*i, -.02), PLASTER, 14); mb.cls = o
    turn(mb, [(.008, .11, .6), (.010, .17, .8), (.065, .235, 1), (.060, .236, .8), (.008, .18, .5)], BRASS, B(-.10, -.02), PLASTER, 14)
    box(mb, R, B(.58, -.04, h+.014), (.44, .28, .028), '#D9B078', 0, Matrix.Rotation(.10, 4, 'Z'), .008)
    for x_, y_, a in ((.48, .00, 0), (.60, -.06, 60)):                                             # mezzi limoni, taglio in su
        turn(mb, [(0, .028, .7), (.030, .034, .8), (.043, .064, 1), (.043, .070, 1)], '#EBC832', B(x_, y_, h), PLASTER, 14); turn(mb, [(.043, .070, 1), (.036, .0705, 1)], '#F6EFD2', B(x_, y_, h), PLASTER, 14); turn(mb, [(.036, .0705, .92), (.004, .0715, 1.08), (0, .0715, 1)], '#EFD56A', B(x_, y_, h), PLASTER, 14)
    knife(mb, R, *B(.70, .02, h+.03), 70); [k48_lemon(mb, R, *B(.80+.05*(i % 2), .06-.08*i, h), .040) for i in range(3)]
    for i in range(6): turn(mb, [(0, 0, .5), (.052, 0, .7), (.054, .13, 1), (.040, .17, 1), (.044, .19, 1.05), (.036, .185, .6)], '#B9C2AE', B(-.72+.13*i, .04, .225), PLASTER, 12)
    [k48_lemon(mb, R, *B(.45+.09*(i % 4), -.08+.09*(i//4), .222), .042) for i in range(12)]; return mb
def k48_crates(R):
    """Le cassette appena arrivate dal limoneto: due colme, una di traverso in cima mezza vuota."""
    mb = MB()
    for x, y, z, a, k in ((0, 0, 0, 0, 0), (0, 0, .25, 4, 16), (.52, .02, 0, -5, 14)):
        with put(mb, x, y, z, a):
            for sx in (-1, 1): [box(mb, R, (0, sx*.165, .05+.085*i), (.46, .016, .074), ('#C99E62', '#B88A4E')[i % 2], 0, bev=.004) for i in range(3)]; [box(mb, R, (sx*.225, 0, .05+.085*i), (.016, .32, .074), '#BE9256', 1, bev=.004) for i in range(3)]; [box(mb, R, (sx*.205, y_, .13), (.034, .034, .25), '#9A6E3C', 2, bev=.004) for y_ in (-.145, .145)]
            box(mb, R, (0, 0, .012), (.44, .32, .016), '#A87C46', 0, bev=.003)
            for i in range(k): k48_lemon(mb, R, -.16+.082*(i % 5)+R.uniform(-.01, .01), -.105+.10*((i//5) % 3), .16+.03*(i//5 > 1)+R.uniform(0, .015), .043)
            if k: [k48_twig(mb, R, (R.uniform(-.15, .15), R.uniform(-.1, .1), .22), (R.uniform(-1, 1), R.uniform(-1, 1), .5), .12, 5, .09) for _ in range(3)]
    return mb
def k48_picker(R):
    """Pioli vicino alla porta: cappello, borsa da raccolta con la bocca di cuoio, cesoie col manico rosso."""
    mb = MB(); box(mb, R, (0, -.02, 0), (.98, .036, .09), '#8A5A34', 0, bev=.010); [rod(mb, (x, -.03, 0), (x, -.12, .02), .012, '#C08C52', n=8, reg=W_PAINT[1]) for x in (-.36, 0, .36)]; o = getattr(mb, 'cls', None)
    with evh_face(mb, -.36, -.07, -.10): turn(mb, [(.19, .0, .7), (.195, .008, 1), (.105, .020, 1), (.095, .09, 1), (.065, .11, 1), (0, .115, 1)], '#DDB65C', reg=THATCH, n=20); turn(mb, [(.104, .022, .9), (.107, .027, 1), (.100, .050, .9)], '#4E72A0', reg=PLASTER, n=20)
    mb.cls = CLOTH_; tube(mb, [(-.12, -.10, -.36), (-.04, -.115, -.12), (.0, -.125, .015), (.04, -.115, -.12), (.13, -.10, -.36)], .014, col='#8A5A34', n=6, reg=PLASTER); soft(mb, (0, -.11, -.72), (.36, .17, .40), '#D9C08E', 3.2, .07, 18, 9); mb.cls = o; [k48_lemon(mb, R, x, -.12, -.365, .038) for x in (-.09, .0, .09)]
    for s_ in (-1, 1): tube(mb, [(.36+s_*.030, -.09, -.02), (.36+s_*.050, -.09, -.10), (.36+s_*.012, -.09, -.17)], .010, col='#A8362E', n=6, reg=PLASTER); seg(mb, R, (.36+s_*.012, -.09, -.17), (.36-s_*.022, -.09, -.28), (.026, .006), STEEL, .002)
    return mb
def k48_orchard_ladder(R, H=2.35):
    """Scala da frutteto stretta in cima, appoggiata al muro."""
    mb = MB(); n = 8; y = lambda t: lerp(-.42, -.04, t); w = lambda t: lerp(.27, .07, t); [rod(mb, (s_*w(0), y(0), 0), (s_*w(1), y(1), H), .026, '#A8733E', .020, 9, W_PAINT[1]) for s_ in (-1, 1)]; [rod(mb, (-w(t)-.03, y(t), H*t), (w(t)+.03, y(t), H*t), .015, '#C9985A', n=7, reg=W_PAINT[1]) for t in ((i+.7)/n for i in range(n))]; return mb
def k48_wardrobe(R, w=1.02, d=.46, H=1.92):
    """Armadio delle bambine, dipinto dal padre: un ramo di limoni che gira sulle ante; una e' rimasta socchiusa."""
    mb = MB(); c, tr, cr = '#4E7E86', '#3A626A', '#EBDDB8'; [box(mb, R, (s_*(w/2-.02), -d/2, H/2), (.04, d, H-.10), c, 2, bev=.008) for s_ in (-1, 1)]; box(mb, R, (0, -.012, H/2), (w-.06, .02, H-.14), '#7E5636', 2, bev=.003); box(mb, R, (0, -d/2, .11), (w+.04, d+.03, .10), tr, 0, bev=.014); [soft(mb, (s_*(w/2-.07), y, 0), (.10, .10, .07), tr, 2.4, 0, 10, 6) for s_ in (-1, 1) for y in (-d+.07, -.07)]
    box(mb, R, (0, -d/2, H-.06), (w+.08, d+.05, .07), tr, 0, bev=.016); cut_shape(mb, [(-w/2, H-.03), (w/2, H-.03), (w/2-.05, H+.05), (.20, H+.09), (0, H+.17), (-.20, H+.09), (-w/2+.05, H+.05)], -d-.004, .035, c); [k48_lemon(mb, R, x, -d-.02, H+.02, .030) for x in (-.05, .05)]
    box(mb, R, (0, -d/2, .62), (w-.08, d-.04, .025), '#A8733E', 0, bev=.004); folded(mb, R, -.22, -.24, .635, .36, .28, 5); rod(mb, (-w/2+.04, -d/2, 1.66), (w/2-.04, -d/2, 1.66), .013, '#A8733E');
    for x, L, col in ((.10, .78, '#C9583E'), (.20, .86, '#E8DCC0'), (.31, .80, '#E2B83A'), (.40, .70, '#7E9AA8')):
        with put(mb, x, -d/2, 1.64, 80): drape(mb, .30, L, col, 0, 0, 1, .03, x*9)
    def leaf_door(m, s_):
        W = w/2-.03; X = lambda q: s_*(q-W/2); box(m, R, (0, 0, .93), (W, .030, 1.58), c, 2, bev=.008); [box(m, R, (0, -.014, z), (W-.07, .014, .62), cr, 2, bev=.008) for z in (.55, 1.32)]
        for z0 in (.28, 1.05):
            P = [(X(.10), -.026, z0), (X(.26), -.027, z0+.14), (X(.16), -.027, z0+.30), (X(.30), -.027, z0+.50)]; tube(m, P, .007, .004, '#7A5A34', 5, PLASTER, 4)
            for x, z, a in ((.20, .08, 1), (.25, .17, -1), (.21, .23, 1), (.16, .32, -1), (.22, .40, 1), (.27, .46, -1), (.14, .05, -1)): p = Vector((X(x), -.028, z0+z)); q = p+Vector((s_*a*.085, -.002, .055)); t = Vector((-(q-p).z, 0, (q-p).x))*.30; tint_poly(m, [p, p.lerp(q, .5)-t*(1 if s_*a > 0 else 1), q, p.lerp(q, .5)+t], K48_LEAF[int(z*50) % 4])
            for x, z in ((.30, .11), (.11, .23), (.30, .36)): soft(m, (X(x), -.030, z0+z-.03), (.052, .014, .070), '#E8C230', 2, 0, 9, 7)
        soft(m, (s_*(W/2-.04) if s_ < 0 else -W/2+.04, -.032, .94), (.035, .035, .035), BRASS, 2, 0, 9, 6)
    m = MB(); leaf_door(m, 1); merge(mb, m, -w/4+.004, -d-.012); m = MB(); m2 = MB(); leaf_door(m, -1); merge(m2, m, -(w/2-.03)/2, 0); merge(mb, m2, w/2-.02, -d-.012, 0, 52); return mb
def k48_graft(mb, R):
    """Tavoletta degli innesti: un tronco, tre rami, un filo di colore diverso per ogni figlia e per la nonna."""
    box(mb, R, (0, 0, .008), (.30, .38, .016), '#C99A62', 1, bev=.004)
    with tint(mb, '#F2E6C8'): quad(mb, [(-.125, -.165, .0175), (.125, -.165, .0175), (.125, .165, .0175), (-.125, .165, .0175)], PLASTER, 1.)
    T = lambda P, r, c: tube(mb, [(x, y, .0195) for x, y in P], r, r*.6, c, 5, PLASTER, 3); T([(0, -.14), (.006, -.05), (0, .02)], .007, '#7A5A3A')
    for (P, c) in (([(0, .0), (-.05, .05), (-.085, .12)], '#C9583E'), ([(0, .02), (.005, .08), (0, .145)], '#4E72A0'), ([(0, -.01), (.05, .04), (.09, .10)], '#D9A23A')): T(P, .004, '#7A5A3A'); x, y = P[1]; ring_rod(mb, (x, y, .021), .009, .0028, c, 8); e = Vector((*P[2], .021)); [leaf_to(mb, R, e, e+Vector((.030*math.cos(a), .030*math.sin(a), .001)), K48_LEAF) for a in (.3, 1.6, 2.8)]; soft(mb, (e.x, e.y-.022, .019), (.020, .026, .006), '#E8C230', 2, 0, 8, 5)
def k48_graft_up(mb, R):
    """La stessa tavoletta appesa al muro, accanto al focolare."""
    with put(mb, 0, 0, 0, 0, 90): k48_graft(mb, R)
    tube(mb, [(-.10, -.008, .18), (0, -.006, .26), (.10, -.008, .18)], .004, col=ROPE, n=5, reg=PLASTER); rod(mb, (0, .01, .258), (0, -.03, .262), .008, IRONC, n=7)
def k48_sprout(mb, R):
    """Il primo seme piantato dalla piu' piccola: una tazza sbeccata, due foglie, uno stecco col nastro."""
    mug(mb, 0, 0, 0, '#4E72A0', 1.25); turn(mb, [(.048, .100, .8), (0, .108, 1)], '#5E4230', reg=PLASTER, n=12); tube(mb, [(0, 0, .10), (.006, 0, .15), (0, .004, .20)], .0035, .002, '#7E9A4A', 5, PLASTER); [leaf_to(mb, R, Vector((0, .003, z)), Vector((.055*math.cos(a), .055*math.sin(a), z+.03)), K48_LEAF) for z, a in ((.20, .4), (.20, 3.4), (.16, 1.9), (.17, 5.2))]; rod(mb, (-.02, .01, .09), (-.024, .012, .26), .003, '#B98A52', n=5); k48_ribbon(mb, [(-.024+.013*i, .010, .245-.004*i*i) for i in range(5)], .016, '#C9583E')
def k48_lemon_boat(mb, R):
    """Barchetta: mezzo limone secco, uno stecco, una foglia per vela."""
    turn(mb, [(0, 0, .6), (.030, .006, .8), (.050, .035, 1), (.052, .046, 1), (.044, .044, .8), (.030, .018, .6), (0, .014, .6)], '#D9A62A', reg=PLASTER, n=16); rod(mb, (0, 0, .014), (0, 0, .15), .003, '#A8733E', n=5); f = lambda u, v: Vector((.050*math.sin(3.1416*v)*(2*u-1), -.018*math.sin(3.1416*u), .055+.085*v)); tn = tint(mb, '#6A9444'); tn.__enter__(); both_sheet(mb, f, 6, 6, .001); tn.__exit__(None, None, None)
def k48_low_fire(base):
    """Fuoco da cucina: braci e fiamme basse sotto la pentola, non un falo'."""
    return lambda mb, R, h=.3, w=.16, k=3: base(mb, R, h*(.52 if h > .45 else 1.), w*(.85 if h > .45 else 1.), k)
a40_swap('house_courtyard', flame=k48_low_fire(flame))
def k48_backsplash(R, L=3.3, z=.866):
    """Paraschizzi di pietra dietro il piano: due corsi bassi per tutto il banco, lastre alte dietro il fuoco. Stessa origine del focolare."""
    mb = MB(); cs = ('#C2B092', '#B4A284', '#CDBC9E', '#A89678'); x0, xa, xb = -L/2, -1.28, .04
    for j in range(2):
        for lo, hi, n in ((x0, xa, 1), (xb, L/2, 5)): [a40_brick(mb, R, (lerp(lo, hi, (i+.5)/n), -.045, z+.09+.175*j), ((hi-lo)/n-.005, .055, .170), cs[(i+2*j) % 4], 0, S_PAINT[0], .012) for i in range(n)]
    [a40_brick(mb, R, (lerp(xa, xb, (i+.5)/3), -.055, z+.32), ((xb-xa)/3-.006, .060, .63), tuple_hex(cs[i], .80), 0, S_PAINT[0], .014) for i in range(3)]; box(mb, R, ((xb+L/2)/2, -.050, z+.375), (L/2-xb, .085, .035), '#B8623E', 0, bev=.010); return mb
@enrich('house_courtyard')
def _(rm, R, F):                                                                                        # la gelata e' vicina: il limone e' rientrato e la marmellata va chiusa stasera
    [k48_drop(rm, n, i) for n, i in (('big_jar', 1), ('big_jar', 0), ('shelf', 2), ('shelf', 0), ('drying_pole', 0), ('-', 5), ('wall_lantern', 2), ('bucket', 0), ('stool', 0), ('crate', 1), ('-', 15), ('bench', 1), ('bench', 0), ('crate', 0), ('-', 15))]; at = lambda p, X, Y, rz=0, z=0., g='Base', solid=True: k48_at(rm, p, X, Y, rz, z, g, solid)
    at(k48_lemon_tree(R), -1.02, 3.56, 8, 0, 'Base', .84); at(p_wall_lantern(R), -2.12, 4.38, 0, 1.78, 'WallBack', False);
    b = rm.g['Base']; m = MB(); [leaf_to(m, R, Vector((x, y, .008)), Vector((x+.09*math.cos(a), y+.09*math.sin(a), .016)), K48_LEAF) for x, y, a in ((R.gauss(0, .55), R.gauss(-.35, .40), R.uniform(0, 6.28)) for _ in range(16))]; k48_lemon(m, R, .52, -.72, .004, .043); k48_lemon(m, R, -.38, -.92, .004, .040); at(m, -1.02, 3.56, 0, 0, 'Base', False)
    at(k48_wash(R), -4.90, -2.62, 90); at(p_bucket(R, .17, .28, '#5E4630'), -4.58, -1.80); at(p_shelf(R, 1.36, 2, .20, .33, '#8A5A36', k48_jam_fill), -4.90, -2.60, 90, 1.38, 'WallLeft', False)
    at(k48_jam_bench(R), -2.60, -4.40, 180); at(k48_crates(R), -.92, -4.14, 180); at(k48_orchard_ladder(R), -.16, -3.62, -90, 0, 'Base', False); at(k48_picker(R), -.86, -4.38, 180, 1.78, 'WallFront', False)
    at(p_wall_lantern(R), -1.56, -4.41, 180, 1.70, 'WallFront', False); [at(k48_slices(R, 4.70, s_, 30), -2.53, y, 0, 2.80, 'WallBack', False) for y, s_ in ((-1.35, .30), (-.78, .24))]; p = next(q for q in rm.pieces if q['nome'] == 'masonry_hearth')['at'].copy(); rm.put(k48_backsplash(R), p.x, p.y, 90, 0, 'Base', False); at(k48_wardrobe(R), 4.90, 1.30, -90)
    at(p_bench(R, 1.9, .30, .44, '#8A5A34'), -2.84, -.42, 90); m = MB(); prop(m, 'chart', 'k48_innesti', k48_graft_up, 0, -.004, 0); at(m, -4.91, -.72, 90, 1.36, 'WallLeft', False); m = MB(); prop(m, 'keepsake', 'k48_seme', k48_sprout, .80, -.42, .822, 0); prop(m, 'dried', 'k48_scorze', lambda q, Q: (bowl(q, 0, 0, 0, .095, '#4E72A0'), [tube(q, [(.045*math.cos(a), .045*math.sin(a), .040), (.02*math.cos(a+1), .02*math.sin(a+1), .062), (-.045*math.cos(a+.4), -.045*math.sin(a+.4), .050)], .006, col=('#E8B83A', '#D9861E')[i % 2], n=5, reg=PLASTER, k=3) for i, a in enumerate(.7*q_ for q_ in range(9))]), .22, -.46, .822); at(m, -2.60, -4.40, 180, 0, 'Base', False)
    m = MB(); prop(m, 'toy', 'k48_barca', k48_lemon_boat, 0, 0, 0, 40); at(m, -4.86, -3.10, 0, .62, 'Base', False)
    l = rm.lights[2]; l['pos'] = [l['pos'][0]-.95, 1.75, l['pos'][2]]; rm.lights[4]['energy'] *= 1.5; rm.light('omni', (-1.24, -2.95, 1.40), '#FFB45E', 1.5, 3.6); k48_keep_takes(rm)
k48_theme('house_courtyard', 'spoon rag bowl crumbs jar folded', 'leaves leaves straw')
# ---------- casa onda: i liutai
def k48_neck(x):
    """Quota della mensola dell'arpa: la stessa onda del tetto."""
    K = ((-.52, 2.03), (-.30, 1.84), (-.02, 1.76), (.24, 1.87), (.46, 1.90), (.66, 1.66)); i = max(k for k in range(len(K)-1) if K[k][0] <= max(K[0][0], x)); (a, p), (c, q) = K[i], K[i+1]; m = lambda k: 0 if k in (0, len(K)-1) else (K[k+1][1]-K[k-1][1])/(K[k+1][0]-K[k-1][0]); t = (x-a)/(c-a); h = c-a
    return (2*t**3-3*t*t+1)*p+(t**3-2*t*t+t)*h*m(i)+(-2*t**3+3*t*t)*q+(t**3-t*t)*h*m(i+1)
def k48_harp(R):
    """L'arpa a onda sul suo tornio: colonna che finisce in cresta, mensola ondulata, meta' delle corde ancora da montare."""
    mb = MB(); red, sp, dk = '#A85E2C', '#DCAE68', '#6E3A20'; z0 = .11; turn(mb, [(.70, 0, .5), (.74, .02, .9), (.74, .085, 1), (.70, .105, 1), (0, .11, 1)], '#9A6A3C', reg=W_PAINT[1], n=36); sh_a_torus(mb, (0, 0, .055), .745, .016, '#C9A45E', 36, 5); [box(mb, R, (0, y, .112), (2*math.sqrt(.68**2-(abs(y)+.06)**2), .150, .010), ('#B8824A', '#A8733E')[i % 2], 0, bev=.003) for i, y in enumerate((-.48, -.32, -.16, 0, .16, .32, .48))]
    with put(mb, -.03, 0, z0):
        box(mb, R, (-.44, 0, .07), (.36, .40, .13), red, 0, bev=.030); [soft(mb, (-.44+sx*.15, sy*.19, 0), (.11, .11, .07), dk, 2.4, 0, 10, 6) for sx in (-1, 1) for sy in (-1, 1)]
        A, B = Vector((-.40, 0, .13)), Vector((.66, 0, 1.68)); d = (B-A).normalized(); n = Vector((-d.z, 0, d.x)); S = []                          # cassa: doghe bombate dietro, tavola chiara davanti
        for i in range(11):
            t = i/10; c = A.lerp(B, t); w, h = lerp(.185, .070, t), lerp(.135, .055, t); S.append([c+Vector((0, w*math.cos(a), 0))-n*h*math.sin(a) for a in (3.1416*j/10 for j in range(11))])
        k48_loft(mb, [s[::-1] for s in S], red, sh=lambda i, j: (1., .82)[j % 2])
        with tint(mb, sp): V = [p for i in range(11) for p in ((lambda t: [A.lerp(B, t)+Vector((0, s_*lerp(.190, .074, t), 0))+n*.007 for s_ in (-1, 1)])(i/10))]; mb.add(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(10)], [uv(W_PAINT[1], .1+.08*(i//2), .2+.5*(i % 2)) for i in range(22)], [1.]*22, smooth=False)
        for s_ in (-1, 1): tube(mb, [A.lerp(B, t)+Vector((0, s_*lerp(.186, .072, t), 0))+n*.010 for t in (0, .5, 1)], .008, col=dk, n=5, reg=PLASTER, k=2)
        for t in (.22, .42, .60):                                                                  # aperture a goccia
            for s_ in (-1, 1): c = A.lerp(B, t)+Vector((0, s_*lerp(.10, .045, t), 0))+n*.0095; P = [c+d*(.045*math.cos(a)+.012*math.cos(2*a))+Vector((0, .020*math.sin(a), 0)) for a in (6.2832*q/10 for q in range(10))]; tn = tint(mb, '#2E1C12'); tn.__enter__(); mb.add(P, [tuple(range(10)), tuple(range(10))[::-1]], [uv(PLASTER, .4, .4)]*10, [.8]*10, smooth=False); tn.__exit__(None, None, None)
        X = [lerp(-.50, .70, i/22) for i in range(23)]; S = []
        for i, x in enumerate(X): e = .01; g = Vector((2*e, 0, k48_neck(min(.659, x+e))-k48_neck(x-e))).normalized(); u = Vector((-g.z, 0, g.x)); c = Vector((x, 0, k48_neck(min(.66, x)))); a_ = lerp(.062, .050, i/22); S.append([c+u*a_*q+Vector((0, w*.036, 0)) for q, w in ((-1, -.6), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -.6), (.6, -1), (-.6, -1))])
        k48_loft(mb, S, red); [tube(mb, [Vector((x, -.040, k48_neck(min(.66, x))-.035)) for x in X[1:21:3]], .006, col=BRASS, n=5, reg=PLASTER, k=3)]
        tube(mb, [(-.53, 0, .12), (-.60, 0, .55), (-.645, 0, 1.05), (-.61, 0, 1.55), (-.525, 0, 1.98)], .062, .050, red, 12, W_PAINT[1], 6); [tube(mb, [(-.53-.115*math.sin(3.1416*min(1, max(0, (z-.12)/1.9)))+(.060)*math.cos(z*9+q), .060*math.sin(z*9+q), z) for z in (.30+.075*i for i in range(20))], .007, col='#D9A84A', n=5, reg=PLASTER, k=1) for q in (0, 3.1416)]
        P = [(-.525, 0, 1.96)]+[(-.40+r_*math.cos(a), 0, 2.18+r_*math.sin(a)) for a, r_ in ((3.3-.52*i, .165*(1-i/17)) for i in range(16))]; tube(mb, P, .058, .016, red, 10, W_PAINT[1], 3); tube(mb, [(x, -.046*(1-i/20), z) for i, (x, _, z) in enumerate(P[1:14])], .009, .005, '#3E8A88', 5, PLASTER, 3)        # la cresta
        for a in (2.9, 2.2, 1.5): tube(mb, [(-.40+.19*math.cos(a), 0, 2.18+.19*math.sin(a)), (-.40+.25*math.cos(a+.1), 0, 2.18+.25*math.sin(a+.1)), (-.40+.275*math.cos(a-.15), 0, 2.18+.275*math.sin(a-.15))], .022, .006, red, 7, W_PAINT[1], 3)
        for i in range(24):
            x = lerp(-.36, .60, i/23); zt = k48_neck(x)-.012; t = (x-A.x)/(B.x-A.x); zb = lerp(A.z, B.z, t)+.018; rod(mb, (x, -.062, zt+.02), (x, .058, zt+.02), .0065, '#A9793C', n=6); box(mb, R, (x, .066, zt+.02), (.007, .018, .018), BRASS, bev=.001)
            if i >= 9: rod(mb, (x, -.048, zt+.015), (x, 0, zb), .0030, ('#EFE3C4', '#EFE3C4', '#B8342A', '#EFE3C4', '#EFE3C4', '#34507E', '#EFE3C4')[i % 7], n=4)
            elif i % 3 == 1: tube(mb, [(x, -.050, zt+.01), (x+.02, -.062, zt-.14), (x-.03, -.055, zt-.26), (x+.025, -.06, zt-.36)], .0028, col='#EFE3C4', n=4, reg=PLASTER, k=4); sh_a_torus(mb, (x+.02, -.06, zt-.40), .038, .004, '#EFE3C4', 12, 4, 'y')
    curls(mb, R, .30, -.45, .118, .35, 16); prop(mb, 'resin', 'k48_pece', lambda q, Q: (soft(q, (0, 0, 0), (.075, .055, .035), '#C9781E', 4, .06, 12, 7), box(q, Q, (0, 0, .006), (.10, .075, .010), '#7E4E2C', bev=.002)), .46, -.30, .116, 25); return mb
def k48_bowl_back(mb, R, L, W, D, cols, face=False, rev=False):
    """Guscio di liuto a doghe, appeso per la punta: origine in alto, pancia verso -Y. face = tavola gia' incollata; rev = in piedi sul fondo, col manico in alto."""
    n = 9; p0 = lambda v: math.sin(3.1416*min(1, .03+.97*v)**.72)**.80 if v < 1 else 0; pr = (lambda v: p0(1-v)) if rev else p0; f = lambda u, v: Vector((W/2*pr(v)*math.sin(1.5708*(2*u-1)), -.02-D*pr(v)*math.cos(1.5708*(2*u-1)), -L*v))
    if face:
        P = [(W/2*pr(i/18), -L*i/18) for i in range(19)]; cut_solid(mb, [(-x, z) for x, z in P[1:]]+[(x, z) for x, z in P[::-1]], -.05, .022, '#E2BC78'); tn = tint(mb, '#4A2A1A'); tn.__enter__(); P = [(0, -.0515, -L*.47)]+[(W*.13*math.cos(6.2832*i/16), -.0515, -L*.47+W*.13*math.sin(6.2832*i/16)) for i in range(16)]; mb.add(P, [(0, 1+i, 1+(i+1) % 16) for i in range(16)], [uv(PLASTER, .4, .4)]*17, [.7]*17, smooth=False); tn.__exit__(None, None, None); [ring_rod(mb, (0, -.053, -L*.47), W*q, .004, c, 16, 'y') for q, c in ((.145, '#8E3E2A'), (.175, '#C9973E'))]; box(mb, R, (0, -.058, -L*.80), (W*.42, .016, .020), '#5E3420', 0, bev=.003); return
    for i in range(n):
        with tint(mb, cols[i % len(cols)]): sheet(mb, lambda u, v: f((i+.04+.92*u)/n, v), 1, 12, W_PAINT[1], 1., lambda u, v: (v, .2+.3*u), flip=True)
    with tint(mb, '#3A2418'): sheet(mb, lambda u, v: f(u, v)+Vector((0, .004, 0)), 12, 12, PLASTER, .6, flip=True)
def k48_body_row(R):
    """I gusci in fila, dal piu' piccolo al piu' grande, appesi a una stecca curva come il tetto: colla di ieri, tavola di oggi."""
    mb = MB(); w = 2.35; zc = lambda x: .10*math.cos(x*2.4); S = [[(x, y, zc(x)+z) for y, z in ((-.045, -.035), (-.045, .035), (0, .035), (0, -.035))] for x in (lerp(-w/2, w/2, i/16) for i in range(17))]; k48_loft(mb, [s[::-1] for s in S], '#7A4A2A')
    for i, (L, W, D, c, fc) in enumerate(((.36, .21, .10, ('#C98A4A', '#7E3E24'), False), (.44, .26, .12, ('#8A4A2A', '#D9A860'), False), (.52, .31, .14, None, True), (.60, .36, .17, ('#A8602E', '#E0B878', '#6E3420'), False), (.70, .43, .20, ('#C98A4A', '#8E4A28'), False))):
        x = (-.98, -.66, -.27, .20, .74)[i]
        with put(mb, x, -.03, zc(x)-.10): rod(mb, (0, .02, .09), (0, -.07, .11), .011, BRASS, n=7); tube(mb, [(0, -.055, .10), (.012, -.05, .04), (0, -.045, -.02)], .006, col=ROPE, n=5, reg=PLASTER); k48_bowl_back(mb, R, L, W, D, c, fc)
    return mb
def k48_luthier_bench(R, w=1.75, d=.60, h=.82):
    """Banco del liutaio: la fascia piegata chiusa nella forma con otto morsetti, colla, pialletto, trucioli."""
    mb = MB(); merge(mb, p_table(R, w, d, h, '#A8733E', low=True), 0, -d/2); G = lambda a, k=1.: (-.22+k*(.235+.055*math.cos(2*a)+.028*math.cos(a))*math.cos(a), -d/2-.02+k*(.235+.055*math.cos(2*a)+.028*math.cos(a))*.70*math.sin(a)); n = 40
    deck_slab(mb, [G(6.2832*i/n, .90) for i in range(n)], h+.001, .030, '#C9A05E'); Z = lambda u, v, k: (lambda p: Vector((p[0], p[1], h+.004+.095*v)))(G(6.2832*u, k))
    for k, fl in ((1., False), (.965, True)):
        with tint(mb, '#D28A48'): sheet(mb, lambda u, v: Z(u, v, k), n, 2, W_PAINT[1], lambda u, v: .8+.2*v, lambda u, v: (tri_wave(u*3), .2+.2*v), flip=fl)
    with tint(mb, '#E2AE6A'): sheet(mb, lambda u, v: Z(u, 1, lerp(1., .965, v)), n, 1, W_PAINT[1], 1.)
    for i in range(8): a = 6.2832*(i+.5)/8; x, y = G(a, .985); [(rod(mb, (x, y, h+.10), (x, y, h+.175), .008, '#8A5A34', n=6), box(mb, R, (x, y, h+.105), (.050, .050, .018), '#6E4428', bev=.004), soft(mb, (x, y, h+.165), (.032, .032, .030), '#B8432F', 2, 0, 8, 5))]
    x = .42; turn(mb, [(0, 0, .5), (.075, 0, .7), (.085, .05, .95), (.080, .10, 1), (.088, .108, 1.1), (.075, .105, .7), (.072, .07, .5), (0, .068, .8)], COPPER, (x, -.17, h), PLASTER, 18); rod(mb, (x+.02, -.17, h+.06), (x+.07, -.13, h+.25), .008, '#B98A52', n=6)
    with put(mb, .56, -.42, h, 24): box(mb, R, (0, 0, .030), (.24, .062, .050), '#B5702E', 0, bev=.010); box(mb, R, (.02, 0, .068), (.012, .040, .06), STEEL, 2, Matrix.Rotation(.6, 4, 'Y'), .002); soft(mb, (-.085, 0, .050), (.05, .03, .06), '#8A4E28', 2.2, 0, 10, 7)
    curls(mb, R, .40, -.34, h+.004, .4, 18); box(mb, R, (0, -.030, h+.20), (w-.06, .035, .075), '#8A5A34', 0, bev=.008); [box(mb, R, (s_*(w/2-.10), -.03, h+.10), (.05, .035, .20), '#8A5A34', 2, bev=.006) for s_ in (-1, 1)]
    for i in range(8): X = -.66+.17*i; rod(mb, (X, -.058, h+.13), (X, -.058, h+.245), .011, ('#C98A4A', '#A8432F', '#D9B070')[i % 3], .013, 8, W_PAINT[1]); box(mb, R, (X, -.058, h+.085), (.018+.004*(i % 3), .005, .09), STEEL, 2, bev=.001)
    for i in range(4): box(mb, R, (-.50+.32*i, -d/2+.03*(i % 2), .243), (.30, .34, .020), ('#D9B070', '#8E4A28', '#E2C48E', '#A8602E')[i], 0, bev=.003)
    return mb
def k48_tonewood(R, w=1.30):
    """Legno da risonanza in piedi nella rastrelliera: spicchi d'abete, acero e noce, separati perche' l'aria giri."""
    mb = MB(); [box(mb, R, (s_*w/2, -.18, .52), (.055, .07, 1.04), '#7A4A2A', 2, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (0, y, z), (w, .045, .055), '#7A4A2A', 0, bev=.008) for y, z in ((-.32, .92), (-.05, .92), (-.32, .10))]; [box(mb, R, (s_*w/2, -.18, z), (.05, .32, .05), '#7A4A2A', 1, bev=.008) for s_ in (-1, 1) for z in (.92, .10)]; box(mb, R, (0, -.18, .035), (w, .34, .03), '#8A5A34', 0, bev=.006)
    n = 13
    for i in range(n): x = -w/2+.09+(w-.18)*i/(n-1); H = R.uniform(1.10, 1.62); c = R.choice(('#E6CB92', '#DDBB7A', '#8A4E2C', '#C98A4A', '#5E3A24', '#EAD6A4')); box(mb, R, (x, -.18+.012*(i % 3), .05+H/2), (.026, .20, H), c, 2, Matrix.Rotation(R.uniform(-.05, .05), 4, 'Y'), .003)
    return mb
def k48_runner(R, P, w=.86, C_=('#3E7E80', '#D9C08A', '#C0602E')):
    """Guida tessuta che segue l'onda delle assi, dalla porta all'arpa."""
    mb = MB(); Q = [Vector((*p, 0)) for p in P]; Q = [Q[0]*2-Q[1]]+Q+[Q[-1]*2-Q[-2]]; C = []
    for i in range(len(Q)-3): a, b, c, d = Q[i:i+4]; C += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (j/9 for j in range(9))]
    C.append(Q[-2]); N = []; [N.append((lambda g: Vector((-g.y, g.x, 0)))((C[min(len(C)-1, i+1)]-C[max(0, i-1)]).normalized())) for i in range(len(C))]; o = getattr(mb, 'cls', None); mb.cls = CLOTH_; m = len(C)-1
    for a, b, col in ((-1, -.84, 0), (-.84, -.70, 1), (-.70, .70, 0), (.70, .84, 1), (.84, 1, 0)):
        for i in range(m):
            k = i % 9; c = C_[col] if abs(a) != .70 or a > 0 else (C_[0] if k < 5 else C_[2] if k in (5, 7) else C_[1]) if k != 6 else C_[1]; f = lambda s, j: C[j]+N[j]*s*w/2+Vector((0, 0, .011+.002*math.sin(j*1.7+s*4)))
            with tint(mb, c): mb.add([f(a, i), f(a, i+1), f(b, i+1), f(b, i)], [(0, 1, 2, 3)], [uv(PLASTER, .2+.02*(i % 20), .3), uv(PLASTER, .22+.02*(i % 20), .3), uv(PLASTER, .22+.02*(i % 20), .5), uv(PLASTER, .2+.02*(i % 20), .5)], [.94+.06*(i % 2)]*4, smooth=False)
    for j, g in ((0, -1), (m, 1)): t = (C[1]-C[0] if j == 0 else C[-1]-C[-2]).normalized()*g; [tube(mb, [C[j]+N[j]*s*w/2+Vector((0, 0, .010)), C[j]+N[j]*s*w/2+t*.075+Vector((0, 0, .005))], .005, col='#E2D2AE', n=4, reg=PLASTER, k=1) for s in (-.95+.136*i for i in range(15))]
    mb.cls = o; return mb
def k48_plan(mb, R):
    """Il disegno dell'arpa: solo la curva, la cassa e le corde contate a trattini."""
    with tint(mb, '#EADBB2'): sheet(mb, lambda u, v: Vector((.36*(u-.5), .28*(v-.5), .003+.030*abs(2*u-1)**6)), 12, 4, PLASTER, lambda u, v: .92+.08*math.sin(u*9), lambda u, v: (u, v))
    T = lambda P, r=.0022, c='#5E3420': tube(mb, [(x, y, .0055) for x, y in P], r, col=c, n=4, reg=PLASTER, k=3); T([(-.09, -.10), (-.105, 0), (-.085, .095), (-.05, .075), (0, .062), (.05, .082), (.085, .060)], .003); T([(-.09, -.10), (.085, .060)], .003); [T([(x, lerp(-.10, .060, (x+.09)/.175)+.004), (x, .058)], .0012, '#A8432F' if i % 3 == 0 else '#5E3420') for i, x in enumerate(-.07+.018*q for q in range(8))]
def k48_key(mb, R):
    """La chiave d'accordatura della nonna, consumata dal pollice, sul suo panno rosso."""
    soft(mb, (0, 0, 0), (.19, .13, .022), '#A83A2E', 5, .05, 14, 6); rod(mb, (0, -.045, .030), (0, .035, .030), .0065, BRASS, n=8); box(mb, R, (0, -.050, .030), (.018, .022, .018), '#A9793C', 1, bev=.002); tube(mb, [(-.045, .038, .030), (0, .046, .032), (.045, .038, .030)], .010, col='#C98A4A', n=8, reg=W_PAINT[1])
def k48_kid_lute(mb, R):
    """Il liuto della figlia: una zucca, un bastone, tre corde di spago. Suona davvero."""
    soft(mb, (-.10, 0, 0), (.24, .18, .10), '#D28A2E', 2.1, .05, 16, 9); disc = [(-.10+.075*math.cos(6.2832*i/14), .060*math.sin(6.2832*i/14), .0985) for i in range(14)]; tn = tint(mb, '#EBDDB8'); tn.__enter__(); mb.add(disc, [tuple(range(14))], [uv(PLASTER, .4, .4)]*14, [1.]*14, smooth=False); tn.__exit__(None, None, None); box(mb, R, (.12, 0, .088), (.34, .030, .022), '#8A5A34', 0, bev=.004); [rod(mb, (-.15, y, .108), (.28, y*.8, .102), .0018, '#EFE3C4', n=4) for y in (-.009, 0, .009)]; [rod(mb, (.25+.018*i, -.028, .092), (.25+.018*i, .028, .092), .005, '#C0602E', n=6) for i in range(3)]; box(mb, R, (-.15, 0, .104), (.010, .045, .012), '#5E3420', 1, bev=.001)
def k48_unpetal(rm, C):
    """Toglie i petali posati sui tappeti tondi: allargando la stanza finivano sparsi sul pavimento. C = centri (x, y, raggio)."""
    m = rm.g['Base']; keep = [i for i, f in enumerate(m.f) if not all(.012 < m.v[j][2] < .045 for j in f) or not any(math.hypot(m.v[f[0]][0]-x, m.v[f[0]][1]-y) < q for x, y, q in C) or any(p['g'] == 'Base' and p['a'][0] <= f[0] < p['b'][0] for p in rm.pieces)]
    m.f, m.uv, m.m, m.sm = ([q[i] for i in keep] for q in (m.f, m.uv, m.m, m.sm))
def k48_chair_back(col):
    """Il dietro dello schienale tondo di p_chair, che nasce aperto e da dietro si vede nero."""
    mb = MB()
    with put(mb, 0, .285, 1.0, 0, 90): turn(mb, [(0, -.0150, 1), (.10, -.0150, .95), (.201, -.0142, .85)], col, n=16)
    return mb
def k48_lute_stand(R, w=1.04):
    """Cavalletto dei lavori a meta', fra l'arpa e la tavola: sul panno blu un liuto con la tavola appena incollata e un guscio stretto dalle fasce mentre asciuga."""
    mb = MB(); c = '#7E4A2C'; zt = 1.22; sl = lambda z: -.30*(1-z/zt)
    for s_ in (-1, 1): [seg(mb, R, (s_*w/2, y, 0), (s_*w/2, 0, zt+.05), (.050, .055), c, .012) for y in (-.32, .32)]; box(mb, R, (s_*w/2, 0, .36), (.040, .46, .05), c, 1, bev=.008)
    rod(mb, (-w/2-.06, 0, zt), (w/2+.06, 0, zt), .024, '#A8733E', n=10, reg=W_PAINT[1]); box(mb, R, (0, -.225, .36), (w-.04, .25, .030), '#A8733E', 0, bev=.008); box(mb, R, (0, -.345, .385), (w-.04, .022, .070), c, 0, bev=.006); box(mb, R, (0, .20, .36), (w-.04, .05, .05), c, 0, bev=.008)
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    def f(u, v): t = 2*v-1; q = min(1, abs(t)*1.03); z = zt+.030-q*(.80 if t < 0 else .62)-.012*math.sin(u*9)*q; y = sl(z)+.012 if t < 0 else -sl(z); return Vector(((w-.13)*(u-.5), y*min(1, abs(t)*7)+.014*math.sin(u*23+2*t)*q, z))
    for a, b, k in ((0, .06, '#E8D8B0'), (.06, .94, '#2F62A0'), (.94, 1, '#E8D8B0')):
        with tint(mb, k): both_sheet(mb, lambda u, v: f(u, lerp(a, b, v)), 26, 3 if b-a < .1 else 22, .005)
    mb.cls = o
    with put(mb, -.24, -.180, 1.00, 0, -11):                                                       # liuto: tavola chiara, rosa intagliata, manico; mancano le corde
        with put(mb, 0, -.030, 0, 180): k48_bowl_back(mb, R, .60, .38, .10, ('#A8602E', '#6E3420'), False, True)
        with put(mb, 0, .025, 0): k48_bowl_back(mb, R, .60, .38, .10, None, True, True)
        box(mb, R, (0, -.022, .16), (.058, .036, .46), '#8A4A2A', 2, bev=.008); [box(mb, R, (0, -.043, .02+.055*i), (.060, .006, .006), '#E2C48E', 0, bev=.001) for i in range(6)]; box(mb, R, (0, .010, .43), (.062, .028, .16), '#5E3420', 2, Matrix.Rotation(-.5, 4, 'X'), .006); [rod(mb, (s_*.03, .010+.022*i, .40+.045*i), (s_*.075, .010+.022*i, .40+.045*i), .006, '#D9B070', n=6) for s_ in (-1, 1) for i in range(3)]
    with put(mb, .24, -.175, .97, 0, -11):                                                          # guscio nudo: doghe chiare e scure, tre fasce blu a tenerle strette
        k48_bowl_back(mb, R, .57, .37, .13, ('#E0B878', '#8A4A2A', '#D28A48'), False, True); pr = lambda v: math.sin(3.1416*(.03+.97*(1-v))**.72)**.80
        for v in (.24, .50, .76): tube(mb, [(.187*pr(v)*math.sin(t), -.024-.134*pr(v)*math.cos(t), -.57*v) for t in (lerp(-1.5, 1.5, i/12) for i in range(13))], .010, col='#2F62A0', n=6, reg=PLASTER, k=1); soft(mb, (0, -.034-.134*pr(v), -.57*v-.016), (.036, .024, .032), BRASS, 2.4, 0, 8, 5)
        box(mb, R, (0, -.015, .05), (.050, .032, .16), '#C98A4A', 2, bev=.006)
    return mb
@enrich('house_wavy')
def _(rm, R, F):                                                                                        # l'arpa del raduno dev'essere pronta: meta' delle corde e' tesa, il resto aspetta sul piolo
    [k48_drop(rm, n, i) for n, i in (('shelf', 3), ('shelf', 1), ('shelf', 0), ('rug', 0), ('music_stand', 0), ('drum', 0), ('stool', 0), ('plant_divider', 0), ('trunk', 0), ('logs', 0), ('-', 1), ('-', 6), ('-', 3), ('-', 4))]; k48_unpetal(rm, ((-2.25, -.10, 1.0), (1.95, -1.22, 1.25))); at = lambda p, X, Y, rz=0, z=0., g='Base', solid=True: k48_at(rm, p, X, Y, rz, z, g, solid); b = rm.g['Base']
    at(k48_harp(R), -1.30, 1.92, -6, 0, 'Base', .84); at(k48_runner(R, ((.30, -2.25), (.50, -1.45), (-.02, -.40), (-.30, .45), (-.12, 1.30), (-.62, 2.20)), 1.0), -.50, -1.10, 0, 0, 'Base', False)
    at(k48_lute_stand(R), .92, 1.06, -14, 0, 'Base', .78); at(k48_body_row(R), -5.42, .56, 90, 2.10, 'WallLeft', False); at(k48_luthier_bench(R), -3.55, -3.52, 180); at(k48_tonewood(R), -5.40, -2.82, 90); at(p_stool(R, .18, .52, '#8A5A34', '#B8502E'), -3.25, -2.86); at(p_wall_lantern(R), -3.62, -3.54, 180, 1.70, 'WallFront', False)
    at(p_shelf(R, .95, 2, .20, .34, '#8E5E34', lambda mb, R, w, k: [bowl(mb, -w/2+.14+.22*i, 0, 0, .085, c) if (i+k) % 2 else jar(mb, -w/2+.14+.22*i, 0, 0, c, .15, .055) for i, c in enumerate(('#5E7F96', '#B8593A', '#C98A4A', '#5E8A7A'))]), 1.58, 3.54, 0, 1.38, 'WallBack', False)
    m = MB(); prop(m, 'chart', 'k48_disegno', k48_plan, .10, -.44, .826, -8); prop(m, 'keepsake', 'k48_chiave', k48_key, .74, -.17, .824, 30); prop(m, 'mallet', 'k48_banco', lambda q, Q: mallet(q, Q, 0, 0, 0), -.70, -.44, .822, 70); at(m, -3.55, -3.52, 180, 0, 'Base', False)
    prop(b, 'instrument', 'k48_zucca', k48_kid_lute, 3.10, -.02, .004, 35); at(p_candle_stand(R), -.74, 3.02); m = MB(); curls(m, R, 0, 0, .004, 1.0, 40); curls(m, R, 2.3, 4.2, .004, .8, 22); at(m, -3.5, -2.75, 0, 0, 'Base', False)
    for a, c, d_, t in ((40, '#8A5636', .92, 0), (128, '#A8743E', .92, 0), (222, '#8A5636', .92, 0), (318, '#9A6A3C', 1.0856, 14)): rm.put(k48_chair_back(c), 1.95+d_*math.cos(math.radians(a)), -1.22+d_*math.sin(math.radians(a)), a-90+t, 0, 'Base', False)
    rm.light('omni', (-.56, 2.20, 1.55), '#FFB45E', 1.3, 3.6); rm.lights[5]['pos'] = [-2.62, 1.62, 2.30]; k48_keep_takes(rm)
k48_theme('house_wavy', 'rag spoon bowl crumbs shavings coil', 'leaves shavings leaves')
# ---------- cima della torre: chi legge il tempo per i mietitori
K48T = (Vector((-1.12, -.92, 1.30)), Vector((-3.50, -.82, 1.74)))                                # oculare e bocca del cannocchiale
def k48_tube(R):
    """Il cannocchiale grande: tubo di doghe dipinte di blu, fasce d'ottone, paraluce verso la finestra."""
    mb = MB(); a, b = K48T; o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, a.z)) @ (b-a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = (b-a).length; bl, cr = '#3E608C', '#E6D6AE'
    turn(mb, [(0, 0, .3), (.026, 0, .7), (.040, .012, 1), (.034, .05, .9), (.034, .13, 1), (.052, .135, .8), (.052, .16, 1)], BRASS, reg=PLASTER, n=16); turn(mb, [(.050, .16, .8), (.058, .165, 1), (.058, .62, 1)], cr, reg=W_PAINT[1], n=8); turn(mb, [(.064, .60, .7), (.074, .61, 1), (.074, .67, 1), (.086, .68, .8)], BRASS, reg=PLASTER, n=16)
    turn(mb, [(.088, .67, .8), (.092, .68, 1), (.112, 1.55, 1)], bl, reg=W_PAINT[1], n=8); turn(mb, [(.115, 1.52, .7), (.126, 1.53, 1), (.126, 1.60, 1), (.136, 1.61, .8)], BRASS, reg=PLASTER, n=16); turn(mb, [(.134, 1.60, .8), (.140, 1.61, 1), (.150, L-.16, 1)], bl, reg=W_PAINT[1], n=8); turn(mb, [(.152, L-.18, .7), (.168, L-.17, 1), (.176, L, 1), (.150, L, .8), (.140, L-.10, .3), (0, L-.12, .25)], BRASS, reg=PLASTER, n=20)
    for z, r_ in ((1.02, .104), (1.98, .149)): turn(mb, [(r_-.004, z-.05, .8), (r_+.006, z-.045, 1), (r_+.008, z+.045, 1), (r_-.002, z+.05, .8)], cr, reg=PLASTER, n=8)
    rod(mb, (.07, 0, .30), (.115, 0, .30), .006, BRASS); soft(mb, (.128, 0, .286), (.035, .035, .030), BRASS, 2, 0, 10, 6); mb.M = o; return mb
def k48_sling(R, zb=3.10):
    """Trave di manovra con carrucole e sacchetto di sabbia: il tubo pesa quanto una piuma. Origine sulla trave, asse X."""
    mb = MB(); a, b = K48T; box(mb, R, (0, 0, 0), (5.7, .14, .16), '#7E4E2E', 0, bev=.022); xm = -2.45; y0 = K48T[0].y; P = lambda s: a.lerp(b, s)-Vector((0, -.86, zb)); g = Vector((xm, 0, -.90))
    for x in (xm, 1.45): box(mb, R, (x, 0, -.13), (.05, .05, .14), IRONC, 2, bev=.004); turn_x(mb, (x, 0, -.24), .062, .014, '#A8733E'); [box(mb, R, (x+s_*.030, 0, -.22), (.012, .07, .15), '#8A5A34', 2, bev=.004) for s_ in (-1, 1)]
    seg(mb, R, g+Vector((.42, 0, -.035)), g+Vector((-.42, 0, .035)), (.045, .055), '#8A5A34', .010); tube(mb, [(xm, .010, -.24), (xm, .004, -.55), (xm, 0, -.88)], .011, col=ROPE, n=6, reg=PLASTER, k=2)
    for s, e in ((.36, .40), (.76, -.40)): q = P(s); top = g+Vector((e, 0, -.035*e/.4)); r_ = .125 if s < .5 else .160; [tube(mb, [top, q+Vector((0, s_*r_, .02)), q+Vector((0, s_*r_*.7, -r_*.75)), q+Vector((0, 0, -r_*1.02))], .010, col=ROPE, n=6, reg=PLASTER, k=3) for s_ in (-1, 1)]
    tube(mb, [(xm, -.05, -.20), (-.5, -.055, -.150), (1.45, -.05, -.18)], .010, col=ROPE, n=6, reg=PLASTER, k=4); tube(mb, [(1.45, -.06, -.24), (1.452, -.05, -.45), (1.45, -.04, -.66)], .010, col=ROPE, n=6, reg=PLASTER, k=2); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    turn(mb, [(0, -1.02, .5), (.075, -1.01, .7), (.115, -.93, .95), (.105, -.80, 1), (.05, -.70, .9), (.035, -.67, .8), (.06, -.62, 1), (0, -.63, .7)], '#C9A46A', (1.45, -.04, 0), PLASTER, 14, sm=1, wob=.06); mb.cls = o; sh_a_torus(mb, (1.45, -.04, -.675), .040, .008, '#A8432F', 10, 5); return mb
def k48_crutch(R):
    """Forcella d'appoggio dell'oculare, con le tacche per alzarla."""
    mb = MB(); zt = K48T[0].lerp(K48T[1], .20).z-.075; rod(mb, (0, 0, .04), (0, 0, zt-.10), .030, '#8A5A34', .026, 10, W_PAINT[1]); [box(mb, R, (0, -.028, .52+.075*i), (.030, .012, .012), '#4E3020', 0, bev=.001) for i in range(7)]
    for a in (90, 210, 330): seg(mb, R, (.05*math.cos(math.radians(a)), .05*math.sin(math.radians(a)), .24), (.30*math.cos(math.radians(a)), .30*math.sin(math.radians(a)), .025), (.045, .045), '#7A4A2A', .010)
    tube(mb, [(0, -.12, zt+.09), (0, -.10, zt-.01), (0, 0, zt-.05), (0, .10, zt-.01), (0, .12, zt+.09)], .019, col='#7A4A2A', n=8, reg=W_PAINT[1]); rod(mb, (.02, 0, .80), (.10, 0, .80), .008, BRASS); return mb
K48_FLAG = ('#E2B030', '#3E6A9E', '#B8382C', '#EADFC4', '#4E8A6A', '#D9762E')
def k48_flag_locker(R, w=1.36, d=.36, h=.90):
    """Casellario delle bandiere del tempo, arrotolate per colore; una pende dove l'hanno tirata su stamattina."""
    mb = MB(); c = '#8A5632'; box(mb, R, (0, -d/2, h-.02), (w+.06, d+.05, .045), '#A8733E', 0, bev=.012); [box(mb, R, (s_*(w/2-.02), -d/2, h/2), (.04, d, h-.04), c, 2, bev=.008) for s_ in (-1, 1)]; box(mb, R, (0, -.015, h/2), (w-.06, .025, h-.06), '#5E3A24', 2, bev=.003); nx, nz = 6, 3; cw, ch = (w-.08)/nx, (h-.16)/nz
    [box(mb, R, (0, -d/2, .08+ch*j), (w-.06, d-.02, .022), c, 0, bev=.004) for j in range(nz)]; [box(mb, R, (-w/2+.04+cw*i, -d/2, h/2+.02), (.018, d-.03, h-.14), c, 2, bev=.004) for i in range(1, nx)]; o = getattr(mb, 'cls', None)
    for i in range(nx):
        for j in range(nz):
            x, z = -w/2+.04+cw*(i+.5), .092+ch*j; k = 1 if (i*5+j*3) % 7 == 0 else 2 if j else 3
            for q in range(k):
                r_ = .046; X, Z_ = x+(q-(k-1)/2)*.092 if k < 3 else x+(q % 2-.5)*.092, z+r_+(.078 if q == 2 else 0); X = x if q == 2 else X; mb.cls = CLOTH_; cc = K48_FLAG[i]
                with evh_face(mb, X, -d+.035+.012*q, Z_): turn(mb, [(r_, -.27, .6), (r_, -.004, .9), (r_*.93, .004, 1), (r_*.80, .0, .7), (r_*.62, .006, 1), (r_*.44, .0, .7), (r_*.26, .006, 1), (0, .004, .7)], cc, reg=PLASTER, n=12)
                mb.cls = o; ring_rod(mb, (X, -d+.10, Z_), r_+.002, .004, '#E9DFC2' if i != 3 else '#A8432F', 10, 'y')
    f = lambda u, v: Vector((-.60+.30*u+.02*math.sin(v*5), -d-.012-.018*math.sin(u*7+v*3), h-.23-.42*v)); tn = tint(mb, K48_FLAG[1]); mb.cls = CLOTH_; tn.__enter__(); both_sheet(mb, f, 10, 8, .003); tn.__exit__(None, None, None); mb.cls = o; return mb
def k48_pennants(R, w=2.0):
    """La sagola delle bandierine: una per ogni giorno passato, sole, vento, pioggia, grandine."""
    mb = MB(); f = lambda t: Vector((w*(t-.5), -.09, -.13*4*t*(1-t))); tube(mb, [f(i/10) for i in range(11)], .006, col=ROPE, n=5, reg=PLASTER, k=2); [rod(mb, (s_*w/2, .02, .0), (s_*w/2, -.12, .01), .013, BRASS) for s_ in (-1, 1)]; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for i, c in enumerate((0, 0, 3, 1, 1, 2, 0)):
        a = f((i+.55)/7.2); s = .20
        with tint(mb, K48_FLAG[c]): both_sheet(mb, lambda u, v: Vector((a.x+s*(u-.5)*(1-.86*v), a.y-.02*math.sin(v*4+i), a.z-.27*v)), 4, 6, .002)
        if c in (0, 1): soft(mb, (a.x, a.y-.014, a.z-.12), (.060, .010, .060) if c == 0 else (.030, .010, .066), '#F4E6BE', 2, 0, 9, 6)
    mb.cls = o; return mb
def k48_big_kite(R, W=1.35, H=1.75):
    """L'aquilone di prova per il vento alto: sei lati, nuvola di temporale e sole, due code lunghe. Origine al centro."""
    mb = MB(); P = [(0, H/2), (W/2, H*.24), (W/2, -H*.24), (0, -H/2), (-W/2, -H*.24), (-W/2, H*.24)]; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with put(mb, 0, 0, 0, 0, -58):
        dep = lambda x, z: -.05-.06*(1-abs(x)/(W/2)); C_ = ('#E6B23A', '#3E608C', '#3E608C', '#C0482E', '#3E608C', '#3E608C')
        for y0, fl in ((0, 0), (.006, 1)):
            for i in range(6):
                a, b = P[i], P[(i+1) % 6]; V = [(x, dep(x, z)+y0, z) for x, z in ((0, 0), a, b)]
                with tint(mb, C_[i if i not in (5,) else 0] if i in (0, 5) else C_[i] if i not in (2, 3) else '#C0482E'): mb.add(V, [(0, 2, 1) if not fl else (0, 1, 2)], [uv(PLASTER, .4+.2*x, .4+.2*z) for x, _, z in V], [1.06, .90, .90], smooth=False)
        for x, z, a, b_ in ((-.17, .02, .20, .15), (.06, .10, .25, .21), (.27, .01, .18, .13), (.04, -.04, .36, .09)): evh_shape(mb, evh_ell(x, z, a, b_, 16), dep(x, z)-.012-.004*(a > .24), '#EFE6D0' if a < .3 else '#D9D2C0')
        [evh_shape(mb, [(x-.018, -.20), (x+.022, -.20), (x-.012, -.36), (x-.040, -.36)], dep(x, -.3)-.012, '#8EB4CC') for x in (-.20, -.06, .08, .22)]; evh_shape(mb, evh_ell(0, .55, .10, .10, 14), dep(0, .5)-.010, '#C0482E'); mb.cls = o
        rod(mb, (0, .012, H/2+.03), (0, .012, -H/2-.03), .010, '#B98A52', n=6); [tube(mb, [(-W/2-.02, -.042, z), (0, -.0, z), (W/2+.02, -.042, z)], .008, col='#B98A52', n=6, reg=PLASTER, k=3) for z in (H*.24, -H*.24)]
        E = [mb.M @ Vector((s_*.16, -.05, -H*.42)) for s_ in (-1, 1)]
    q = mb.M.inverted()
    for i, e in enumerate(E): e = q @ e; k48_ribbon(mb, [e+Vector((.07*math.sin(j*.9+i*2), -.05*j, -.115*j+.012*j*j*.5)) for j in range(10)], .07, ('#E6B23A', '#EADFC4')[i], (1, .1, 0))
    [tube(mb, [(x, .15, .42), (x*.8, .22, .70)], .005, col=ROPE, n=4, reg=PLASTER) for x in (-.5, .5)]; return mb
def k48_weather_glass(mb, R):
    """Boccia di vetro col beccuccio: se l'acqua sale nel collo, arriva il temporale."""
    o = getattr(mb, 'cls', None); box(mb, R, (0, 0, .010), (.14, .10, .020), '#7A4A2A', 0, bev=.004); mb.cls = (0., .08); turn(mb, [(0, .022, .7), (.045, .03, .9), (.060, .075, 1.1), (.045, .125, 1.15), (.016, .160, 1.1), (.012, .19, 1), (0, .195, 1)], '#5E9ABC', reg=PLASTER, n=16, sm=1); tube(mb, [(.052, 0, .055), (.090, 0, .070), (.098, 0, .13), (.094, 0, .205)], .010, .007, '#8EC0D4', 8, PLASTER); mb.cls = o; [rod(mb, (-.055, s_*.035, .02), (-.030, s_*.012, .165), .004, BRASS, n=5) for s_ in (-1, 1)]; ring_rod(mb, (0, 0, .160), .020, .004, BRASS, 10)
def k48_cloud_card(mb, R):
    """Le nuvole in scala, dal fiocco sereno all'incudine del temporale; un cursore d'ottone segna quella di oggi. In piedi, schiena a y = 0."""
    box(mb, R, (0, -.012, .31), (.86, .024, .62), '#9A6238', 0, bev=.008); evh_shape(mb, [(-.40, .03), (.40, .03), (.40, .59), (-.40, .59)], -.0255, '#EBDDB6')
    for i in range(5): x = -.32+.16*i; evh_shape(mb, [(x-.072, .13), (x+.072, .13), (x+.072, .565), (x-.072, .565)], -.0280, ('#4F93BE', '#3F7FAE', '#386C9A', '#2F5078', '#25344E')[i])
    K = (((-.32, .46, .030, .012), (-.30, .43, .034, .010)), ((-.16, .42, .044, .022), (-.18, .44, .026, .022), (-.14, .445, .026, .026)), ((0, .38, .058, .030), (-.02, .41, .034, .036), (.025, .405, .030, .030)), ((.16, .34, .064, .034), (.14, .38, .038, .046), (.18, .40, .038, .048), (.16, .45, .030, .036)), ((.32, .25, .060, .040), (.32, .32, .040, .070), (.32, .42, .046, .045), (.32, .475, .068, .020)))
    for i, cl in enumerate(K): [evh_shape(mb, evh_ell(x, z, a, b_, 14), -.0300-.0014*j, ('#F6F1E4', '#F6F1E4', '#EDE6D6', '#D9D3C8', '#B9B4B4')[i]) for j, (x, z, a, b_) in enumerate(cl)]
    [evh_shape(mb, [(.29+.022*q, .20), (.294+.022*q, .20), (.286+.022*q, .145), (.282+.022*q, .145)], -.0300, '#E6EEF2') for q in range(4)]; rod(mb, (-.39, -.036, .085), (.39, -.036, .085), .005, BRASS); box(mb, R, (.0, -.044, .085), (.030, .018, .060), '#A9793C', 2, bev=.004); evh_shape(mb, [(-.012, .118), (.012, .118), (0, .138)], -.040, '#B8382C')
def k48_sign_shelf(R, w=.98):
    """Mensola dei segni: le nuvole dipinte, la boccia, tre pigne che si aprono col secco, l'alga che si ammoscia con l'umido."""
    mb = MB(); box(mb, R, (0, -.10, 0), (w, .20, .032), '#A06A40', 0, bev=.010); [curve_seg(mb, R, (s_*.36, -.01, -.17), (s_*.36, -.09, -.13), (s_*.36, -.16, -.02), (.04, .04), '#7A4A2A') for s_ in (-1, 1)]; prop(mb, 'chart', 'k48_nuvole', k48_cloud_card, .02, -.006, .017); prop(mb, 'keepsake', 'k48_boccia', k48_weather_glass, -.36, -.125, .017, -25)
    for i, x in enumerate((.10, .23, .37)):
        with put(mb, x, -.13, .016): [[leaf_to(mb, R, Vector((.012*math.cos(a), .012*math.sin(a), .010+.013*j)), Vector(((.016+(.010, .020, .032)[i]*(1-j/8))*math.cos(a), (.016+(.010, .020, .032)[i]*(1-j/8))*math.sin(a), .026+.013*j)), ('#8A5A34', '#6E4428')) for a in (6.2832*k/7+j*.45 for k in range(7))] for j in range(7)]; turn(mb, [(0, 0, .6), (.016, .01, .8), (.014, .07, .9), (0, .105, 1)], '#5E3A24', reg=PLASTER, n=8)
    return mb
def k48_kite_bench(R, w=1.02, d=.40, h=.50):
    """Il banchetto del figlio: un aquilone a meta', stecche, colla di farina, carta colorata."""
    mb = MB(); merge(mb, p_table(R, w, d, h, '#A8733E', top=.05), 0, -d/2-.08); y = -d/2-.08; P = [(-.12, .20), (.14, .06), (-.12, -.40), (-.38, .06)]
    with put(mb, .0, -.055, 1.0, 0, 6): [rod(mb, (a[0], 0, a[1]), (b[0], 0, b[1]), .003, '#E2D2AE', n=4) for a, b in zip(P, P[1:]+P[:1])]; rod(mb, (-.12, .004, .22), (-.12, .004, -.44), .008, '#B98A52', n=6); rod(mb, (-.40, -.006, .06), (.16, -.006, .06), .007, '#B98A52', n=6); evh_shape(mb, [(-.12, .20), (.14, .06), (-.12, .06)], -.010, '#E6B23A'); evh_shape(mb, [(.14, .06), (-.12, -.40), (-.12, .06)], -.011, '#C0482E'); evh_shape(mb, [(.14, .06), (-.12, .06), (-.12, -.40)], .008, '#C0482E'); rod(mb, (-.12, .05, .22), (-.12, -.01, .24), .008, IRONC)
    for i, c in enumerate(('#C0482E', '#E6B23A', '#3E608C')): soft(mb, (.30-.02*i, y-.02+.02*i, h+.012*i), (.30, .22, .012), c, 9, .01, 12, 4)
    turn(mb, [(0, 0, .5), (.055, 0, .7), (.062, .05, 1), (.056, .075, 1), (.050, .072, .7), (0, .055, 1)], '#C9B48A', (-.10, y+.06, h), PLASTER, 14); rod(mb, (-.09, y+.06, h+.05), (-.03, y+.10, h+.19), .006, '#8A5A34', n=6)
    for i in range(6): rod(mb, (-.44+.016*i, y-.12+.02*i, h+.008), (-.05+.02*i, y-.10+.012*i, h+.008+.004*(i % 2)), .005, '#C99A5E', n=5)
    prop(mb, 'toy', 'k48_girandola', k48_whirligig, .40, y+.10, h, 0); return mb
def k48_whirligig(mb, R):
    """Girandola da mano: quattro ali di carta, un tappo, un bastoncino piantato in un rocchetto."""
    turn(mb, [(0, 0, .6), (.030, 0, .7), (.032, .008, 1), (.018, .012, .9), (.018, .034, .9), (.032, .038, 1), (.030, .046, 1), (0, .047, 1)], '#C98A4A', reg=W_PAINT[1], n=12); rod(mb, (0, 0, .04), (0, 0, .24), .004, '#B98A52', n=5)
    for i in range(4):
        with put(mb, 0, -.012, .235, 0, 0, 90*i+12): V = [(0, 0, 0), (.075, -.004, .010), (.062, -.022, .058), (.006, -.010, .055)]; tn = tint(mb, ('#C0482E', '#E6B23A', '#3E608C', '#EADFC4')[i]); tn.__enter__(); mb.add(V, [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .4, .4)]*4, [.8, 1, 1, 1], smooth=False); tn.__exit__(None, None, None)
    soft(mb, (0, -.026, .227), (.016, .014, .016), BRASS, 2, 0, 7, 5)
def k48_tower_window(base):
    """Le finestre della torre, una diversa dall'altra. Quella del cannocchiale (x = 2) e' libera: vetrata aperta, solo cielo, due sportelli blu contro il muro."""
    def f(mb, R, x, z, w, h, frame, sill=None, muntins=(1, 2), **k):
        n = round(x*100); base(mb, R, x, z, w, h, frame, muntins=(0, 0) if n == 200 else muntins, **k)
        with put(mb, x, 0, z):
            if n == 200:
                for s_ in (-1, 1):
                    cx = s_*(w/2+.30); [box(mb, R, (cx-.135+.09*i, -.055, h/2), (.086, .026, h), ('#3E608C', '#466A96')[i % 2], 2, bev=.005) for i in range(4)]; [box(mb, R, (cx, -.078, q), (.35, .022, .07), '#E6D6AE', 0, bev=.005) for q in (.16, h-.16)]; [box(mb, R, (s_*(w/2+.13), -.092, q), (.14, .010, .030), IRONC, 0, bev=.002) for q in (.16, h-.16)]
            elif n == 105: plant(mb, R, -.17, -.17, -.01, .80, '#F0E8D0', 1.2); jar(mb, .17, -.17, -.01, '#4E72A0', .17, .06, .6)
            elif n == 455: plant(mb, R, .20, -.17, -.01, .50); jar(mb, -.22, -.17, -.01, '#7E8A5A', .24, .07, .5); jar(mb, -.06, -.18, -.01, '#C9973E', .13, .055, .6)
            elif n == 220: plant(mb, R, -.20, -.17, -.01, .62, '#D9A23A', 1.4); plant(mb, R, .19, -.17, -.01, .44)
            else: jar(mb, -.20, -.17, -.01, '#B8693E', .20, .08, .6); [wheat_ear(mb, R, (-.20+.012*i, -.17, .16), (.10*(i-2), .06*(i % 2), 1), .22) for i in range(5)]; plant(mb, R, .16, -.17, -.01, .66, '#8E6AA8', 1.)
    return f
a40_swap('tower_top', window_in=k48_tower_window(window_in), curtain=None)
@enrich('tower_top')
def _(rm, R, F):                                                                                        # il temporale si vede da qui un'ora prima: si guarda, si segna la nuvola, si alza la bandiera
    [k48_drop(rm, n, i) for n, i in (('spyglass', 0), ('stool', 0), ('basket', 0), ('trunk', 0), ('-', 1))]; at = lambda p, X, Y, rz=0, z=0., g='Base', solid=True: k48_at(rm, p, X, Y, rz, z, g, solid); b = rm.g['Base']; a, e = K48T
    at(k48_tube(R), a.x, a.y, 0, 0, 'Base', False); at(k48_sling(R), 0, -.86, 0, 3.10, 'WallBack', False); q = a.lerp(e, .20); at(k48_crutch(R), q.x, q.y, 4, 0, 'Base', .35); m = MB(); m.v = [Vector((x, y, z)) for x in (-.80, .85) for y in (-.09, .09) for z in (1.2, 1.7)]; _put0_col(rm, m, -1.72, -.60, 0, 0, True)
    at(k48_flag_locker(R), 3.72, .54, -90); at(k48_pennants(R, 2.1), 3.72, .54, -90, 2.24, 'WallRight', False); at(k48_sign_shelf(R), -1.12, 3.352, 0, 1.12, 'WallBack', False); at(k48_big_kite(R), -1.95, 1.35, 28, 3.02, 'WallBack', False); at(k48_kite_bench(R), -2.98, -3.44, 180)
    m = MB(); prop(m, 'feather', 'k48_airone', lambda q, Q: (tube(q, [(-.16, 0, .006), (0, .012, .010), (.17, -.01, .016)], .0035, .0015, '#F2EAD8', 5, PLASTER, 4), [leaf_to(q, Q, Vector((-.08+.022*i, .006, .010)), Vector((-.045+.022*i, s_*.026+.006, .012)), ('#7E96A8', '#A9BCC6', '#66808E')) for i in range(11) for s_ in (-1, 1)]), .30, -.18, .912, 25); prop(m, 'bell', 'k48_avviso', lambda q, Q: bell(q, .055, .095, BRASS), -.42, -.20, .912); at(m, 3.72, .54, -90, 0, 'Base', False)
    prop(b, 'stool', 'k48_gradino', lambda q, Q: merge(q, p_stool(Q, .18, .34, '#A8733E')), -1.12, -1.26, .004); at(p_wall_lantern(R), 3.74, -.62, -90, 1.66, 'WallRight', False); at(p_wall_lantern(R), -2.95, -3.46, 180, 1.66, 'WallFront', False); rm.light('omni', (2.48, -.46, 1.32), '#FFB45E', .9, 3.2); rm.light('omni', (-2.17, -2.28, 1.32), '#FFB45E', .8, 2.8); k48_keep_takes(rm)
k48_theme('tower_top', 'sheets rag bowl jug folded', 'leaves')
