# Terza revisione delle stanze, gruppo A (eseguito da hollow_plains_interiors.py).
# Stillmere: cantiere delle barche, fischiettaio, intagliatore di anatre, sala dei sottaceti, casa dei retai. Coordinate prima di grow().
class StrakeOrder:
    """Finto generatore: consegna i colori dei corsi di fasciame in ordine, per dipingere una barca a fasce."""
    def __init__(s, cols): s.c = list(cols); s.i = 0
    def choice(s, _): s.i += 1; return s.c[(s.i-1) % len(s.c)]
def skirt_wall(rm, F, g, piece, t, out=0.):
    """Come on_wall da terra, ma nel gruppo del muro: nello spaccato sparisce col suo muro."""
    x, y, rz, w = F[g]; a = math.radians(rz); rm.put(piece, x+math.cos(a)*t+math.sin(a)*out, y+math.sin(a)*t-math.cos(a)*out, rz, 0, g, False)
def blots(mb, R, x, y, z, w, d, col, k=8):
    """Macchie di vernice piatte, tonde e irregolari, sul piano z."""
    n = 16
    for i in range(k):
        r_ = R.uniform(.018, .060)*(1.5 if i < 2 else 1); a0, b0 = R.uniform(0, 6.28), R.uniform(0, 6.28); cx, cy, zz = x+R.gauss(0, w*.30), y+R.gauss(0, d*.30), z+R.uniform(0, .002)
        with tint(mb, col): mb.add([(cx, cy, zz)]+[(cx+r_*(1+.18*math.sin(2*a+a0)+.10*math.sin(3*a+b0))*math.cos(a), cy+r_*(1+.18*math.sin(2*a+a0)+.10*math.sin(3*a+b0))*math.sin(a), zz) for a in (6.2832*j/n for j in range(n))], [(0, 1+j, 1+(j+1) % n) for j in range(n)], [uv(PLASTER, .4, .4)]*(n+1), [1.]*(n+1), smooth=False)
def paint_tin(mb, R, x, y, z, col, r=.075, h=.15, brush_=False):
    """Latta di vernice aperta, con la colatura e magari il pennello dentro."""
    turn(mb, [(r*.96, 0, .8), (r, .010, 1), (r*.95, .020, 1), (r*.95, h-.012, 1), (r*1.02, h, 1), (r*.90, h, .8), (r*.88, h-.03, .7)], '#77757C', (x, y, z), PLASTER, 20); turn(mb, [(0, h-.022, 1), (r*.90, h-.022, 1)][::-1], col, (x, y, z), PLASTER, 20)
    [soft(mb, (x+q, y-r*.97, z+h-L), (.020, .010, L), col, 2, .1, 8, 6) for q, L in ((-.02, .10), (.012, .065))]
    if brush_: rod(mb, (x, y, z+h-.03), (x+.07, y+.03, z+h+.15), .009, '#B07C46', reg=W_PAINT[1]); rod(mb, (x+.05, y+.021, z+h+.10), (x+.058, y+.025, z+h+.12), .013, IRONC)
def p_keel_up(R, L=2.2):
    """Barchino rovesciato sui cavalletti, dipinto per meta': un fianco finito a fasce, l'altro ancora di legno chiaro."""
    mb = MB(); H = .60; d = .40; w = .88; bare = '#DDB272'; Q = ['#E6DCC6', '#B8432F', '#3F8A86', '#3F8A86', '#3F8A86', '#3F8A86', bare, '#D2A462', bare, '#C99A58']
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, H+d+.03)) @ Matrix.Rotation(math.pi, 4, 'X'); boat_hull(mb, StrakeOrder(Q), L, w, d, Q, 2); B = lambda t: (w/2)*max(.02, 1-abs(2*t-1)**3.2)**.55; S = lambda t: .30*abs(2*t-1)**2.6
    f = lambda t, v: (lambda a: Vector((L*(t-.5)*(1-.05*(1-abs(math.cos(a))))*.985, .985*B(t)*math.copysign(abs(math.cos(a))**.75, math.cos(a)), d*(1-math.sin(a)**.8)+S(t)*(1-.55*math.sin(a))+.008)))(math.pi*(.02+.96*v))
    with tint(mb, '#4A3A2E'): [sheet(mb, f, 24, 24, W_PAINT[1], .8, lambda u, v: (.1+.8*u, .1+.8*v), flip=fl) for fl in (False, True)]          # calafataggio scuro dietro le fessure tra i corsi
    mb.M = o; K_ = [(L*(t-.5)*.95, 0, H+d+.045-S(t)*.45) for t in (.06+.088*i for i in range(11))]; [seg(mb, R, Vector(a)-(Vector(b)-Vector(a))*.05, Vector(b)+(Vector(b)-Vector(a))*.05, (.110, .050), '#8A5E3A', .002) for a, b in zip(K_, K_[1:])]
    for x in (-L*.24, L*.24): box(mb, R, (x, 0, H), (.10, .98, .08), '#8A6444', 1, bev=.014); [seg(mb, R, (x+sx*.20, sy*.44, 0), (x+sx*.02, sy*.32, H-.02), (.06, .06), '#9A7450', .010) for sx in (-1, 1) for sy in (-1, 1)]; seg(mb, R, (x, -.40, .22), (x, .40, .22), (.04, .045), '#8A6444', .008)
    return mb
def p_drop_canvas(R, w=2.5, d=1.6):
    """Telo da imbianchino a terra: pieghe basse e macchie dei colori di tutte le barche passate."""
    mb = MB(); f = lambda u, v: Vector((w*(u-.5)*(1+.03*math.sin(v*11)), d*(v-.5)*(1+.04*math.sin(u*9)), .010+.008*n3((u*4, v*4, 1), 1.5)))
    with tint(mb, '#E2D6BC'): sheet(mb, f, 20, 14, PLASTER, lambda u, v: .92+.08*math.sin(u*17+v*8), lambda u, v: (.1+.6*u, .1+.6*v))
    for c, x, y in (('#B8432F', -.5, -.45), ('#3F8A86', .35, .45), ('#D9A23A', .75, -.35), ('#3F6E9A', -.85, .30), ('#3F8A86', -.1, -.60)): blots(mb, R, x, y, .021, .55, .40, c, 9)
    return mb
def p_half_models(R, w=1.35):
    """Tavola dei mezzi modelli: una barca varata, un mezzo scafo appeso. L'ultimo e' ancora grezzo."""
    mb = MB(); h = .92; box(mb, R, (0, -.02, 0), (w, .035, h), '#2E5E72', 0, bev=.010); [box(mb, R, (0, -.030, s_*h/2), (w+.08, .055, .055), '#B07C46', 0, bev=.012) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.030, 0), (.055, .055, h), '#B07C46', 2, bev=.012) for s_ in (-1, 1)]
    S_ = ((-.32, .20, ('#B8432F', '#E6DCC6')), (.32, .20, ('#D9A23A', '#3F6E4E')), (-.32, -.10, ('#E6DCC6', '#3F8A86')), (.32, -.10, ('#3F6E9A', '#D9A23A')), (-.32, -.38, ('#C4604A', '#E6DCC6')), (.32, -.38, ('#DDB272', '#D2A462')))
    for x, z, (a, b) in S_:
        with put(mb, x, -.04, z), stretch(mb, .30, .30, .30): boat_hull(mb, StrakeOrder([b, a, a, a, b, b, a, a, a, b]), 1.75, .62, .42, (a, b))
        box(mb, R, (x, -.042, z-.045), (.16, .010, .030), BRASS, 0, bev=.003)
    return mb
def p_paint_station(R, w=1.30):
    """Banco dei colori: latte aperte, pennelli a mollo, e dietro le assi di prova con tutte le tinte del villaggio."""
    mb = MB(); C_ = ('#B8432F', '#3F8A86', '#E6DCC6', '#D9A23A', '#3F6E9A', '#3F6E4E', '#D8694A'); n = 9
    for i in range(n): c = C_[i % 7]; x = -w/2+w*(i+.5)/n; q = R.uniform(1.22, 1.42); box(mb, R, (x, -.045, q/2), (w/n-.008, .028, q), '#B08A5E', 2, bev=.006); box(mb, R, (x, -.0605, q-.24), (w/n-.03, .004, .30), c, 2, bev=.001); box(mb, R, (x, -.0605, q-.46), (w/n-.03, .004, .09), tuple_hex(c, .75), 2, bev=.001)
    for z in (.18, .74): [box(mb, R, (0, -.12-.10*i, z), (w, .095, .032), R.choice(('#9A7450', '#8A6444', '#A67E56')), 0, bev=.007) for i in range(3)]
    [box(mb, R, (sx*(w/2-.03), y, .37), (.055, .055, .74), '#7E5C3E', 2, bev=.010) for sx in (-1, 1) for y in (-.10, -.34)]
    for i, c in enumerate(C_[:6]): paint_tin(mb, R, -w/2+.13+.175*i, -.17-.09*(i % 2), .757, c, brush_=i in (0, 3))
    jar(mb, w/2-.13, -.22, .757, '#8A6A4E', .17, .06, .8); [(rod(mb, (w/2-.13+.02*math.cos(a), -.22+.02*math.sin(a), .85), (w/2-.13+.06*math.cos(a), -.22+.05*math.sin(a), 1.06), .008, '#C99A62', reg=W_PAINT[1]), soft(mb, (w/2-.13+.065*math.cos(a), -.22+.055*math.sin(a), 1.05), (.026, .020, .065), c, 2.3, .05, 9, 7)) for a, c in ((.3, '#5E4432'), (2.2, '#B8432F'), (4.1, '#3F6E9A'), (5.3, '#D9CDB4'))]
    for i, c in enumerate(('#3F8A86', '#B8432F', '#8E8A84')): turn(mb, [(.10, 0, .8), (.115, .02, 1), (.12, .14, 1), (.115, .26, 1), (.10, .28, 1), (0, .285, 1)], '#9A7450', (-.42+.28*i, -.22, .197), W_PAINT[1], 20); [ring_rod(mb, (-.42+.28*i, -.22, .197+z), .121, .007, IRONC, 20) for z in (.06, .22)]; blots(mb, R, -.42+.28*i, -.22, .484, .08, .08, c, 4)
    [soft(mb, (.42+.02*i, -.22+.01*i, .197+.055*i), (.26-.02*i, .20, .06), c, 3, .10, 14, 7) for i, c in enumerate(('#D9CDB4', '#A84A38', '#D9CDB4'))]; return mb
def p_transom_boards(R):
    """Tre specchi di poppa dipinti in attesa della loro barca: onda, sole e canne."""
    mb = MB(); W = (.50, .56, .46)
    for x, w, c, b, k in ((-.60, W[0], '#3F6E9A', '#E6DCC6', 0), (0, W[1], '#B8432F', '#E2B34A', 1), (.58, W[2], '#3F7A5E', '#E6DCC6', 2)):
        h = .46; z0 = -.10*(k == 1); P = [(x-w*.26, z0-h/2), (x+w*.26, z0-h/2), (x+w*.44, z0-h*.12), (x+w*.5, z0+h*.30), (x+w*.25, z0+h*.40), (x, z0+h*.44), (x-w*.25, z0+h*.40), (x-w*.5, z0+h*.30), (x-w*.44, z0-h*.12)]; cut_shape(mb, P, -.060, .040, c)
        [tube(mb, [(p[0], -.062, p[1]) for p in q], .014, col='#8A5E3A' if k != 1 else '#6E4630', n=7, reg=W_PAINT[1], k=1) for q in (P+P[:1],)]
        [(tube(mb, [(x+s_*w*.30, -.045, z0+h*.36), (x+s_*w*.16, -.035, z0+h*.62), (x, -.030, z0+h*.74)], .007, col=ROPE, n=5, reg=PLASTER)) for s_ in (-1, 1)]; soft(mb, (x, -.030, z0+h*.72), (.024, .050, .024), IRONC, 2, 0, 9, 6)
        if k == 0: [tube(mb, [(x-w*.34+w*.68*i/18, -.066, z0+.06-.085*j+.022*math.sin(i*1.05+j)) for i in range(19)], .010, col=b, n=5, reg=PLASTER, k=1) for j in range(3)]
        elif k == 1: rod(mb, (x, -.060, z0+.02), (x, -.070, z0+.02), .062, b, n=22); [seg(mb, R, (x+.082*math.cos(a), -.065, z0+.02+.082*math.sin(a)), (x+.135*math.cos(a), -.065, z0+.02+.135*math.sin(a)), (.008, .022), b, .002) for a in (6.2832*i/10 for i in range(10))]
        else: [(tube(mb, [(x+q, -.066, z0-h*.36), (x+q*1.2, -.066, z0), (x+q*1.5, -.066, z0+t)], .006, col=b, n=5, reg=PLASTER), soft(mb, (x+q*1.5, -.067, z0+t-.01), (.022, .014, .075), '#8A4A2E', 2.2, 0, 9, 7)) for q, t in ((-.07, .03), (-.02, .09), (.03, .05), (.08, -.01))]
    return mb
def p_tan_sail(R, w=1.55, h=1.05, drop=.30):
    """Vela conciata messa ad asciugare: teli rossi, crema e ocra cuciti, appesa al picco con due cime. Origine al soffitto."""
    mb = MB(); [rod(mb, (s_*w*.36, 0, .05), (s_*w*.36, 0, -drop), .010, ROPE) for s_ in (-1, 1)]; rod(mb, (-w/2-.12, 0, -drop), (w/2+.12, 0, -drop), .032, '#A07C54', .024, reg=W_PAINT[1]); C_ = ('#A8432F', '#E2CFA0', '#A8432F', '#C98A2E', '#A8432F', '#E2CFA0'); n = len(C_)
    f = lambda u, v: Vector((w*(u-.5)*(1-.10*v), .06*math.sin(u*11)*v**.7, -drop-.03-h*v*(1-.16*math.sin(math.pi*u))-.02*math.sin(u*math.pi*n)**2))
    for i, c in enumerate(C_):
        with tint(mb, c): both_sheet(mb, lambda u, v, i=i: f((i+u)/n, v), 4, 14, .004)
    [tube(mb, [f(i/n, j/8)+Vector((0, s_*.007, 0)) for j in range(9)], .005, col='#E6DAC0', n=4, reg=PLASTER, k=1) for i in range(1, n) for s_ in (-1, 1)]; [lash(mb, (w*(i/7-.5)*.98, 0, -drop), .036, (1, 0, 0), 2, .008) for i in range(8)]
    [(rod(mb, tuple(f((i+.5)/n, .45)+Vector((0, s_*.010, 0))), tuple(f((i+.5)/n, .58)+Vector((.01, s_*.018, 0))), .006, ROPE, n=5)) for i in range(n) for s_ in (-1, 1)]; tube(mb, [f(i/24, 1) for i in range(25)], .012, col=ROPE, n=6, reg=PLASTER, k=1); return mb
@enrich('marsh_boat_yard')
def _(rm, R, F):
    relight(rm, 1.12); rm.put(p_drop_canvas(R), 2.35, -.45, 80, .004, solid=False); rm.put(p_keel_up(R), 2.35, -.45, 80); [rm.put((lambda m: (paint_tin(m, R, 0, 0, 0, c, .085, .17, True), m)[-1])(MB()), x, y, a, .015, solid=False) for x, y, c, a in ((1.82, -1.05, '#3F8A86', 20), (1.70, -.82, '#B8432F', 140))]
    m = MB(); fence_foot(m, R, -1.30, 1.30, .86, ('#4F9486', '#B8503A', '#E0D6BE', '#6E98B0', '#D9A23A', '#5E8E96')); skirt_wall(rm, F, 'WallFront', m, 1.60); on_wall(rm, F, 'WallFront', p_paint_station(R), 1.45, out=.11); on_wall(rm, F, 'WallFront', p_half_models(R), 1.45, 2.02, out=.05, solid=False)
    rm.put(p_tan_sail(R, 1.95, 1.10), -1.95, .95, 0, 3.52, 'Ceiling', False)
    for g, t, w_, h_ in (('WallBack', 6.35, 1.7, .92), ('WallLeft', 1.40, 1.9, .66)): m = MB(); fence_foot(m, R, -w_/2, w_/2, h_, ('#4F9486', '#B8503A', '#E0D6BE', '#6E98B0', '#D9A23A', '#5E8E96')); skirt_wall(rm, F, g, m, t)
    on_wall(rm, F, 'WallBack', p_transom_boards(R), 6.30, 1.85, out=.05, solid=False); rm.light('omni', (2.3, -1.45, 2.0), '#FFE2BC', 2.4, 4.5); rm.light('omni', (-1.2, -1.2, 2.3), '#DCE8F0', 1.6, 5.)
# ---------- casa dei fischietti
def p_marsh_horn(R, L=1.75):
    """Il corno della palude: canna lunga curvata a vapore, dipinta a fasce, posata su due cavallettini; si suona nelle sere di nebbia."""
    mb = MB(); P = lambda t: Vector((L*(t-.5), .05*math.sin(t*3), .44+2.3*max(0, t-.60)**2)); r = lambda t: .020+.050*t+.075*t**7; S_ = [(0, .10, '#8A5A34'), (.10, .16, '#B8503A'), (.16, .34, '#C9985A'), (.34, .38, '#E9DFC2'), (.38, .43, '#3F6E9A'), (.43, .47, '#E9DFC2'), (.47, .66, '#C9985A'), (.66, .72, '#B8503A'), (.72, .78, '#E9DFC2'), (.78, .93, '#3F6E9A'), (.93, 1., '#D9A640')]
    for a, b, c in S_: k = max(2, round((b-a)*22)); T = [lerp(a, b, i/k) for i in range(k+1)]; [tube(mb, [P(p), P(q)], r(p), r(q), c, 16, W_PAINT[1] if c == '#C9985A' else PLASTER, 1, 0., False) for p, q in zip(T, T[1:])]
    [lash(mb, tuple(P(t)), r(t)+.004, tuple(P(t+.01)-P(t)), 5, .007, '#7E5A30') for t in (.13, .25, .56, .69)]
    d = (P(1)-P(.97)).normalized(); e = P(1); rod(mb, tuple(e-d*.012), tuple(e+d*.012), r(1)*1.06, '#8A5A34', reg=W_PAINT[1], n=20); rod(mb, tuple(e+d*.010), tuple(e+d*.0135), r(1)*.90, '#2A1E16', n=20); d = (P(.01)-P(0)).normalized(); rod(mb, tuple(P(0)-d*.07), tuple(P(0)), .034, BRASS, .018, 14)
    for t in (.22, .74):
        c = P(t); z = c.z-r(t); [seg(mb, R, (c.x+s_*.02, -.20*q, 0), (c.x-s_*.0, .11*q+c.y, z+.09), (.034, .040), '#8E6A42', .007) for q, s_ in ((1, 1), (-1, -1))]; lash(mb, (c.x, c.y*.5, z-.07), .040, (1, 0, 0), 4, .008); rod(mb, (c.x, -.13, .12), (c.x, .13, .12), .014, '#7A5632', reg=W_PAINT[1])
    x = L*.44; [tube(mb, [P(.93)+Vector((0, s_*.05, -r(.93))), P(.93)+Vector((.02, s_*.07, -.30)), P(.93)+Vector((.0, s_*.05, -.42))], .008, col=c, n=6, reg=PLASTER) for s_, c in ((-1, '#B8503A'), (1, '#D9A640'))]; return mb
def p_score_stand(R, H=1.02):
    """Leggio di canne con lo spartito dei fischietti: ogni nota e' una fila di fori pieni o vuoti, a colori."""
    mb = MB(); [seg(mb, R, (0, 0, .34), (.27*math.cos(a), .27*math.sin(a), 0), (.034, .034), '#8E6A42', .007) for a in (.52, 2.62, 4.71)]; rod(mb, (0, 0, .28), (0, 0, H), .020, '#C9A25A', .017, reg=WICK); [lash(mb, (0, 0, z), .024, (0, 0, 1), 4, .007, '#5E8A56') for z in (.36, H-.12)]
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, 0, H-.02)) @ Matrix.Rotation(-.42, 4, 'X'); box(mb, R, (0, 0, .19), (.62, .022, .40), '#9A6C40', 0, bev=.008); box(mb, R, (0, -.030, .005), (.62, .060, .022), '#7E5632', 0, bev=.006)
    for x, rz in ((-.145, .03), (.150, -.03)):
        box(mb, R, (x, -.0145, .19), (.25, .004, .32), '#F0E6CC', 2, Matrix.Rotation(rz, 4, 'Y'), .001)
        for j in range(5):
            c = ('#B8503A', '#3F6E9A', '#5E8A56', '#C98A2E', '#3E3228')[(j+int(x > 0)) % 5]; [soft(mb, (x-.09+.036*i, -.0185, .315-.056*j), (.022, .005, .022) if (i*3+j*5+int(x > 0)) % 3 else (.011, .005, .011), c, 2, 0, 8, 5) for i in range(6)]; box(mb, R, (x, -.0172, .305-.056*j), (.215, .001, .003), '#A89878', 0, bev=.0003)
    whistle(mb, R, (-.20, -.045, .034), (1, 0, 0), .22, '#D9BC74', '#B8503A'); mb.M = o; return mb
def p_cane_bundles(R, D=((-.62, .55, '#B8503A'), (-.30, .38, '#D9A640'), (.02, .62, '#3F6E9A'), (.34, .42, '#5E8A56'), (.64, .55, '#B8503A'))):
    """Mazzi di canne tagliate a misura che stagionano al caldo sotto il tetto, col nastro del colore della nota."""
    mb = MB()
    for x, dr, c in D:
        L = R.uniform(.40, .56); tube(mb, [(x, 0, .04), (x, 0, -dr)], .007, col=ROPE, n=5, reg=PLASTER, k=1); rod(mb, (x, 0, -dr-.02), (x, 0, -dr+.02), .016, ROPE)
        for i in range(8): a = 2.4*i; q = .030*math.sqrt(i); p = Vector((x+q*math.cos(a)*1.5, q*math.sin(a)*1.5, -dr-L*R.uniform(.82, 1.))); e = Vector((-q*math.cos(a)*.35, -q*math.sin(a)*.35, L)).normalized(); c_ = R.choice(('#D9BC74', '#C9A25A', '#B8944A')); rod(mb, p, p+e*L*.80, .0135, c_, n=9); rod(mb, p-e*.0015, p, .010, '#2E2218', n=8); [rod(mb, p+e*L*u, p+e*(L*u+.008), .0160, tuple_hex(c_, .78), n=9) for u in (.22, .58)]
        [ring_rod(mb, (x, 0, -dr-L*.36+.014*j), .092, .009, c, 16) for j in range(3)]
        for s_ in (-1, 1):
            with tint(mb, c): both_sheet(mb, lambda u, v: Vector((x+s_*(.02+.05*v)+.030*(u-.5), -.100-.012*math.sin(v*7), -dr-L*.36-.26*v)), 2, 7, .002)
    return mb
def p_ocarina_board(R, w=.92):
    """Asse a ripiani con le ocarine smaltate, ognuna col suo laccio; un piolo e' vuoto: l'ultima e' in prova."""
    mb = MB(); h = .62; box(mb, R, (0, -.018, 0), (w, .030, h), '#3F6E9A', 0, bev=.008); box(mb, R, (0, -.045, h/2+.02), (w+.10, .10, .045), '#B08A54', 0, bev=.012); K = ('#B8432F', '#E0A83A', '#4E9A92', '#E9DFC2', '#6E4A8A', '#5E8A56', '#D8694A')
    for j in range(2):
        z = -.02-.26*j; box(mb, R, (0, -.075, z-.075), (w-.04, .11, .022), '#B08A54', 0, bev=.006)
        for i in range(4):
            x = -w/2+.13+(w-.26)*i/3; soft(mb, (x, -.030, z+.165), (.018, .030, .018), BRASS, 2, 0, 8, 6)
            if (i, j) == (2, 1): continue
            c = K[(i+4*j) % 7]; [tube(mb, [(x, -.045, z+.170), (x+s_*.045, -.055, z+.09), (x+s_*.040, -.070, z+.02)], .0035, col='#7E3A2A', n=4, reg=PLASTER, k=3) for s_ in (-1, 1)]
            soft(mb, (x, -.080, z-.062), (.150, .070, .095), c, 2.1, .02, 18, 11); seg(mb, R, (x+.055, -.080, z-.010), (x+.082, -.080, z+.045), (.034, .026), c, .008); [soft(mb, (x-.045+.028*q, -.1155+.002*abs(q-1), z-.022+.012*(q % 2)), (.012, .006, .012), '#2A1E16', 2, 0, 7, 5) for q in range(4)]; tube(mb, [(x-.055, -.100, z-.040), (x, -.116, z-.046), (x+.050, -.102, z-.038)], .0045, col='#F0E6CC' if c != '#E9DFC2' else '#3F6E9A', n=5, reg=PLASTER)
    return mb
@enrich('marsh_whistle_cabin')
def _(rm, R, F):
    relight(rm, .95); rm.put(p_marsh_horn(R, 1.18), -1.88, -1.16, 90); rm.put(p_score_stand(R), -1.10, 1.40, 40); rm.put(p_floor_drum(R, .21, .27, '#3F6E9A', '#9A6A46'), .74, -.46, 30); rm.put(p_floor_cushion(R, .46, '#B8503A', '#E9DFC2'), -.30, -.60, 25, .010, 'Base', False)
    rm.put(p_cane_bundles(R), -1.18, -.10, 90, 2.92, 'Ceiling', False); on_wall(rm, F, 'WallRight', p_ocarina_board(R), 3.52, 1.60, out=.05, solid=False)
# ---------- casa delle anatre di legno
def p_drying_tree(R, H=1.42):
    """Albero di pioli dove asciugano le anatre appena dipinte, con le gocce di colore sull'asse sotto."""
    mb = MB(); box(mb, R, (0, 0, .018), (.66, .62, .030), '#E2D6BC', 0, bev=.006); [blots(mb, R, x, y, .0345, .22, .20, c, 6) for x, y, c in ((-.2, -.15, '#3E6E52'), (.18, .1, '#B8683E'), (.05, -.22, '#2E5E7A'), (-.15, .2, '#C9A640'))]; [seg(mb, R, (0, 0, .075), (.29*math.cos(a), .27*math.sin(a), .050), (.075, .050), '#7E5838', .012) for a in (.78, 2.36, 3.93, 5.50)]
    turn(mb, [(.050, .04, .8), (.044, .20, 1), (.056, .24, 1), (.036, .30, 1), (.032, H-.20, 1), (.046, H-.15, 1), (.028, H-.10, 1), (.044, H-.03, 1), (0, H, 1)], '#8E6640', reg=W_PAINT[1], n=18)
    k = 0
    for z, A in ((.42, (20, 140, 260)), (.80, (75, 200, 320)), (1.16, (10, 190))):
        for a in A:
            q = math.radians(a); e = (.27*math.cos(q), .27*math.sin(q)); seg(mb, R, (0, 0, z-.06), (e[0]*1.12, e[1]*1.12, z), (.030, .030), '#A8764A', .006); rod(mb, (*e, z), (*e, z+.05), .010, '#C99A62', reg=W_PAINT[1]); decoy(mb, R, e[0], e[1], z+.035, .84, a+90+R.uniform(-20, 20), k, k == 7); k += 1
    return mb
def p_float_basin(R, r=.40, h=.36):
    """Tinozza della prova: un'anatra galleggia diritta, l'altra pende da un lato e tornera' sul banco."""
    mb = MB(); n = 20; Zw = h-.075
    for i in range(n): a = 6.2832*i/n; box(mb, R, (r*math.cos(a), r*math.sin(a), h/2+R.uniform(-.004, .004)), (.030, 2*math.pi*r/n-.003, h), R.choice(('#C9A06A', '#D2AA74', '#BC9058')), 2, Matrix.Rotation(a, 4, 'Z'), .006)
    [ring_rod(mb, (0, 0, z), r+.018, .011, COPPER, 32) for z in (.07, h-.08)]; o = getattr(mb, 'cls', None); mb.cls = (0., .05)
    with tint(mb, '#4E8290'): mb.add([(0, 0, Zw)]+[(r*.97*math.cos(6.2832*i/28), r*.97*math.sin(6.2832*i/28), Zw) for i in range(28)], [(0, i+1, (i+1) % 28+1) for i in range(28)], [uv(PLASTER, .4, .4)]*29, [1.]*29, smooth=False)
    mb.cls = o; [ring_rod(mb, (x, y, Zw+.001), q, .0035, '#A8CCD0', 28) for x, y, q in ((-.10, .08, .17), (-.10, .08, .215))]; decoy(mb, R, -.10, .08, Zw-.035, .78, 35, 1)
    m = mb.M.copy(); mb.M = m @ Matrix.Translation((.13, -.13, Zw-.02)) @ Matrix.Rotation(math.radians(-62), 4, 'Z') @ Matrix.Rotation(.75, 4, 'X'); decoy(mb, R, 0, 0, -.03, .64, 0, 0, True); mb.M = m
    with put(mb, 0, -r-.015, h+.012): drape(mb, .30, .26, '#D9A23A', .06, .01, 2, .010)
    return mb
def cut_shape(mb, P, y0, t, col):
    """Sagoma piatta di legno: P antioraria vista dal fronte, spessore t verso il muro."""
    k = len(P); V = [(x, y0, z) for x, z in P]+[(x, y0+t, z) for x, z in P]
    with tint(mb, col): mb.add(V, [tuple(range(k))]+[(j, k+j, k+(j+1) % k, (j+1) % k) for j in range(k)], [uv(W_PAINT[1], .5+x, .4+z) for x, z in P]*2, [1.]*k+[.75]*k, smooth=False)
def p_profile_templates(R, w=1.02):
    """Le sagome del maestro: un profilo di legno per ogni specie, appese al regolo; si ricalcano sul ceppo prima di sgrossare."""
    mb = MB(); box(mb, R, (0, -.030, 0), (w, .045, .075), '#4E7E7A', 0, bev=.012); D = [(-.20, .09), (-.15, .03), (-.05, 0), (.08, .005), (.15, .05), (.155, .11), (.17, .15), (.235, .155), (.235, .170), (.185, .195), (.15, .215), (.115, .20), (.10, .16), (.09, .12), (0, .115), (-.10, .10)]
    for x, z, s, c, fl in ((-.27, -.36, 1.15, '#D9B07A', 1), (.26, -.34, 1.0, '#A85236', -1), (-.25, -.70, .95, '#4E7E7A', -1), (.24, -.72, 1.2, '#E2C48E', 1)):
        P = [(x+fl*s*a, z+s*b) for a, b in D]; P = P if fl > 0 else P[::-1]; cut_shape(mb, P, -.050, .018, c); tp = z+s*.112; [tube(mb, [(x+q, -.055, -.03), (x+q*.5, -.056, (tp-.03)/2), (x, -.054, tp-.012)], .004, col=ROPE, n=4, reg=PLASTER, k=2) for q in (-.02, .02)]
        soft(mb, (x, -.050, tp-.030), (.016, .008, .016), '#2A1E16', 2, 0, 7, 5); soft(mb, (x, -.060, -.012), (.022, .036, .022), BRASS, 2, 0, 9, 6); [box(mb, R, (x+fl*s*q, -.0515, z+s*.05), (.004, .002, s*.07), '#5E4432', 2, bev=.0005) for q in (-.06, .0, .06)]
    return mb
@enrich('marsh_duck_cabin')
def _(rm, R, F):
    rm.put(p_drying_tree(R), -1.38, 1.12, 20, sc=.86); rm.put(p_float_basin(R, .35, .34), -1.80, -1.68, 60); on_wall(rm, F, 'WallBack', p_profile_templates(R), 3.02, 1.72, out=.055, solid=False)
# ---------- sala dei sottaceti
def check_cloth(mb, L, w, z, drop, cols, q=.10):
    """Tovaglia a quadri con le falde: piano e quattro cadute appena mosse."""
    nx, ny, nd = round(L/q), round(w/q), max(1, round(drop/q)); V = {0: [], 1: [], 2: []}; g = lambda s: .012*math.sin(s*13)
    def cell(P, i, j): V[0 if (i+j) % 2 else (1 if i % 2 else 2)].append(P)
    for i in range(nx):
        x0, x1 = L*(i/nx-.5), L*((i+1)/nx-.5); [cell([(x0, w*(j/ny-.5), z), (x1, w*(j/ny-.5), z), (x1, w*((j+1)/ny-.5), z), (x0, w*((j+1)/ny-.5), z)], i, j) for j in range(ny)]
        for k in range(nd):
            a, b = z-drop*k/nd, z-drop*(k+1)/nd; ga, gb = k/nd, (k+1)/nd
            for s_ in (-1, 1): y = s_*w/2; P = [(x0, y+s_*(.01+g(x0))*gb, b), (x1, y+s_*(.01+g(x1))*gb, b), (x1, y+s_*(.01+g(x1))*ga, a), (x0, y+s_*(.01+g(x0))*ga, a)]; cell(P if s_ < 0 else P[::-1], i, (k+1) if s_ < 0 else ny+k)
    for j in range(ny):
        y0, y1 = w*(j/ny-.5), w*((j+1)/ny-.5)
        for k in range(nd):
            a, b = z-drop*k/nd, z-drop*(k+1)/nd
            for s_ in (-1, 1): x = s_*L/2; P = [(x+s_*.012*(k+1)/nd, y0, b), (x+s_*.012*(k+1)/nd, y1, b), (x+s_*.012*k/nd, y1, a), (x+s_*.012*k/nd, y0, a)]; cell(P if s_ > 0 else P[::-1], (k+1) if s_ < 0 else nx+k, j)
    for t, c in enumerate(cols):
        with tint(mb, c): mb.add([p for P in V[t] for p in P], [tuple(range(4*i, 4*i+4)) for i in range(len(V[t]))], [uv(PLASTER, *e) for e in ((.3, .3), (.4, .3), (.4, .4), (.3, .4))]*len(V[t]), [1.]*(4*len(V[t])), smooth=False)
def rosette(mb, R, x, y, z, col, s=1.):
    """Coccarda di premio: petali a pieghe, bottone d'ottone, due nastri."""
    [seg(mb, R, (x+.028*s*math.cos(a), y-.004*(i % 2), z+.028*s*math.sin(a)), (x+.072*s*math.cos(a), y-.004*(i % 2), z+.072*s*math.sin(a)), (.010, .034*s), col if i % 2 else tuple_hex(col, 1.18), .003) for i, a in enumerate(6.2832*j/12 for j in range(12))]
    soft(mb, (x, y-.010, z-.030*s), (.062*s, .020, .062*s), '#F0E6CC', 2, 0, 14, 8); soft(mb, (x, y-.022, z-.016*s), (.032*s, .014, .032*s), BRASS, 2, 0, 10, 7); [box(mb, R, (x+q*.030*s, y+.002, z-.12*s), (.030*s, .005, .13*s), tuple_hex(col, .9), 2, Matrix.Rotation(-q*.20, 4, 'Y'), .001) for q in (-1, 1)]
def p_tasting_table(R, L=1.65, w=.62, h=.78):
    """La gara dei sottaceti: cinque vasi in lizza, assaggi nelle ciotole e un bicchiere di fagioli davanti a ognuno. Si vota con un fagiolo."""
    mb = MB(); box(mb, R, (0, 0, h-.03), (L-.02, w-.02, .05), '#B8925E', 0, bev=.008); [seg(mb, R, (sx*(L/2-.22), sy*.27, 0), (sx*(L/2-.22), sy*.05, h-.06), (.055, .055), '#8E6A42', .010) for sx in (-1, 1) for sy in (-1, 1)]; seg(mb, R, (-L/2+.22, 0, .28), (L/2-.22, 0, .28), (.06, .045), '#8E6A42', .010); check_cloth(mb, L, w, h, .20, ('#D9685A', '#F3EBD8', '#B03A30'), .103)
    z = h+.002; K = (('#6E8A3E', 7), ('#C98A2E', 4), ('#A83E5A', 15), ('#8A9A3E', 5), ('#D8694A', 9))
    for i, (c, votes) in enumerate(K):
        x = -L/2+.19+(L-.38)*i/4; pickles(mb, R, x, .17, z, c, .25, .070); turn(mb, [(0, .006, .6), (.040, 0, .6), (.066, .012, .9), (.080, .034, 1.05), (.072, .034, .9), (.050, .014, .6), (0, .012, .6)], '#F0EBDD', (x-.02, -.02, z), PLASTER, 22)
        [turn(mb, [(0, 0, .8), (.018, 0, .8), (.018, .008, 1), (0, .009, 1)], tuple_hex(c, R.uniform(.95, 1.25)), (x-.02+.030*math.cos(a), -.02+.030*math.sin(a), z+.016+.006*(j % 2)), PLASTER, 10) for j, a in enumerate(1.26*q for q in range(5))]; rod(mb, (x, -.02, z+.02), (x+.015, -.03, z+.12), .0025, '#C9A06A', n=5); box(mb, R, (x+.036, -.03, z+.105), (.045, .003, .030), ('#3F6E9A', '#D9A23A', '#B8432F', '#5E8A72', '#6E4A8A')[i], 0, bev=.0006)
        turn(mb, [(.034, 0, .7), (.040, .010, 1), (.042, .058, 1), (.036, .058, .8), (.034, .034, .6), (0, .034, .6)], '#C9784E', (x+.02, -.205, z), PLASTER, 18)
        for j in range(votes): a = 2.4*j; q = min(.026, .008*math.sqrt(j)); soft(mb, (x+.02+q*math.cos(a), -.205+q*math.sin(a), z+.034+.0045*(j//3)), (.016, .011, .010), ('#F0E6D0', '#7A3A2E')[j % 2], 2.2, 0, 7, 5)
    rosette(mb, R, 0, .085, z+.135, '#3F6E9A', .85); [soft(mb, (x, y, z), (.016, .011, .009), '#7A3A2E', 2.2, 0, 7, 5) for x, y in ((.31, -.255), (-.28, -.25), (.12, -.27))]; return mb
def p_crock_ledge(R, w=1.62):
    """Due ripiani di orci smaltati col panno legato in testa: le salamoie dell'inverno, un colore per famiglia."""
    mb = MB(); K = ('#2F5E8A', '#C98A2E', '#9A4030', '#3F8A7E', '#E2D6B8', '#6E3E5E'); T = ('#F0E6D0', '#C4584A', '#D9B45A', '#7EA08A')
    for z, n, h, r, d in ((0, 5, .33, .125, .30), (.52, 7, .22, .088, .24)):
        box(mb, R, (0, -d/2, z), (w, d, .040), '#DAD2BE', 0, bev=.010); box(mb, R, (0, -d+.004, z-.030), (w, .020, .05), '#4E7A62', 0, bev=.006); [(box(mb, R, (x, -.035, z-.13), (.05, .05, .24), '#4E7A62', 2, bev=.008), seg(mb, R, (x, -.05, z-.22), (x, -d+.05, z-.04), (.040, .040), '#4E7A62', .008)) for x in (-w/2+.12, w/2-.12)]
        for i in range(n):
            x = -w/2+w*(i+.5)/n; c = K[(i*2+(z > 0)*3+i//3) % 6]; t = T[(i+(z > 0)) % 4]; q = h*R.uniform(.90, 1.06); y = -d/2-.01; zz = z+.020
            turn(mb, [(0, 0, .6), (r*.70, 0, .65), (r*.97, q*.24, .92), (r, q*.46, 1), (r*.92, q*.66, 1), (r*.70, q*.86, .95), (r*.72, q*.95, 1), (0, q*.95, 1)], c, (x, y, zz), PLASTER, 24, sm=1); turn(mb, [(r*.985, q*.36, .9), (r*1.020, q*.40, 1), (r*1.022, q*.50, 1), (r*.99, q*.54, .9)], tuple_hex(c, 1.35) if c != '#E2D6B8' else '#2F5E8A', (x, y, zz), PLASTER, 24)
            turn(mb, [(r*1.0, q*.80, .8), (r*.93, q*.86, 1), (r*.78, q*.90, .9), (r*.80, q*.97, 1), (r*.55, q*1.02, 1), (0, q*1.03, 1)], t, (x, y, zz), PLASTER, 24, wob=.05); ring_rod(mb, (x, y, zz+q*.895), r*.80, .006, '#7E5A30', 20)
    return mb
def p_pepper_ropes(R, L=1.55, drop=.17):
    """Pertica al soffitto con le collane di peperoni, aglio e agrumi secchi per le salamoie."""
    mb = MB(); [rod(mb, (s_*L*.40, 0, .04), (s_*L*.40, 0, -drop), .009, ROPE) for s_ in (-1, 1)]; pole(mb, R, (-L/2, 0, -drop), (L/2, 0, -drop), .026, '#8E7E62', .06)
    for i, k in enumerate('rgorygro'):
        x = -L/2+.12+(L-.24)*i/7; n = R.choice((7, 8, 9)); tube(mb, [(x, 0, -drop+.02), (x, 0, -drop-.09-.062*n)], .005, col=ROPE, n=4, reg=PLASTER, k=1); lash(mb, (x, 0, -drop), .030, (1, 0, 0), 2, .006)
        for j in range(n):
            z = -drop-.09-.062*j; a = 2.4*j+i
            for b in ((a, a+3.1) if k != 'o' else (a,)):
                e = Vector((math.cos(b), math.sin(b), 0)); p = Vector((x, 0, z))
                if k == 'g': soft(mb, tuple(p+e*.028-Vector((0, 0, .03))), (.055, .055, .050), '#EFE8D8', 2, .05, 9, 6)
                elif k == 'o': turn(mb, [(0, -.006, .9), (.046, -.006, .9), (.048, 0, 1), (.046, .006, 1), (0, .006, 1)], '#D98A2E', tuple(p), PLASTER, 14)
                else: c = R.choice(('#B8301F', '#A82A1E', '#C94028') if k == 'r' else ('#D9A23A', '#C98A2E')); tube(mb, [p+e*.008, p+e*.050-Vector((0, 0, .020)), p+e*.066-Vector((0, 0, .075))], .016, .004, c, 7, PLASTER, 3)
    return mb
def p_prize_board(R, w=1.12, h=.74):
    """Tabellone delle coccarde vinte dalla sala, un anno per chiodo. L'ultimo chiodo aspetta."""
    mb = MB(); box(mb, R, (0, -.02, 0), (w, .032, h), '#2F6652', 0, bev=.008); [box(mb, R, (0, -.030, s_*h/2), (w+.07, .055, .05), '#C99A56', 0, bev=.012) for s_ in (-1, 1)]; [box(mb, R, (s_*w/2, -.030, 0), (.05, .055, h), '#C99A56', 2, bev=.012) for s_ in (-1, 1)]; C_ = ('#B8432F', '#3F6E9A', '#D9A23A', '#B8432F', '#E9DFC2', '#3F6E9A', '#B8432F')
    for i in range(8):
        x, z = -w/2+.16+(w-.32)*(i % 4)/3, .19-.33*(i//4); box(mb, R, (x, -.039, z-.205), (.11, .004, .028), '#E9DFC2', 0, bev=.001); [box(mb, R, (x-.030+.020*q, -.0418, z-.205), (.005, .001, .016), '#4A3A2E', 2, bev=.0002) for q in range(1+i % 4)]
        rosette(mb, R, x, -.050, z, C_[i], 1.05) if i < 7 else rod(mb, (x, -.036, z), (x, -.075, z+.006), .007, IRONC)
    with put(mb, 0, -.040, 0): cuke(mb, R, 0, 0, h/2+.030, 0, .30, .040, '#5E8A3E')
    return mb
def p_duckboards(R, w=1.35, d=.55):
    """Pedana di listelli dipinti davanti ai tini, coi piedi asciutti sopra e la salamoia sotto."""
    mb = MB(); puddle(mb, R, .12, -.10, w*.62, d*.92); [box(mb, R, (0, s_*d*.32, .030), (w, .055, .040), '#5E4E3E', 0, bev=.006) for s_ in (-1, 1)]; n = round(w/.105)
    [box(mb, R, (-w/2+w*(i+.5)/n, R.uniform(-.008, .008), .060), (w/n-.024, d*R.uniform(.97, 1.02), .022), R.choice(('#5E98A0', '#4E8890', '#6EA4A8', '#A89878')), 1, bev=.006) for i in range(n)]; return mb
@enrich('marsh_pickle_hall')
def _(rm, R, F):
    relight(rm, .95); rm.put(p_tasting_table(R), -.32, -.36, 6); on_wall(rm, F, 'WallBack', p_crock_ledge(R), 5.32, 1.55, out=.05, solid=False); on_wall(rm, F, 'WallLeft', p_prize_board(R), 2.42, 1.90, out=.05, solid=False)
    rm.put(p_pepper_ropes(R), -1.90, -.25, 90, 2.96, 'Ceiling', False); rm.put(p_duckboards(R), .45, .68, -4, .004, solid=False)
# ---------- casa dei retai
def p_mend_frame(R, w=1.55, H=1.60):
    """Telaio da rammendo: la rete vecchia color canapa, il rattoppo nuovo in filo rosso e verde, la navetta ferma a meta' maglia."""
    mb = MB(); c = '#8A6240'
    for sx in (-1, 1): box(mb, R, (sx*w/2, 0, H/2), (.065, .065, H), c, 2, bev=.014); seg(mb, R, (sx*w/2, -.26, .035), (sx*w/2, .26, .035), (.070, .065), c, .012); [seg(mb, R, (sx*w/2, s_*.22, .06), (sx*w/2, s_*.02, .36), (.040, .040), '#A07850', .008) for s_ in (-1, 1)]; soft(mb, (sx*w/2, 0, H-.01), (.085, .085, .085), '#4F9486', 2.2, 0, 14, 9)
    [rod(mb, (-w/2-.09, 0, z), (w/2+.09, 0, z), .024, '#B08A5A', reg=W_PAINT[1]) for z in (H-.12, .24)]; Z1, Z0 = H-.14, .30; n, k = 13, 11
    f = lambda u, v: Vector(((w-.09)*(u-.5)*(1-.04*math.sin(math.pi*v)), .025*math.sin(u*7+v*4)*math.sin(math.pi*v), lerp(Z1, Z0, v)-.02*math.sin(math.pi*u)*v))
    def col(i, j): u, v = i/n, j/k; q = (u-.62)**2/.055+(v-.56)**2/.075; return None if q < .13 else ('#B8432F' if q < .62 else '#2F7E78' if q < 1.0 else '#C9B07E')
    for i in range(n):
        for s_ in (0, 1):
            run, last = [], None
            for j in range(k+1):
                p = f(min(1, (i+((j+s_+i) % 2))/n), j/k); g = col(i, j)
                if run and g != last: (tube(mb, run+([p] if g else []), .0062, col=last, n=4, reg=PLASTER, k=1, caps=False) if last and len(run) > 0 and (g or len(run) > 1) else None); run = []
                run.append(p); last = g
            if last and len(run) > 1: tube(mb, run, .0062, col=last, n=4, reg=PLASTER, k=1, caps=False)
    [lash(mb, tuple(f(i/9, v)+Vector((0, 0, .02 if v == 0 else -.05))), .027, (1, 0, 0), 2, .006) for i in range(10) for v in (0, 1)]; [cork(mb, R, f((i+.5)/7, 1)+Vector((0, -.035, -.01)), ('#B8432F', '#E9DFC2', '#D9A23A', '#2F7E78')[i % 4], 1.25, (1, 0, 0)) for i in range(7)]
    p = f(.62, .56); tube(mb, [p+Vector((-.05, -.01, .06)), p+Vector((0, -.05, -.05)), p+Vector((.04, -.055, -.20))], .004, col='#B8432F', n=5, reg=PLASTER); seg(mb, R, tuple(p+Vector((.04, -.055, -.19))), tuple(p+Vector((.055, -.055, -.38))), (.034, .012), '#E2BC84', .005); [ring_rod(mb, tuple(p+Vector((.046, -.055, -.25-.02*i))), .019, .004, '#B8432F', 10) for i in range(4)]
    for i, (x, q) in enumerate(((-.55, '#B8432F'), (-.38, '#2F7E78'), (-.21, '#D9A23A'))): turn(mb, [(.040, 0, .9), (.040, .012, 1), (.026, .016, 1), (.036, .05, 1), (.026, .086, 1), (.040, .090, 1), (.040, .102, 1), (0, .102, 1)], q, (x, 0, H-.098), PLASTER, 16)
    return mb
def p_twine_basket(R):
    """Cesta coi gomitoli del rammendo e le forbici infilate."""
    mb = MB(); reed_basket(mb, R, 'bowl', 0, 0, 0, 1.5)
    for x, y, z, r, c in ((-.09, .03, .07, .17, '#B8432F'), (.09, .05, .07, .16, '#2F7E78'), (0, -.10, .07, .16, '#C9B07E'), (.01, .02, .19, .14, '#D9A23A')): soft(mb, (x, y, z), (r, r, r), c, 2, .02, 14, 10); [tube(mb, [(x+r*.51*math.cos(t)*math.cos(a), y+r*.51*math.cos(t)*math.sin(a), z+r/2+r*.51*math.sin(t)) for t in (6.2832*q/12 for q in range(13))], .0045, col=tuple_hex(c, .8), n=4, reg=PLASTER, k=1) for a in (.2, .9, 1.7, 2.5)]
    return mb
def p_net_festoon(R, L=2.3, cols=('#B8432F', '#E9DFC2', '#D9A23A', '#2F7E78')):
    """Festone di rete coi sugheri dipinti, teso tra due travi. Origine alla trave."""
    mb = MB(); net_swag(mb, R, (-L/2, 0, .02), (L/2, 0, .02), .30, .34, 7, cols=cols); [lash(mb, (s_*L/2, 0, .01), .030, (0, 0, 1), 4, .009) for s_ in (-1, 1)]; return mb
@enrich('marsh_net_home')
def _(rm, R, F):
    relight(rm, 1.12); rm.put(p_wavy_rug(R, 1.12, .88), 1.36, -.40, 8, -.004, solid=False); rm.put(p_mend_frame(R), -1.15, -.42, 5); rm.put(p_woven_stool(R), -1.18, -.86, 10); rm.put(p_twine_basket(R), -1.66, -.84, 0); rm.put(p_toy_boat_big(R), -.66, -1.02, -35, .010, solid=False, sc=.62)
    [rm.put(p_net_festoon(R, L_), x, y, 0, 2.22+2.13*(1-abs(y)/2.2)-.02, 'Ceiling', False) for x, y, L_ in ((-1.2, -1.05, 2.2), (1.35, .85, 2.0))]; rm.light('omni', (-1.0, -1.1, 1.9), '#FFDDB0', 1.6, 4.)
