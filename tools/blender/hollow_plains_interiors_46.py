# Quinta revisione delle stanze, gruppo H (eseguito da hollow_plains_interiors.py).
# Ghiacciaia dei cacciatori, avamposto di pietra blu, camera sopra la bottega delle conchiglie.
# ---------- attrezzi: ritrovare, spostare e togliere pezzi gia' posati (le misure sono quelle finali, dopo grow())
def h46_piece(rm, nome, n=0): return [p for p in rm.pieces if p['nome'] == nome][n]
def h46_to(rm, p, X, Y, drz=0, z=None):
    """Porta il pezzo p nel punto finale (X, Y), girato di drz gradi, con collisione, fuochi e oggetti."""
    x, y = grown_xy(rm, X, Y); c = p['at']; q = Vector((x, y, c.z if z is None else z)); M = Matrix.Translation(q) @ Matrix.Rotation(math.radians(drz), 4, 'Z') @ Matrix.Translation(-c); m = rm.g[p['g']]; a, b = p['a'], p['b']
    for i in range(a[0], b[0]): m.v[i] = M @ m.v[i]
    for i in range(a[1], b[1]): rm.col[i] = (M @ rm.col[i][0], *rm.col[i][1:])
    for i in range(a[2], b[2]): m.fires[i] = (M @ Vector(m.fires[i][0]), *m.fires[i][1:])
    for i in range(a[3], b[3]): m.props[i] = (m.props[i][0], M @ m.props[i][1])
    p['at'] = q
def h46_cut(m, bad):
    """Toglie dalla mesh le facce per cui bad(indici) e' vero; i vertici restano sciolti e non si esportano."""
    K = [not bad(f) for f in m.f]
    for k in ('f', 'uv', 'm', 'sm'): setattr(m, k, [q for q, s_ in zip(getattr(m, k), K) if s_])
def h46_drop(rm, *P):
    for p in P:
        a, b = p['a'], p['b']; m = rm.g[p['g']]; h46_cut(m, lambda f: a[0] <= f[0] < b[0]); rm.pieces.remove(p); n, k = b[1]-a[1], b[3]-a[3]
        for i in range(a[0], b[0]): m.v[i] = Vector((0, 0, 0))                                      # sciolti, fuori dai conti d'ingombro
        del rm.col[a[1]:b[1]]; e = a[1]; rm.loose = {i-n if i >= e+n else i for i in getattr(rm, 'loose', set()) if not e <= i < e+n}
        if k: del m.props[a[3]:b[3]]
        for q in rm.pieces:
            for w in ('a', 'b'):
                if q[w][1] >= b[1]: q[w][1] -= n
                if k and q['g'] == p['g'] and q[w][3] >= b[3]: q[w][3] -= k
def h46_light(rm, i, X, Y, z, e=1., r=None):
    """Sposta la luce i; e moltiplica la sua forza."""
    kv = SPACE.get(rm.name, (1, 1))[1]; x, y = grown_xy(rm, X, Y); l = rm.lights[i]; l['pos'] = [round(x, 3), round(z/kv if z/kv > 1.3 else z, 3), round(-y, 3)]; l['energy'] *= e; l['range'] = r or l['range']
def h46_fan(mb, c, r, col, q=.35, N=None, k=6):
    """Dischetto di conchiglia a doppio cono, orientato secondo N."""
    N = Vector(N or (0, -1, 0)).normalized(); a = N.orthogonal().normalized(); b = N.cross(a); c = Vector(c); V = [c+N*r*q]+[c+(a*math.cos(6.2832*i/k)+b*math.sin(6.2832*i/k))*r for i in range(k)]+[c-N*r*q]
    with tint(mb, col): mb.add(V, [(0, 1+i, 1+(i+1) % k) for i in range(k)]+[(k+1, 1+(i+1) % k, 1+i) for i in range(k)], [uv(PLASTER, .4, .4)]*(k+2), [1.06]+[.84]*k+[1.0], smooth=True)
# ---------- ghiacciaia: il pozzo del freddo
def p_h46_ice_well(R, r=.53, dep=1.20):
    """Il pozzo del ghiaccio sotto l'arco di mascella di balena: i blocchi scendono con le tenaglie e il bozzello, l'acqua di fusione cola in fondo e torna al mare."""
    mb = MB(); w = lambda a, z: r*(1+.045*math.sin(3*a+z*5)+.03*math.sin(7*a-z*9))+.17*max(0, 1-9*z); c0, c1 = hx('#C8EEF6'), hx('#1F7FB4')
    with icy(mb): sheet(mb, lambda u, v: Vector((w(6.2832*u, v)*math.cos(6.2832*u), w(6.2832*u, v)*math.sin(6.2832*u), .04-(dep+.04)*v)), 40, 9, PLASTER, lambda u, v: tuple(lerp(p, q, min(1, v*1.15))*(.90+.16*n3((math.cos(6.2832*u)*2, math.sin(6.2832*u)*2, v*5), 1.4)) for p, q in zip(c0, c1)), lambda u, v: (tri_wave(u*4), tri_wave(v*2)))
    with glow(mb, '#FFFFFF'):                                                                         # il fondo e' ghiaccio di mare: il giorno passa sotto dalla riva
        mb.t = None; n, m = 28, 4; mb.add([(r*1.05*(j/m)*math.cos(6.2832*i/n), r*1.05*(j/m)*math.sin(6.2832*i/n), -dep) for j in range(m+1) for i in range(n)], [(n*j+i, n*j+n+i, n*j+n+(i+1) % n, n*j+(i+1) % n) for j in range(m) for i in range(n)], [uv(PLASTER, .4, .4)]*(n*(m+1)), [tuple(q*(.62+.55*abs(n3((j*math.cos(6.2832*i/n), j*math.sin(6.2832*i/n), 3), .9))) for q in (.16, .66, .92)) for j in range(m+1) for i in range(n)], smooth=True)
    for x, y, z, s, a in ((-.17, .10, -1.18, (.44, .40, .38), 12), (.24, .16, -1.18, (.36, .36, .36), -20), (.06, -.26, -1.18, (.42, .34, .34), 6), (-.10, .14, -.79, (.42, .38, .36), -9), (.25, -.10, -.80, (.34, .36, .34), 24)):
        with put(mb, x, y, z, a), icy(mb): soft(mb, (0, 0, 0), s, R.choice(('#8EE0F6', '#6CCDEE', '#B4F0FC')), 10, .012, 18, 10, dark=.72)
    for _ in range(60): a, q = R.uniform(0, 6.283), R.uniform(0, .34); x, y, b = q*math.cos(a), q*math.sin(a), R.uniform(0, 6.283); rod(mb, (x, y, -.415), (x+.16*math.cos(b), y+.16*math.sin(b), -.41+R.uniform(-.02, .02)), .0045, R.choice(('#D9BC7A', '#C4A562', '#E6CF96')), .002, 4)
    n = 13                                                                                            # parapetto di massi con la neve pressata sopra
    for i in range(n):
        a = 6.2832*(i+.5)/n; h = R.uniform(.27, .33)
        with put(mb, (r+.185)*math.cos(a), (r+.185)*math.sin(a), -.03, math.degrees(a)+90+R.uniform(-5, 5)): soft(mb, (0, 0, 0), (.335, R.uniform(.24, .28), h+.03), R.choice(('#5C6468', '#6A7276', '#50585E', '#747C7E')), 4.2, .10, 16, 10, S_PAINT[0], dark=.55); soft(mb, (R.uniform(-.02, .02), 0, h-.052), (R.uniform(.27, .33), .23, .100), SNOW_, 2.8, .10, 14, 8) if i % 4 != 1 else None
    for i in range(130): a = R.uniform(0, 6.283); q = R.uniform(r+.24, r+.46); x, y, b = q*math.cos(a), q*math.sin(a), a+1.57+R.gauss(0, .5); rod(mb, (x, y, R.uniform(.008, .03)), (x+.17*math.cos(b), y+.17*math.sin(b), R.uniform(.008, .035)), .005, R.choice(('#D9BC7A', '#C4A562', '#E6CF96', '#B0904E')), .002, 4) if y < .62 else None
    J = lambda s_: [(s_*.93, .02, -.06), (s_*1.02, .015, .45), (s_*1.00, .01, .95), (s_*.80, .0, 1.55), (s_*.46, 0, 2.03), (s_*.10, s_*.045, 2.30), (s_*-.10, s_*.055, 2.42)]
    for s_ in (-1, 1):                                                                                # due mandibole incrociate in cima, incassate fra i sassi
        P = J(s_); tube(mb, P, .112, .050, '#E8DCC0', 14, PLASTER, 6, .04); [soft(mb, (s_*(.95+dx), dy, -.05), (.24, .22, .22), q, 3.4, .12, 14, 8, S_PAINT[0]) for dx, dy, q in ((-.17, -.10, '#5C6468'), (.13, -.12, '#6A7276'), (.02, .17, '#50585E'))]
        tube(mb, [(s_*1.095, -.05, .30), (s_*1.10, -.055, .75), (s_*1.055, -.05, 1.15)], .006, .003, '#B8A47C', 5, PLASTER); lash(mb, Vector(P[2])+Vector((0, 0, .02)), .108, (0, 0, 1), 3, .012, '#8E6A42')
    lash(mb, (0, 0, 2.355), .125, (1, 0, 0), 6, .016, '#8E6A42')
    rod(mb, (0, 0, 2.30), (0, 0, 2.10), .013, IRONC, n=8); [box(mb, R, (0, sy*.045, 2.005), (.10, .018, .25), '#7E5638', 2, bev=.006) for sy in (-1, 1)]; turn_y_at(mb, (0, -.030, 2.0), .080, .060, '#A97A4A'); turn_y_at(mb, (0, -.060, 2.0), .020, .012, IRONC)
    top = 1.44; tube(mb, [(-.080, 0, top+.05), (-.080, 0, 1.80), (-.080, 0, 1.98), (-.055, 0, 2.060), (0, 0, 2.082), (.055, 0, 2.060), (.085, 0, 1.98), (.40, -.02, 1.52), (.90, -.08, .92)], .0135, col='#C9A46A', n=7, reg=THATCH, k=4)
    lash(mb, (1.00, .01, .90), .116, (0, 0, 1), 4, .0135, '#C9A46A'); tube(mb, [(.93, -.11, .86), (.95, -.17, .55), (.90, -.20, .20), (.92, -.24, .02), (1.02, -.26, .016)], .0125, col='#C9A46A', n=7, reg=THATCH); [tube(mb, [(1.0+.16*math.cos(t), -.38+.13*math.sin(t), .02+.004*i) for i, t in enumerate(.55*q for q in range(26))], .0125, col='#C9A46A', n=6, reg=THATCH, k=1)]
    with put(mb, -.080, 0, 0, 14):                                                                    # tenaglie: il peso del blocco le stringe da solo
        ring_rod(mb, (0, 0, top+.03), .034, .010, IRONC, 16, 'y')
        for s_ in (-1, 1): tube(mb, [(-s_*.012, s_*.004, top), (-s_*.075, s_*.012, top-.10), (0, s_*.014, top-.24), (s_*.20, s_*.010, top-.36), (s_*.262, 0, top-.50), (s_*.205, 0, top-.585)], .0145, .010, '#54525A', 9, PLASTER, 5)
        turn_y_at(mb, (0, -.024, top-.24), .026, .05, '#77757C'); z0 = top-.76
        with icy(mb): soft(mb, (0, 0, z0), (.42, .36, .40), '#8EE4FA', 11, .010, 26, 16, dark=.82); [tube(mb, [(x-.05, -.183, z0+a), (x+.02, -.186, z0+a+.07), (x+.03, -.183, z0+a+.16)], .0035, .0015, '#EAF8FB', 5, PLASTER) for x, a in ((-.09, .10), (.10, .16))]
        soft(mb, (.02, .02, z0+.380), (.30, .24, .045), SNOW_, 2.4, .25, 18, 8); [icicle(mb, R, (x, y, z0+.012), L, .010) for x, y, L in ((-.12, -.10, .10), (.03, -.13, .15), (.13, .02, .08), (-.04, .11, .12))]
    return mb
def p_h46_saw_station(R):
    """Dove si taglia: due cavalletti d'osso, il blocco lungo appena arrivato e la sega a due mani ferma a meta'; sotto, la neve di segatura e i pezzi pronti nella paglia."""
    mb = MB(); straw_litter(mb, R, -.72, .98, -.42, .34, 300, .012)
    for x in (-.36, .30):
        for s_ in (-1, 1): tube(mb, [(x-.02, s_*.25, 0), (x, s_*.21, .18), (x, s_*.13, .345)], .036, .028, BONE_, 10, PLASTER, 4, .06); soft(mb, (x-.02, s_*.25, -.012), (.100, .090, .070), BONE_, 2.2, .10, 10, 7); lash(mb, (x, s_*.135, .335), .042, (0, 1, 0), 3, .009, '#8E6A42')
        tube(mb, [(x, -.23, .350), (x+.006, 0, .343), (x, .23, .350)], .036, col=BONE_, n=10, reg=PLASTER, wob=.05); [soft(mb, (x, s_*.235, .305), (.095, .075, .090), BONE_, 2.2, .10, 10, 7) for s_ in (-1, 1)]
    zb = .385
    with icy(mb): [soft(mb, (x, 0, zb), (L, .32, .31), c, 12, .008, 26, 14, dark=.80) for x, L, c in ((-.265, .62, '#7AD6F2'), (.305, .50, '#7AD6F2'))]; box(mb, R, (.052, 0, zb+.065), (.03, .30, .13), '#7AD6F2', 1, bev=.003)
    [soft(mb, (x, .02, zb+.292), (L, .24, .042), SNOW_, 2.4, .25, 18, 7) for x, L in ((-.30, .42), (.33, .30))]
    with put(mb, .052, -.12, zb+.15, 90, 0, -7):                                                      # la lama nel taglio: denti verso il basso, un manico d'osso per ciascuno
        with tint(mb, STEEL): both_sheet(mb, lambda u, v: Vector((1.10*(v-.5), 0, .15*u+.018*(1-(2*v-1)**2)*u+(.014*(int(v*44) % 2) if u < .01 else 0))), 3, 44, .0022)
        [(tube(mb, [(s_*.525, 0, .02), (s_*.545, 0, .20), (s_*.525, 0, .40)], .021, .018, BONE_, 10, PLASTER), lash(mb, (s_*.533, 0, .09), .024, (0, 0, 1), 3, .006)) for s_ in (-1, 1)]
    soft(mb, (.05, -.02, -.02), (.46, .52, .13), SNOW_, 2.1, .22, 20, 9); [soft(mb, (.05+R.gauss(0, .16), R.gauss(-.03, .15), .0), (q, q, q*.7), '#D8F2F8', 3, .2, 7, 5) for q in (R.uniform(.015, .04) for _ in range(26))]
    ice_block(mb, R, (.80, .10, .02), (.36, .34, .34), 14); ice_block(mb, R, (.84, .08, .36), (.32, .30, .30), -8); return mb
def p_h46_melt_run(R, P):
    """Il solco scavato nel ghiaccio che porta l'acqua di fusione al pozzo; P = punti (x, y)."""
    mb = MB(); Q = [Vector((*p, 0)) for p in P]; n = len(Q)-1; e = lambda t: (lambda k: Q[k].lerp(Q[k+1], t*n-k))(min(n-1, int(t*n))); sm = lambda t: sum((e(min(1, max(0, t+d))) for d in (-.12, -.06, 0, .06, .12)), Vector())/5
    def f(u, v): d = (sm(min(1, v+.02))-sm(max(0, v-.02))).normalized(); s_ = 2*u-1; return sm(v)+Vector((-d.y, d.x, 0))*s_*(.115+.02*math.sin(v*31))*(1 if .02 < v < .98 else .4)+Vector((0, 0, .012+.018*math.exp(-((abs(s_)-.72)/.20)**2)))
    a, b = hx('#2E8FBE'), hx('#E6F5F9')
    with icy(mb): sheet(mb, f, 10, 46, PLASTER, lambda u, v: tuple(lerp(p, q, min(1, abs(2*u-1)**2*1.5)) for p, q in zip(a, b)), lambda u, v: (.2+.3*u, tri_wave(v*3)), flip=True)
    return mb
def h46_poppy_ice(m, Q):
    """Un papavero dell'estate chiuso in una mattonella di ghiaccio pulita con la mano."""
    with icy(m): soft(m, (0, 0, 0), (.20, .145, .105), '#7CD3EC', 9, .015, 22, 12, dark=.78); soft(m, (0, 0, .092), (.165, .115, .018), '#CFF2FA', 5, .02, 20, 6, dark=.95)
    z = .1115; tube(m, [(.062, -.034, z), (.030, -.018, z+.001), (-.018, .004, z+.001)], .0032, .0025, '#6E9A4A', 6, PLASTER); [soft(m, (-.030+.021*math.cos(a), .010+.021*math.sin(a), z-.002), (.040, .036, .008), c, 2, .08, 12, 5, dark=.92) for a, c in ((.3, '#F6C52E'), (1.9, '#EDB21E'), (3.45, '#F9D24A'), (5.0, '#F2BC26'))]; soft(m, (-.030, .010, z+.003), (.016, .016, .007), '#8A9A34', 2, 0, 9, 5)
    for x, y, a in ((.045, -.006, .5), (.052, -.050, -.7)): soft(m, (x, y, z-.001), (.030, .011, .004), '#5E8A46', 2, .1, 9, 4)
def h46_tags(m, Q):
    """Le tacche delle famiglie: medagliette d'osso infilate su una corda, ognuna col suo segno inciso (pesce, onda, stella, monte, luna)."""
    tube(m, [(.085*math.cos(t), .062*math.sin(t), .008) for t in (6.2832*i/20 for i in range(21))], .005, col='#A8432F', n=6, reg=PLASTER, k=1); C_ = ('#24567E', '#A8432F', '#2E6E5A', '#7E4A2E', '#B07A1E')
    for i in range(7):
        a = -2.9+i*.55; o = Vector((.085*math.cos(a), .062*math.sin(a), .010+.0035*(i % 3)))
        with put(m, o.x, o.y, o.z, math.degrees(a)-90, 3):
            soft(m, (0, .044, 0), (.036, .086, .010), ('#EADFC4', '#E2D6B8', '#F0E7D0')[i % 3], 4, .04, 14, 6, dark=.8); c = C_[i % 5]; z = .0108; k = i % 5
            if k == 0: soft(m, (0, .046, z-.002), (.013, .034, .004), c, 2, 0, 9, 4); mb_quad(m, [(0, .032, z+.001), (.009, .021, z+.001), (0, .024, z+.001), (-.009, .021, z+.001)], c)
            elif k == 1: [tube(m, [(-.012, y, z), (-.004, y+.006, z), (.004, y, z), (.012, y+.006, z)], .0016, col=c, n=4, reg=PLASTER, k=2) for y in (.032, .044, .056)]
            elif k == 2: [rod(m, (-.012*math.cos(q), .046-.012*math.sin(q), z), (.012*math.cos(q), .046+.012*math.sin(q), z), .0016, c, n=4) for q in (0, 1.047, 2.094)]
            elif k == 3: mb_quad(m, [(-.013, .032, z+.001), (.013, .032, z+.001), (.001, .060, z+.001), (-.001, .060, z+.001)], c)
            else: ring_rod(m, (0, .046, z), .0115, .0018, c, 14); soft(m, (0, .046, z-.001), (.007, .007, .003), c, 2, 0, 7, 4)
def h46_cod(m, Q):
    """Quattro merluzzi aperti e seccati al vento, legati per la coda."""
    for i, (x, z, a) in enumerate(((-.05, 0, -5), (.045, .002, 6), (-.005, .022, 1), (.025, .040, -9))):
        with put(m, x, 0, z, a), tint(m, ('#E2C48A', '#D6B274', '#EAD09C', '#DDBB80')[i]): both_sheet(m, lambda u, v: Vector(((u-.5)*(.105*math.sin(math.pi*min(1, .10+v*.86))**.7 if v < .88 else .030+.50*(v-.88)), .17-.36*v, .012+.012*abs(2*u-1)+.004*math.sin(v*14+i))), 6, 14, .003)
    lash(m, (.004, -.125, .030), .036, (0, 1, 0), 3, .006, '#A8432F')
def h46_flask(m, Q):
    """Fiasca di pelle col brodo caldo, avvolta nel feltro, tappo d'osso."""
    turn(m, [(0, 0, .5), (.052, .002, .6), (.066, .03, .85), (.070, .085, 1), (.058, .135, 1), (.030, .165, .95), (.024, .185, 1), (.030, .192, 1.05), (.020, .194, .8), (0, .194, .7)], '#8E4E2E', reg=PLASTER, n=22, sm=1); turn(m, [(.0675, .030, .8), (.0735, .036, 1), (.0765, .080, 1), (.0725, .108, 1), (.067, .112, .85)], '#C9A23E', reg=PLASTER, n=24, sm=1); [ring_rod(m, (0, 0, z), q, .003, '#7E3428', 22) for z, q in ((.048, .0755), (.094, .0755))]
    turn(m, [(.017, .190, .8), (.018, .212, 1), (.012, .222, 1), (0, .223, 1)], BONE_, reg=PLASTER, n=12); tube(m, [(.022, 0, .178), (.066, .01, .19), (.092, .01, .13), (.080, .0, .075)], .006, col='#5E3424', n=6, reg=PLASTER)
def h46_pick(m, Q):
    """Rompighiaccio: punta di ferro, manico d'osso fasciato."""
    rod(m, (-.17, 0, .019), (-.02, 0, .019), .017, BONE_, .015, 12); lash(m, (-.10, 0, .019), .018, (1, 0, 0), 6, .0045, '#8E4E2E'); rod(m, (-.02, 0, .019), (.005, 0, .019), .020, IRONC, .018, 12); rod(m, (.005, 0, .019), (.19, 0, .008), .009, STEEL, .0015, 9)
def h46_ladle(m, Q):
    """Mestolo ricavato da un corno, per togliere l'acqua dal solco."""
    turn(m, [(0, .002, .5), (.030, 0, .6), (.048, .018, .85), (.054, .044, 1), (.050, .046, 1.05), (.042, .020, .55), (0, .010, .45)], '#B08E5E', reg=PLASTER, n=18, sm=1); tube(m, [(.048, 0, .036), (.13, .010, .060), (.24, -.010, .034), (.32, 0, .010)], .012, .008, '#8A6844', 9, PLASTER, 5)
_T['h46_nulla'] = (lambda *a: None, .1, .1)                                                            # gli oggetti sono tutti scelti a mano: settle() aggiunge solo qualche ciotola
for _s, _a in (('floe_ice_cellar', ['h46_nulla']), ('floe_outpost_room', ['bowl']), ('nr_shell_up', ['h46_nulla'])): THEMES['h46_'+_s] = (_a, ['h46_nulla']); THEME_OF[_s] = 'h46_'+_s
@enrich('floe_ice_cellar')
def _(rm, R, F):
    """Lo slittino scende dalla rampa, il blocco si sega accanto alla porta, le tenaglie lo calano nel pozzo; sopra le provviste, ognuna col segno della famiglia che la reclama."""
    b = rm.g['Base']; T = lambda a, q: (q*math.cos(math.radians(a)), q*math.sin(math.radians(a))); P = T(154, 2.74); D = [h46_piece(rm, '-', i) for i in (1, 2, 3)]
    h46_drop(rm, *D, *(h46_piece(rm, n) for n in ('ice_stack', 'ham_pole', 'orca_toy', 'fur_rolls'))); own = set(i for p in rm.pieces if p['g'] == 'Base' for i in range(p['a'][0], p['b'][0])); k = SPACE[rm.name][0]
    h46_cut(b, lambda f: f[0] not in own and all(math.hypot(b.v[i].x*k-P[0], b.v[i].y*k-P[1]) < .70 and b.v[i].z < .20 for i in f))
    U = next(f for f in b.f if len(f) > 20 and max(b.v[i].z for i in f) < 0); O = [Vector(b.v[i][:2]) for i in U]; z = b.v[U[0]].z; h46_cut(b, lambda f: f is U or f == U); c = Vector(P)/k; V = []      # il sottofondo in un pezzo solo si riapre ad anello attorno al pozzo
    for i in range(48):
        d = Vector((math.cos(.1309*i), math.sin(.1309*i))); t = min(q for q in ((o-c).cross(e-o)/d.cross(e-o) for o, e in zip(O, O[1:]+O[:1]) if abs(d.cross(e-o)) > 1e-6) if q > 0); V += [(*(c+d*.64/k), z), (*(c+d*t), z)]
    with tint(b, '#4A3A30'): b.add(V, [(2*i, 2*i+1, (2*i+3) % 96, (2*i+2) % 96) for i in range(48)], [uv(PLASTER, .5, .5)]*96, [1.]*96, smooth=False)
    place_at(rm, p_h46_ice_well(R), *P, 64); M, lo, hi = rm.col.pop(); f = lambda x, y, a, w, d: rm.col.append((M @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'), [-w, -d, 0], [w, d, 1.5]))
    [f(0, 0, .7854*i, .80, .33) for i in range(4)]; [f(s_*1.0, 0, 0, .11, .11) for s_ in (-1, 1)]; rm.pieces[-1]['b'][1] = len(rm.col)      # ingombro tondo del parapetto e i due piedi dell'arco
    place_at(rm, p_h46_saw_station(R), *T(197.5, 3.13), 107.5); M, lo, hi = rm.col.pop(); rm.col.append((M, [-.60, -.20, 0], [1.02, .22, 1.02])); q = (-2.0, -.5); place_at(rm, p_h46_melt_run(R, [(x-q[0], y-q[1]) for x, y in ((-1.86, -1.50), (-2.02, -.95), (-1.98, -.40), (-2.02, .10), (-2.16, .46))]), *q, solid=False)
    h46_to(rm, h46_piece(rm, 'low_block'), .66, -2.80, 8); h46_to(rm, h46_piece(rm, 'silver_rail'), *T(262, 3.46), 112); h46_to(rm, h46_piece(rm, 'sled'), -.62, -2.82); place_at(rm, p_ham_pole(R, 2.70, 6), *T(197, 3.05), 107, 2.20, 'WallFront', False); [h46_to(rm, h46_piece(rm, 'wave_tub', i), *T(a, 3.42)) for i, a in enumerate((104, 87.5, 73))]
    place_at(rm, full_basket(R, 'cozze', 1.65), -1.66, 2.58, solid=False); place_at(rm, full_basket(R, 'rosse', 1.05), -.08, 3.44, 0, .668, solid=False); place_at(rm, full_basket(R, 'viola', 1.3), 1.58, 2.74, solid=False)
    h46_light(rm, 6, P[0], P[1], .45, 1.15, 3.2); h46_light(rm, 7, -2.0, -1.9, 2.5, .75); [h46_light(rm, i, rm.lights[i]['pos'][0]*k, -rm.lights[i]['pos'][2]*k, z, .72) for i, z in ((3, 2.5), (4, 3.0), (5, 2.8))]
    m = MB(); m2 = lambda *a: prop(m, *a); xt, yt = T(73, 3.42); m2('toy', 'h46_orca', lambda o, Q: merge(o, p_orca_toy(Q)), xt-.10, yt+.10, .670, 200); m2('keepsake', 'h46_poppy', h46_poppy_ice, xt+.05, yt-.17, .672, -14)
    xt, yt = T(87.5, 3.42); m2('keepsake', 'h46_tags', h46_tags, xt+.08, yt-.19, .662, 170); xt, yt = T(104, 3.42); m2('dried', 'h46_cod', h46_cod, xt+.13, yt-.19, .681, 80)
    m2('broth', 'h46_flask', h46_flask, 1.00, -2.86, .455, 30); [cup(m, x, y, z, '#8E5A3A') for x, y, z in ((.38, -2.60, .470), (.86, -2.98, .420))]; m2('tool', 'h46_pick', h46_pick, -2.05, -2.05, .002, 70); m2('scoop', 'h46_ladle', h46_ladle, P[0]+.54, P[1]-.73, .287, 215)
    m2('bucket', 'h46_melt', lambda o, Q: (merge(o, p_bucket(Q, .14, .25, '#8FC4DC'))), -1.62, -2.72, 0, 20); m2('coil', 'h46_sled', lambda o, Q: coil(o, Q, 0, 0, 0, .12, '#B8976A'), .16, -2.98, .05, 0); m2('boots', 'h46_fur', lambda o, Q: boots(o, Q, 0, 0, 0, '#8A6A4A', 0), 1.62, -1.02, -.004, 60)
    h46_props(rm, m)
def h46_props(rm, m):
    """Posa nella stanza gli oggetti di m, dati nelle misure finali, ognuno come pezzo a se'."""
    for n, M in m.props: o = MB(); t = M.translation.copy(); N = M.copy(); N.translation = (0, 0, 0); o.props = [(n, N)]; place_at(rm, o, t.x, t.y, 0, t.z, solid=False)
# ---------- avamposto: la macchina delle maree e dei venti
H46_OAK, H46_RED = '#8E5E38', '#B4402E'
def p_h46_tide_engine(R, W=1.26):
    """Mareografo: il galleggiante nel pozzetto sale col mare e gira la ruota, la ruota alza la matita rossa sul tamburo di carta, un peso fa girare il tamburo. Schiena su y = 0."""
    mb = MB(); O, y = H46_OAK, -.17; [box(mb, R, (s_*W/2, y, 1.24), (.115, .135, 2.48), O, 2, bev=.018) for s_ in (-1, 1)]; [box(mb, R, (s_*W/2, y-.02, .06), (.19, .30, .12), tuple_hex(O, .85), 0, bev=.02) for s_ in (-1, 1)]; box(mb, R, (0, y, 2.53), (W+.34, .17, .15), O, 0, bev=.024)
    [curve_seg(mb, R, (s_*(W/2-.03), y, 2.02), (s_*(W/2-.05), y, 2.36), (s_*(W/2-.34), y, 2.46), (.06, .07), tuple_hex(O, 1.1), 7) for s_ in (-1, 1)]; [box(mb, R, (-W/2+.06+(W-.12)*(i+.5)/6, -.075, 1.70), ((W-.12)/6-.006, .03, 1.52), ('#3E6480', '#37597A', '#456C88')[i % 3], 2, bev=.006) for i in range(6)]
    zt = .90; box(mb, R, (.13, -.36, zt-.025), (1.02, .50, .05), tuple_hex(O, 1.12), 0, bev=.012); [seg(mb, R, (x, -.13, zt-.38), (x, -.52, zt-.05), (.045, .05), O, .01) for x in (-.30, .54)]
    # pozzetto di rame col galleggiante
    xw = -.46; yw = -.42; turn(mb, [(.215, 0, .7), (.215, .02, .85), (.190, .05, .9), (.185, .40, 1), (.215, .43, 1.05), (.220, .465, 1.1), (.190, .47, .9), (.170, .45, .55), (.165, .20, .3), (0, .20, .3)], COPPER, (xw, yw, 0), PLASTER, 30); [ring_rod(mb, (xw, yw, z), .190, .008, BRASS, 28) for z in (.13, .32)]
    with icy(mb): turn(mb, [(.166, .30, .8), (.10, .304, 1), (0, .302, 1.05)], '#2F6E8E', (xw, yw, 0), PLASTER, 26)
    soft(mb, (xw, yw, .27), (.165, .165, .165), '#F0E4CC', 2, 0, 18, 12); ring_rod(mb, (xw, yw, .352), .083, .012, H46_RED, 26); rod(mb, (xw, yw, .43), (xw, yw, .47), .012, BRASS, n=9)
    # ruota
    zc, rw, yr = 1.98, .46, -.42; rod(mb, (0, -.06, zc), (0, yr-.09, zc), .022, '#77757C', n=12); [box(mb, R, (0, q, zc-.04), (.12, .05, .20), O, 2, bev=.01) for q in (-.11, -.30)]; box(mb, R, (0, -.20, zc-.16), (.10, .24, .05), O, 1, bev=.01)
    k = 40; C_ = [(rw*math.cos(6.2832*i/k), rw*math.sin(6.2832*i/k)) for i in range(k)]
    r0, r1, y0, y1 = rw-.052, rw, yr-.026, yr+.026
    V = [(q*x/rw, q2, zc+q*z/rw) for x, z in C_ for q, q2 in ((r0, y0), (r1, y0), (r1-.014, (y0+y1)/2), (r1, y1), (r0, y1))]
    with tint(mb, BRASS): mb.add(V, [(5*i+(j+1) % 5, 5*((i+1) % k)+(j+1) % 5, 5*((i+1) % k)+j, 5*i+j) for i in range(k) for j in range(5)], [uv(PLASTER, .3+.1*(i % 2), .4) for i in range(len(V))], [(.8, 1., .55, 1., .7)[i % 5] for i in range(len(V))], smooth=False)
    for i in range(8): a = math.pi/4*i+.2; tube(mb, [(.05*math.cos(a), yr, zc+.05*math.sin(a)), (.24*math.cos(a+.16), yr, zc+.24*math.sin(a+.16)), ((rw-.045)*math.cos(a), yr, zc+(rw-.045)*math.sin(a))], .013, .010, BRASS, 8, PLASTER, 4)
    turn_y_at(mb, (0, yr-.045, zc), .070, .09, BRASS); turn_y_at(mb, (0, yr-.075, zc), .030, .03, H46_RED)
    S = [((rw+.004)*math.cos(t), yr, zc+(rw+.004)*math.sin(t)) for t in (math.pi*(1-i/18) for i in range(19))]; tube(mb, [(xw, yw, .46), (xw-.001, yr, 1.2)]+S+[(rw+.004, yr, 1.62)], .0055, col='#E6D6B0', n=5, reg=PLASTER, k=1)
    turn(mb, [(0, 1.30, .6), (.050, 1.30, .8), (.056, 1.32, 1), (.056, 1.50, 1), (.046, 1.53, 1), (.014, 1.545, .9), (.012, 1.62, .9), (0, 1.62, .9)], '#54525A', (rw+.004, yr, 0), PLASTER, 18); [ring_rod(mb, (rw+.004, yr, z), .057, .004, BRASS, 18) for z in (1.35, 1.47)]
    # tamburo di carta con la curva della settimana, corona dentata sotto, matita sulla slitta
    xd, yd, rd = .06, -.40, .150; z0, z1 = zt+.055, zt+.47; turn(mb, [(0, 0, .6), (rd+.03, 0, .7), (rd+.03, .012, 1), (rd-.01, .018, .9), (rd-.01, .055, .8), (0, .055, .8)], BRASS, (xd, yd, zt), PLASTER, 30); [box(mb, R, (xd+(rd+.034)*math.cos(a), yd+(rd+.034)*math.sin(a), zt+.007), (.018, .012, .013), BRASS, 0, Matrix.Rotation(a, 4, 'Z'), .002) for a in (6.2832*i/36 for i in range(36))]
    turn(mb, [(rd, z0, .85), (rd, z0+.01, .95), (rd, z1-.01, 1), (rd, z1, 1.02), (rd-.02, z1+.004, .9)], '#F2E8D0', (xd, yd, 0), PLASTER, 40); turn(mb, [(rd+.006, z1, .8), (rd+.008, z1+.014, 1), (rd-.03, z1+.024, 1), (0, z1+.026, 1)], BRASS, (xd, yd, 0), PLASTER, 34); rod(mb, (xd, yd, z1), (xd, yd, z1+.10), .012, BRASS, n=10); soft(mb, (xd, yd, z1+.09), (.034, .034, .034), BRASS, 2, 0, 10, 7)
    [ring_rod(mb, (xd, yd, lerp(z0, z1, q)), rd+.0006, .0011, '#C2B498', 40) for q in (.2, .4, .6, .8)]; wv = lambda t: lerp(z0, z1, .50+.27*math.sin(4*t)+.07*math.sin(2*t+.6)); tube(mb, [(xd+(rd+.0015)*math.cos(t), yd+(rd+.0015)*math.sin(t), wv(t)) for t in (-math.pi*1.42+.049*i for i in range(98))], .0030, col='#C23A28', n=5, reg=PLASTER, k=1)
    te = -math.pi*1.42+.049*97; xs, ys = xd+(rd+.15)*math.cos(te), yd+(rd+.15)*math.sin(te); [rod(mb, (xs+q, ys, zt), (xs+q, ys, zc-.36), .007, BRASS, n=8) for q in (-.022, .022)]; box(mb, R, (xs, ys, zc-.36), (.09, .03, .02), BRASS, 0, bev=.004); zp = wv(te); box(mb, R, (xs, ys, zp), (.075, .036, .05), BRASS, 2, bev=.006); rod(mb, (xs, ys, zp), (xd+(rd+.028)*math.cos(te), yd+(rd+.028)*math.sin(te), zp), .0075, '#8A5A34', n=8); rod(mb, (xd+(rd+.028)*math.cos(te), yd+(rd+.028)*math.sin(te), zp), (xd+(rd+.002)*math.cos(te), yd+(rd+.002)*math.sin(te), zp), .0075, H46_RED, .001, 8)
    rod(mb, (xs, ys, zp+.02), (.055, yr-.02, zc), .0035, '#E6D6B0', n=5)
    gear(mb, (.36, -.36, zt-.12), .12, BRASS, 16, .035, 'z'); rod(mb, (xd, yd, zt-.02), (xd, yd, zt-.16), .012, '#77757C', n=9); gear(mb, (xd+.03, yd, zt-.12), .11, '#A9793C', 14, .035, 'z'); rod(mb, (.36, -.36, zt-.05), (.36, -.36, zt-.20), .012, '#77757C', n=9); turn(mb, [(0, 0, .6), (.05, 0, .8), (.05, .09, 1), (0, .09, .9)], O, (.36, -.36, zt-.27), W_PAINT[1], 16)     # il peso che muove il tamburo
    tube(mb, [(.41, -.36, zt-.22), (.41, -.36, zt-.45), (.41, -.36, .34)], .006, col='#C9A46A', n=5, reg=THATCH); boulder(mb, R, (.41, -.36, .11), (.20, .18, .24), .10); lash(mb, (.41, -.36, .24), .088, (0, 0, 1), 2, .006, '#8E6A42')
    rod(mb, (W/2, y, 1.86), (W/2+.24, y-.14, 1.88), .012, IRONC, n=8); tube(mb, [(W/2+.23, y-.135, 1.88), (W/2+.23, y-.135, 1.80)], .006, col=IRONC, n=6, reg=PLASTER); ship_lantern(mb, R, W/2+.23, y-.135, 1.36, 1.05, BRASS, '#3E5E7A')
    with put(mb, .47, -.52, zt+.004, 70): [scroll(mb, R, (.05*i-.05, 0, .026), .26, .024) for i in range(2)]
    return mb
def p_h46_wind_dial(R, H=.89):
    """Il quadrante dei venti sopra la macchina: l'asta sale alla banderuola sul tetto. Origine sul trave della macchina."""
    mb = MB(); O, y = H46_OAK, -.17
    # quadrante dei venti: otto spicchi di colore, nessuna scritta
    zd, rq = .35, .335; yq = -.235; box(mb, R, (0, y, .35), (.10, .09, .66), O, 2, bev=.012); turn_y_at(mb, (0, yq+.035, zd), rq+.035, .055, O); turn_y_at(mb, (0, yq+.002, zd), rq, .018, '#EFE4CC'); ring_rod(mb, (0, yq-.012, zd), rq+.008, .015, BRASS, 44, 'y'); CW = ('#B4402E', '#2E5E86', '#D9A23A', '#3E8078', '#B4402E', '#2E5E86', '#D9A23A', '#3E8078')
    for i in range(8):
        a = math.pi/4*i; P = lambda r_, da: (r_*math.sin(a+da), yq-.013, zd+r_*math.cos(a+da)); q = 1. if i % 2 == 0 else .72
        with tint(mb, CW[i]): mb.add([P(.045, 0), P(rq*.42*q, .30), P(rq*.93*q, 0)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)
        with tint(mb, tuple_hex(CW[i], .72)): mb.add([P(.045, 0), P(rq*.93*q, 0), P(rq*.42*q, -.30)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [1.]*3, smooth=False)
        soft(mb, (rq*.93*math.sin(a+.3927), yq-.018, zd+rq*.93*math.cos(a+.3927)-.009), (.018, .010, .018), BRASS, 2, 0, 8, 5)
    with put(mb, 0, yq-.045, zd, 0, 0, 62): rod(mb, (0, 0, -.18), (0, 0, .22), .0085, '#3A3E46', n=8); mb_quad(mb, [(-.042, -.004, .20), (.042, -.004, .20), (.002, -.004, .30), (-.002, -.004, .30)], '#3A3E46'); mb_quad(mb, [(-.034, -.004, -.25), (.034, -.004, -.25), (.010, -.004, -.15), (-.010, -.004, -.15)], H46_RED)
    turn_y_at(mb, (0, yq-.045, zd), .030, .05, BRASS); turn(mb, [(0, 0, .7), (.080, 0, .8), (.080, .018, 1), (.040, .055, 1), (0, .055, .9)], BRASS, (0, yq+.13, zd+.37), PLASTER, 20); rod(mb, (0, yq+.13, zd+.36), (0, yq+.13, H), .015, '#77757C', n=10); turn(mb, [(.015, -.05, .8), (.055, -.04, 1), (.060, 0, 1), (0, 0, .9)], IRONC, (0, yq+.13, H), PLASTER, 16)
    return mb
def p_h46_snow_bench(R, w=1.50, d=.40, h=.80):
    """Il banco freddo, lontano dalla stufa: i fiocchi si guardano con la lente sul velluto blu prima che si sciolgano; accanto il cilindro della neve e l'asta a fasce."""
    mb = MB(); c = '#6E8494'; box(mb, R, (0, -d/2, h-.022), (w, d, .045), tuple_hex(c, 1.15), 0, bev=.012); [box(mb, R, (sx*(w/2-.05), -d/2+sy*(d/2-.05), h/2-.02), (.065, .065, h-.04), c, 2, bev=.010) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, -d/2, .20), (w-.06, d-.06, .030), tuple_hex(c, .9), 0, bev=.008); [box(mb, R, (0, -d/2+sy*(d/2-.05), h-.085), (w-.10, .030, .08), tuple_hex(c, .92), 0, bev=.008) for sy in (-1, 1)]
    x = -.46; box(mb, R, (x, -.24, h+.012), (.36, .28, .022), '#7E5638', 0, bev=.006); soft(mb, (x, -.24, h+.018), (.32, .24, .014), '#28345C', 7, .01, 24, 6, dark=.9)
    for i, (dx, dy, r) in enumerate(((-.10, .05, .020), (-.02, -.06, .026), (.09, .03, .018), (.10, -.07, .015), (-.11, -.07, .014))):  # fiocchi posati sul velluto
        for q in range(3): a = 1.047*q+i; rod(mb, (x+dx-r*math.cos(a), -.24+dy-r*math.sin(a), h+.0335), (x+dx+r*math.cos(a), -.24+dy+r*math.sin(a), h+.0335), .0018, '#F2F8FB', n=4); [rod(mb, (x+dx+s_*r*.62*math.cos(a), -.24+dy+s_*r*.62*math.sin(a), h+.0335), (x+dx+s_*r*.95*math.cos(a+.38*e), -.24+dy+s_*r*.95*math.sin(a+.38*e), h+.0335), .0013, '#F2F8FB', n=4) for s_ in (-1, 1) for e in (-1, 1)]
    turn(mb, [(0, 0, .6), (.055, 0, .8), (.055, .012, 1), (.020, .022, .9), (.012, .05, .9), (.012, .34, 1), (0, .345, 1)], BRASS, (x+.24, -.12, h), PLASTER, 20); soft(mb, (x+.24, -.12, h+.30), (.036, .036, .036), BRASS, 2, 0, 10, 7); tube(mb, [(x+.24, -.12, h+.318), (x+.14, -.17, h+.33), (x+.062, -.232, h+.243)], .0085, .007, BRASS, 8, PLASTER, 5)
    with put(mb, x-.005, -.24, h+.235, 0, -14, 10): ring_rod(mb, (0, 0, 0), .070, .0095, BRASS, 30); turn(mb, [(.064, 0, .9), (.040, .010, 1.05), (0, .014, 1.1)], '#CFE6EE', reg=PLASTER, n=26); turn(mb, [(0, -.014, .8), (.040, -.010, .9), (.064, 0, .95)], '#B4D4E0', reg=PLASTER, n=26)
    turn(mb, [(0, 0, .6), (.085, 0, .8), (.088, .015, 1), (.075, .022, .9), (.075, .30, 1), (.092, .325, 1.05), (.092, .335, 1.05), (.070, .325, .5), (.068, .25, .4), (0, .25, .9)], '#B08A44', (.56, -.24, h), PLASTER, 28); soft(mb, (.56, -.24, h+.25), (.13, .13, .075), SNOW_, 2.2, .08, 16, 8); [ring_rod(mb, (.56, -.24, h+z), .077, .005, BRASS, 26) for z in (.10, .20)]
    for i in range(9): box(mb, R, (w/2+.07, -.12, .10+.19*i), (.052, .024, .188), ('#EFE6D2', H46_RED)[i % 2], 2, bev=.004)
    rod(mb, (w/2+.07, -.12, 0), (w/2+.07, -.12, .02), .012, IRONC, n=8); box(mb, R, (w/2+.02, -.055, 1.40), (.18, .05, .03), IRONC, 0, bev=.005); [box(mb, R, (.10*i-.30, -.25, .30), (.085, .26, .17), ('#7E5638', '#8E6240', '#735034')[i % 3], 2, bev=.006) for i in range(3)]
    return mb
def p_h46_airer(R, L=1.45, D=.56, drop=.98):
    """Stendino a carrucola davanti alla stufa: maglione, giubba di pelle, muffole col cordino, calze e sciarpa a sgocciolare nel caldo. Origine al soffitto."""
    mb = MB(); W = '#A87A4C'; z = -drop; [box(mb, R, (sx*L/2, 0, z), (.05, D+.10, .06), '#6E5442', 1, bev=.012) for sx in (-1, 1)]; [rod(mb, (-L/2-.05, y, z+.02), (L/2+.05, y, z+.02), .014, W, n=10, reg=W_PAINT[1]) for y in (-D/2, 0, D/2)]
    for sx in (-1, 1): [rod(mb, (sx*L/2, sy*D/2, z+.03), (sx*L/2, 0, z+.42), .007, '#C9A46A', n=5) for sy in (-1, 1)]; tube(mb, [(sx*L/2, 0, z+.42), (sx*L/2, 0, -.14), (sx*L/2, 0, -.10)], .008, col='#C9A46A', n=6, reg=THATCH); turn_y_at(mb, (sx*L/2, -.02, -.085), .045, .035, '#77757C'); box(mb, R, (sx*L/2, 0, -.035), (.06, .07, .08), IRONC, 2, bev=.008)
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    def wear(x, y, w, h, col, sl, hem=None, seed=0):                                                       # capo a due falde sulla pertica, maniche che pendono
        f = lambda u, v: (lambda a: Vector((x+w*(u-.5)*(1+.10*abs(a)/math.pi), y+(.022+.016*abs(math.sin(u*9+seed)))*math.copysign(1, a)*min(1, abs(a)*6), z+.04-h*abs(a))))(2*v-1)
        with tint(mb, col): both_sheet(mb, f, 16, 20, .006)
        if hem:
            for s_ in (0, 1):
                for q in (.0, .10):
                    with tint(mb, hem): both_sheet(mb, lambda u, v: f(u, (q+.045*v) if s_ == 0 else 1-(q+.045*v))+Vector((0, .008*(-1 if s_ == 0 else 1), 0)), 16, 1, .003)
        for s_ in (-1, 1): tube(mb, [(x+s_*w*.46, y, z+.02), (x+s_*(w*.5+.045), y-.01, z-.10), (x+s_*(w*.5+.030), y-.015, z-sl)], .048, .040, col, 11, PLASTER, 5, .05); tube(mb, [(x+s_*(w*.5+.031), y-.015, z-sl+.05), (x+s_*(w*.5+.030), y-.015, z-sl-.01)], .045, .044, hem or tuple_hex(col, .8), 11, PLASTER, 2)
    wear(-.36, -D/2, .44, .56, '#D29A2E', .42, '#F0E4C8', 1); wear(.36, 0, .46, .66, '#6E4A34', .48, '#CDB48E', 2.5); wear(-.40, D/2, .40, .50, '#4E7E78', .40, None, 4); mb.cls = o
    for x, c, q in ((.14, '#A8432F', 0), (.27, '#A8432F', 1)): tube(mb, [(x, -D/2, z+.03), (x+.01, -D/2-.012, z-.12)], .004, col='#EADFC6', n=5, reg=PLASTER, k=1); soft(mb, (x+.01, -D/2-.012, z-.34), (.105, .06, .22), c, 2.6, .05, 14, 9); soft(mb, (x+.01+(.05 if q else -.05), -D/2-.014, z-.27), (.05, .05, .10), c, 2.2, .05, 10, 7); turn(mb, [(.046, 0, .8), (.052, .02, 1), (.046, .045, .9)], '#EFE4CC', (x+.01, -D/2-.012, z-.155), PLASTER, 14)
    for x, a, b in ((.46, '#E9DFCA', '#3E6480'), (.60, '#E9DFCA', '#3E6480')): knit_sock(mb, x, -D/2, z-.02, 1.25, a, b, -100)
    with tint(mb, H46_RED): both_sheet(mb, lambda u, v: (lambda a: Vector((.46+.17*(u-.5), D/2+.026*math.copysign(1, a)*min(1, abs(a)*8)+.008*math.sin(u*8), z+.045-(.62 if a < 0 else .44)*abs(a))))(2*v-1), 6, 22, .005)
    mb.hung = False; return mb
def p_h46_flake_rug(R, w=3.10, d=2.25):
    """Tappeto di lana annodata: fiocchi a otto punte ocra e crema su petrolio, bordo a dente di lupo."""
    mb = MB(); nx, ny = 86, 62; cx, cy = w/nx, d/ny; col = {k: hx(v) for k, v in dict(a='#27505E', b='#E9DCC0', c='#D09A36', d='#A8432F', e='#1F3E4C').items()}
    def px(i, j):
        e = min(i, nx-1-i, j, ny-1-j)
        if e < 1: return 'e'
        if e < 5: t = (i if e == min(j, ny-1-j) else j) % 8; return 'b' if abs(t-4) >= e else 'd'
        if e < 6: return 'c'
        x, y = (i-6) % 25-12, (j-6) % 25-12; ax, ay = abs(x), abs(y); m = (i-6)//25+(j-6)//25
        if max(ax, ay) <= 9 and (abs(ax-ay) <= 1 and ax+ay > 3 or min(ax, ay) == 0 and max(ax, ay) > 2 or (ax+ay in (9, 10) and min(ax, ay) >= 2)): return 'c' if m % 2 else 'b'
        if ax+ay <= 2: return 'd'
        if ax+ay >= 23: return 'd'
        return 'a'
    V = lambda i, j: (w*(i/nx-.5), d*(j/ny-.5)+.012*math.sin(i*.12), .012+.004*n3((i*.09, j*.09, 2), 1.)); vs, fs, cs = [], [], []
    for j in range(ny):
        i = 0
        while i < nx:
            k = i; c = px(i, j)
            while i < nx and px(i, j) == c and i-k < 8: i += 1
            n = len(vs); vs += [V(k, j), V(i, j), V(i, j+1), V(k, j+1)]; fs.append((n, n+1, n+2, n+3)); q = R.uniform(.90, 1.04); cs += [tuple(t*q for t in col[c])]*4
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; mb.add(vs, fs, [uv(PLASTER, .3+.1*(p[0] % 1), .3+.1*(p[1] % 1)) for p in vs], cs, smooth=False); mb.cls = o
    [rod(mb, (s_*(w/2), d*(j/46-.5), .010), (s_*(w/2+.075), d*(j/46-.5)+R.uniform(-.015, .015), .006), .006, '#E9DCC0', .003, 4) for s_ in (-1, 1) for j in range(47)]; return mb
def p_h46_portiere(R, h=2.60):
    """La tenda di lana pesante contro gli spifferi, scostata di lato con una fascia; anelli d'ottone sulla barra. Origine alla barra, a meta' porta."""
    mb = MB(); rod(mb, (-.98, -.10, 0), (.98, -.10, 0), .018, IRONC, n=12); [(soft(mb, (s_*1.0, -.10, -.030), (.06, .06, .06), BRASS, 2, 0, 12, 8), seg(mb, R, (s_*.90, 0, 0), (s_*.90, -.10, 0), (.03, .03), IRONC, .005)) for s_ in (-1, 1)]
    P = lambda v: lerp(.34, .17+.10*max(0, (v-.62)/.38), min(1, v/.62)**1.4) if v < .62 else lerp(.17, .27, ((v-.62)/.38)**.8); f = lambda u, v: Vector((.80+P(v)*(2*u-1)-.06*math.sin(math.pi*v), -.10-.050*math.sin(u*28+v*1.5)*(1 if v > .02 else .7), -.03-(h-.10)*v)); C_ = ('#8E3A2E', '#A24A36', '#E4D2A8', '#2E5668')
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for a, b, c in ((0, .80, 0), (.80, .83, 2), (.83, .90, 3), (.90, .93, 2), (.93, 1, 1)):
        with tint(mb, C_[c]): both_sheet(mb, lambda u, v, a=a, b=b: f(u, lerp(a, b, v)), 44, max(1, round((b-a)*26)), .006)
    mb.cls = o; [ring_rod(mb, (.80+.33*(i/3.5-1), -.10, -.012), .030, .005, BRASS, 14, 'x') for i in range(8)]; tube(mb, [(.62, -.10, -1.44), (.72, -.20, -1.46), (.88, -.18, -1.45), (.94, -.08, -1.42)], .024, col='#D09A36', n=8, reg=PLASTER); tube(mb, [(.94, -.08, -1.42), (.98, -.03, -1.40)], .010, col='#D09A36', n=6, reg=PLASTER); return mb
def h46_flakes(m, Q):
    """Cartoncini coi fiocchi di neve disegnati a gesso bianco sul blu: ogni mattina uno, mai due uguali."""
    for i, (x, y, a) in enumerate(((-.06, .03, 14), (.055, .035, -10), (-.01, -.055, 3), (.10, -.045, 24))):
        with put(m, x, y, .003+.0075*i, a):
            r = .038
            with tint(m, '#EDE2C8'): both_sheet(m, lambda u, v: Vector((.115*(u-.5), .115*(v-.5), 0)), 2, 2, .0012)
            with tint(m, ('#2C4A78', '#27608A', '#3A3E78', '#1F5A6E')[i]): both_sheet(m, lambda u, v: Vector((.100*(u-.5), .100*(v-.5), .0036)), 2, 2, .0008)
            for q in range(6):
                t = 1.0472*q; D = Vector((math.cos(t), math.sin(t), 0)); N = Vector((-D.y, D.x, 0)); o = Vector((0, 0, .0050)); rod(m, o, o+D*r, .0011, '#F6FAFC', n=4)
                for s_ in (-1, 1): [rod(m, o+D*r*p, o+D*r*(p+l)+N*s_*r*l, .0009, '#F6FAFC', n=4) for p, l in (((.45, .30), (.72, .20)), ((.55, .34),), ((.35, .18), (.60, .28), (.82, .14)), ((.70, .30),))[i]]
def h46_cups(m, Q):
    """Mulinello da vento a mano: quattro coppette d'ottone, il giro si conta e la forza si annota."""
    turn(m, [(0, 0, .6), (.050, 0, .8), (.052, .012, 1), (.018, .022, .9), (.011, .035, .9), (.011, .20, 1), (.017, .205, 1.05), (0, .215, 1)], BRASS, reg=PLASTER, n=20); turn(m, [(.012, .055, .8), (.019, .065, 1), (.019, .125, 1), (.012, .135, .9)], '#8E4E2E', reg=PLASTER, n=14)
    for q in range(4):
        t = 1.5708*q+.3; D = Vector((math.cos(t), math.sin(t), 0)); rod(m, (0, 0, .198), tuple(D*.095+Vector((0, 0, .198))), .0035, BRASS, n=6)
        with put(m, D.x*.105, D.y*.105, .198, math.degrees(t), 90): turn(m, [(.030, 0, 1), (.027, -.013, .95), (.017, -.024, .85), (0, -.029, .8)][::-1], (H46_RED, '#EFE6D2')[q % 2], reg=PLASTER, n=16); turn(m, [(.030, 0, .8), (.025, -.011, .55), (.015, -.021, .45), (0, -.026, .4)], '#A9793C', reg=PLASTER, n=16)
def h46_draughts(m, Q):
    """Dama d'osso e ardesia a partita aperta: due avversari, una mossa per sera."""
    s = .052; box(m, Q, (0, 0, .012), (.35, .35, .024), '#6E4630', 0, bev=.005); [box(m, Q, (s*(i-2.5), s*(j-2.5), .025), (s-.002, s-.002, .005), ('#E4D9BE', '#4E6A84')[(i+j) % 2], 0, bev=.001) for i in range(6) for j in range(6)]
    for i, j, c in ((0, 1, 0), (2, 1, 0), (4, 1, 0), (1, 2, 0), (3, 4, 1), (5, 4, 1), (4, 5, 1), (0, 5, 1), (3, 2, 1)): turn(m, [(0, 0, .6), (.019, 0, .75), (.021, .004, 1), (.020, .011, 1.02), (.013, .010, .8), (0, .010, .95)], ('#F2EAD6', H46_RED)[c], (s*(i-2.5), s*(j-2.5), .0275), PLASTER, 16)
    turn(m, [(0, 0, .6), (.019, 0, .75), (.021, .004, 1), (.020, .011, 1.02), (0, .010, .95)], '#F2EAD6', (.05, -.205, .0), PLASTER, 16)
def h46_tide_strip(m, Q):
    """La striscia della settimana: la curva rossa delle maree, col disegno della luna sopra ogni marea viva."""
    f = lambda u, v: Vector((.40*(u-.5), .15*(v-.5), .004+.050*max(0, abs(2*u-1)-.80)**1.5/.09))
    with tint(m, '#F2E8D0'): both_sheet(m, f, 26, 4, .0008)
    g = lambda u: .5+.26*math.sin(u*34)*(.55+.45*math.cos(u*6.28)**2); tube(m, [f(u, g(u)-.06)+Vector((0, 0, .002)) for u in (.03+.94*i/90 for i in range(91))], .0017, col='#C23A28', n=4, reg=PLASTER, k=1); [tube(m, [f(u, v)+Vector((0, 0, .0012)) for u in (.03, .25, .5, .75, .97)], .0007, col='#B4A688', n=4, reg=PLASTER, k=3) for v in (.2, .44, .68)]
    for i in range(5): u = .14+.18*i; p = f(u, .87)+Vector((0, 0, .0018)); turn(m, [(.0085, 0, 1), (0, .0006, 1)], ('#D09A36', '#3E6480')[i % 2], tuple(p), PLASTER, 14)
def p_h46_pallet_bits(R):
    """Accanto alla pelle: lo sgabello basso della partita a dama con le due tazze."""
    mb = MB(); turn(mb, [(0, 0, .6), (.24, 0, .7), (.25, .03, .9), (.235, .30, 1), (.27, .32, 1.02), (.27, .355, 1.05), (.25, .365, 1), (0, .365, 1)], '#8E6240', reg=W_PAINT[1], n=30); [ring_rod(mb, (0, 0, z), .247, .010, IRONC, 30) for z in (.07, .25)]; return mb
def p_h46_stove_base(R, w=1.44, d=1.74):
    """Base di pietra pulita sotto la stufa: lastre larghe con la cornice, per braci e legna."""
    mb = MB(); nx, ny = 4, 5
    for i in range(nx):
        for j in range(ny): e = i == 0 or j in (0, ny-1); slab_in(mb, R, (-w/2+w*(i+.5)/nx, -d/2+d*(j+.5)/ny, .012), (w/nx-.008, d/ny-.008, .036), tuple_hex('#6E6A6C' if e else '#9A928C', R.uniform(.94, 1.05)), .008)
    return mb
def p_h46_bed_warmth(R, w=.80):
    """La branda vissuta: coperta di lana a righe che scende sul fianco, pelle di renna ai piedi, secondo cuscino, baule basso sotto la rete. Stessa origine della branda."""
    mb = MB(); C_ = ('#A8402E', '#A8402E', '#E4D8BC', '#2F6470', '#2F6470', '#E4D8BC', '#C98F2E', '#E4D8BC'); N, L0, L1 = 24, -.92, .10
    def f(u, v): s_ = 1.12*v; y = -.04-min(s_, w+.01); z = .508-max(0, s_-w-.01)+.004*math.sin(u*17+v*5); return Vector((lerp(L0, L1, u), y-(.012+.010*math.sin(u*23))*(s_ > w+.01), z))
    [sheet_cell(mb, f, i/N, (i+1)/N, j/14, (j+1)/14, C_[i % 8], .004) for i in range(N) for j in range(14)]; [rod(mb, f((i+.5)/40, 1.), f((i+.5)/40, 1.)-Vector((0, 0, .05)), .004, '#E4D8BC', .002, 4) for i in range(40)]
    k = len(mb.v); merge(mb, p_fur_hide(R, .56, n=1800), -.50, -.50, .512, 84)
    for i in range(k, len(mb.v)):
        v = mb.v[i]; q = -v.y-w-.02
        if q > 0: mb.v[i] = Vector((v.x, -w-.02-(v.z-.512)-.012, .512-q))
    soft(mb, (.62, -.50, .560), (.30, .46, .13), '#A8402E', 4, .05, 20, 10); merge(mb, p_trunk(R, .66, .44, .29, '#3E6A72', BRASS), -.40, -.74, 0); return mb
def h46_melted(rm, X, Y, r=2.05):
    """Vicino alla stufa non resta ghiaccio: via neve, brina e ghiaccioli entro r metri (misure finali)."""
    k = SPACE[rm.name][0]; x, y = grown_xy(rm, X, Y)
    for g in ('WallRight', 'WallBack', 'Ceiling'):
        m = rm.g[g]; h46_cut(m, lambda f: all(m.c[i][1] > .58 and m.c[i][2] >= m.c[i][0] for i in f) and m.m[0] is not None and min(math.hypot(m.v[i].x-x, m.v[i].y-y) for i in f)*k < r)
def h46_snow_view(rm):
    """Fuori dalle finestre: cielo grigio azzurro, crinale lontano, linea di neve. Sostituisce il vetro bianco."""
    x0, y0 = (q/2 for q in rm.info['size'][:2]); lum = lambda c, q=1.: tuple(a*q for a in hx(c))
    for g in ('WallBack', 'WallFront', 'WallLeft', 'WallRight'): m = rm.g[g]; K = [q != 3 for q in m.m]; m.f, m.uv, m.sm, m.m = ([a for a, s_ in zip(L, K) if s_] for L in (m.f, m.uv, m.sm, m.m))
    for n, (M, w, h) in enumerate(rm.windows if getattr(rm, 'windows', None) else WINDOWS):
        t = M.translation; g = ('WallRight' if t.x > 0 else 'WallLeft') if abs(t.x)/x0 > abs(t.y)/y0 else 'WallBack' if t.y > 0 else 'WallFront'; m = rm.g[g]; o, s_, tn = m.M, getattr(m, 'sky', False), getattr(m, 't', None); m.sky = True; N = 14
        snow = lambda u: .30+.05*n3((u*1.6, n, 0), 1.)+.03*math.sin(u*4+n); ridge = lambda u: snow(u)+.17+.13*n3((u*2.4, n, 5), 1.3)
        with glow(m, '#FFFFFF'):
            m.t = None; m.M = M
            for v0, v1, a, b in ((lambda u: 0, snow, '#B4C6D2', '#E2ECF2'), (snow, lambda u: ridge(u)-.05, '#7C96AA', '#8AA3B5'), (lambda u: ridge(u)-.05, ridge, '#C2D2DC', '#CFDCE4'), (ridge, lambda u: .75, '#B4C8D4', '#98B2C4'), (lambda u: .75, lambda u: 1., '#98B2C4', '#7E9CB4')):
                m.add([(-w/2+w*i/N, 0, h*(v0, v1)[j](i/N)) for i in range(N+1) for j in (0, 1)], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(N)], [uv(PLASTER, .4, .4)]*(2*N+2), [lum((a, b)[j]) for i in range(N+1) for j in (0, 1)], smooth=False)
        m.M, m.sky, m.t = o, s_, tn
@enrich('floe_outpost_room')
def _(rm, R, F):
    """Caldo a destra (stufa, branda, panni ad asciugare), freddo a sinistra (neve, venti, maree), la scrivania in mezzo raccoglie le misure."""
    g = lambda n, i=0: h46_piece(rm, n, i); lan, bits = ([p for p in rm.pieces if p['nome'] == n] for n in ('wall_lantern', '-'))
    h46_to(rm, g('straight_chair'), .07, 1.04); h46_to(rm, g('camp_bed'), 3.60, -1.86, 180); h46_to(rm, g('barrel'), -3.24, -1.52); h46_to(rm, bits[4], -3.24, -1.52); h46_to(rm, g('paper_crate', 1), -2.42, -2.69, 17, .375); h46_to(rm, g('coal'), 3.36, .70); h46_to(rm, g('logs'), 3.51, 2.42); h46_to(rm, bits[1], 3.51, 2.42)
    h46_drop(rm, lan[0], lan[1], bits[2], bits[3], g('fur_hide')); h46_to(rm, g('coat_stand'), -3.18, -.98, 150); h46_to(rm, g('bone_lantern'), 1.30, 2.18)
    place_at(rm, p_h46_tide_engine(R), -2.95, 2.30, 45, solid=.64); place_at(rm, p_h46_wind_dial(R), -2.95, 2.30, 45, 2.55, solid=False); place_at(rm, p_h46_snow_bench(R), -3.56, .30, 90); place_at(rm, p_h46_airer(R), 1.55, 1.05, 90, 3.30, 'Ceiling', False); place_at(rm, p_h46_flake_rug(R), 0, .42, 0, .002, solid=False); place_at(rm, p_h46_portiere(R), 0, -2.74, 180, 2.62, 'WallFront', False)
    place_at(rm, p_h46_pallet_bits(R), 2.06, 2.62); m = MB(); prop(m, 'keepsake', 'h46_draughts', h46_draughts, 2.06, 2.62, .367, 24); [cup(m, x, y, .368, c) for x, y, c in ((1.86, 2.50, '#7E5A40'), (2.26, 2.74, '#8C9296'))]
    prop(m, 'picture', 'h46_flakes', h46_flakes, -3.34, .47, .798, 82); prop(m, 'instrument', 'h46_cups', h46_cups, .02, .76, .741, 10); prop(m, 'chart', 'h46_tide', h46_tide_strip, -2.33, 2.30, .897, 45); prop(m, 'broth', 'h46_flask', h46_flask, 3.10, 1.62, .785, 200); prop(m, 'lantern', 'h46_store', lambda o, Q: ship_lantern(o, Q, 0, 0, 0, .9, BRASS, '#3E5E7A'), -3.12, -2.22, .556, 0)
    prop(m, 'folded', 'h46_wool', lambda o, Q: folded(o, Q, 0, 0, 0, .34, .26, 3, ('#D29A2E', '#4E7E78', '#E9DFCA')), 3.20, -1.14, .518, 90); h46_props(rm, m)
    place_at(rm, p_h46_stove_base(R), 2.84, 1.69, solid=False); place_at(rm, p_basket(R, .23, .32, 'logs'), 2.52, 2.24, 30, .03, solid=False); place_at(rm, p_h46_bed_warmth(R), 3.60, -1.86, -90, solid=False); h46_melted(rm, 2.99, 1.445); h46_snow_view(rm)
    h46_light(rm, 2, 1.32, 2.14, .42, .65); h46_light(rm, 3, -2.38, 2.62, 1.66, 1.25); h46_light(rm, 6, -.4, -.6, 2.7, .55); h46_light(rm, 7, -2.6, -.2, 2.2, .80); h46_light(rm, 0, 2.44, 1.42, .36, .62); rm.lights[0]['color'] = '#FF6A1E'; del rm.lights[4]; rm.info['sky'] = 1.6
# ---------- camera sopra la bottega: la tenda della marea
def p_h46_shell_curtain(R, W=1.62, n=43):
    """La tenda di conchiglie che fa da paravento al letto: ogni sera qualche filo in piu'. Le valve scelte per colore disegnano il sole che scende nella marea; gli ultimi fili sono a meta', con l'ago che pende. Origine al ramo, X lungo il ramo."""
    mb = MB(); tube(mb, [(-W/2-.24, 0, .00), (-W/2+.1, .015, .012), (0, -.01, -.006), (W/2-.1, .01, .010), (W/2+.36, 0, .00)], .046, .036, '#A8906E', 12, W_PAINT[1], 6, .07); [tube(mb, [(x, 0, .02), (x+.05, -.03, .10), (x+.12, -.05, .13)], .017, .008, '#9A8262', 7, W_PAINT[1]) for x in (-.55, .38)]
    sky = lambda x, z: '#FFF3E4' if z < .20 else '#F8DCCB' if z < .42 else '#F0BFAE' if z < .66 else '#E9A596'
    def tone(x, z):
        d = math.hypot(x-.06, (z-.74)); w = .98+.075*math.sin(x*6.2+.7)
        if z < w-.03: return '#D2492E' if d < .17 else '#E8743F' if d < .27 else '#F6B27C' if d < .315 else sky(x, z)
        if z < w+.03: return '#FFFDF6'
        q = z-w-.05*math.sin(x*9); return '#A9DCD2' if q < .17 else '#4FA79F' if q < .33 else '#FFF8EC' if q < .365 else '#2F7F8C' if q < .56 else '#24587A'
    for i in range(n):
        s_ = i/(n-1); x = W*(s_-.5); L = 1.30+.47*abs(2*s_-1)**1.7; done = 1. if i > 5 else (.34, .46, .30, .62, .74, .88)[i]; ph = R.uniform(0, 6.28); P = lambda z: (x+.006*math.sin(z*4+ph), .010*math.sin(z*3+ph*2), -z)
        rod(mb, P(.03), P(L if done == 1 else L*done+.16), .0016, '#EADFC6', n=3); lash(mb, (x, 0, .003), .047, (1, 0, 0), 1, .003, '#EADFC6'); z = .075
        while z < L*done:
            r = R.uniform(.0185, .0225); a = ph+z*9+R.gauss(0, .7); h46_fan(mb, P(z), r, tuple_hex(tone(x, z), R.uniform(.90, 1.06)), .30, (.75*math.sin(a), -abs(math.cos(a))-.45, R.uniform(-.25, .25))); z += r*1.86
        if done < 1: q = P(L*done+.16); rod(mb, q, (q[0], q[1], q[2]-.055), .0022, BRASS, .0006, 5)
        else: soft(mb, (P(L)[0], P(L)[1], -L-.036), (.026, .026, .036), ('#D9B48C', '#8E5E3A')[i % 2], 2, 0, 8, 6)
    return mb
def p_h46_scallop_rug(R, r=2.05, span=128):
    """Tappeto a ventaglio cucito con le cime vecchie della flotta: raggi in rilievo, fasce corallo, crema e verde mare, orlo smerlato."""
    mb = MB(); k = 11; A = math.radians(span); e = lambda u: 1-.045*(1-abs(math.sin(math.pi*u*k)))**1.5; C_ = [(0, '#C98A6A'), (.17, '#F1E2CB'), (.24, '#D9795E'), (.42, '#F1E2CB'), (.48, '#E7AE98'), (.63, '#F1E2CB'), (.69, '#7DB8AE'), (.84, '#F1E2CB'), (.90, '#3E8580'), (1.01, '#3E8580')]
    f = lambda u, v: (lambda a, q: Vector((q*math.sin(a), -q*math.cos(a), .007+.013*abs(math.sin(math.pi*u*k))**.6*min(1, v*5)*(1 if v < .995 else .2))))(A*(u-.5), .10+(r*e(u)-.10)*v)
    def cc(u, v): c = [hx(q) for t, q in C_ if t <= v][-1]; s_ = .80+.20*abs(math.sin(math.pi*u*k))**.5; g = .95+.05*math.sin(v*190); return tuple(t*s_*g for t in c)
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_; vs, fs, us, cs = [], [], [], []; N, M = k*7, 34
    for i in range(N):
        for j in range(M): n = len(vs); q = [(i/N, j/M), ((i+1)/N, j/M), ((i+1)/N, (j+1)/M), (i/N, (j+1)/M)]; vs += [f(*p) for p in q]; fs.append((n+3, n+2, n+1, n)); c = (j+.5)/M; cs += [cc(p[0], c) for p in q]; us += [uv(PLASTER, .2+.4*tri_wave(p[0]*3), .2+.4*tri_wave(p[1]*3)) for p in q]
    mb.add(vs, fs, us, cs, smooth=True); mb.cls = o
    tube(mb, [f(i/(k*8), 1)+Vector((0, 0, .004)) for i in range(k*8+1)], .014, col='#EAD9BC', n=6, reg=PLASTER, k=1); [tube(mb, [f(u, v/8)+Vector((0, 0, .004)) for v in range(9)], .013, col='#EAD9BC', n=6, reg=PLASTER, k=1) for u in (0, 1)]; soft(mb, (0, -.05, .0), (.42, .20, .035), '#EAD9BC', 3, .04, 20, 7); return mb
def h46_shells(mb, R, x, y, z, r, k, cols, s=.030):
    """Mucchietto di valve piccole, mezze per dritto e mezze rovesce."""
    for i in range(k): a, q = R.uniform(0, 6.283), r*R.random()**.6; h46_fan(mb, (x+q*math.cos(a), y+q*math.sin(a), z+s*.35+s*1.0*(1-q/r)*R.random()), s*R.uniform(.75, 1.15), R.choice(cols), .42, (R.gauss(0, .5), R.gauss(0, .5), 1), 7)
def p_h46_drill_bench(R, w=1.42, d=.50, h=.66):
    """Il banco contro la ringhiera della scala: vassoio a petali per dividere le valve, trapano a pompa che le fora sulla sabbia, fili pronti sui pioli. Schiena su y = 0."""
    mb = MB(); G = '#9A8264'; [pole(mb, R, (sx*(w/2-.10), -d/2+sy*.17, 0), (sx*(w/2-.14), -d/2+sy*.13, h-.05), .042, '#8A7458', .08) for sx in (-1, 1) for sy in (-1, 1)]; [pole(mb, R, (sx*(w/2-.115), -.06, .20), (sx*(w/2-.115), -d+.06, .20), .026, '#8A7458', .06) for sx in (-1, 1)]; pole(mb, R, (-w/2+.10, -d/2, .20), (w/2-.10, -d/2, .20), .028, '#8A7458', .05)
    [box(mb, R, (0, -d*(i+.5)/3, h-.026), (w-R.uniform(0, .03), d/3-.005, .052), ('#B49A78', G, '#A89070')[i], 0, bev=.010) for i in range(3)]; soft(mb, (.36, -.26, h-.004), (.40, .34, .014), '#F6EDE0', 2.2, .25, 20, 6)
    # vassoio a petali
    x0, y0, r = -.36, -.255, .225; turn(mb, [(0, 0, .6), (r*.9, 0, .7), (r, .012, .9), (r+.012, .045, 1.05), (r-.006, .047, 1.05), (r-.018, .018, .7), (0, .016, .85)], '#8E5E3E', (x0, y0, h), W_PAINT[1], 40); K = (('#D2492E', '#E8743F'), ('#F6B27C', '#F0BFAE'), ('#FFF3E4', '#F1E2CB'), ('#A9DCD2', '#C4E4DC'), ('#4FA79F', '#3E8F8C'), ('#2F7F8C', '#24587A'), ('#E9A596', '#D98A84'), ('#8A6A86', '#A98AA4'))
    for i in range(8):
        a = .7854*i; seg(mb, R, (x0+.055*math.cos(a), y0+.055*math.sin(a), h+.029), (x0+(r-.012)*math.cos(a), y0+(r-.012)*math.sin(a), h+.029), (.009, .030), '#A8744E', .002); b = a+.3927; h46_shells(mb, R, x0+.142*math.cos(b), y0+.142*math.sin(b), h+.016, .045, 11, K[i], .017)
    turn(mb, [(.05, .016, .7), (.056, .044, 1), (.047, .046, 1.05), (.043, .022, .6), (0, .02, .8)], '#A8744E', (x0, y0, h), W_PAINT[1], 22); h46_shells(mb, R, x0, y0, h+.024, .026, 6, ('#EFE6DA',), .012)
    # trapano a pompa nel suo telaio
    x1, y1 = .36, -.24; [box(mb, R, (x1+s_*.17, y1+.03, h+.29), (.036, .042, .58), '#7E5A3C', 2, bev=.007) for s_ in (-1, 1)]; box(mb, R, (x1, y1+.03, h+.57), (.44, .050, .045), '#7E5A3C', 0, bev=.010); box(mb, R, (x1, y1+.03, h+.155), (.33, .040, .030), '#7E5A3C', 0, bev=.007); [soft(mb, (x1+s_*.20, y1+.03, h+.59), (.05, .05, .04), '#A8744E', 2, 0, 12, 7) for s_ in (-1, 1)]
    rod(mb, (x1, y1+.03, h+.075), (x1, y1+.03, h+.70), .0125, '#B98A56', .010, 12, W_PAINT[1]); rod(mb, (x1, y1+.03, h+.035), (x1, y1+.03, h+.08), .003, STEEL, .008, 8); turn(mb, [(0, 0, .6), (.075, 0, .7), (.084, .012, 1), (.084, .030, 1), (.074, .042, .95), (0, .042, .9)], '#8C9090', (x1, y1+.03, h+.190), S_PAINT[0], 28)
    tube(mb, [(x1-.155, y1+.03, h+.402), (x1, y1+.03, h+.415), (x1+.155, y1+.03, h+.402)], .013, .013, '#A8744E', 9, W_PAINT[1], 4)
    for s_ in (-1, 1): tube(mb, [(x1+s_*.148, y1+.03, h+.405)]+[(x1+s_*(.148*(1-t)**1.0+.012)*math.cos(t*9.4), y1+.03+.016*math.sin(t*9.4+(0 if s_ > 0 else 3.14))*(t > .2), h+.405+.285*t) for t in (.2, .4, .6, .8, 1.)], .0035, col='#EADFC6', n=5, reg=PLASTER, k=3)
    turn(mb, [(0, 0, .5), (.060, 0, .7), (.066, .020, 1), (.058, .022, 1), (0, .016, .9)], '#7E5A3C', (x1, y1+.03, h), W_PAINT[1], 22); h46_fan(mb, (x1, y1+.03, h+.028), .034, '#F0BFAE', .30, (0, 0, 1), 10); [h46_fan(mb, (x1+dx, y1+dy, h+.010), .020, c, .4, (.1, 0, 1), 8) for dx, dy, c in ((-.11, -.12, '#F6B27C'), (-.06, -.155, '#4FA79F'), (.02, -.14, '#FFF3E4'), (.10, -.13, '#E9A596'), (.15, -.08, '#D2492E'))]
    for i, (c, m) in enumerate((('#F0BFAE', 9), ('#4FA79F', 12), ('#FFF3E4', 7), ('#E8743F', 10))):              # fili pronti appesi al bordo
        x = -.10+.085*i; rod(mb, (x, -d+.01, h-.035), (x, -d-.045, h-.028), .007, '#A8744E', n=8); rod(mb, (x, -d-.035, h-.03), (x, -d-.035, h-.07-.030*m), .0015, '#EADFC6', n=3); [h46_fan(mb, (x, -d-.035, h-.060-.030*q), .0165, tuple_hex(c, R.uniform(.9, 1.06)), .32, (math.sin(q*2.1), -1, 0)) for q in range(m)]
    with put(mb, .10, -.24, 0): reed_basket(mb, R, 'bowl', 0, 0, 0, 1.25); h46_shells(mb, R, 0, 0, .085, .15, 46, ('#CDBBA6', '#B8A48E', '#8E8A90', '#D9C8B4', '#A9988E'), .032)
    return mb
def p_h46_clam_lamp(R, s=.30):
    """Lume da muro: una grande valva fa da riflettore, sul piattino la fiamma vera."""
    mb = MB(); box(mb, R, (0, -.018, .02), (.10, .036, .30), '#7E5A3C', 2, bev=.010)
    with put(mb, 0, -.035, -.10, 0, 14):
        k = 9; f = lambda u, v: (lambda a, q: Vector((q*math.sin(a), -.10*(1-math.cos(1.5*v))-.10*v**3-.012*math.cos(u*k*6.2832)*v, q*math.cos(a)*1.05)))(lerp(-1.30, 1.30, u), s*v*(1+.05*math.cos(u*k*6.2832)*v)); a, b = hx('#FBE3CC'), hx('#EBB59E')
        for fl in (False, True): sheet(mb, lambda u, v: f(u, v)+Vector((0, .005 if fl else 0, 0)), 54, 9, PLASTER, (lambda u, v: tuple(lerp(p, q, v)*(.86+.14*math.cos(u*k*6.2832)) for p, q in zip(a, b))) if not fl else .7, lambda u, v: (.2+.4*u, .2+.4*v), flip=fl)
    tube(mb, [(0, -.03, -.12), (0, -.10, -.145), (0, -.155, -.11)], .013, .011, BRASS, 9, PLASTER, 5); turn(mb, [(0, 0, .6), (.040, .002, .8), (.068, .018, 1), (.070, .024, 1.05), (.060, .022, .8), (.030, .012, .7), (0, .012, .8)], BRASS, (0, -.155, -.105), PLASTER, 24)
    with put(mb, 0, -.155, -.090): stub(mb, R, 0, 0, 0, .07)
    return mb
def h46_ear(m, Q):
    """Orecchia di mare grande come una mano: dentro cambia colore con la luce, i fori in fila sembrano una scala."""
    a, b = .098, .070; cs = [hx(q) for q in ('#7FC4C0', '#C9A6D0', '#F0B8C0', '#9ED8B8', '#8FB0E0', '#EADFC0')]
    f = lambda u, v: Vector((a*v*math.cos(6.2832*u)*(1+.12*math.cos(6.2832*u)), b*v*math.sin(6.2832*u), .006+.036*v**2.2))
    def cc(u, v): t = (n3((math.cos(6.2832*u)*v*2.4, math.sin(6.2832*u)*v*2.4, 1), 1.3)*1.7+v*2.4+u) % 1*len(cs); i = int(t) % len(cs); g = t-int(t); return tuple(lerp(p, q, g) for p, q in zip(cs[i], cs[(i+1) % len(cs)])) if v < .93 else hx('#A8604A')
    with icy(m): sheet(m, f, 48, 14, PLASTER, cc, lambda u, v: (.2+.4*u, .2+.4*v), flip=True)
    with tint(m, '#8E5644'): sheet(m, lambda u, v: f(u, v)+Vector((0, 0, -.005)), 36, 8, PLASTER, lambda u, v: .75+.25*math.sin(v*24), lambda u, v: (.2+.4*u, .2+.4*v), flip=False)
    for i in range(6): t = .62+.085*i; p = f(t, .84); soft(m, (p.x, p.y, p.z-.001), (.010-.0009*i, .008-.0007*i, .006), '#4A3230', 2, 0, 9, 5)
def h46_mussel_boat(m, Q):
    """Barchetta di mitilo con la vela di tela, zavorrata con un sassolino: galleggia davvero."""
    f = lambda u, v: (lambda t, w: Vector((.12*(t-.5)*2*.62, w*(2*v-1), .006+.034*(1-(1-abs(2*v-1)**2.2)**.5)*1.0+.030*abs(2*t-1)**3)))(u, .040*max(.02, math.sin(math.pi*min(1, .06+.92*u**.8)))**.7); m2 = f
    for fl, c in ((False, '#9FB6D8'), (True, '#26304E')):
        with tint(m, c): sheet(m, lambda u, v: m2(u, v)+Vector((0, 0, 0 if not fl else -.003)), 20, 14, PLASTER, lambda u, v: .8+.2*abs(2*v-1), lambda u, v: (.2+.4*u, .2+.4*v), flip=fl)
    soft(m, (.0, 0, .008), (.030, .026, .016), '#8E8A84', 2.2, .1, 10, 6); rod(m, (.005, 0, .014), (.005, 0, .165), .0028, '#B98A56', .0020, 7); rod(m, (.006, 0, .048), (-.062, .012, .050), .0018, '#B98A56', n=6)
    with tint(m, '#F2E6CE'): both_sheet(m, lambda u, v: Vector((.004-.064*u*(1-v), .004+.018*math.sin(math.pi*u)*(1-v)+.010*u*(1-v), .050+.100*v)), 8, 8, .0008)
    with tint(m, '#D2492E'): both_sheet(m, lambda u, v: Vector((.005+.030*u, .004*math.sin(u*5), .150+.012*v*(1-u))), 5, 2, .0007)
def h46_cove_chart(m, Q):
    """La carta delle calette: per ogni spiaggia, incollata al suo posto, la conchiglia che ci si trova."""
    w, d = .46, .32; A, B_, C1, D1 = hx('#EAD9B0'), hx('#8CC0BE'), hx('#B98A5A'), hx('#5E9AA6')
    def cc(u, v): q = n3((u*2.1+4.2, v*1.8+.3, 6), 1.15)+.7*(v-.46)+.16*n3((u*9, v*9, 2), 1.); return D1 if q < -.30 else B_ if q < -.02 else C1 if q < .02 else A
    box(m, Q, (0, 0, .0045), (w+.03, d+.03, .009), '#8E6240', 0, bev=.003); sheet(m, lambda u, v: Vector((w*(u-.5), d*(v-.5), .0135)), 58, 40, PLASTER, cc, lambda u, v: (.2+.3*u, .2+.3*v), smooth=False)
    q = lambda u, v: n3((u*2.1+4.2, v*1.8+.3, 6), 1.15)+.7*(v-.46)+.16*n3((u*9, v*9, 2), 1.)
    for i in range(8):
        u = .09+.117*i; v = min((j/60 for j in range(3, 58)), key=lambda t: abs(q(u, t)-.03)); x, y = w*(u-.5), d*(v-.5)+.018; c = ('#F0BFAE', '#D2492E', '#FFF3E4', '#4FA79F', '#F6B27C', '#8A6A86', '#24587A', '#E9A596')[i]
        if i % 3 == 2: tube(m, [(x+.013*(1-t)*math.cos(t*13), y+.013*(1-t)*math.sin(t*13), .016+.012*t) for t in (k/16 for k in range(17))], .0065, .0012, c, 7, PLASTER, 1)
        else: h46_fan(m, (x, y, .0185), .0135, c, .45, (.1, .1, 1), 10)
        if i < 7: u1 = u+.117; v1 = min((j/60 for j in range(3, 58)), key=lambda t: abs(q(u1, t)-.03)); [soft(m, (lerp(x, w*(u1-.5), t), lerp(y, d*(v1-.5)+.018, t)+.012, .0125), (.006, .006, .003), '#A8432F', 2, 0, 6, 4) for t in (.3, .5, .7)]
def h46_shell_box(m, Q):
    """Scatola dei ricordi foderata di conchiglie: il coperchio e' finito a meta', la colla e' ancora fresca."""
    box(m, Q, (0, 0, .045), (.19, .13, .09), '#B98A5E', 0, bev=.006); box(m, Q, (0, 0, .097), (.202, .142, .018), '#A87A50', 0, bev=.005)
    for i in range(9):
        for j in range(6):
            if i+j*.6 > 8.2: continue
            x, y = -.086+.0215*i, -.056+.0225*j; r = math.hypot(x+.012, y); h46_fan(m, (x, y, .1075), .0105, '#D2492E' if r < .022 else '#F6B27C' if r < .044 else '#FFF3E4' if r < .066 else '#4FA79F' if (i+j) % 2 else '#A9DCD2', .5, (0, 0, 1), 8)
    [h46_fan(m, (-.084+.021*i, -.066, z), .0100, ('#F0BFAE', '#FFF3E4')[(i+q) % 2], .4, (0, -1, 0), 7) for i in range(9) for q, z in enumerate((.022, .046, .070))]; soft(m, (.060, .040, .104), (.050, .036, .006), '#EFE0B8', 2, .2, 10, 4)
@enrich('nr_shell_up')
def _(rm, R, F):
    """La cesta della bassa marea sale dalla scala, le valve si dividono e si forano al banco appoggiato alla ringhiera della scala, si infilano sedute sul tappeto e la sera finiscono sulla tenda che fa da paravento al letto."""
    g = lambda n, i=0: h46_piece(rm, n, i); h46_drop(rm, g('rug_round')); h46_to(rm, g('wave_bed'), -3.16, .74); h46_to(rm, g('ship_lantern', 1), -2.35, 1.93); h46_to(rm, g('ship_lantern'), .95, .80); h46_light(rm, 2, -2.35, 1.80, 1.79, .80); h46_light(rm, 1, .95, .80, 1.79, .90)
    rm.put(p_h46_shell_curtain(R), -2.06, -.07, 180, 2.11, 'Ceiling', False); rm.put(p_h46_scallop_rug(R), -.28, .12, 52, .003, solid=False); rm.put(p_h46_drill_bench(R), 1.0, 1.72, -3); h46_to(rm, g('washbench'), -1.94, 2.82); h46_to(rm, g('shell_mirror'), -1.94, 2.85); on_wall(rm, F, 'WallFront', p_h46_clam_lamp(R), 1.86, 1.42, .07, False); rm.light('omni', (1.44, -2.42, 1.46), '#FFB45E', .55, 3.2, True)
    m = MB(); P = lambda *a: prop(m, *a); P('chart', 'h46_coves', h46_cove_chart, -1.72, .30, .604, 98); P('shell', 'h46_ear', h46_ear, -2.98, -.80, .621, 40); P('toy', 'h46_boat', h46_mussel_boat, 2.46, -1.98, .357, 150); P('keepsake', 'h46_box', h46_shell_box, 3.02, -1.62, .567, -90)
    P('spool', 'h46_thread', lambda o, Q: spool(o, Q, 0, 0, 0, '#EADFC6'), .94, 1.31, .659, 0); P('basket', 'h46_tide', lambda o, Q: (reed_basket(o, Q, 'bowl', 0, 0, 0, 1.5), h46_shells(o, Q, 0, 0, .10, .17, 60, ('#CDBBA6', '#24304E', '#8E8A90', '#D9C8B4', '#B0705E'), .036)), 2.06, 1.52, 0, 0); P('stool', 'h46_low', lambda o, Q: merge(o, p_stool(Q, .17, .36, '#8A6A4C')), 1.36, 1.02, .012, 10)
    for k, (y, c, r) in enumerate(((-1.56, '#4FA79F', .055), (-1.36, '#D9968C', .046))): P('jar', f'h46_pot{k}', lambda o, Q, c=c, r=r: turn(o, [(0, 0, .6), (r*.72, 0, .7), (r, r*.9, 1), (r*.86, r*1.8, 1), (r*.58, r*2.2, .9), (r*.70, r*2.45, 1.05), (r*.52, r*2.4, .6), (0, r*1.9, .4)], c, reg=PLASTER, n=20), -3.03, y, .621, 0)
    h46_to(rm, g('tea_table'), 2.18, -2.22); h46_to(rm, g('floor_cushion'), 2.10, -1.46, 60); h46_to(rm, g('floor_cushion', 1), 1.42, -2.10, 30); h46_to(rm, g('shell_mobile'), 2.30, -2.05); h46_props(rm, m)
