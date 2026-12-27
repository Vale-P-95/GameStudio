# Eight Vales, gruppo F (eseguito da hollow_plains_interiors.py): torretta della porta, padiglione del te', mulino ad acqua.
# Il mulino e' rifatto da capo (sostituisce ev_water_mill di _15.py): gira tutto, ma la tramoggia resta vuota (V08).
F44_C8, F44_PEG = ('#A8342E', '#3E7A4E', '#3F6A9A', '#DDA93C', '#8A4A6E', '#4E9A94', '#D0642E', '#E8D9B0'), '#D9B47A'
def f44_drop(rm, test):
    """Toglie dalla stanza gli arredi per cui test(pezzo) e' vero: maglia, collisione, fuochi e oggetti sciolti."""
    for p in [q for q in rm.pieces if test(q)]:
        m = rm.g[p['g']]; a, b = p['a'][0], p['b'][0]; k = b-a; keep = [i for i, f in enumerate(m.f) if not a <= f[0] < b]
        m.f = [[v-k if v >= b else v for v in m.f[i]] for i in keep]; m.uv, m.m, m.sm = ([L[i] for i in keep] for L in (m.uv, m.m, m.sm)); m.s += [(0., .8)]*(len(m.v)-len(m.s))
        for L in (m.v, m.c, m.s): del L[a:b]
        n = [k]+[p['b'][j]-p['a'][j] for j in (1, 2, 3)]; c0, c1 = p['a'][1], p['b'][1]; del rm.col[c0:c1]; rm.loose = {i-n[1] if i >= c1 else i for i in getattr(rm, 'loose', set()) if not c0 <= i < c1}
        for j, key in ((2, 'fires'), (3, 'props')):
            L = getattr(m, key, None)
            if L: del L[p['a'][j]:p['b'][j]]
        rm.pieces.remove(p)
        for q in rm.pieces:
            for j in range(4):
                if (j == 1 or q['g'] == p['g']) and q['a'][j] >= p['b'][j]: q['a'][j] -= n[j]; q['b'][j] -= n[j]
def f44_near(x, y, r=.12): return lambda p: math.hypot(p['at'].x-x, p['at'].y-y) < r
def f44_unlight(rm, x, y, r=.12): rm.lights = [l for l in rm.lights if math.hypot(l['pos'][0]-x, -l['pos'][2]-y) > r]
def f44_wedge(mb, r0, r1, a0, a1, z0, z1, col, k=2, q=1., reg=None):
    """Concio ad arco attorno a Z: corone di ruote, doghe, piani ad anello."""
    V, U = [], []; reg = reg or W_PAINT[1]
    for i in range(k+1):
        a = lerp(a0, a1, i/k); c, s = math.cos(a), math.sin(a); V += [(r0*c, r0*s, z0), (r1*c, r1*s, z0), (r1*c, r1*s, z1), (r0*c, r0*s, z1)]; u = tri_wave(.1+a*r1/1.8); U += [uv(reg, u, .15), uv(reg, u, .45), uv(reg, u, .60), uv(reg, u, .9)]
    F = [f for i in range(k) for b, j in ((4*i, 4*i+4),) for f in ((b+1, j+1, j+2, b+2), (b+3, b+2, j+2, j+3), (b, j, j+1, b+1), (b, b+3, j+3, j))]+[(0, 1, 2, 3), (4*k+3, 4*k+2, 4*k+1, 4*k)]
    with tint(mb, col): mb.add(V, F, U, [.72*q, .78*q, q, .95*q]*(k+1), smooth=False)
def f44_wheel(mb, R, r, w, t, n, col, up=True, ph=.5, peg=.13, rp=None, arms=2, hub=.17):
    """Ruota a pioli con l'asse Z: corona a due strati di conci sfalsati, razze incrociate, pioli in faccia (up) o in fuori."""
    k = 8; T = 6.28319; e = .004
    for lay, (z0, z1) in enumerate(((-t/2, 0), (0, t/2))): [f44_wedge(mb, r-w, r, T*(i+.5*lay)/k+e, T*(i+1+.5*lay)/k-e, z0, z1, tuple_hex(col, R.uniform(.88, 1.10)), 3) for i in range(k)]
    for i in range(arms):
        a = math.pi*i/arms+.35
        for s_ in (-1, 1): x = s_*hub*.62; box(mb, R, (-x*math.sin(a), x*math.cos(a), (-1)**i*t*.20), (2*(r-w*.55), .085, t*.38), tuple_hex(col, .86), 0, Matrix.Rotation(a, 4, 'Z'), .010)
    [soft(mb, ((r-w*.5)*math.cos(a), (r-w*.5)*math.sin(a), s_*t/2-.008), (.034, .034, .016), IRONC, 2, 0, 7, 4) for a in (T*(i+.25)/k for i in range(k)) for s_ in (-1, 1)]; rp = rp or r-w*.45
    for i in range(n):
        a = T*(i+ph)/n; c, s = math.cos(a), math.sin(a); P = ((rp*c, rp*s, t/2-.01), (rp*c, rp*s, t/2+peg)) if up else (((r-.02)*c, (r-.02)*s, 0), ((r+peg)*c, (r+peg)*s, 0)); rod(mb, *P, .025, F44_PEG, .021, 8, W_PAINT[1])
def f44_lantern(mb, R, rp, n, H, ph=0., col='#7E4430'):
    """Rocchetto a gabbia: due dischi e i fusi verticali, cerchiati di ferro. Asse Z, centro nell'origine."""
    for s_ in (-1, 1): z = s_*(H/2+.02); turn(mb, [(0, z-.02, .7), (rp+.045, z-.02, .8), (rp+.050, z, 1), (rp+.045, z+.02, 1), (0, z+.02, .9)], col, reg=W_PAINT[1], n=24); ring_rod(mb, (0, 0, z), rp+.050, .008, IRONC, 24)
    [rod(mb, (rp*math.cos(a), rp*math.sin(a), -H/2-.01), (rp*math.cos(a), rp*math.sin(a), H/2+.01), .021, F44_PEG, n=8, reg=W_PAINT[1]) for a in (6.28319*(i+ph)/n for i in range(n))]
def f44_cloth(mb, prof, col, c, n=26, wob=.05):
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; turn(mb, prof, col, c, PLASTER, n, 1, wob=wob); mb.cls = o
# ---------- mulino ad acqua
F44_S, F44_C = (2.22, 1.95), (1.35, 1.34)                                                          # albero in piedi e asse delle macine, misure finali
def f44_water_mill(R):
    rm = Room('ev_water_mill'); X, Y, h = 2.75, 3.1, 3.05; k, kv = SPACE['ev_water_mill']; S, C_ = F44_S, F44_C
    F = vale_room(rm, R, X, Y, h, [('WallLeft', Y, '#6E8A5E', '#7A4E2C', 'outside')], [('WallFront', 3.9, 1.15, .95, .95), ('WallBack', 1.0, 1.25, .80, .80)], '#6E4A30', {'*': '#CDC6AC', 'WallRight': '#AEB09C'}, foot='#87907A', dado=.95, fcol=('#9A948E', '#8A8690', '#A69E92', '#7E7A84'), n=3, hole=(2.47/k, 2.89/k, .88/k, 3.02/k))
    # luce sulla gora: il muro si apre davvero sulla ruota
    m = rm.g['WallRight']; y0, y1, z0, z1 = 1.38/k, 2.52/k, 1.34/kv, 2.28/kv; near = lambda v: abs(v.x-X) < .10 and y0-.13 < v.y < y1+.13 and z0-.13 < v.z < z1+.13
    for i, v in enumerate(m.v):
        if near(v): m.v[i] = Vector((v.x, *(min((a, b), key=lambda e: abs(e-q)) if min(abs(q-a), abs(q-b)) < .125 else q for q, a, b in ((v.y, y0, y1), (v.z, z0, z1)))))
    ok = [i for i, f in enumerate(m.f) if not (all(near(m.v[j]) for j in f) and y0 < sum(m.v[j].y for j in f)/len(f) < y1 and z0 < sum(m.v[j].z for j in f)/len(f) < z1)]; m.f, m.uv, m.m, m.sm = ([L[i] for i in ok] for L in (m.f, m.uv, m.m, m.sm))
    for g, (x, y, rz, L) in F.items():                                                               # muschio sullo zoccolo: tanto dalla parte della gora, poco alla porta
        with put(rm.g[g], x, y, 0, rz):
            for _ in range({'WallRight': 60, 'WallBack': 40, 'WallFront': 34}.get(g, 22)):
                t, z = R.uniform(.15, L-.15), .92*R.random()**1.5+.02
                if g == 'WallLeft' and abs(t-Y) < .85: continue
                q = R.uniform(.10, .30); soft(rm.g[g], (t, -.105, z), (q, .075, q*R.uniform(.22, .42)), R.choice(('#5E7A3E', '#6E8A46', '#4E6A3A', '#7E9450')), 2.2, .22, 8, 4)
    W = lambda a, x: Matrix.Translation((x, S[1]/k, z0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); n = len(WINDOWS); place_at(rm, p_f44_race(R), 3.245, S[1], -90, 0, 'WallRight', False); del WINDOWS[n:]; WINDOWS.append((W(-90, X), (y1-y0), z1-z0)); rm.open = [(W(90, X+.12), (y1-y0)*.9, z1-z0)]
    place_at(rm, p_f44_pit(R), 2.68, 1.95, 0, 0, 'Base', False); place_at(rm, p_f44_pit_wheel(R), *S); place_at(rm, p_f44_stones(R), *C_); place_at(rm, p_f44_overhead(R), *S, 0, 0, 'Base', False); place_at(rm, p_f44_sack_stand(R), C_[0]-.362, C_[1]-.995, 0, solid=.8); place_at(rm, p_f44_hopper_step(R), C_[0]-.98, C_[1]+.02, -90)
    place_at(rm, p_f44_trap(R), 1.95, -1.35, 0, 0, 'Base', False); place_at(rm, p_f44_hoist_hook(R), 1.95, -1.35, 0, 0, 'Base', False)
    on_wall(rm, F, 'WallFront', p_stairs(R, 2.90, h, .92, '#7A5030'), 1.825, out=.06); rm.col.pop(); rm.pieces[-1]['b'][1] -= 1; xs = X-1.75; rm.info['stair'] = [[xs-1.57, -Y+.54, 0], [xs+1.36, -Y+.54, h], .88]
    place_at(rm, p_f44_sack_truck(R), 3.12, -.42, -90); place_at(rm, p_sack_pile(R, (2, 1), '#C9B28A'), 1.75, -3.17, 180); place_at(rm, p_grain_bin(R, .30, .80), 2.80, -2.98, 180); place_at(rm, p_crate(R, .55, .34), .72, -3.08, 6)
    # arrivo: pesa, taglie dei clienti, carretto; fondo: macina da battere; vicino alla scala l'angolo del mugnaio
    place_at(rm, p_scale_bench(R), -2.90, 2.25, 90); place_at(rm, p_f44_tallies(R), -3.19, 2.25, 90, 1.62, 'WallLeft', False); place_at(rm, p_handcart(R), -1.70, 2.95, 0); place_at(rm, p_f44_dressing(R), -.15, 3.58, 0); place_at(rm, p_dead_sacks(R), -.15, 3.60, 0, 2.42, 'WallBack', False)
    place_at(rm, p_grain_bin(R, .30, .80), .98, 3.22, 0); place_at(rm, p_f44_rest(R), -2.95, -1.75, 90); place_at(rm, p_pegs(R, .7, ((-.16, .32, .95, '#8A8E7E'), (.16, .28, .5, STRAWC))), -3.19, -2.95, 90, 1.85, 'WallLeft', False); m = MB(); merge(m, p_flour_sieves(R), 0, 0, 1.46); place_at(rm, m, 1.62, -2.52, 180, 0, 'Base', False)
    place_at(rm, p_wall_lantern(R), 3.19, -2.72, -90, 1.72, 'WallRight', False); warm_at(rm, 2.62, -2.80, 1.46, '#FFB45E', 1.15, 3.4)                         # lume del sottoscala: i sacchi si contano anche li'
    b = rm.g['Base']; dust(b, R, .95/k, .10/k, .017, 1.5, .9, ground='#8A8690', k=260); dust(b, R, 1.6/k, -.65/k, .017, .8, 1.2, ground='#8A8690', k=120)
    for x, y, z, d, e in ((.62, .30, 3.02, .70, 1.5), (-2.05, 1.30, 3.02, .62, 1.2), (-1.55, -1.65, 3.02, .75, 1.3), (2.70, -.85, 3.02, .62, 1.2)): place_at(rm, p_hex_lantern(R, d), x, y, R.uniform(-20, 20), z, 'Ceiling', False); warm_at(rm, x, y, z-d-.30, '#FFB45E', e, 4.6)
    m = MB(); prop(m, 'spool', 'f44_spago', lambda o, Q: spool(o, Q, 0, 0, 0, '#D9C49A'), 0, 0, 0); place_at(rm, m, .72, -3.08, 0, .345, solid=False)      # lo spago per legare i sacchi
    rm.exits += [dict(to='ev_mill_loft', at=[xs+1.36, h, Y-.54])]; return rm
def p_f44_race(R):
    """La gora vista dal varco: telaio, spalle profonde, sbarre, ruota a pale sotto la doccia, acqua. x lungo il muro, +Y fuori."""
    mb = MB(); w, z0, z1 = 1.14, 1.34, 2.28; c = VERMV; zm = (z0+z1)/2
    for s_ in (-1, 1): box(mb, R, (s_*(w/2+.02), .10, zm), (.06, .42, z1-z0+.10), '#8A7F78', 2, bev=.008); box(mb, R, (s_*(w/2+.05), -.06, zm), (.13, .12, z1-z0+.24), c, 2, bev=.018); box(mb, R, (0, .10, zm+s_*((z1-z0)/2+.02)), (w+.10, .42, .06), '#8A7F78', 0, bev=.008)
    box(mb, R, (0, -.07, z1+.09), (w+.44, .17, .15), c, 0, bev=.022); box(mb, R, (0, -.10, z0-.05), (w+.36, .26, .08), c, 0, bev=.018); [rod(mb, (x, .02, z0), (x, .02, z1), .012, IRONC, n=8) for x in (-.285, 0, .285)]; rod(mb, (-w/2, .02, zm), (w/2, .02, zm), .010, IRONC, n=8)
    merge(mb, p_sh_water_wheel(R, 1.36, .62), 0, .92, .62, 90); zt = 2.12                                        # la ruota gira sullo stesso albero della ruota grande
    box(mb, R, (.95, .92, zt), (1.75, .50, .05), '#6E5A48', 0, bev=.008); [box(mb, R, (.95, .92+s_*.25, zt+.10), (1.75, .05, .24), '#7E6852', 0, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (x, .92, zt-.06), (.07, .62, .07), '#5E4838', 1, bev=.008) for x in (.25, 1.05)]
    o = getattr(mb, 'cls', None); mb.cls = GLAZE; P = [(1.80, zt+.13), (.9, zt+.125), (.12, zt+.12), (-.06, zt+.07), (-.20, zt-.08), (-.31, zt-.30), (-.40, zt-.62), (-.46, zt-1.0)]
    def f(u, v): q = v*(len(P)-1)*.9999; i = int(q); a, b = P[i], P[i+1]; return Vector((lerp(a[0], b[0], q-i), .70+.44*u, lerp(a[1], b[1], q-i)+.010*math.sin(u*19+v*31)))
    with tint(mb, '#A9D6D2'): both_sheet(mb, f, 9, 28, .008)
    [tube(mb, [f(u, .42+.02*i % .1), f(u+.01, .60), f(u, .80), f(u-.01, .99)], .012, .020, '#F2FAF6', 5, PLASTER, 3) for i, u in enumerate((.08, .24, .37, .55, .70, .88))]; mb.cls = o
    with put(mb, 0, 2.6, -.6): view(mb, 6.4, 4.4, 2)
    mb.props = []; return mb
def p_f44_pit(R):
    """Fossa della ruota grande: pareti di sasso, fondo scuro umido, cordolo. Centro della fossa nell'origine."""
    mb = MB(); a, b, d = .22, 1.09, .52
    for p, q in (((-a, -b), (-a, b)), ((-a, b), (a, b)), ((a, b), (a, -b)), ((a, -b), (-a, -b))):
        n = max(1, round(math.dist(p, q)/.30)); D = Vector((q[0]-p[0], q[1]-p[1], 0))/n; N = Vector((D.y, -D.x, 0)).normalized()
        for r in range(3):
            for i in range(n):
                o = Vector((p[0], p[1], 0))+D*i; z = -d*(r+1)/3; e = N*R.uniform(0, .012); g = .010; t = D.normalized()*g; k = R.uniform(.8, 1.05)*(.85-.18*r); V = [o+t+e+Vector((0, 0, z+g)), o+D-t+e+Vector((0, 0, z+g)), o+D-t+e+Vector((0, 0, z+d/3-g)), o+t+e+Vector((0, 0, z+d/3-g))]
                with tint(mb, R.choice(('#8E8A92', '#7E8A84', '#9A928A'))): mb.add(V, [(0, 1, 2, 3)], [uv(S_PAINT[0], .2+.5*u, .2+.5*v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], [k*.8, k*.8, k, k], smooth=False)
        with tint(mb, '#3E3A40'): mb.add([(*p, -d), (*q, -d), (*q, 0), (*p, 0)], [(0, 1, 2, 3)], [uv(PLASTER, .3, .3)]*4, [.5]*4, smooth=False)
    o = getattr(mb, 'cls', None); mb.cls = GLAZE; mb_quad(mb, [(-a, -b, -d+.01), (a, -b, -d+.01), (a, b, -d+.01), (-a, b, -d+.01)], '#3E4A4A'); mb.cls = o
    for s_ in (-1, 1):
        for i in range(5): y = lerp(-b, b, i/5); tile(mb, R, rect_poly(*sorted((s_*a, s_*(a+.13))), y+.004, y+2*b/5-.004), R.choice(('#A39C96', '#928C94', '#B2A89C')), S_PAINT, .10, .016, .14, .002)
        tile(mb, R, rect_poly(-a, a, *sorted((s_*b, s_*(b+.12)))), '#A39C96', S_PAINT, .10, .016, .14, .002)
    return mb
def p_f44_pit_wheel(R):
    """Albero della ruota ad acqua, ruota grande a pioli e rocchetto che gira l'albero in piedi. Origine sotto l'albero in piedi."""
    mb = MB(); z = .62; T = '#8E4A32'
    with put(mb, .46, 0, z, 0, 0, -90): f44_wheel(mb, R, .99, .19, .15, 39, T, True, .5, .15, .90, 2, .19)
    tube(mb, [(1.05, 0, z), (.4, 0, z), (-.34, 0, z)], .105, col='#6E4A30', n=14, reg=W_PAINT[1], k=2); [ring_rod(mb, (x, 0, z), .110, .013, IRONC, 20, 'x') for x in (.97, .70, .25, -.10)]; turn_x(mb, (-.36, 0, z), .045, .10); box(mb, R, (1.0, 0, z), (.05, .40, .40), '#7A5030', 2, bev=.012)
    box(mb, R, (-.24, 0, .22), (.22, .40, .44), '#8E8A92', 2, bev=.03); box(mb, R, (-.24, 0, .48), (.20, .34, .10), '#5E3E28', 1, bev=.014); [box(mb, R, (-.24, s_*.13, .60), (.15, .06, .20), '#5E3E28', 2, bev=.012) for s_ in (-1, 1)]; soft(mb, (-.24, -.13, .70), (.07, .07, .035), '#E6D49A', 2, .1, 9, 5)
    for s_ in (-1, 1): box(mb, R, (0, s_*.62, .58), (.15, .15, 1.16), VERMV, 2, bev=.02); box(mb, R, (0, s_*.62, .05), (.26, .26, .10), '#8E8A92', 0, bev=.02); curve_seg(mb, R, (0, s_*.56, .74), (0, s_*.50, 1.02), (0, s_*.26, 1.18), (.09, .07), VERMV)
    box(mb, R, (0, 0, 1.235), (.20, 1.56, .15), VERMV, 1, bev=.022); turn(mb, [(.10, 1.31, .7), (.105, 1.33, 1), (.07, 1.35, 1), (0, 1.35, 1)], BRASS, n=18)
    turn(mb, [(.085, 1.345, .8), (.085, 1.96, 1)], '#7A5030', reg=W_PAINT[1], n=8)
    with put(mb, 0, 0, 1.52): f44_lantern(mb, R, .277, 12, .20, 0.)
    return mb
def p_f44_stones(R):
    """Castello delle macine: macina ferma, macina che gira coi solchi, cassa a doghe verdi, scivolo della farina, tramoggia vuota col suo campanello."""
    mb = MB(); w = '#7A5030'; T = 6.28319
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*.46, sy*.46, .31), (.15, .15, .62), w, 2, bev=.02)
        box(mb, R, (sx*.46, 0, .54), (.13, 1.10, .14), '#6A4428', 1, bev=.018); box(mb, R, (0, sx*.46, .20), (.80, .09, .09), '#6A4428', 0, bev=.012)
    B = ngon(.69, 8, .5); [tile(mb, R, clip(rect_poly(-.7+.2*i, -.5+.2*i, -.7, .7), B), R.choice(('#9A6A40', '#8A5C36', '#A87648')), W_PAINT, .70, .010, .08, .002, wood=True) for i in range(7)]
    turn(mb, [(.54, .70, .6), (.55, .72, .9), (.55, .84, 1), (.535, .862, .9), (0, .862, .5)], '#9A949C', reg=S_PAINT[0], n=36); turn(mb, [(.50, .875, .5), (.525, .89, .9), (.53, 1.03, 1), (.51, 1.06, 1.05), (.115, 1.075, 1), (.105, 1.06, .7), (.10, .90, .3), (0, .90, .25)], '#B8B2AC', reg=S_PAINT[1], n=40); ring_rod(mb, (0, 0, .955), .533, .013, IRONC, 40)
    for i in range(10):                                                                             # solchi sulla faccia alta, consumati
        a = T*i/10; tube(mb, [(.14*math.cos(a), .14*math.sin(a), 1.0755), (.32*math.cos(a+.22), .32*math.sin(a+.22), 1.069), (.50*math.cos(a+.34), .50*math.sin(a+.34), 1.060)], .007, col='#7E7880', n=5, reg=PLASTER, k=3)
    n = 22; aS = math.radians(250)
    for i in range(n):
        a = T*i/n
        if abs((a+T/n/2-aS+math.pi) % T-math.pi) > .16: f44_wedge(mb, .585, .625, a+.004, a+T/n-.004, .70, .985, ('#3F7A5E', '#4A8668', '#376E54')[i % 3], 1)
    [f44_wedge(mb, .57, .655, T*i/8+.004, T*(i+1)/8-.004, .985, 1.015, '#8A5C36', 4) for i in range(8)]; [f44_wedge(mb, .626, .634, aS+.17, aS-.17+T, z-.017, z+.017, '#4A4746', 26, reg=PLASTER) for z in (.765, .93)]
    with put(mb, 0, 0, 0, 250):                                                                   # scivolo della farina
        for s_ in (-1, 1): seg(mb, R, (.52, s_*.10, .83), (.98, s_*.075, .635), (.024, .12), '#8A5C36', .005)
        seg(mb, R, (.50, 0, .775), (.99, 0, .58), (.19, .022), '#C9A06A', .004); f = lambda u, v: Vector((lerp(.54, .985, u), lerp(-.075, .075, v)*(1-.2*u), lerp(.778, .598, u)+.012*math.sin(v*3.14)+.004*math.sin(u*17+v*9))); sheet(mb, f, 8, 5, PLASTER, 1., lambda u, v: (.3+.2*u, .3+.2*v), flip=False)
    # tramoggia sul suo cavalletto, spostata dall'asse: in mezzo scende il ferro che gira la macina
    x0, x1, yh, zt, zb = -.70, -.08, .31, 1.72, 1.30; xc = -.39; V = [(x0, -yh, zt), (x1, -yh, zt), (x1, yh, zt), (x0, yh, zt), (xc-.07, -.07, zb), (xc+.07, -.07, zb), (xc+.07, .07, zb), (xc-.07, .07, zb)]
    for a in range(4):
        b = (a+1) % 4; Q = [V[a+4], V[b+4], V[b], V[a]]; U = [uv(W_PAINT[2], *g) for g in ((.2, .1), (.35, .1), (.55, .8), (.0, .8))]
        with tint(mb, VERMV): mb.add(Q, [(0, 1, 2, 3)], U, [.75, .75, 1., 1.], smooth=False)
        with tint(mb, '#B98A5A'): mb.add([Vector(p)+Vector((0, 0, .02)) for p in Q[::-1]], [(0, 1, 2, 3)], U[::-1], [.95, .95, .45, .45], smooth=False)
        seg(mb, R, V[a], V[b], (.055, .055), '#7E2E26', .010)
    for sy in (-1, 1): seg(mb, R, (-.67, sy*.31, 1.70), (-.55, sy*.27, 1.01), (.055, .055), w, .010); seg(mb, R, (-.11, sy*.31, 1.70), (-.11, sy*.60, 1.01), (.055, .055), w, .010); seg(mb, R, (-.62, sy*.292, 1.36), (-.11, sy*.45, 1.36), (.04, .045), w, .008)
    seg(mb, R, (-.47, 0, 1.262), (-.115, 0, 1.125), (.15, .018), '#C9A06A', .004); [seg(mb, R, (-.47, s_*.075, 1.29), (-.115, s_*.055, 1.150), (.016, .07), '#A8784A', .004) for s_ in (-1, 1)]; [tube(mb, [(-.20, s_*.075, 1.17), (-.18, s_*.09, 1.38), (-.13, s_*.10, 1.66)], .005, col=ROPE, n=5, reg=PLASTER, k=2) for s_ in (-1, 1)]
    tube(mb, [(0, 0, 1.02), (0, 0, 1.4), (0, 0, 1.93)], .032, col=IRONC, n=8, k=1); box(mb, R, (0, 0, 1.055), (.24, .07, .030), IRONC, 0, bev=.006); box(mb, R, (0, 0, 1.165), (.085, .085, .13), '#5E3E28', 2, None, .010)
    prop(mb, 'bell', 'f44_tramoggia', f44_hopper_bell, -.62, -.345, 1.36); rod(mb, (-.62, -.24, 1.525), (-.62, -.36, 1.535), .008, IRONC); return mb
def f44_hopper_bell(m, Q):
    """Campanello della tramoggia: suonava quando il grano finiva."""
    turn(m, [(.050, 0, .6), (.056, .004, .9), (.050, .020, 1), (.038, .050, 1), (.032, .078, 1), (.018, .092, 1), (0, .095, .9)], BRASS, n=22, sm=1); turn(m, [(.050, .002, .5), (.034, .04, .35), (0, .06, .3)][::-1], '#6E5226', n=18); ring_rod(m, (0, 0, .022), .0505, .0025, '#7A5628', 22); rod(m, (0, 0, .05), (0, 0, -.005), .004); soft(m, (0, 0, -.018), (.022, .022, .022), IRONC, 2, 0, 9, 6)
    ring_rod(m, (0, 0, .108), .014, .004, BRASS, 12, 'y'); tube(m, [(0, 0, .115), (.004, 0, .150), (0, 0, .172)], .006, col='#A8342E', n=6, reg=PLASTER); [tube(m, [(0, 0, .118), (s_*.018, -.006, .095), (s_*.030, -.010, .062)], .005, .003, '#A8342E', 5, PLASTER) for s_ in (-1, 1)]
def p_f44_overhead(R):
    """Sopra la testa: ruota orizzontale, rocchetto della macina, coroncina e albero lungo che porta la forza al tamburo del paranco. Origine sotto l'albero in piedi."""
    mb = MB(); T = '#8E4A32'; cx, cy = F44_C[0]-F44_S[0], F44_C[1]-F44_S[1]; a = math.atan2(cy, cx)/6.28319
    turn(mb, [(.085, 1.94, .8), (.085, 2.96, 1)], '#7A5030', reg=W_PAINT[1], n=8); [ring_rod(mb, (0, 0, z), .090, .012, IRONC, 18) for z in (2.08, 2.38, 2.80)]
    with put(mb, 0, 0, 2.24): f44_wheel(mb, R, .77, .17, .13, 36, T, False, (a*36+.5) % 1, .10, None, 2, .17)
    with put(mb, cx, cy, 2.24): f44_lantern(mb, R, .2306, 10, .17, ((a+.5)*10) % 1)
    tube(mb, [(cx, cy, 1.90), (cx, cy, 2.4), (cx, cy, 2.97)], .036, col=IRONC, n=8, k=1)
    for y in (0, cy): box(mb, R, (-.12, y, 3.05), (2.05, .15, .15), '#6A4428', 0, bev=.020)
    for x, y in ((0, 0), (cx, cy)): turn(mb, [(.075, 2.93, .8), (.085, 2.95, 1), (.085, 2.98, 1)], BRASS, (x, y, 0), n=16)
    with put(mb, 0, 0, 2.46): f44_wheel(mb, R, .345, .11, .07, 13, '#7E4430', True, .5, .09, .29, 2, .11)
    za = 2.690
    with put(mb, 0, -.29, za, 0, 90): f44_lantern(mb, R, .134, 6, .12, .25, '#5E3E28')
    tube(mb, [(0, -.17, za), (0, -1.4, za), (0, -2.74, za)], .042, col='#7A5030', n=10, reg=W_PAINT[1], k=1)
    for y in (-.66, -2.66):                                                                         # staffe appese al solaio
        [box(mb, R, (s_*.085, y, 2.96), (.045, .10, .70), '#6A4428', 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, y, 2.625), (.24, .11, .055), '#6A4428', 0, bev=.010); [soft(mb, (s_*.112, y, 2.80), (.016, .034, .034), IRONC, 2, 0, 8, 5) for s_ in (-1, 1)]
    with put(mb, 0, -2.31, za, 0, 90): turn(mb, [(0, -.19, .7), (.17, -.19, .8), (.17, -.165, 1), (.115, -.16, .8), (.115, .16, .8), (.17, .165, 1), (.17, .19, 1), (0, .19, .9)], '#A06E42', reg=W_PAINT[1], n=22)
    tube(mb, [(.133*math.cos(6.28319*i/10), -2.44+.026*i/10, za+.133*math.sin(6.28319*i/10)) for i in range(71)], .014, col=ROPE, n=6, reg=PLASTER, k=1); tube(mb, [(.133, -2.258, za), (.134, -2.258, 3.0), (.134, -2.258, 3.33)], .014, col=ROPE, n=6, reg=PLASTER, k=2); box(mb, R, (.134, -2.258, 3.300), (.16, .16, .04), '#6A4428', 0, bev=.008)
    seg(mb, R, (.14, -2.60, 2.66), (.46, -2.60, 2.56), (.05, .035), VERMV, .010); tube(mb, [(.44, -2.60, 2.56), (.445, -2.60, 2.0), (.44, -2.60, 1.50)], .009, col=ROPE, n=6, reg=PLASTER, k=2); turn(mb, [(0, 1.34, .7), (.024, 1.355, .9), (.030, 1.40, 1), (.018, 1.47, 1), (0, 1.51, .9)], VERMV, (.44, -2.60, 0), W_PAINT[1], 14, 1); return mb
def p_f44_trap(R):
    """Botola dei sacchi vista da sotto: due ante a cerniera di cuoio che il sacco apre salendo, e la catena che passa in mezzo."""
    mb = MB(); z = 3.27; w, d = .96, .84
    for s_ in (-1, 1): box(mb, R, (0, s_*(d/2+.03), z-.02), (w+.16, .09, .12), VERMV, 0, bev=.014); box(mb, R, (s_*(w/2+.03), 0, z-.02), (.09, d, .12), VERMV, 1, bev=.014); [box(mb, R, (s_*(w/4+.004)+(j-1)*w/6, 0, z-.012+.006*(j % 2)), (w/6-.005, d-.02, .035), ('#B07E50', '#A06E42', '#BC8C5C')[j], 1, bev=.006) for j in range(3)]; [box(mb, R, (s_*(w/2-.10), y, z-.040), (.24, .07, .010), '#5E3E2A', 0, bev=.003) for y in (-.24, .24)]; box(mb, R, (s_*w/4, 0, z-.045), (.05, d-.14, .03), '#7A5030', 1, bev=.006)
    turn(mb, [(.075, z-.055, .8), (.080, z-.045, 1), (.080, z-.030, 1)], IRONC, n=18); chain(mb, [(0, 0, 3.32), (0, 0, 2.38)], .050); return mb
def p_f44_hoist_hook(R):
    """Fine della catena con il gancio, l'ultimo sacco vuoto che ci dondola, la pedana dove si legano i sacchi pieni."""
    mb = MB(); chain(mb, [(0, 0, 2.40), (0, 0, 1.70)], .050); tube(mb, [(0, 0, 1.70), (0, 0, 1.60), (.055, 0, 1.53), (.035, 0, 1.455), (-.035, 0, 1.46), (-.050, 0, 1.51)], .014, .009, IRONC, 8, PLASTER); ring_rod(mb, (0, 0, 1.71), .026, .008, IRONC, 12, 'y')
    tube(mb, [(-.03, 0, 1.24), (-.02, .01, 1.40), (.0, 0, 1.475), (.03, -.01, 1.40), (.03, 0, 1.24)], .010, col=ROPE, n=6, reg=PLASTER)
    with put(mb, 0, 0, .52, 25), stretch(mb, 1, .42, 1):
        f44_cloth(mb, [(.190, 0, .8), (.205, .06, .95), (.200, .26, 1), (.165, .48, .92), (.085, .66, .85), (.040, .725, .8), (.060, .765, 1), (.085, .80, 1), (0, .79, .8)], '#D8C49A', (0, 0, 0), 30, .09); f44_cloth(mb, [(0, .30, .3), (.14, .25, .4), (.182, .05, .6), (.190, .001, .8)], '#A8946E', (0, 0, 0), 26, .06); [f44_cloth(mb, [(r-.002, z-.018, 1), (r+.004, z, 1), (r-.002, z+.018, 1)], c, (0, 0, 0), 30, .09) for r, z, c in ((.206, .17, '#A8342E'), (.206, .23, '#3F6A9A'))]
    for i in range(5): box(mb, R, (0, -.36+.18*i, .085), (1.0, .170, .030), ('#A87648', '#9A6A40', '#B08050')[i % 3], 0, bev=.008)
    [box(mb, R, (x, 0, .035), (.09, .90, .07), '#6A4428', 1, bev=.010) for x in (-.40, .40)]; return mb
def p_f44_sack_truck(R):
    """Carrello da sacchi appoggiato al muro: porta dal treppiede alla pedana; sopra, i sacchi vuoti piegati."""
    mb = MB(); w = '#8A5C36'
    for s_ in (-1, 1): seg(mb, R, (s_*.17, -.42, .16), (s_*.21, -.06, 1.34), (.045, .050), w, .012); rod(mb, (s_*.206, -.092, 1.23), (s_*.217, -.025, 1.46), .022, '#3F7A5E', .026, 12, W_PAINT[1]); turn_x(mb, (s_*.25, -.40, .135), .135, .045, '#6A4428'); turn_x(mb, (s_*.25, -.40, .135), .138, .018, IRONC); turn_x(mb, (s_*.25, -.40, .135), .035, .07, IRONC)
    [seg(mb, R, (-.19, -.42+.36*t, .16+1.18*t), (.19, -.42+.36*t, .16+1.18*t), (.055, .028), '#A06E42', .008) for t in (.12, .34, .56, .78)]; rod(mb, (-.27, -.40, .135), (.27, -.40, .135), .014, IRONC); box(mb, R, (0, -.53, .125), (.40, .26, .018), IRONC, 0, bev=.004); folded_stack(mb, R, 0, -.55, .136, 4, .34, .22, ('#DCC9A0', '#D2BE98', '#C9B28A')); return mb
def p_f44_sack_stand(R):
    """Treppiede col cerchio che tiene aperto il sacco sotto lo scivolo: dentro, due dita di farina vecchia."""
    mb = MB(); w = '#7A5030'; T = 6.28319
    ring_rod(mb, (0, 0, .545), .205, .015, '#8A5C36', 28, 'z', W_PAINT[1]); [seg(mb, R, (.215*math.cos(a), .215*math.sin(a), .56), (.30*math.cos(a), .30*math.sin(a), 0), (.038, .038), w, .008) for a in (.4, 2.0, 3.6, 5.2)]
    f44_cloth(mb, [(0, .012, .5), (.17, .010, .55), (.215, .045, .75), (.205, .15, .95), (.165, .27, .88), (.185, .40, 1), (.190, .53, 1), (.212, .560, 1.05), (.218, .535, .9), (.222, .455, .85)], '#DCC9A0', (0, 0, 0), 32, .06); f44_cloth(mb, [(0, .21, 1.05), (.07, .195, 1.0), (.145, .165, .85)][::-1], '#F4EBD6', (0, 0, 0), 22, .02); f44_cloth(mb, [(.150, .15, .4), (.152, .27, .55), (.172, .40, .75), (.180, .53, .95), (.205, .556, 1)][::-1], '#C9B48A', (0, 0, 0), 30, .05)
    [f44_cloth(mb, [(r-.002, z-.016, 1), (r+.005, z, 1), (r-.002, z+.016, 1)], c, (0, 0, 0), 32, .06) for r, z, c in ((.208, .125, '#3E7A4E'), (.200, .175, '#3E7A4E'))]
    [tube(mb, [(.206*math.cos(a), .206*math.sin(a), .50), (.226*math.cos(a), .226*math.sin(a), .555), (.196*math.cos(a+.05), .196*math.sin(a+.05), .56)], .007, col='#A8342E', n=5, reg=PLASTER) for a in (T*i/6 for i in range(6))]; return mb
def p_f44_hopper_step(R):
    """Predella a due gradini per versare il grano nella tramoggia, consumata in mezzo."""
    mb = MB(); w = '#8A5C36'
    for s_ in (-1, 1): box(mb, R, (s_*.26, .13, .21), (.04, .26, .42), '#6A4428', 2, bev=.008); box(mb, R, (s_*.26, -.14, .10), (.04, .28, .20), '#6A4428', 2, bev=.008)
    for y, z in ((-.15, .215), (.12, .435)): box(mb, R, (0, y, z), (.60, .30, .035), w, 0, bev=.012); soft(mb, (0, y-.02, z+.0165), (.36, .17, .004), '#C9A274', 2, .1, 16, 4)
    box(mb, R, (0, .22, .20), (.50, .02, .36), '#7A5030', 0, bev=.006); return mb
def p_f44_dressing(R):
    """Una macina di ricambio appoggiata al muro con i solchi mezzo ribattuti, e gli attrezzi per rifarli."""
    mb = MB(); r = .52
    with put(mb, 0, -.34, .512, 0, 78):
        turn(mb, [(0, -.17, .5), (r-.02, -.17, .6), (r, -.15, .8), (r, -.02, 1), (r-.02, 0, 1), (.10, .004, .95), (.09, -.01, .6), (.085, -.12, .25), (0, -.12, .2)], '#B8B2AC', reg=S_PAINT[1], n=40); ring_rod(mb, (0, 0, -.08), r+.002, .012, IRONC, 40)
        for i in range(8):                                                                          # otto settori: quelli gia' ribattuti hanno i solchi netti
            a = .7854*i; e = (math.cos(a), math.sin(a)); t = (-e[1], e[0]); new = i < 5
            for j in range(3): q = .075*j; p0, p1 = (e[0]*(.15+.10*j)+t[0]*q, e[1]*(.15+.10*j)+t[1]*q), (e[0]*.475+t[0]*q, e[1]*.475+t[1]*q); (math.hypot(*p1) < r-.01) and tube(mb, [(*p0, .003), (*p1, .001)], .010 if new else .005, col='#6A646C' if new else '#9E9892', n=5, reg=PLASTER, k=2)
    [box(mb, R, (s_*.30, -.38, .035), (.13, .20, .07), '#7A5030', 1, bev=.012) for s_ in (-1, 1)]; pad(mb, R, .62, -.62, 0, .42, .36, '#6E7A5E', 12, None, .09)
    prop(mb, 'mallet', 'f44_picca', f44_mill_bill, .58, -.62, .092, 40); [soft(mb, (R.gauss(.0, .22), -.55+R.gauss(0, .08), 0), (R.uniform(.015, .045), R.uniform(.015, .04), .012), R.choice(('#C9C2BA', '#A8A2A0')), 2, .2, 6, 4) for _ in range(26)]; return mb
def f44_mill_bill(m, Q):
    """Picca da mugnaio: lama a due tagli infilata nel manico corto."""
    rod(m, (-.17, 0, .035), (.10, 0, .035), .016, '#9A6A40', .021, 12, W_PAINT[1]); box(m, Q, (.12, 0, .035), (.07, .075, .065), '#7A5030', 1, bev=.012); [seg(m, Q, (.12, 0, .035), (.12, s_*.13, .030), (.040, .020), STEEL, .006) for s_ in (-1, 1)]; ring_rod(m, (.075, 0, .035), .026, .004, IRONC, 12, 'x')
def p_f44_tallies(R):
    """La mensolina delle taglie: per ogni famiglia un bastoncino con le tacche dei sacchi portati, legato col suo colore."""
    mb = MB(); W = '#6E4628'; box(mb, R, (0, -.018, 0), (.92, .036, .10), W, 0, bev=.010)
    for i in range(8):
        x = -.385+.11*i; L = (.34, .27, .38, .30, .25, .36, .31, .22)[i]; rod(mb, (x, 0, .005), (x, -.055, .012), .007, '#C99A5E', n=7, reg=W_PAINT[1])
        if i == 5: continue
        tube(mb, [(x-.010, -.040, -.050), (x, -.050, .020), (x+.010, -.040, -.050)], .0035, col=F44_C8[i], n=5, reg=PLASTER, k=2); box(mb, R, (x, -.042, -.05-L/2), (.036, .020, L), ('#C99A5E', '#B8854E', '#D9B47A')[i % 3], 2, bev=.004); box(mb, R, (x, -.042, -.075), (.040, .024, .026), F44_C8[i], 0, bev=.004)
        [box(mb, R, (x+.010, -.0525, -.115-.022*j), (.020, .002, .0055), '#4E3626', 0, bev=.0005) for j in range(int((L-.09)/.022))]
    prop(mb, 'keepsake', 'f44_taglia', f44_tally, .165, -.075, -.355); return mb
def f44_tally(m, Q):
    """La taglia della famiglia che e' venuta per ultima: mezza bianca, le tacche si fermano a meta'."""
    box(m, Q, (0, 0, .16), (.040, .022, .32), '#D9B47A', 2, bev=.005); box(m, Q, (0, 0, .295), (.046, .028, .030), '#4E9A94', 0, bev=.005); [box(m, Q, (.011, -.0115, .270-.022*j), (.022, .003, .006), '#4E3626', 0, bev=.0005) for j in range(5)]
    tube(m, [(-.010, 0, .315), (-.004, .014, .365), (.004, .014, .365), (.010, 0, .315)], .004, col='#4E9A94', n=5, reg=PLASTER, k=4); [soft(m, (.016*(q-1), -.014, .050+.004*q), (.013, .008, .013), F44_C8[3], 2, 0, 8, 5) for q in range(3)]
def p_f44_rest(R):
    """La panca dove il mugnaio aspetta: cuscino, tavolino col te' per due, una ruotina a pale per i bambini."""
    mb = p_bench(R, 1.35, .40, .42); pad(mb, R, -.22, 0, .44, .80, .36, '#3F6A9A', 0, '#E8D9B0', .08); folded_stack(mb, R, .50, .02, .445, 2, .30, .26, ('#DCC9A0', '#D2BE98'))
    turn(mb, [(.03, 0, .6), (.15, 0, .7), (.16, .03, .9), (.05, .08, .9), (.04, .30, 1), (.17, .36, .9), (.24, .375, 1), (.245, .40, 1), (0, .402, 1)], VERMV, (.30, -.52, 0), W_PAINT[1], 28); iron_kettle(mb, R, .38, -.60, .402, .62, a=200)
    [prop(mb, 'tankard', f'f44_te{i}', lambda m, Q, c=c: mug(m, 0, 0, 0, c, .85), x, y, .403, 40*i) for i, (x, y, c) in enumerate(((.20, -.44, '#3E7A4E'), (.27, -.67, '#E8D9B0')))]; prop(mb, 'toy', 'f44_ruotina', f44_toy_wheel, .52, .04, .502, 25); return mb
def f44_toy_wheel(m, Q):
    """Mulinello da ruscello: otto palette colorate su due forcelle, da mettere nell'acqua."""
    box(m, Q, (0, 0, .008), (.12, .09, .016), '#C99A5E', 0, bev=.004); [seg(m, Q, (s_*.045, 0, .01), (s_*.045, 0, .105), (.012, .014), '#A8784A', .003) for s_ in (-1, 1)]; rod(m, (-.060, 0, .095), (.060, 0, .095), .005, '#6E4628', n=8); turn_x(m, (0, 0, .095), .016, .055, '#C99A5E')
    for i in range(8): a = .7854*i; o = m.M.copy(); m.M = o @ Matrix.Translation((0, 0, .095)) @ Matrix.Rotation(a, 4, 'X'); box(m, Q, (0, 0, .040), (.050, .005, .062), F44_C8[i], 2, bev=.0015); m.M = o
ROOMS['ev_water_mill'] = f44_water_mill
# ---------- torretta della porta
def f44_lamplight(mb, idx, col='#F0A040'):
    """Carta accesa: chiara a meta' altezza, del suo colore vicino ai coperchi."""
    zs = [mb.v[i].z for i in idx]; a, b = min(zs), max(zs); c0, c1 = hx(col), hx('#FFE0A0')
    for i in idx: t = .85*math.sin(math.pi*(mb.v[i].z-a)/(b-a))**1.3; mb.c[i] = tuple(lerp(.80*u, v, t) for u, v in zip(c0, c1))
def p_f44_moon_gong(R):
    """Il grande gong delle otto valli: cerchio di lacca rossa, disco di bronzo con le terrazze sbalzate, otto lanterne attorno; accese quelle di chi e' ancora per strada."""
    mb = MB(); zc = 1.36; y = -.36; T = 6.28319; r1 = .92
    box(mb, R, (0, y, .035), (2.10, .86, .07), '#6A2E26', 0, bev=.016); box(mb, R, (0, y, .10), (1.50, .42, .10), '#8E8A92', 0, bev=.030)
    with evh_face(mb, 0, y, zc):
        for i in range(12): a0, a1 = T*(i+.5)/12, T*(i+1.5)/12; f44_wedge(mb, r1-.07, r1+.07, a0+.002, a1-.002, -.075, .075, tuple_hex(VERMV, R.uniform(.92, 1.08)), 4)
        [turn(mb, [(r-.012, -.085, .8), (r+.012, -.085, .8), (r+.012, .085, 1), (r-.012, .085, 1)], '#C9933A', reg=PLASTER, n=56) for r in (r1-.072, r1+.072)]
        [f44_wedge(mb, r1-.085, r1+.085, T*i/12-.030, T*i/12+.030, -.082, .082, BRASS, 1, reg=PLASTER) for i in range(12)]
        pr = [(0, .085, 1.25), (.06, .080, 1.2), (.105, .055, 1.0), (.125, .030, .6), (.16, .030, .95), (.30, .036, 1.04), (.45, .038, 1.0), (.525, .030, .75), (.555, .010, .9), (.560, -.05, .7), (.53, -.055, .4)][::-1]; turn(mb, pr, '#A9793C', reg=PLASTER, n=72, sm=1)
        for k, r in enumerate((.20, .245, .29)): turn(mb, [(r-.007, .030, .7), (r, .043, 1.15), (r+.007, .032, .8)][::-1], '#7E5424', reg=PLASTER, n=56)
        for i in range(8):                                                                          # otto valli: tre terrazze e un bollo di smalto ciascuna
            am = T*(i+.5)/8
            for j in range(3): rr = .345+.040*j; tube(mb, [(rr*math.cos(am+q*(.30-.05*j)), rr*math.sin(am+q*(.30-.05*j)), .039-.010*abs(q)) for q in (-1, -.5, 0, .5, 1)], .0085, col='#E2B45E', n=6, reg=PLASTER, k=3)
            o = getattr(mb, 'cls', None); mb.cls = GLAZE; soft(mb, (.480*math.cos(am), .480*math.sin(am), .026), (.050, .050, .024), F44_C8[i], 2.2, 0, 14, 7); mb.cls = o
    for s_ in (-1, 1):
        tube(mb, [(s_*.17, y, zc+.53), (s_*.19, y-.02, zc+.62), (s_*.23, y, zc+.80)], .016, col='#D9C08A', n=8, reg=PLASTER); soft(mb, (s_*.175, y-.03, zc+.49), (.05, .05, .05), '#D9C08A', 2, .1, 10, 7)
        tube(mb, [(s_*.80, y, .13), (s_*.74, y, .26), (s_*.70, y, .44), (s_*.64, y, zc-.66)], .085, .062, VERMV, 14, W_PAINT[1], 5); box(mb, R, (s_*.66, y, .21), (.16, .34, .13), '#8A2E26', 0, bev=.03); tube(mb, [(s_*.58, y, .19), (s_*.40, y, .22), (s_*.24, y, .33), (s_*.17, y, zc-.93)], .055, .045, '#8A2E26', 12, W_PAINT[1], 5)
    for i in range(8):                                                                              # le lanterne, su bracci d'ottone fuori dal cerchio
        a = math.radians(lerp(-6, 186, i/7)); c, s = math.cos(a), math.sin(a); L = 1.27; p, q = (r1*c, y, zc+r1*s), (L*c, y, zc+L*s+.12); tube(mb, [(p[0]+.07*c, y, p[2]+.07*s), ((p[0]+q[0])/2, y, max(p[2], q[2])+.04), q], .012, col=BRASS, n=7, reg=PLASTER)
        k0, f0, lit = len(mb.v), len(mb.f), i in (1, 3, 6)
        with put(mb, q[0], y, q[2]): paper_lamp(mb, R, 0, 0, -.145, .64, F44_C8[i], lit)
        if lit: f44_lamplight(mb, sorted({j for f, g in zip(mb.f[f0:], mb.m[f0:]) if g == 2 for j in f}), F44_C8[i])
        ring_rod(mb, (q[0], y, q[2]-.012), .016, .004, BRASS, 10, 'y')
    return mb
def p_f44_mallet_rest(R):
    """Forcella col mazzuolo del gong, all'altezza della mano."""
    mb = MB(); turn(mb, [(0, 0, .5), (.15, 0, .6), (.155, .035, .9), (.05, .07, .9), (.028, .14, .9), (.030, .66, 1), (.045, .70, 1), (0, .71, .9)], '#8A2E26', reg=W_PAINT[1], n=20, sm=1); box(mb, R, (0, 0, .725), (.34, .05, .045), '#8A2E26', 0, bev=.010); [box(mb, R, (s_*.15, q*.035, .765), (.035, .016, .055), '#8A2E26', 2, bev=.005) for s_ in (-1, 1) for q in (-1, 1)]
    prop(mb, 'mallet', 'f44_gong', f44_gong_mallet, 0, 0, .748); return mb
def f44_gong_mallet(m, Q):
    rod(m, (-.21, 0, .020), (.22, 0, .020), .015, '#A8703E', .013, 12, W_PAINT[1]); turn_x(m, (.24, 0, .020), .030, .06, '#C9933A')
    with put(m, .33, 0, .020, 0, 0, 90): turn(m, [(0, -.085, .7), (.055, -.080, .8), (.085, -.04, 1), (.088, .02, 1), (.060, .075, .9), (0, .085, .8)], '#E8D9B0', reg=PLASTER, n=18, sm=2); [ring_rod(m, (0, 0, z), r, .006, '#A8342E', 18) for z, r in ((-.045, .083), (.0, .090), (.045, .079))]
    ring_rod(m, (-.20, 0, .020), .020, .005, '#A8342E', 10, 'x'); [tube(m, [(-.215, 0, .015), (-.235, .010*s_, -.02), (-.23, .016*s_, -.07)], .006, .003, '#A8342E', 5, PLASTER) for s_ in (-1, 0, 1)]
def p_f44_road_floor(R):
    """Il pavimento della torretta: la botola sulla strada e otto file di sassi smaltati, una per ogni valle, fino al colore della sua lanterna."""
    mb = MB(); s = .56; T = 6.28319; z = .022
    for i in range(4):
        with put(mb, rz=90*i): tile(mb, R, [(-s-.13, -s-.13), (s+.13, -s-.13), (s, -s), (-s, -s)], '#5E4030', W_PAINT, .030, .010, .05, .002, wood=True); soft(mb, (-s-.06, -s-.06, .020), (.07, .07, .020), BRASS, 2, 0, 12, 5)
    [tile(mb, R, rect_poly(-s+2*s*j/7, -s+2*s*(j+1)/7, -s, s), R.choice(('#A06C40', '#8E5E38', '#AC7A4C')), W_PAINT, z, .010, .04, .003, wood=True) for j in range(7)]; box(mb, R, (0, 0, z+.001), (.018, 2*s, .005), '#2E2220', 1, bev=.001)
    for sx in (-1, 1):
        for y in (-.36, .36): box(mb, R, (sx*.33, y, z+.006), (.42, .060, .012), IRONC, 0, bev=.004); [soft(mb, (sx*(.17+.15*j), y, z+.008), (.026, .026, .012), '#6A6866', 2, 0, 7, 4) for j in range(3)]
        ring_rod(mb, (sx*.10, 0, z+.012), .050, .008, IRONC, 16); soft(mb, (sx*.155, 0, z+.002), (.030, .040, .020), IRONC, 2, 0, 8, 5)
    o = getattr(mb, 'cls', None); mb.cls = GLAZE
    for i in range(8):
        a = T*(i+.5)/8; c, s_ = math.cos(a), math.sin(a); r0 = min((s+.17)/max(abs(c), abs(s_)), 1.0); r1 = 1.90
        def P(t, i=i, c=c, s_=s_, r0=r0): r = lerp(r0, r1, t); w = .10*math.sin(t*5.5+i*1.7)*t**.5; return r*c-w*s_, r*s_+w*c
        n = 15
        for j in range(n):
            for q in (-1, 1): x, y = P(j/n); x += -s_*q*.034; y += c*q*.034; turn(mb, [(.036, 0, .6), (.034, .011, .95), (.020, .016, 1.05), (0, .017, 1.05)], tuple_hex(F44_C8[i], R.uniform(.82, 1.12)) if R.random() < .82 else '#D9CDB4', (x+R.gauss(0, .003), y+R.gauss(0, .003), 0), PLASTER, 9)
        x, y = P(1.); turn(mb, [(.135, 0, .6), (.130, .012, 1), (.105, .015, 1)], '#C9933A', (x, y, 0), PLASTER, 28); turn(mb, [(.105, .014, .95), (.05, .017, 1.05), (0, .018, 1.05)], F44_C8[i], (x, y, 0), PLASTER, 24)
    mb.cls = o; return mb
def p_f44_drop_lantern(R):
    """La lanterna da calare: carrucola sotto la catena del tetto, corda che corre alla galloccia. Origine a terra sotto la carrucola."""
    mb = MB(); z = 2.52; [box(mb, R, (s_*.045, 0, z-.08), (.016, .09, .22), IRONC, 2, bev=.004) for s_ in (-1, 1)]; o = mb.M.copy(); turn_x(mb, (0, 0, z-.12), .075, .05, '#8A5C36'); turn_x(mb, (0, 0, z-.12), .018, .13); mb.M = o
    tube(mb, [(0, -.078, z-.12), (0, -.078, 2.41), (0, -.078, 2.355)], .010, col=ROPE, n=6, reg=PLASTER, k=1); tube(mb, [(0, -.078+.078*(1-math.cos(q)), z-.12+.080*math.sin(q)) for q in (math.pi*i/8 for i in range(9))]+[(0, .078, z-.13)], .010, col=ROPE, n=6, reg=PLASTER, k=1)
    with put(mb, 0, -.078, 2.00, 20):
        R_ = .115; [turn(mb, p, '#2E2622', n=8) for p in ([(0, 0, .5), (R_+.02, 0, .7), (R_+.02, .03, 1), (0, .032, .9)], [(R_+.045, .25, .8), (R_+.04, .27, 1), (.05, .335, 1), (.02, .35, 1), (0, .35, .9)])]; [box(mb, R, (R_*math.cos(a), R_*math.sin(a), .14), (.014, .014, .23), '#8A2E26', 2, Matrix.Rotation(a, 4, 'Z'), .003) for a in (.7854*i for i in range(8))]
        with glow(mb, '#F0A24A'): turn(mb, [(R_-.008, .03, 1), (R_-.008, .25, 1)], '#F0A24A', reg=PLASTER, n=8)
        ring_rod(mb, (0, 0, .345), .035, .006, IRONC, 14, 'y')
    tube(mb, [(0, .078, z-.13), (1.4, .085, z-.075), (2.86, .092, z-.045)], .010, col=ROPE, n=6, reg=PLASTER, k=8)
    with put(mb, 2.865, .092, z-.115, 90): turn_x(mb, (0, 0, 0), .062, .045, '#8A5C36'); turn_x(mb, (0, 0, 0), .016, .11)
    [box(mb, R, (2.865, .092+s_*.045, z-.055), (.09, .014, .20), IRONC, 2, bev=.004) for s_ in (-1, 1)]; tube(mb, [(2.86+.068*math.sin(q), .092, z-.115+.068*math.cos(q)) for q in (math.pi/2*i/6 for i in range(7))]+[(2.930, .092, 2.1), (3.0, .06, 1.75), (3.02, .01, 1.53)], .010, col=ROPE, n=6, reg=PLASTER, k=3); return mb
def p_f44_cleat(R):
    """Galloccia con la corda avvolta a otto e la matassa di scorta."""
    mb = MB(); box(mb, R, (0, -.015, 0), (.13, .03, .30), '#6E4628', 2, bev=.008); box(mb, R, (0, -.055, 0), (.05, .05, .08), '#8A5C36', 2, bev=.008); seg(mb, R, (0, -.085, -.12), (0, -.085, .12), (.032, .030), '#8A5C36', .010)
    tube(mb, [(.034*math.sin(t), -.085-.022*math.cos(t*.5)-.002*t, .075*math.sin(t*.5)) for t in (.5*i for i in range(56))], .0085, col=ROPE, n=6, reg=PLASTER, k=1); [tube(mb, [(.06*math.sin(q)*(1+.08*j), -.10-.010*j, -.24-.15*math.cos(q)*(1+.05*j)) for q in (6.28319*i/16 for i in range(17))], .0085, col=ROPE, n=6, reg=PLASTER, k=1) for j in range(4)]; return mb
def f44_road_chart(m, Q):
    """Carta dipinta delle otto valli: monti, terrazze, otto strade colorate che si incontrano alla porta."""
    w, h = .62, .54; f = lambda u, v: Vector((w*(u-.5), .012*math.sin(v*5)-.004*math.sin(u*9), h*v))
    with tint(m, '#EBDDB6'): both_sheet(m, f, 10, 8, .003)
    [rod(m, (-w/2-.03, .006, z), (w/2+.03, .006, z), .013, '#8A2E26', n=10, reg=W_PAINT[1]) for z in (0, h)]; at = lambda x, z, d=-.007: (x, f(x/w+.5, z/h).y+d, z); g = (0, .20)
    for i in range(8):
        a = math.pi*(i+.5)/8; e = (.262*math.cos(a), .20+.255*math.sin(a)); k = .035*(-1)**i; P = [lerp(0, 1, t) for t in (0, .33, .66, 1)]; tube(m, [at(e[0]*t+k*math.sin(t*6.28)*math.sin(a), lerp(g[1], e[1], t)+k*math.sin(t*6.28)*math.cos(a)) for t in P], .0055, col=F44_C8[i] if i < 7 else '#B8A070', n=5, reg=PLASTER, k=4); soft(m, (*at(*e)[:2], e[1]-.010), (.030, .010, .030), F44_C8[i], 2, 0, 12, 5)
        if i < 7: b = a+.196; x, z = .225*math.cos(b), .20+.235*math.sin(b); c = tuple_hex('#7E98A0', Q.uniform(.85, 1.1)); s = .034; evh_shape(m, [(x-s, z-s*.8), (x+s, z-s*.8), (x, z+s*1.1)], at(x, z, -.0065)[1], c); evh_shape(m, [(x+s*.15, z-s*.8), (x+s, z-s*.8), (x, z+s*1.1)], at(x, z, -.0085)[1], '#4E6A78')
    [tube(m, [at(-.27+.02*j+.15*q, .055+.026*j+.012*math.sin(q*3+j)) for q in (0, .33, .66, 1)], .0035, col=('#5E8A4A', '#7E9E54', '#4E7E56')[j], n=5, reg=PLASTER, k=3) for j in range(3)]; [tube(m, [at(.08+.02*j+.15*q, .055+.026*j+.012*math.sin(q*3+j)) for q in (0, .33, .66, 1)], .0035, col=('#5E8A4A', '#7E9E54', '#4E7E56')[j], n=5, reg=PLASTER, k=3) for j in range(3)]
    for s_ in (-1, 1): box(m, Q, (s_*.030, at(0, .19)[1], .185), (.010, .008, .060), '#A8342E', 2, bev=.002)
    tube(m, [at(-.055, .222, -.009), at(0, .212, -.009), at(.055, .222, -.009)], .006, col='#A8342E', n=6, reg=PLASTER)
def f44_pinwheel(m, Q):
    """Girandola di carta in un vasetto: otto petali, uno per valle, lasciata alla porta da un bambino di passaggio."""
    turn(m, [(0, 0, .5), (.040, 0, .6), (.048, .03, 1), (.036, .075, 1), (.040, .082, 1.1), (.032, .080, .5), (.028, .03, .3), (0, .03, .3)], '#3F6A9A', reg=PLASTER, n=18, sm=1); rod(m, (0, 0, .03), (.012, -.006, .30), .006, '#C79C56', n=8); c = Vector((.012, -.020, .295))
    for i in range(8):
        a = .7854*i; e = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-e.z, 0, e.x)); f = lambda u, v: c+e*(.012+.095*v)+t*((u-.1)*.062*math.sin(3.1416*min(1, v*.9+.1)))+Vector((0, -.030*math.sin(3.1416*u)*v-.004, 0))
        with tint(m, F44_C8[i]): both_sheet(m, f, 4, 5, .0012)
    soft(m, (c.x, c.y-.012, c.z-.010), (.022, .016, .022), BRASS, 2, 0, 12, 7)
def f44_sandals(m, Q):
    """Sandaletti di paglia da bambino, legati col nastro rosso: lasciati qui quando i piedi sono cresciuti."""
    for s_ in (-1, 1):
        with put(m, s_*.036, -.030, .008, 0, 88, 7*s_):
            L, w = .15, .030; [tube(m, [((w-.0065*k)*math.cos(t)*(1+.12*math.sin(t)), L/2+(L/2-.0065*k)*math.sin(t), 0) for t in (6.28319*i/20 for i in range(21))], .0048, col=('#D9BC7A', '#C9A862', '#E2CB92')[k % 3], n=6, reg=PLASTER, k=1) for k in range(5)]; tube(m, [(0, .010, 0), (0, L-.02, 0)], .006, col='#C9A862', n=6, reg=PLASTER)
            [tube(m, [(0, L*.80, .004), (q*.020, L*.62, .024), (q*.028, L*.36, .006)], .0045, col='#A8342E', n=6, reg=PLASTER) for q in (-1, 1)]
    tube(m, [(-.036, -.026, .155), (-.010, -.016, .200), (0, -.004, .222), (.010, -.016, .200), (.036, -.026, .155)], .004, col='#A8342E', n=6, reg=PLASTER); rod(m, (0, .034, .214), (0, -.018, .222), .006, IRONC, n=8)
THEMES['f44_gate'] = ('rag jar coil bowl'.split(), 'straw coil logs'.split()); THEMES['f44_mill'] = (['flour'], 'straw pebbles coil'.split()); THEMES['f44_tea'] = (['bowl'], 'leaves'.split()); THEME_OF.update(ev_gate_room='f44_gate', ev_water_mill='f44_mill', ev_pavilion_room='f44_tea')
@enrich('ev_gate_room')
def _(rm, R, F):                                                                                    # chi e' di guardia: guarda la strada, batte il gong, accende la lanterna della valle, cala il lume, segna il passaggio
    X, Y, h = 3.1, 2.8, 2.6; f44_drop(rm, lambda p: p['nome'] in ('gong', 'rug_round', 'scroll', 'big_jar', 'rice_basket', 'crate', 'woven_stool')); on_wall(rm, F, 'WallRight', p_woven_stool(R), 2.75, out=.94); on_wall(rm, F, 'WallLeft', p_woven_stool(R), 1.5, out=.94); on_wall(rm, F, 'WallBack', p_rice_basket(R, .24, .30, False), 5.45, out=.40)
    for p in rm.pieces:
        if p['nome'] == 'lantern_bench': m = rm.g[p['g']]; a, b = p['a'][0], p['b'][0]; f44_lamplight(m, sorted({j for f, g in zip(m.f, m.m) if g == 2 and a <= f[0] < b for j in f}), '#E8622E')
    f44_drop(rm, lambda p: p['nome'] == 'hex_lantern' and f44_near(0, -.35)(p)); f44_unlight(rm, 0, -.35)
    on_wall(rm, F, 'WallBack', p_f44_moon_gong(R), X, out=.01, solid=.66); rm.put(p_f44_mallet_rest(R), 1.45, 2.32, -20, solid=.5); rm.light('omni', (-.25, Y-.80, 2.20), '#FFB060', 1.25, 4.4, True)
    rm.put(p_f44_road_floor(R), .001, -.25, 0, .002, solid=False); rm.put(p_f44_drop_lantern(R), 0, 0, 0, 0, 'Base', False); rm.light('omni', (0, -.08, 1.90), '#FFB45E', 1.7, 5.4); on_wall(rm, F, 'WallRight', p_f44_cleat(R), Y, 1.46, .05, False)
    m = MB(); prop(m, 'chart', 'f44_strade', f44_road_chart, 0, -.035, 0); on_wall(rm, F, 'WallLeft', m, 2.25, 1.14, .04, False)
    m = MB(); prop(m, 'keepsake', 'f44_sandali', f44_sandals, 0, -.045, 0); on_wall(rm, F, 'WallFront', m, 4.48, 1.22, .03, False); m = MB(); prop(m, 'toy', 'f44_girandola', f44_pinwheel, 0, 0, 0); on_wall(rm, F, 'WallRight', m, 1.70, 1.094, .19, False)
# ---------- padiglione: il te' dei viandanti
def p_f44_mats(R, r0=.98, r1=1.78):
    """Otto stuoie di paglia a trapezio attorno al fuoco, bordate di stoffa verde."""
    mb = MB(); T = 6.28319
    for i in range(8):
        a = T*i/8; f8 = math.tan(math.pi/8)
        with put(mb, rz=360*i/8):
            P = lambda u, v, e=0.: Vector((lerp(r0+e, r1-e, v), (u-.5)*2*(lerp(r0+e, r1-e, v)*f8-e-.012), .010)); n = 14; c = ('#D9C07E', '#CDB26E')[i % 2]
            for j in range(n): q = R.uniform(.94, 1.05); g = lambda u, v, j=j: P(u, (j+v)/n, .05)+Vector((0, 0, .003*(j % 2))); o = getattr(mb, 'cls', None); mb.cls = CLOTH_; mb_quad(mb, [g(0, 0), g(0, 1), g(1, 1), g(1, 0)][::-1], tuple_hex(c, q)); mb.cls = o
            Q = [P(0, 0, .025), P(1, 0, .025), P(1, 1, .025), P(0, 1, .025)]; [seg(mb, R, a_+Vector((0, 0, .0)), b_, (.050, .010), '#2E5E44', .003) for a_, b_ in zip(Q, Q[1:]+Q[:1])]
    return mb
def p_f44_tea_ring(R):
    """Il tavolo ad anello dei viandanti: otto lati, otto colori intarsiati, il braciere di pietra al centro col fuoco di carbone."""
    mb = MB(); T = 6.28319; h = .38; r0, r1 = .43, .93; f8 = 1/math.cos(math.pi/8)
    for i in range(8):
        a0, a1 = T*(i-.5)/8, T*(i+.5)/8; P = lambda r, a: (r*f8*math.cos(a), r*f8*math.sin(a))
        for j, (ra, rb) in enumerate(((r0, .59), (.595, .755), (.76, r1))): tile(mb, R, [P(ra, a0), P(rb, a0), P(rb, a1), P(ra, a1)], R.choice(('#8E4E30', '#9A5836', '#84462C')), W_PAINT, h, .010, .055, .002, wood=True)
        c, s = math.cos(T*i/8), math.sin(T*i/8); o = getattr(mb, 'cls', None); mb.cls = GLAZE
        with put(mb, 0, 0, h+.0005, 360*i/8): mb_quad(mb, [(.800, -.075, .002), (.860, 0, .002), (.800, .075, .002), (.740, 0, .002)], F44_C8[i]); [mb_quad(mb, [(.80, s_*.12-.022, .002), (.822, s_*.12, .002), (.80, s_*.12+.022, .002), (.778, s_*.12, .002)], F44_C8[i]) for s_ in (-1, 1)]
        mb.cls = o; x, y = P(r1-.03, a0); seg(mb, R, (x*.985, y*.985, h-.05), (x*.985, y*.985, 0), (.085, .085), PINEG, .018); soft(mb, (x*.985, y*.985, .0), (.12, .12, .06), '#2E5E44', 2.6, 0, 12, 7)
        x2, y2 = P(r1-.05, a1); x3, y3 = P(r1-.05, a0); seg(mb, R, (x3, y3, h-.10), (x2, y2, h-.10), (.030, .085), PINEG, .010)
        f44_wedge(mb, .33, .425, T*(i-.5)/8+.006, T*(i+.5)/8-.006, 0, h+.045, ('#A39C96', '#928C94', '#B2A89C')[i % 3], 3, reg=S_PAINT[0])
    for i in range(12): f44_wedge(mb, .305, .455, T*i/12+.012, T*(i+1)/12-.012, h+.040, h+.040+R.uniform(.050, .060), ('#B8AFA4', '#A39C96', '#C2B8AA')[i % 3], 2, reg=S_PAINT[0])      # cornice di pietra: tiene braci e cenere lontane dal legno
    turn(mb, [(.335, .36, .5), (.24, .365, .8), (.10, .385, .95), (0, .39, 1)], '#8A7C74', reg=PLASTER, n=28, wob=.05)
    for i in range(34):                                                                             # carbone acceso
        a, q = 2.4*i, .25*((i+.5)/34)**.5; z = .375+.055*(1-q/.25); lit = q < .19 and i % 5
        (soft(mb, (q*math.cos(a), q*math.sin(a), z), (.062, .050, .045), '#3A3234', 3, .1, 8, 6) if not lit else None)
        if lit:
            with glow(mb, '#FF7A20'): soft(mb, (q*math.cos(a), q*math.sin(a), z), (.060, .050, .045), R.choice(('#F0601A', '#FF8E2E', '#D8480F')), 3, .1, 8, 6)
    with put(mb, 0, 0, .42): flame(mb, R, .17, .17)
    for a in (.5, 2.6, 4.7): tube(mb, [(.36*math.cos(a), .36*math.sin(a), .42), (.24*math.cos(a), .24*math.sin(a), .555), (.13*math.cos(a), .13*math.sin(a), .575)], .012, col=IRONC, n=7, reg=PLASTER)
    ring_rod(mb, (0, 0, .575), .14, .011, IRONC, 24)
    for i, (a, r) in enumerate(((100, .66), (62, .68))): prop(mb, 'bowl', f'f44_te{i}', lambda m, Q, c=F44_C8[(1, 3)[i]]: f44_tea_bowl(m, c), r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), h+.001, 30*i)
    a = math.radians(188); prop(mb, 'jug', 'f44_teiera', f44_teapot, .66*math.cos(a), .66*math.sin(a), h+.001, 210)
    with put(mb, .60*math.cos(.1), .60*math.sin(.1)-.10, h, 12): box(mb, R, (0, 0, .012), (.30, .20, .024), '#2E2622', 0, bev=.008); [kaki(mb, R, -.09+.09*(q % 3), -.045+.09*(q//3), .064, .036) for q in range(5)]
    return mb
def f44_tea_bowl(m, c):
    turn(m, [(0, .004, .5), (.024, 0, .6), (.028, .008, .8), (.046, .026, .95), (.054, .055, 1), (.055, .068, 1.1), (.050, .067, .8), (.044, .040, .55), (0, .038, .5)], c, reg=PLASTER, n=26, sm=1); o = getattr(m, 'cls', None); m.cls = GLAZE; turn(m, [(.0485, .052, 1), (0, .053, 1.05)], '#9A8A3A', reg=PLASTER, n=22); m.cls = o
def f44_teapot(m, Q):
    """Teierina panciuta di smalto verde acqua col manico di canna."""
    turn(m, [(0, 0, .5), (.050, 0, .6), (.078, .025, .9), (.086, .060, 1), (.070, .095, 1), (.040, .110, .9), (.042, .115, 1.1), (.020, .128, 1), (0, .130, 1)], '#4E9A94', reg=PLASTER, n=26, sm=1); soft(m, (0, 0, .127), (.020, .020, .020), '#E8D9B0', 2, 0, 10, 7); tube(m, [(.072, 0, .055), (.105, 0, .070), (.125, 0, .105)], .015, .008, '#4E9A94', 9, PLASTER); tube(m, [(-.060, 0, .095), (-.058, 0, .165), (0, 0, .195), (.058, 0, .165), (.060, 0, .095)], .007, col='#C79C56', n=7, reg=PLASTER); [ring_rod(m, (x, 0, z), .009, .003, '#8A6A34', 8, 'y') for x, z in ((-.058, .150), (.058, .150), (0, .195))]
def p_f44_smoke_cap(R):
    """Lo sfiato al colmo: collare annerito dal fumo, stecche inclinate con il cielo in mezzo, tappo di tavole rialzato. Origine sul collare."""
    mb = MB(); n = 16
    with glow(mb, '#D6E6EE'): sheet(mb, lambda u, v: Vector((.365*math.cos(6.2832*u), .365*math.sin(6.2832*u), .03+.17*v)), 24, 1, PLASTER, 1., lambda u, v: (.4, .4), flip=True)
    turn(mb, [(.36, -.03, .6), (.44, -.06, .9), (.45, .00, 1), (.35, .035, .8), (.33, .01, .6), (.36, -.03, .6)], '#4A4038', n=8, reg=W_PAINT[1]); turn(mb, [(.37, .20, .6), (.32, .215, .7), (0, .225, .6)][::-1], '#6E5A48', n=8, reg=W_PAINT[1])
    for i in range(n): a = 6.2832*(i+.5)/n; box(mb, R, (.345*math.cos(a), .345*math.sin(a), .115), (.016, .050, .19), '#3E6A50', 2, Matrix.Rotation(a, 4, 'Z'), .003)
    for z in (.085, .145): ring_rod(mb, (0, 0, z), .338, .008, '#3E6A50', 24)
    rod(mb, (-.34, 0, .02), (.34, 0, .02), .020, IRONC, n=8); return mb
def p_f44_ribbon(R, i):
    """Uno degli otto nastri delle valli, annodato alla trave, col suo campanellino."""
    mb = MB(); c = EIGHTC[i]; L = .46+.09*((i*3) % 4);
    with tint(mb, c): both_sheet(mb, lambda u, v: Vector(((u-.5)*.10, .030*math.sin(v*6+i), -L*v)), 3, 12, .003)
    soft(mb, (0, 0, -.025), (.07, .05, .05), c, 2, 0, 9, 6); turn(mb, [(.026, -.03, .8), (.022, .005, 1), (.010, .020, 1), (0, .023, 1)], BRASS, (0, .030*math.sin(6+i), -L-.01), n=12); return mb
def p_f44_great_kettle(R, top=4.05):
    """Il bollitore grande di rame, appeso al lanternino del tetto con corda, canna di bambu' e gancio che si alza e si abbassa."""
    mb = MB(); z = .588
    turn(mb, [(0, 0, .5), (.15, .002, .6), (.225, .05, .85), (.250, .13, 1), (.235, .21, 1), (.17, .275, .98), (.115, .295, .8), (.118, .31, 1.1), (.10, .318, 1), (.045, .352, 1), (0, .358, 1)], COPPER, (0, 0, z), PLASTER, 40, 2); soft(mb, (0, 0, z+.352), (.055, .055, .05), '#5E3A2A', 2.2, 0, 14, 9); [turn(mb, [(r-.002, zz-.007, .8), (r+.005, zz, 1.15), (r-.002, zz+.007, .9)], BRASS, (0, 0, z), PLASTER, 40) for r, zz in ((.250, .13), (.172, .275))]
    tube(mb, [(.20, 0, z+.09), (.30, 0, z+.12), (.335, 0, z+.21), (.385, 0, z+.26)], .040, .020, COPPER, 12, PLASTER); [soft(mb, (0, s_*.205, z+.215), (.05, .03, .05), BRASS, 2, 0, 10, 7) for s_ in (-1, 1)]
    tube(mb, [(0, -.215, z+.24), (0, -.225, z+.42), (0, -.10, z+.56), (0, 0, z+.585), (0, .10, z+.56), (0, .225, z+.42), (0, .215, z+.24)], .013, col=IRONC, n=9, reg=PLASTER)
    zh = z+.585; tube(mb, [(-.045, 0, zh+.035), (-.030, 0, zh-.020), (.020, 0, zh-.026), (.040, 0, zh+.03), (.012, 0, zh+.10), (0, 0, zh+.20)], .012, col=IRONC, n=9, reg=PLASTER)
    turn(mb, [(.030, zh+.18, .7), (.034, zh+.19, 1), (.030, zh+.60, 1), (.035, zh+.615, 1.05), (.030, zh+.63, 1), (.030, zh+1.05, 1), (.034, zh+1.06, 1), (0, zh+1.07, .8)], '#C79C56', reg=PLASTER, n=16)
    P = [(-.19, zh+.565), (-.11, zh+.52), (0, zh+.505), (.12, zh+.53), (.20, zh+.60), (.11, zh+.625), (0, zh+.625), (-.11, zh+.61)]; cut_shape(mb, [(a, b) for a, b in P], -.055, .024, '#3E7A4E'); tube(mb, [(-.18, -.057, zh+.566), (0, -.058, zh+.565), (.19, -.057, zh+.60)], .005, col='#E8D9B0', n=5, reg=PLASTER)     # la leva a foglia che blocca l'altezza
    tube(mb, [(.17, -.04, zh+.60), (.10, -.02, zh+.85), (0, 0, zh+1.10), (0, 0, zh+1.5), (0, 0, top)], .013, col=ROPE, n=7, reg=PLASTER, k=6); return mb
def p_f44_tea_cabinet(R):
    """Il mobile dei te': otto cassetti, uno per valle, col nastro del suo colore; sopra i barattoli, il misurino e i sassi portati dai viandanti."""
    mb = MB(); w, d, h = 1.56, .48, .68; c = '#7E3A2A'
    box(mb, R, (0, -d/2, h-.02), (w+.10, d+.06, .045), c, 0, bev=.014); box(mb, R, (0, -d/2, h/2), (w-.02, d-.04, h-.10), '#5E2A20', 0, bev=.010); [box(mb, R, (s_*(w/2-.03), -d+.05, h/2), (.07, .07, h-.02), c, 2, bev=.014) for s_ in (-1, 1)]; box(mb, R, (0, -d+.03, .07), (w-.10, .05, .08), c, 0, bev=.010)
    for i in range(8):
        x, z = -w/2+.225+.370*(i % 4), .235+.265*(i//4); box(mb, R, (x, -d+.008, z), (.345, .030, .245), '#9A4E36', 0, bev=.012); box(mb, R, (x, -d-.008, z), (.275, .012, .180), F44_C8[i], 0, bev=.006); box(mb, R, (x, -d-.012, z), (.230, .012, .135), '#9A4E36', 0, bev=.005); ring_rod(mb, (x, -d-.030, z-.020), .026, .005, BRASS, 16, 'y'); soft(mb, (x, -d-.024, z-.002), (.024, .022, .024), BRASS, 2, 0, 9, 6)
    for i, (x, r, hh) in enumerate(((-.66, .060, .19), (-.51, .055, .15), (-.37, .060, .19), (-.23, .052, .14))): turn(mb, [(0, 0, .5), (r, .002, .7), (r+.003, .015, 1), (r, hh*.68, 1), (r+.004, hh*.69, .8), (r+.004, hh*.72, 1.1), (r+.004, hh*.95, 1), (r*.8, hh, 1.05), (0, hh, 1)], F44_C8[(1, 6, 2, 4)[i]], (x, -.36, h+.003), PLASTER, 24); turn(mb, [(r+.0045, hh*.25, 1), (r+.0055, hh*.40, 1.1), (r+.0045, hh*.55, 1)], '#E8D9B0', (x, -.36, h+.003), PLASTER, 24)
    flat_basket(mb, R, .60, -.30, h+.003, .17, 'tea'); prop(mb, 'herbs', 'f44_te', f44_tea_bundle, .02, -.38, h+.004, 20); prop(mb, 'keepsake', 'f44_sassi', f44_stones8, .27, -.37, h+.004, 0); return mb
def f44_tea_bundle(m, Q):
    """Mazzetto di te' di montagna legato in una foglia."""
    soft(m, (0, 0, 0), (.15, .085, .055), '#6E8A3E', 2.6, .06, 18, 9); [tube(m, [(.05+.004*i, (i-2.5)*.010, .028), (.10, (i-2.5)*.016, .034), (.135+.01*(i % 3), (i-2.5)*.024, .030+.006*(i % 2))], .006, .002, ('#4E6A30', '#7E9A4A')[i % 2], 5, PLASTER) for i in range(6)]; [tube(m, [(x, .046*math.cos(q), .028+.032*math.sin(q)) for q in (.5236*i for i in range(13))], .004, col='#A8342E', n=5, reg=PLASTER, k=1) for x in (-.03, .02)]
def f44_stones8(m, Q):
    """Otto sassi di fiume su un vassoio di sabbia: ognuno porta dipinta un'onda col colore della valle da cui viene."""
    box(m, Q, (0, 0, .008), (.30, .20, .016), '#2E2622', 0, bev=.005); [box(m, Q, (0, s_*.095, .018), (.30, .012, .024), '#2E2622', 0, bev=.004) for s_ in (-1, 1)]; [box(m, Q, (s_*.145, 0, .018), (.012, .20, .024), '#2E2622', 1, bev=.004) for s_ in (-1, 1)]; box(m, Q, (0, 0, .018), (.28, .18, .008), '#D9CDB0', 0, bev=.002)
    for i in range(8):
        x, y = -.10+.066*(i % 4), -.040+.080*(i//4); s = (.052, .046, .056, .044, .048, .055, .045, .050)[i]; soft(m, (x, y, .021), (s, s*.82, s*.50), ('#8E8A92', '#A8A29A', '#7A7E86')[i % 3], 2.3, .05, 14, 8); tube(m, [(x+s*.36*q, y+.005*math.sin(q*4+i), .021+s*.50*(1-.16*q*q)-.0005) for q in (-1, -.5, 0, .5, 1)], .0036, col=F44_C8[i], n=5, reg=PLASTER, k=3)
def p_f44_spring(R):
    """La sorgente: l'acqua della montagna entra da una canna, riempie la vasca di pietra e il troppo pieno torna fuori dal muro."""
    mb = MB(); w, d, h = .92, .46, .54; g = '#8E929A'
    for r in range(3):
        n = (3, 4, 3)[r]; z1 = h*(r+1)/3; [tile(mb, R, rect_poly(-w/2+w*i/n, -w/2+w*(i+1)/n, -d, -d+.09), R.choice((g, '#9E9A96', '#7E868A')), S_PAINT, z1, .018, h/3, .003) for i in range(n)]; [tile(mb, R, rect_poly(*sorted((s_*w/2, s_*(w/2-.09))), -d+.09, 0), R.choice((g, '#9E9A96')), S_PAINT, z1, .018, h/3, .003) for s_ in (-1, 1)]
    mb_quad(mb, [(-w/2+.08, -.0, .20), (w/2-.08, -.0, .20), (w/2-.08, -d+.08, .20), (-w/2+.08, -d+.08, .20)][::-1], '#5E6A6A'); o = getattr(mb, 'cls', None); mb.cls = GLAZE; f = lambda u, v: Vector((lerp(-w/2+.085, w/2-.085, u), lerp(-d+.085, -.005, v), h-.075+.004*math.sin(30*math.hypot(u-.42, (v-.55)*.5))))
    with tint(mb, '#7FB8B4'): sheet(mb, f, 18, 9, PLASTER, lambda u, v: .85+.25*math.sin(30*math.hypot(u-.42, (v-.55)*.5)), lambda u, v: (.3+.2*u, .3+.2*v), flip=False)
    [tube(mb, [(-.07+x, -.175, .775), (-.07+x, -.200, .72), (-.07+x*1.2, -.215, .60), (-.07+x*1.5, -.22, h-.085)], .010, .013, '#D6EEEA', 6, PLASTER, 4) for x in (-.010, .008)]; mb.cls = o
    with put(mb, -.07, 0, .80, 0, 100): turn(mb, [(.034, -.03, .8), (.034, .185, 1), (.026, .186, .6), (.024, .10, .3)], '#C79C56', reg=PLASTER, n=14); [ring_rod(mb, (0, 0, z), .035, .005, '#8A6A34', 14) for z in (.03, .12)]
    box(mb, R, (-.07, -.015, .80), (.20, .035, .20), PINEG, 0, bev=.010)
    with put(mb, .36, -.02, h-.045, 0, 100): turn(mb, [(.028, -.08, .8), (.028, .05, 1)], '#C79C56', reg=PLASTER, n=12)                                  # troppo pieno
    xd, yd = -w/2-.20, -.20; o = getattr(mb, 'cls', None)                                                                                       # scarico: dalla vasca una canna porta l'acqua nella bocchetta di pietra a terra
    tube(mb, [(-w/2+.10, yd, h-.075), (-w/2-.02, yd, h-.080), (xd-.01, yd, h-.115)], .024, col='#C79C56', n=9, reg=PLASTER, k=3); [ring_rod(mb, (x, yd, z), .026, .004, '#8A6A34', 12, 'x') for x, z in ((-w/2-.03, h-.081), (xd+.03, h-.105))]; seg(mb, R, (xd+.03, yd+.02, h-.13), (xd+.03, 0, h-.20), (.028, .030), PINEG, .006)
    mb.cls = GLAZE; tube(mb, [(xd-.012, yd, h-.118), (xd-.030, yd, h-.17), (xd-.034, yd, .25), (xd-.034, yd, .012)], .010, .015, '#D6EEEA', 6, PLASTER, 4); mb_quad(mb, [(xd-.12, yd-.10, .012), (xd+.06, yd-.10, .012), (xd+.06, yd+.10, .012), (xd-.12, yd+.10, .012)], '#4E7A7A'); mb.cls = o
    [tile(mb, R, P, c, S_PAINT, .045, .012, .05, .002) for P, c in ((rect_poly(xd-.20, xd+.14, yd-.18, yd-.10), g), (rect_poly(xd-.20, xd+.14, yd+.10, yd+.18), '#9E9A96'), (rect_poly(xd-.20, xd-.12, yd-.10, yd+.10), '#7E868A'), (rect_poly(xd+.06, xd+.14, yd-.10, yd+.10), g))]; [rod(mb, (xd-.12+.045*i, yd-.11, .036), (xd-.12+.045*i, yd+.11, .036), .006, IRONC, n=6) for i in range(1, 4)]
    prop(mb, 'scoop', 'f44_mestolo', f44_ladle, .26, -d+.05, h+.001, 100); prop(mb, 'toy', 'f44_barchetta', f44_leaf_boat, .16, -.20, h-.083, 40); return mb
def f44_ladle(m, Q):
    turn(m, [(0, 0, .5), (.038, .001, .7), (.040, .055, 1), (.036, .056, .9), (.034, .008, .4), (0, .008, .35)], '#C79C56', reg=PLASTER, n=18); rod(m, (.034, 0, .035), (.30, 0, .040), .006, '#A87E40', n=8)
def f44_leaf_boat(m, Q):
    """Barchetta: guscio di corteccia, un bastoncino, una foglia rossa per vela."""
    f = lambda u, v: Vector((.055*(2*u-1), .024*max(0, math.sin(3.1416*(.06+.88*u)))**.7*(2*v-1), .006+.020*(2*v-1)**2+.010*(2*u-1)**4))
    with tint(m, '#8A5C36'): both_sheet(m, f, 12, 8, .0025)
    rod(m, (0, 0, .008), (.004, 0, .095), .003, '#6E4628', n=6); V = Vector((.006, 0, .030)); g = lambda u, v: V+Vector((.046*max(0, math.sin(3.1416*v))**.8*(u-.15), .012*math.sin(3.1416*u)*math.sin(3.1416*v), .066*v))
    with tint(m, '#B8382A'): both_sheet(m, g, 6, 8, .0012)
def f44_flute(m, Q):
    """Flauto di canna con sette fori, legature nere e una nappa verde."""
    L = .44; o = m.M.copy(); m.M = o @ Matrix.Translation((-L/2, 0, .014)) @ Matrix.Rotation(math.pi/2, 4, 'Y'); turn(m, [(.009, 0, .4), (.014, .001, .9), (.0135, L*.5, 1), (.0125, L-.001, 1), (.008, L, .4)], '#C79C56', reg=PLASTER, n=16); [turn(m, [(.0138, z-.007, 1), (.0150, z, 1), (.0138, z+.007, 1)], '#2E2622', reg=PLASTER, n=16) for z in (.03, .12, .30, L-.03)]; m.M = o
    [soft(m, (-L/2+.09, 0, .0255), (.014, .010, .004), '#2E1E16', 2, 0, 10, 4)]; [soft(m, (-L/2+.18+.032*i, 0, .0250), (.009, .009, .004), '#2E1E16', 2, 0, 9, 4) for i in range(6)]; tube(m, [(L/2-.03, .010, .010), (L/2-.01, .035, .006), (L/2-.03, .06, .006)], .003, col='#2E5E44', n=5, reg=PLASTER); [tube(m, [(L/2-.03, .06, .006), (L/2-.035+.006*q, .085, .006), (L/2-.04+.010*q, .115, .005)], .003, .002, '#3E7A4E', 5, PLASTER, 2) for q in (-1, 0, 1, 2)]
def p_f44_low_bench(R, w, c):
    """La panca della finestra, coi due guanciali posati sul sedile invece che infilati nel davanzale."""
    mb = p_window_bench(R, w, c); n, k = 2*11*19, 2*10*18
    for L in (mb.v, mb.c, mb.s): del L[-n:]
    for L in (mb.f, mb.uv, mb.m, mb.sm): del L[-k:]
    pad(mb, R, -w/2+.27, -.27, .485, .38, .34, '#C9593A', 6, None, .10); pad(mb, R, w/2-.26, -.26, .485, .36, .34, '#D8B26A', -8, None, .10); return mb
def p_f44_tea_bush(R):
    """Pianta di te' in vaso, quella da cui si colgono le foglie: rami veri, foglie attaccate, qualche fiore bianco."""
    mb = MB(); turn(mb, [(.13, 0, .6), (.17, .03, .9), (.21, .20, 1), (.19, .32, 1), (.215, .35, 1), (.205, .37, 1), (.175, .35, .7), (.17, .30, .5)], '#B8653E', n=26); turn(mb, [(.178, .31, .6), (.09, .325, .8), (0, .33, .8)], '#5A4030', reg=PLASTER, n=20)
    for i in range(9):
        a, q, H = 2.4*i, .10+.17*((i+.5)/9), R.uniform(.36, .52)*(1.15-.35*i/9); c, s_ = math.cos(a), math.sin(a); B = lambda t: Vector((q*c*t**1.4+.02*c, q*s_*t**1.4+.02*s_, .31+H*t)); tube(mb, [tuple(B(t/5)) for t in range(6)], .011, .005, '#7A5638', 6, W_PAINT[1], 1)
        for k in range(11):
            t = .30+.70*k/10; g = 2.4*k+a; L = R.uniform(.075, .105); o = B(t); d = Vector((math.cos(g), math.sin(g), .55)).normalized(); w = Vector((-math.sin(g), math.cos(g), 0))
            f = lambda u, v, o=o, d=d, w=w, L=L: o+d*(L*v)+w*((u-.5)*L*.62*math.sin(math.pi*min(1, .06+.94*v)**.85))+Vector((0, 0, abs(u-.5)*L*.22-L*.30*v*v))
            with tint(mb, R.choice(('#4E8A4A', '#5E9A50', '#3E7A46', '#86B45C') if t < .9 else ('#A6CC6A', '#94C060'))): both_sheet(mb, f, 4, 5, .002)
        if i % 3 == 0: o = B(.8)+Vector((c, s_, .3))*.045; [soft(mb, (o.x+.016*math.cos(e), o.y+.016*math.sin(e), o.z), (.024, .024, .012), '#F6EEDC', 2, 0, 7, 4) for e in (0, 1.257, 2.513, 3.77, 5.027)]; soft(mb, (o.x, o.y, o.z+.007), (.016, .016, .014), '#E2B040', 2, 0, 7, 4); tube(mb, [tuple(B(.8)), tuple(o)], .004, col='#7A5638', n=5, reg=PLASTER, k=1)
    return mb
@enrich('ev_pavilion_room')
def _(rm, R, F):                                                                                    # il te' dei viandanti: si entra, ci si sciacqua le mani, si siede, si beve; chi resta gioca o suona guardando la valle
    f44_drop(rm, lambda p: p['nome'] in ('rug_round', 'stone_game', 'low_table_ev', 'round_stove_small', 'big_jar', 'ribbon_ring')); f44_drop(rm, lambda p: any(f44_near(.92*math.cos(q), .10+.92*math.sin(q), .03)(p) for q in (0, 1.5708, 3.14159, 4.71239))); f44_drop(rm, lambda p: p['nome'] == 'hex_lantern' and f44_near(0, .35)(p)); f44_unlight(rm, 0, .35); f44_unlight(rm, -1.35, -1.35); f44_drop(rm, lambda p: p['nome'] == 'window_bench')
    f44_drop(rm, lambda p: p['nome'] == '-' and not p['wall'] and f44_near(2.45*math.cos(math.radians(315)), 2.45*math.sin(math.radians(315)), .25)(p)); at = ringer(rm, 3.05); place = lambda m, r, deg, rz=0, solid=True, z=0.: place_at(rm, m, r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg)), rz, z, 'Base', solid)
    rm.put(p_f44_mats(R), 0, .03, 0, .010, solid=False); rm.put(p_f44_tea_ring(R), 0, .03, 0, solid=.92); rm.put(p_f44_great_kettle(R), 0, .03, 160, solid=False); rm.light('omni', (0, -.02, 1.24), '#FF9A48', 1.9, 5.0, True); rm.info['sky'] = 1.5
    place_at(rm, p_f44_smoke_cap(R), 0, 0, 0, 4.50, 'Ceiling', False); [place_at(rm, p_f44_ribbon(R, i), 1.40*math.cos(.7854*i), 1.40*math.sin(.7854*i), 45*i+90, 3.95, 'Ceiling', False) for i in range(8)]      # i nastri stanno alla corona di travi, lontani dalla verticale del fuoco
    for i in range(8): m = MB(); pad(m, R, 0, 0, 0, .46, .46, F44_C8[i], 0, None, .11); a = 45*i+R.uniform(-3, 3); place(m, 1.36, a, a+R.uniform(-8, 8), False, .022)
    at(p_f44_tea_cabinet(R), 225, .03); at(p_f44_spring(R), 315, .03); place(p_stone_game(R), 2.30, 45, 20, .85); m = MB(); pad(m, R, 0, 0, 0, .44, .44, '#D8B26A', 0, None, .11); place(m, 2.42, 180, 4, False, .012)
    for d, c in ((45, '#3E7A4E'), (90, '#4E6A8E'), (135, '#3E7A4E')): at(p_f44_low_bench(R, 1.90, c), d, .08)
    f44_drop(rm, lambda p: p['nome'] == '-' and not p['wall'] and f44_near(-1.05, -2.63, .06)(p)); rm.put(p_f44_tea_bush(R), -1.05, -2.63, 0, solid=.8)
    m = p_basket(R, .20, .24, 'logs'); place(m, 2.95, 293, 0, .8); m = MB(); prop(m, 'instrument', 'f44_flauto', f44_flute, 0, 0, 0); at(m, 90, .34, .502, 'Base', False, 12)
