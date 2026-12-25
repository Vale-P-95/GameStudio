# Quinta revisione delle stanze, gruppo G (eseguito da hollow_plains_interiors.py): Eight Vales, la bottega che LAVORA il te', la casa che lo SERVE, la casa sul pendio e quella della tessitura.
# Le quattro stanze sono riscritte qui per intero: la bottega e la casa del te' non hanno piu' un solo mobile in comune.
g45_CANE, g45_LACQ, g45_GOLD, g45_HUSK = '#C2A24E', '#9E3426', '#D9B45A', '#C9AE74'
g45_FRESH, g45_WILT, g45_DRY = ('#6E9A3A', '#86B04A', '#557F2E', '#9CBC5C'), ('#4E6E30', '#5E7E38', '#6E8A44'), ('#3A4A2C', '#4A5230', '#5E5A34', '#33402A')
THEMES.update(g45_shop=(('bowl',), ('leaves',)), g45_tea=(('rag',), ('leaves',)), g45_slope=(('rag', 'bowl'), ('straw', 'leaves')), g45_weave=(('h46_nulla',), ('leaves',)))
# ---------- attrezzi comuni
def g45_hearth_drum(mb, R, rr, h, col, m0, zm, trim, k=18, w=.26):
    """Fornello tondo di terra, bocca ad arco verso -Y col fuoco dentro; rr(z) = raggio, m0 = mezzo angolo della bocca, zm = altezza dell'arco, w = mezza larghezza del vano."""
    P = lambda a, z, q=0.: Vector(((rr(z)-q)*math.sin(a), -(rr(z)-q)*math.cos(a), z)); z0 = lambda a: zm*math.sqrt(max(0, 1-(a/m0)**2)) if abs(a) < m0 else 0.; A = lambda u: lerp(-3.1416, 3.1416, u); y0 = -rr(.2)+.02
    with tint(mb, col): sheet(mb, lambda u, v: P(A(u), lerp(z0(A(u)), h, v)), 60, 7, PLASTER, lambda u, v: .70+.30*v+.10*n3((A(u)*2, v*3, h), 1.4), lambda u, v: (tri_wave(u*3), .1+.7*v))
    with tint(mb, '#4A342C'): sheet(mb, lambda u, v: P(lerp(-m0, m0, u), z0(lerp(-m0, m0, u)), .15*v), 16, 1, PLASTER, .6, flip=True)
    with tint(mb, '#33241E'): quad(mb, [(-w-.10, .02, 0), (w+.10, .02, 0), (w+.10, .02, h*.8), (-w-.10, .02, h*.8)], PLASTER, .5); quad(mb, [(-w, y0+.04, 0), (-w, .02, 0), (-w, .02, h*.8), (-w, y0+.04, h*.8)], PLASTER, .5); quad(mb, [(w, .02, 0), (w, y0+.04, 0), (w, y0+.04, h*.8), (w, .02, h*.8)], PLASTER, .5); quad(mb, [(-w, y0, .010), (w, y0, .010), (w, .02, .010), (-w, .02, .010)], PLASTER, .7)
    for j in range(9): a0, a1 = (lerp(-m0*.98, m0*.98, (j+q)/9) for q in (.06, .94)); seg(mb, R, P(a0, z0(a0), -.012), P(a1, z0(a1), -.012), (.085, .070), R.choice(trim), .014)
    with put(mb, 0, y0*.52, .020): embers(mb, R, w*1.7, .28, k, .060, .8)
    with put(mb, 0, y0*.50, .070): flame(mb, R, .25, .14, 4)
def g45_clay(mb, x0, x1, y0, y1, z0, z1, col, e=9, reg=None):
    """Blocco intonacato o di sasso dagli spigoli consumati, senza venature di legno."""
    soft(mb, ((x0+x1)/2, (y0+y1)/2, z0), (x1-x0, y1-y0, z1-z0), col, e, .012, 28, 14, reg=reg, dark=.80)
def g45_cane(mb, p, q, r=.022, col=g45_CANE):
    """Canna di bambu' coi nodi."""
    p, q = Vector(p), Vector(q); v = q-p; L = v.length; n = max(1, round(L/.30)); P = [(0, 0, .7), (r*.98, 0, .8)]
    for i in range(n): z0, z1 = L*i/n, L*(i+1)/n; P += [(r*.95, z0+.03, 1), (r*.97, z1-.018, .95)]+([(r*1.17, z1, .72)] if i < n-1 else [(r*.95, L, .9), (0, L, .8)])
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(p) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4(); turn(mb, P, col, reg=PLASTER, n=8); mb.M = o
def g45_leaves(mb, R, f, k, cols, s=(.045, .075), up=.012):
    """k foglie sparse sulla superficie f(u, v): qualcuna alza la punta."""
    for _ in range(k): p = Vector(f(R.random(), R.random())); a = R.uniform(0, 6.28); l = R.uniform(*s); leaf_to(mb, R, p+Vector((0, 0, .003)), p+Vector((l*math.cos(a), l*math.sin(a), R.uniform(.004, .004+up*2))), cols)
def g45_disc(x, y, z, r, h=0.): return lambda u, v: (x+r*math.sqrt(u)*math.cos(6.2832*v), y+r*math.sqrt(u)*math.sin(6.2832*v), z+h*(1-u))
def g45_tray(mb, R, x, y, z, r=.42, cols=g45_FRESH, k=70, c=None, under_=False):
    """Graticcio tondo leggero colmo di foglie."""
    c = c or R.choice(('#D2AA66', '#C49A54')); turn(mb, [(0, .004, 1.1), (r*.92, .004, 1.1), (r, .046, 1), (r*.98, .054, 1.05), (r*.93, .018, .7), (0, .014, .8)], c, (x, y, z), PLASTER, 26); ring_rod(mb, (x, y, z+.050), r*.995, .008, '#9A7234', 22)
    if under_:
        with put(mb, x, y, z): [seg(mb, R, *(((t, -u, -.002), (t, u, -.002)) if q else ((-u, t, -.007), (u, t, -.007))), (.034, .005), ('#FFE09A', '#E9B750')[q], .001) for t, u in ((r*(-.84+.21*i), r*math.sqrt(1-(-.84+.21*i)**2)*.95) for i in range(9)) for q in (0, 1)]; [leaf_to(mb, R, Vector((r*.97*math.cos(t), r*.97*math.sin(t), .054)), Vector((r*1.12*math.cos(t+.05), r*1.12*math.sin(t+.05), R.uniform(-.02, .05))), cols) for t in (R.uniform(0, 6.28) for _ in range(34))]
    if cols: turn(mb, [(r*.90, .018, .8), (r*.66, .040, 1), (r*.30, .052, 1.05), (0, .054, 1)], cols[0], (x, y, z), PLASTER, 20, wob=.05); g45_leaves(mb, R, g45_disc(x, y, z+.024, r*.86, .034), k, cols)
def g45_mound(mb, R, x, y, z, w, d, h, cols, k, s=(.045, .075)):
    """Mucchio di foglie: anima morbida e foglie vere sopra."""
    soft(mb, (x, y, z-h*.5), (w, d, h*1.5), tuple_hex(cols[0], .72), 2.2, .10, 18, 8); [leaf_to(mb, R, p, p+Vector((l*math.cos(a), l*math.sin(a), R.uniform(0, .022))), cols) for p, a, l in ((Vector((x+w*.5*q*math.cos(t), y+d*.5*q*math.sin(t), z+h*math.sqrt(max(0, 1-q*q*.96))+.002)), R.uniform(0, 6.28), R.uniform(*s)) for q, t in ((R.random()**.5, R.uniform(0, 6.28)) for _ in range(k)))]
def g45_cake(mb, x, y, z, r=.10, col='#4A4A2C'): turn(mb, [(0, 0, .6), (r*.82, 0, .7), (r, .012, .95), (r*.97, .028, 1), (r*.55, .040, 1), (r*.18, .036, .9), (0, .026, .7)], col, (x, y, z), PLASTER, 20)
def g45_tong(mb, R, x, y, z, r=.092, h=.215, band='#A8342E'):
    """Sette forme di te' in pila, fasciate nella guaina di bambu' e legate: come partono con le carovane."""
    c = R.choice((g45_HUSK, '#BFA064', '#D2BA84')); turn(mb, [(0, 0, .6), (r*.88, 0, .7), (r, .022, .95), (r*.98, h*.5, 1), (r, h-.022, 1), (r*.80, h, 1.05), (r*.20, h+.014, .9), (0, h+.012, .8)], c, (x, y, z), PLASTER, 14, wob=.05); turn(mb, [(r*.98, h*.36, .8), (r*1.03, h*.38, 1), (r*1.03, h*.62, 1), (r*.98, h*.64, .8)], band, (x, y, z), PLASTER, 14)
    [turn(mb, [(r*.98, h*q-.006, .7), (r*1.06, h*q, 1), (r*.98, h*q+.006, .7)], '#8A6A3A', (x, y, z), PLASTER, 12) for q in (.20, .82)]
def g45_brick(mb, R, x, y, z, a=0, c='#E2D2A4', b='#A8342E'):
    """Mattonella di te' incartata, legata a croce."""
    with put(mb, x, y, z, a): box(mb, R, (0, 0, .024), (.21, .135, .048), c, 0, bev=.007); box(mb, R, (0, 0, .024), (.030, .139, .052), b, 1, bev=.002); box(mb, R, (0, 0, .024), (.214, .008, .0505), '#8A6A3A', 0, bev=.001)
def g45_backbasket(mb, R, x=0, y=0, r=.25, h=.56, cols=g45_FRESH, k=120, a=0):
    """Gerla da raccolta con le cinghie rosse, colma di germogli."""
    with put(mb, x, y, 0, a):
        wick(mb, [(0, .012, .5), (r*.62, .004, .7), (r*.80, h*.35, 1), (r, h*.80, 1), (r*1.05, h, 1), (r*.98, h*.99, .8), (r*.90, h*.84, .5)], '#B98A4A', n=22); ring_rod(mb, (0, 0, h), r*1.03, .013, '#8E6430', 22); [ring_rod(mb, (0, 0, h*q), r*s, .008, '#8E6430', 20) for q, s in ((.35, .82), (.72, .97))]
        g45_mound(mb, R, 0, 0, h*.86, r*1.86, r*1.86, .13, cols, k); [tube(mb, [(s_*.09, r*.98, h*.92), (s_*.12, r*1.22, h*.70), (s_*.10, r*1.10, h*.34), (s_*.08, r*.80, h*.30)], .013, col=g45_LACQ, n=6, reg=PLASTER, k=3) for s_ in (-1, 1)]
# ---------- bottega: dalla foglia alla mattonella
def p_g45_firing_stove(R, H=2.95):
    """Il fornello della tostatura: tre bocche tonde di terra rossa, tre conche inclinate verso chi lavora, una canna sola. Da sinistra a destra la foglia passa da verde a scura."""
    mb = MB(); C_, G_ = '#B8643E', '#3E7460'; g45_clay(mb, -1.47, 1.47, -.45, -.01, -.03, .79, '#A85C3A', 14); n = 9; [box(mb, R, (-1.48+2.96*(i+.5)/n, -.235, .80), (2.96/n-.008, .49, .05), R.choice((G_, '#4E8670', '#356652')), 0, bev=.008) for i in range(n)]
    for i, x in enumerate((-.97, 0, .97)):
        with put(mb, x, -.62, 0):
            g45_hearth_drum(mb, R, lambda z: .435+.050*math.sin(math.pi*min(1, z/.74)), .74, C_, .56, .40, (G_, '#4E8670', '#5E947C'), 18, .26)
            log(mb, R, (.10-.12*i, -.66, .040), (-.02, -.26, .10), .034, .026, wob=.1, seg=1); turn(mb, [(.34, .72, .5), (.49, .725, .8), (.512, .755, 1), (.50, .800, 1.06), (.42, .806, .9), (.36, .79, .5)], G_, n=36)
            with put(mb, 0, -.02, .845, 0, 17):
                turn(mb, [(0, -.15, .5), (.20, -.125, .7), (.355, -.03, .9), (.430, .035, 1.1), (.420, .046, 1.05), (.340, -.018, .6), (.19, -.105, .5), (0, -.128, .45)], '#4A4644', n=32, sm=1); [tube(mb, [(sx*.42, -.07, .035), (sx*.485, -.05, .065), (sx*.485, .05, .065), (sx*.42, .07, .035)], .012, col='#5E5854', n=7, reg=PLASTER) for sx in (-1, 1)]
                c = (g45_FRESH, g45_WILT, g45_DRY)[i]; g45_mound(mb, R, 0, -.05+.02*i, -.075, .60-.05*i, .54-.05*i, .075, c, (120, 120, 130)[i], ((.05, .085), (.035, .06), (.022, .042))[i]); g45_leaves(mb, R, lambda u, v: (.36*math.cos(4+1.6*u)*(.86+.1*v), .36*math.sin(4+1.6*u)*(.86+.1*v), .012), 14, c)
    b = Vector((0, -.20, .82)); w0, w1, d0, d1, z1 = .70, .30, .20, .17, 1.52; V = [(sx*w, -.20+sy*d, z) for z, w, d in ((.82, w0, d0), (z1, w1, d1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    with tint(mb, '#B87048'): mb.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], [uv(PLASTER, .3+.35*v[0], .1+.4*v[2]) for v in V], [.82]*4+[1.]*4, smooth=False)
    g45_clay(mb, -w1, w1, -.20-d1, -.20+d1, z1-.04, H+.06, '#B87048', 16); [box(mb, R, (0, -.20, z), (w1*2+.07, d1*2+.06, .06), G_, 0, bev=.014) for z in (z1+.02, 2.30)]
    rod(mb, (.32, -.24, 1.70), (1.30, -.24, 1.70), .014, IRONC); rod(mb, (1.30, -.24, 1.70), (1.30, 0, 1.70), .012, IRONC)
    for x, L, c in ((.50, .40, g45_CANE), (.74, .46, '#A8804E'), (1.0, .36, g45_CANE)):                                                     # scopini di canna per girare le foglie
        tube(mb, [(x, -.24, 1.685), (x+.012, -.262, 1.71), (x, -.268, 1.66)], .004, col=ROPE, n=5, reg=PLASTER, k=2); rod(mb, (x, -.266, 1.665), (x, -.270, 1.665-L*.5), .011, '#8A5A34', n=8); lash(mb, (x, -.270, 1.665-L*.5), .016, (0, 0, 1), 3, .005); [rod(mb, (x+.010*math.cos(a), -.27+.010*math.sin(a), 1.67-L*.5), (x+.052*math.cos(a), -.27+.030*math.sin(a), 1.665-L), .0045, c, .003, 4) for a in (.571*q for q in range(11))]
    crock(mb, R, -1.28, -.20, .83, 1.2, '#4E6E66'); crock(mb, R, -1.02, -.16, .83, .95, '#C98A3E'); [g45_tray(mb, R, 1.18, -.23, .83+.040*q, .215, None, 0) for q in range(4)]
    prop(mb, 'tool', 'g45_whisk', lambda m, Q: (rod(m, (-.17, 0, .022), (.02, 0, .022), .013, '#8A5A34', n=8), [rod(m, (.0, .006*q, .022+.005*(q % 2)), (.17, .017*q, .012+.012*(q % 2)), .0045, g45_CANE, .003, 4) for q in range(-4, 5)], lash(m, (.01, 0, .022), .017, (1, 0, 0), 3, .005)), -.50, -.30, .83, 24); return mb
def p_g45_press(R, H=2.78):
    """La pressa a leva: un tronco fa da braccio, un masso di fiume da peso; il torchietto stringe il te' ammorbidito dal vapore in forme e mattonelle. La fune rialza il masso."""
    mb = MB(); W, y = '#8A4A30', -.46
    g45_clay(mb, -.80, .08, y-.38, y+.37, -.03, .455, '#A8A2A8', 9, S_PAINT[1]); box(mb, R, (-.36, y, .475), (.74, .60, .07), '#94663E', 0, bev=.014)
    for s_ in (-1, 1): box(mb, R, (-1.18, y+s_*.20, .78), (.17, .13, 1.56), W, 2, bev=.022); box(mb, R, (-1.18, y+s_*.20, .06), (.62, .15, .12), '#6E3A26', 0, bev=.02); [seg(mb, R, (-1.18+q*.26, y+s_*.20, .10), (-1.18+q*.05, y+s_*.20, .56), (.08, .08), W, .014) for q in (-1, 1)]
    box(mb, R, (-1.18, y, 1.58), (.26, .74, .12), W, 1, bev=.024); [soft(mb, (-1.18, y+s_*.39, 1.535), (.12, .07, .10), g45_GOLD, 2.4, 0, 10, 7, reg=PLASTER) for s_ in (-1, 1)]; rod(mb, (-1.18, y-.32, 1.10), (-1.18, y+.32, 1.10), .032, IRONC, n=12)
    a, b = Vector((-1.42, y, 1.095)), Vector((1.42, y, 1.215)); at = lambda x: a.lerp(b, (x-a.x)/(b.x-a.x)); pole(mb, R, a, b, .118, '#9A5A38', .16, .088)
    for x in (-.90, .52, 1.36): lash(mb, tuple(at(x)), .112, tuple(b-a), 5, .013)
    turn(mb, [(0, .51, .6), (.205, .51, .7), (.215, .53, 1), (.205, .76, 1), (.195, .775, 1.05), (.165, .765, .6), (.160, .70, .4), (0, .70, .4)], '#A8743E', (-.36, y, 0), W_PAINT[1], 28); [turn(mb, [(.208, z, .7), (.222, z+.006, 1), (.222, z+.030, 1), (.208, z+.036, .7)], IRONC, (-.36, y, 0), PLASTER, 28) for z in (.555, .690)]
    [soft(mb, (-.36+.175*math.cos(t), y+.175*math.sin(t), .745), (.11, .075, .055), '#EADDBE', 2.4, .12, 9, 6) for t in (.3, 1.4, 2.7, 4.0, 5.2)]; turn(mb, [(.145, .73, .7), (.150, .82, 1), (.110, .835, 1), (.095, .97, .9), (.12, 1.01, 1), (.12, 1.045, .8)], '#7A4A2C', (-.36, y, 0), W_PAINT[1], 20)
    c = Vector((1.10, y, .30)); tint_ = tint(mb, '#9E98A2'); tint_.__enter__(); boulder(mb, R, tuple(c), (.60, .54, .50), .13); tint_.__exit__(None, None, None); moss_bits(mb, R, [(1.02, y-.20, .60), (1.24, y-.16, .56)], .8)
    [ring_rod(mb, (1.10, y, z), r, .014, ROPE, 20) for z, r in ((.44, .285), (.62, .262))]
    for t in (.6, 2.17, 3.74, 5.31): tube(mb, [(1.10+.10*math.cos(t), y+.09*math.sin(t), .285), (1.10+.292*math.cos(t), y+.262*math.sin(t), .46), (1.10+.262*math.cos(t), y+.235*math.sin(t), .66), (1.10+.06*math.cos(t), y+.06*math.sin(t), .90), (1.10, y, 1.06)], .013, col=ROPE, n=6, reg=PLASTER, k=4)
    lash(mb, tuple(at(1.10)), .108, tuple(b-a), 6, .017); px, pz = .28, H-.20; box(mb, R, (px, y, H-.03), (.30, .12, .07), W, 0, bev=.012); [box(mb, R, (px, y+s_*.045, pz+.03), (.075, .020, .26), IRONC, 2, bev=.004) for s_ in (-1, 1)]; turn_y_at(mb, (px, y, pz), .090, .052, '#94663E')                       # carrucola alla trave
    rod(mb, (px+.086, y, pz), tuple(at(.60)+Vector((0, 0, .09))), .011, ROPE, n=6); lash(mb, tuple(at(.60)), .108, tuple(b-a), 3, .015); rod(mb, (px-.086, y, pz), (-1.05, y-.20, 1.36), .011, ROPE, n=6); rod(mb, (-1.10, y-.20, 1.34), (-1.10, y-.40, 1.34), .018, IRONC); [ring_rod(mb, (-1.10, y-.30, 1.27-.012*q), .085+.010*(q % 2), .010, ROPE, 14, 'y') for q in range(4)]
    box(mb, R, (.40, y+.02, .30), (.52, .50, .045), '#94663E', 0, bev=.010); [box(mb, R, (.40+sx*.21, y+.02+sy*.19, .14), (.05, .05, .28), '#7A4A2C', 2, bev=.008) for sx in (-1, 1) for sy in (-1, 1)]                     # le forme appena tolte
    for k_, (x, yy) in enumerate(((.27, -.10), (.52, -.08), (.29, .13), (.54, .14))): [g45_cake(mb, x+R.uniform(-.006, .006), y+yy, .323+.041*j, .098, R.choice(('#4E5A30', '#5A5A34', '#465230'))) for j in range((3, 1, 4, 2)[k_])]
    prop(mb, 'keepsake', 'g45_mould', g45_mould, -.12, y-.24, .511, 18); prop(mb, 'folded', 'g45_cloth', lambda m, Q: folded(m, Q, 0, 0, 0, .22, .17, 2, ('#EADDBE', '#E2D2A8')), -.62, y-.20, .511, 8); return mb
def g45_mould(m, Q):
    """Lo stampo di pero intagliato: terrazze, sole e onda, e il bordo consumato da una vita di mani."""
    turn(m, [(0, 0, .6), (.092, 0, .7), (.105, .012, 1), (.105, .050, 1), (.098, .058, 1.05), (.086, .056, .9), (.080, .040, .55), (0, .040, .62)], '#8A5230', reg=W_PAINT[1], n=30); L = '#C08A52'
    [tube(m, [(-.072+.006*j, -.040+.020*j, .042), (-.020, -.050+.022*j, .043), (.024, -.036+.022*j, .043), (.070-.006*j, -.046+.020*j, .042)], .0048, col=L, n=5, reg=PLASTER, k=3) for j in range(4)]; soft(m, (.026, .050, .038), (.034, .034, .012), L, 2, 0, 14, 6); [tube(m, [(.026+.021*math.cos(a), .050+.021*math.sin(a), .043), (.026+.030*math.cos(a), .050+.030*math.sin(a), .043)], .003, .001, L, 4, PLASTER, 1) for a in (.785*q for q in range(8))]
    box(m, Q, (-.150, 0, .028), (.10, .034, .030), '#8A5230', 0, bev=.010); tube(m, [(-.19, 0, .03), (-.225, .018, .012), (-.235, -.018, .006), (-.19, -.004, .016)], .004, col=g45_LACQ, n=5, reg=PLASTER, k=3)
def g45_first_leaf(m, Q):
    """Il primo rametto del giardino, pressato sotto la cornice: sette foglie, due boccioli e un fiore ormai avorio."""
    w, h = .34, .44; box(m, Q, (0, -.008, h/2), (w, .012, h), '#EFE3C4', 2, bev=.001); [box(m, Q, (s_*w/2, -.014, h/2), (.034, .030, h+.034), '#7A3E2A', 2, bev=.006) for s_ in (-1, 1)]; [box(m, Q, (0, -.014, z), (w+.05, .032, .034), '#7A3E2A', 0, bev=.006) for z in (0, h)]
    P = [(-.05, -.020, .06), (-.02, -.021, .17), (.03, -.021, .27), (.04, -.020, .36)]; tube(m, P, .0045, .002, '#7A6240', 5, PLASTER, 4)
    for (x, z), a, l in (((-.045, .09), 200, .085), ((-.035, .14), -20, .095), ((-.01, .19), 160, .090), ((.01, .23), 10, .085), ((.03, .28), 140, .075), ((.038, .32), 40, .070), ((.04, .36), 95, .055)):
        d = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); t = Vector((-d.z, 0, d.x)); p = Vector((x, -.018, z)); E_ = [p]+[p+d*l*q+t*l*.24*s for q, s in ((.25, .75), (.55, 1), (.85, .5))]+[p+d*l]+[p+d*l*q-t*l*.24*s for q, s in ((.85, .5), (.55, 1), (.25, .75))]; evh_shape(m, [(v.x, v.z) for v in E_], -.0185, Q.choice(('#7E8A4E', '#6E7A40', '#8E9658'))); tube(m, [p+Vector((0, -.002, 0)), p+d*l*.9+Vector((0, -.002, 0))], .0016, .0008, '#A8A870', 4, PLASTER, 1)
    [soft(m, (.075+.020*math.cos(a), -.018, .185+.020*math.sin(a)), (.032, .006, .032), '#F2EAD2', 2, 0, 9, 5) for a in (.3, 1.56, 2.8, 4.07, 5.33)]; soft(m, (.075, -.022, .194), (.016, .008, .016), '#D9A84A', 2, 0, 8, 5); tube(m, [(.0, -.019, .20), (.04, -.019, .19), (.070, -.019, .20)], .0025, col='#7A6240', n=4, reg=PLASTER, k=2); tube(m, [(-.10, -.012, h+.012), (0, -.004, h+.085), (.10, -.012, h+.012)], .003, col=g45_LACQ, n=5, reg=PLASTER, k=1)
def p_g45_cake_rack(R, w=2.10, H=2.14):
    """La parete del te' pronto: pile fasciate con la tinta della loro valle, mattonelle incartate, forme in mostra di taglio."""
    mb = MB(); c = '#3E5E4A'; d = .36; B_ = ('#A8342E', '#3E7A4E', '#D9A03A', '#4E6A8E', '#8A4A6E', '#E6D9B8'); Z = (.14, .50, .86, 1.28, 1.64)
    [box(mb, R, (-w/2+w*i/2, -d/2, H/2), (.055, d, H), c, 2, bev=.010) for i in range(3)]; [box(mb, R, (0, -d/2, z-.02), (w, d, .038), '#4E705A', 0, bev=.008) for z in Z]; box(mb, R, (0, -d/2-.01, H), (w+.16, d+.08, .06), c, 0, bev=.016); [curve_seg(mb, R, (s_*(w/2+.08), -d/2-.01, H+.01), (s_*(w/2+.17), -d/2-.01, H+.02), (s_*(w/2+.20), -d/2-.01, H+.10), (d+.05, .045), c, 3) for s_ in (-1, 1)]
    for q in range(2):
        x0 = -w/2+.06+q*w/2; W_ = w/2-.12; X_ = lambda n: [x0+W_*(i+.5)/n for i in range(n)]
        for r_, z in enumerate(Z):
            k = (r_*2+q*3) % 5
            if r_ == 2:
                for i, x in enumerate(X_(3)):                                                          # in mostra, di taglio, sul loro piedino
                    with put(mb, x, -.13, z+.018, 0, 74): g45_cake(mb, 0, .112, 0, .118, ('#4E5A30', '#5E4A2E', '#3E4A2C')[(i+q) % 3]); turn(mb, [(0, .036, 1), (.030, .038, 1), (.032, .030, .8)], B_[(i+q*3) % 6], (0, .112, .004), PLASTER, 14)
                    [box(mb, R, (x+s_*.06, -.17, z+.018), (.022, .16, .034), '#8A5A34', 1, bev=.004) for s_ in (-1, 1)]
            elif k in (0, 3): n = 5; [g45_brick(mb, R, x, -d/2+R.uniform(-.02, .02), z+.050*j, 90+R.uniform(-4, 4), R.choice(('#E2D2A4', '#D9C48E', '#EADDBE')), B_[(i+r_) % 6]) for i, x in enumerate(X_(n)) for j in range(3+(i*7+r_) % 3)]
            else: [g45_tong(mb, R, x, -d*.5+R.uniform(-.015, .015), z, .090, .225, B_[(r_*2+q+(i//2)) % 6]) for i, x in enumerate(X_(5)) if not (r_ == 3 and i == 3)]
    return mb
def g45_liquors(m, Q):
    """La scala dei liquori: sette tazzine bianche sul legno, dal verde paglia al rosso bruno, una per ogni giorno di riposo della foglia."""
    box(m, Q, (0, 0, .012), (.60, .115, .024), '#5E3A24', 0, bev=.006)
    for i, c in enumerate(('#C9D27A', '#D9C85A', '#E2B044', '#D98E34', '#C06A28', '#9A4420', '#6E2A1A')): turn(m, [(0, 0, .7), (.018, 0, .8), (.034, .030, 1), (.036, .036, 1.05), (.032, .034, .9), (.028, .024, .7)], '#F2ECDC', (-.24+.08*i, 0, .024), PLASTER, 14); turn(m, [(.030, .027, .95), (0, .0275, 1.05)], c, (-.24+.08*i, 0, .024), PLASTER, 14)
def p_g45_sale_desk(R, L=1.65, d=.56, h=.92):
    """Banco di vendita rivestito di canne spaccate: la bilancia d'ottone con la forma su un piatto e i pesi a zucca sull'altro, la scala dei liquori da assaggiare."""
    mb = MB(); box(mb, R, (0, 0, h/2-.03), (L-.10, d-.10, h-.08), '#4E3A2A', 0, bev=.01); box(mb, R, (0, 0, h-.03), (L+.10, d+.08, .06), '#6E3E28', 0, bev=.020); box(mb, R, (0, 0, .05), (L, d, .10), '#4A2C1E', 0, bev=.014)
    k = 26; [rod(mb, (-L/2+.03+(L-.06)*i/(k-1), s_*(d/2-.045), .10), (-L/2+.03+(L-.06)*i/(k-1), s_*(d/2-.045), h-.06), .031, R.choice((g45_CANE, '#B4953F', '#CFB25E')), n=8) for i in range(k) for s_ in (-1, 1)]; [rod(mb, (s_*(L/2-.045), y, .10), (s_*(L/2-.045), y, h-.06), .031, g45_CANE, n=8) for y in (-.16, -.08, 0, .08, .16) for s_ in (-1, 1)]
    for z in (.30, .66): [box(mb, R, (0, s_*(d/2-.010), z), (L, .018, .030), '#7E5A2A', 0, bev=.004) for s_ in (-1, 1)]
    x = -.42; turn(mb, [(0, 0, .7), (.115, 0, .7), (.120, .015, 1), (.050, .035, .9), (.020, .06, 1), (.016, .40, 1), (.030, .43, 1), (.012, .47, 1), (0, .50, 1)], BRASS, (x, .04, h), PLASTER, 20, sm=1); tube(mb, [(x-.27, .04, h+.395), (x-.10, .04, h+.425), (x+.10, .04, h+.425), (x+.27, .04, h+.430)], .010, col=BRASS, n=8, reg=PLASTER)
    for s_, dz in ((-1, .395), (1, .430)):
        z = h+dz-.31; turn(mb, [(0, 0, .7), (.06, .004, .9), (.098, .022, 1), (.100, .028, 1.1), (.060, .012, .8), (0, .008, .8)], BRASS, (x+s_*.27, .04, z), PLASTER, 22); [rod(mb, (x+s_*.27, .04, h+dz), (x+s_*.27+.094*math.cos(t), .04+.094*math.sin(t), z+.026), .0025, BRASS, n=4) for t in (.5, 2.6, 4.7)]
    g45_cake(mb, x-.27, .04, h+.095, .080, '#4E5A30'); [turn(mb, [(0, 0, .7), (.022*q, 0, .8), (.026*q, .018*q, 1), (.012*q, .036*q, .9), (.017*q, .050*q, 1), (0, .060*q, 1)], '#A9793C', (x+.27+dx, .04+dy, h+.128), PLASTER, 12, sm=1) for dx, dy, q in ((-.02, .02, 1.15), (.035, -.02, .85))]
    prop(mb, 'chart', 'g45_liquors', g45_liquors, .28, -.13, h, 3); prop(mb, 'scoop', 'g45_cane', lambda m, Q: (rod(m, (-.13, 0, .026), (.0, 0, .026), .011, '#8A5A34', n=8), sheet(m, lambda u, v: Vector((.13*u, .036*math.cos(math.pi*(1+v))*1., .036-.034*math.sin(math.pi*v))), 3, 8, PLASTER, .95), sheet(m, lambda u, v: Vector((.13*u, .033*math.cos(math.pi*(1+v)), .037-.031*math.sin(math.pi*v))), 3, 8, PLASTER, .8, flip=True)), .02, .13, h, -30)
    [crock(mb, R, xx, .13, h, s, c) for xx, s, c in ((.36, 1.05, '#A8342E'), (.55, .95, '#D9C48E'), (.72, 1.1, '#3E6A58'))]; g45_brick(mb, R, .70, -.12, h, 12); g45_brick(mb, R, .69, -.115, h+.050, -6, '#EADDBE', '#3E7A4E'); return mb
def p_g45_rolling(R, w=1.75, d=.92, h=.80):
    """Tavolo della rullatura: la stuoia a coste, la palla di foglie chiusa nel telo e strizzata a mano, e i tre mucchi, dal molle al ritorto."""
    mb = MB(); n = 5; [box(mb, R, (0, -d/2+d*(i+.5)/n, h-.03), (w, d/n-.005, .06), R.choice(('#B07E4C', '#A06E40', '#BC8C58')), 0, bev=.010) for i in range(n)]
    for sx in (-1, 1): [g45_cane(mb, (sx*(w/2-.10)+s_*.0, s_*(d/2-.10), h-.05), (sx*(w/2-.06), s_*(d/2-.04), 0), .032) for s_ in (-1, 1)]; g45_cane(mb, (sx*(w/2-.08), -d/2+.03, .24), (sx*(w/2-.08), d/2-.03, .24), .022); [lash(mb, (sx*(w/2-.075), s_*(d/2-.065), .24), .036, (0, 0, 1), 3, .007) for s_ in (-1, 1)]
    g45_cane(mb, (-w/2+.05, 0, .275), (w/2-.05, 0, .275), .024); k = 34; [rod(mb, (-.40+.80*i/(k-1), -.33, h+.010), (-.40+.80*i/(k-1), .33, h+.010), .0105, ('#D9C07A', '#CBAF66')[i % 2], n=5) for i in range(k)]; [box(mb, R, (0, s_*.31, h+.020), (.84, .018, .010), g45_LACQ, 0, bev=.002) for s_ in (-1, 1)]
    soft(mb, (.02, -.03, h+.015), (.30, .28, .20), '#EADDBE', 2.1, .10, 22, 12); [tube(mb, [(.02+.12*math.cos(t), -.03+.12*math.sin(t), h+.15), (.02+.04*math.cos(t+.5), -.03+.04*math.sin(t+.5), h+.215), (.02, -.03, h+.225)], .012, .008, '#DCCBA2', 6, PLASTER, 3) for t in (.785*q for q in range(8))]; soft(mb, (.02, -.03, h+.195), (.085, .080, .060), '#EADDBE', 2, .12, 12, 8); ring_rod(mb, (.02, -.03, h+.205), .036, .008, '#C9A46A', 14); [soft(mb, (.02+.055*math.cos(t), -.03+.055*math.sin(t), h+.225), (.085, .040, .022), '#F0E6CC', 2, .15, 9, 5) for t in (.4, 2.5, 4.4)]
    g45_mound(mb, R, -.64, .06, h, .34, .42, .11, g45_WILT, 150, (.04, .065)); [tube(mb, [p, p+Vector((.022*math.cos(a), .022*math.sin(a), .008)), p+Vector((.040*math.cos(a+.8), .040*math.sin(a+.8), .002))], .0042, .002, R.choice(g45_DRY), 4, PLASTER, 1) for p, a in ((Vector((.62+q*.15*math.cos(t), .05+q*.19*math.sin(t), h+.004+.06*math.sqrt(1-q*q*.97))), R.uniform(0, 6.28)) for q, t in ((R.random()**.5, R.uniform(0, 6.28)) for _ in range(150)))]; soft(mb, (.62, .05, h-.035), (.30, .38, .095), g45_DRY[0], 2.2, .06, 16, 7)
    [leaf_to(mb, R, p, p+Vector((.04*math.cos(a), .04*math.sin(a), .008)), g45_WILT) for p, a in ((Vector((R.uniform(-.42, .55), R.uniform(-.36, .36), h+.022)), R.uniform(0, 6.28)) for _ in range(26))]; prop(mb, 'bowl', 'g45_water', lambda m, Q: bowl(m, 0, 0, 0, .095, '#4E7A6E', '#8FB0A8'), .58, -.31, h, 0); return mb
def p_g45_wither_rack(R, w=1.95, d=.66, H=1.86):
    """Castello dell'appassimento: cinque letti di canne inclinati verso chi li guarda, la foglia in basso e' di stamattina, in alto e' gia' molle."""
    mb = MB(); lv = 5
    for sx in (-1, 0, 1): g45_cane(mb, (sx*w/2, -.04, 0), (sx*w/2, -.04, H), .026); g45_cane(mb, (sx*w/2, -d+.03, 0), (sx*w/2, -d+.03, H-.20), .026); g45_cane(mb, (sx*w/2, -d+.0, H-.24), (sx*w/2, 0, H-.06), .020)
    for j in range(lv):
        z = .20+.335*j; [g45_cane(mb, (-w/2-.07, y, zz), (w/2+.07, y, zz), .018) for y, zz in ((-.05, z+.10), (-d+.04, z))]; [lash(mb, (sx*w/2, y, zz), .032, (0, 0, 1), 3, .006) for sx in (-1, 0, 1) for y, zz in ((-.04, z+.10), (-d+.03, z))]
        for q in (-1, 1):
            f = lambda u, v, q=q, z=z: Vector((q*w/4+(w/2-.09)*(u-.5), lerp(-d+.05, -.06, v), z+.026+.10*v+.016*n3((u*3+j, v*2, q), 1.5))); c = (g45_FRESH, g45_FRESH, g45_WILT, g45_WILT, g45_WILT)[j]
            with tint(mb, '#C9A860'): both_sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .012)), 4, 2, .003)
            [seg(mb, R, tuple(f(0, v)+Vector((0, 0, .004))), tuple(f(1, v)+Vector((0, 0, .004))), (.018, .045), '#B08C42', .003) for v in (0, 1)]; [seg(mb, R, tuple(f(u, 0)+Vector((0, 0, .004))), tuple(f(u, 1)+Vector((0, 0, .004))), (.018, .045), '#B08C42', .003) for u in (0, 1)]
            up = lambda u, v, q=q: .020+.022*n3((u*5+q, v*4, j), 1.6)-.016*abs(2*u-1)**5
            with tint(mb, tuple_hex(c[0], .70)): sheet(mb, lambda u, v: f(.03+.94*u, .04+.92*v)+Vector((0, 0, up(u, v))), 14, 7, PLASTER, lambda u, v: .86+.35*n3((u*6, v*5, j), 2.))
            g45_leaves(mb, R, lambda u, v: f(.05+.90*u, .06+.88*v)+Vector((0, 0, up(u, v)+.002)), 190, c, (.055, .095), .020)
    return mb
def p_g45_sky_trays(R, D=((0, 0, .48, .42), (.05, .03, .74, .50))):
    """Graticci alzati al soffitto con una carrucola: il calore dei fornelli sale e asciuga l'ultima foglia. Origine alla trave."""
    mb = MB(); turn_y_at(mb, (0, 0, -.08), .062, .040, '#94663E'); rod(mb, (0, 0, .02), (0, 0, -.08), .010, IRONC, n=6); z0 = -.15
    for i, (x, y, dz, r) in enumerate(D):
        g45_tray(mb, R, x, y, -dz, r, (g45_WILT, g45_FRESH, g45_WILT)[i], 60, '#E6B653', True); p = [Vector((x+r*.98*math.cos(t), y+r*.98*math.sin(t), -dz+.05)) for t in (.5, 2.594, 4.689)]
        for j, q in enumerate(p): n = D[i-1] if i else None; up = Vector((0, 0, z0)) if i == 0 else Vector((n[0]+n[3]*.98*math.cos(.5+2.0944*j), n[1]+n[3]*.98*math.sin(.5+2.0944*j), -n[2]+.02)); rod(mb, q, up, .011, '#E2C894', n=6)
    return mb
def p_g45_sieve(R, H=2.78, r=.43):
    """Setaccio a dondolo: appeso alla trave, si scuote con due dita; sotto, il cesto largo raccoglie la polvere buona per le mattonelle."""
    mb = MB(); z = 1.02; turn(mb, [(r*.96, 0, .6), (r, .006, .9), (r*1.01, .105, 1), (r*.98, .112, 1.05), (r*.955, .100, .8), (r*.95, .030, .6)], '#C99A5E', (0, 0, z), W_PAINT[1], 36); [ring_rod(mb, (0, 0, z+q), r*1.012, .006, '#8E5E34', 30) for q in (.020, .088)]
    m = 13; [(rod(mb, (t, -u, z+.028), (t, u, z+.028), .0028, '#D9C48E', n=4), rod(mb, (-u, t, z+.032), (u, t, z+.032), .0028, '#D9C48E', n=4)) for t, u in ((r*.95*(-1+2*(j+.5)/m), r*.95*math.sqrt(max(0, 1-(-1+2*(j+.5)/m)**2))) for j in range(m))]
    g45_mound(mb, R, .05, .02, z+.036, r*1.15, r*1.05, .055, g45_DRY, 130, (.022, .045)); P = [(r*math.cos(t), r*math.sin(t)) for t in (.6, 2.17, 3.74, 5.31)]; [rod(mb, (x, y, z+.10), (x*.10, y*.10, 1.86), .0075, ROPE, n=6) for x, y in P]; soft(mb, (0, 0, 1.83), (.07, .07, .09), ROPE, 2.2, .08, 10, 7); rod(mb, (0, 0, 1.90), (0, 0, H), .010, ROPE, n=6); lash(mb, (0, 0, H-.10), .020, (0, 0, 1), 5, .010)
    wick(mb, [(0, .010, .5), (.33, .004, .7), (.41, .16, 1), (.44, .27, 1), (.42, .272, .8), (.37, .15, .5)], '#B98A4A', n=26); ring_rod(mb, (0, 0, .272), .43, .015, '#8E6430', 26); g45_mound(mb, R, 0, 0, .19, .76, .76, .085, ('#5E6238', '#7E8248', '#6A6E3E'), 240, (.018, .034)); g45_mound(mb, R, .02, 0, .25, .34, .32, .07, ('#6A6E3E', '#8A8A4E', '#767A44'), 90, (.016, .030))
    for _ in range(44): t, q = R.uniform(0, 6.28), R.random()**.5*.30; p = Vector((q*math.cos(t), q*math.sin(t), R.uniform(.30, .98))); leaf_to(mb, R, p, p+Vector((.010, .004, .012)), ('#6A6E3E', '#8A8A4E'))
    return mb
def p_g45_packing(R, w=1.72, d=.46, h=.76):
    """Banco dell'imballo sotto la finestra: carta di gelso, una mattonella incartata a meta', lo spago che scende dal rocchetto, le guaine di bambu' in un cesto."""
    mb = MB(); W = '#7A5636'; [box(mb, R, (0, -d*(.25+.5*i), h-.025), (w, d/2-.004, .05), (W, tuple_hex(W, 1.12))[i], 0, bev=.010) for i in (0, 1)]; [box(mb, R, (sx*(w/2-.08), -d/2, h/2-.03), (.06, d-.06, h-.06), '#5E4028', 2, bev=.010) for sx in (-1, 1)]; box(mb, R, (0, -d/2, .20), (w-.16, d-.08, .035), '#5E4028', 0, bev=.008)
    [box(mb, R, (-.56+.004*(j % 2), -.23, h+.004+.006*j), (.30, .30, .005), R.choice(('#EADDBE', '#E2D2A4', '#F0E6CC')), 0, Matrix.Rotation(R.uniform(-.05, .05), 4, 'Z'), .001) for j in range(7)]
    with put(mb, -.12, -.24, h, 14):                                                                  # incartata a meta': due lembi chiusi, due aperti
        box(mb, R, (0, 0, .027), (.20, .130, .046), '#4A5030', 0, bev=.008); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
        with tint(mb, '#EFE3C4'): both_sheet(mb, lambda u, v: Vector((.34*(u-.5), .20*(v-.5)*1.2, .003+.010*abs(2*u-1)**3)), 6, 4, .0012); both_sheet(mb, lambda u, v: Vector((-.17+.17*u, .06*(2*v-1), .054-.050*(1-min(1, u*2.2))**2)), 8, 2, .0012); both_sheet(mb, lambda u, v: Vector((.105+.065*u, .075*(2*v-1), .012+.075*u-.02*u*u)), 5, 2, .0012)
        mb.cls = o
    [g45_brick(mb, R, .20+.0*j, -.30, h+.050*j, 4*j-3, c, b) for j, (c, b) in enumerate((('#E2D2A4', '#A8342E'), ('#EADDBE', '#3E7A4E'), ('#D9C48E', '#D9A03A')))]; rod(mb, (.52, -.13, h), (.52, -.13, h+.27), .010, '#8A5A34', n=8); turn(mb, [(.020, .03, .7), (.060, .035, 1), (.052, .13, 1), (.030, .21, 1), (.018, .215, .8)], '#C9A46A', (.52, -.13, h), PLASTER, 16, wob=.04); tube(mb, [(.50, -.17, h+.16), (.40, -.24, h+.03), (.30, -.36, h+.006), (.42, -.40, h+.006), (.36, -.33, h+.006)], .0035, col='#C9A46A', n=5, reg=PLASTER, k=5)
    prop(mb, 'papers', 'g45_mulberry', lambda m, Q: [turn(m, [(0, 0, .6), (.017, 0, .8), (.019, .004, 1), (.019, .25, 1), (.013, .252, .8), (.006, .246, .5), (0, .246, .5)], c, (x, y, 0), PLASTER, 12) for x, y, c in ((0, 0, '#F0E6CC'), (.036, .006, '#E2D2A4'), (.016, .032, '#EADDBE'))]+[ring_rod(m, (.017, .012, .12), .040, .004, g45_LACQ, 14)], .74, -.13, h, 0)
    x = -.38; turn(mb, [(0, 0, .5), (.15, 0, .7), (.18, .16, 1), (.17, .17, 1), (.15, .04, .5), (0, .04, .5)], '#A9803F', (x, -d/2, .218), PLASTER, 20); [seg(mb, R, (x+R.uniform(-.10, .10), -d/2+R.uniform(-.09, .09), .28), (x+R.uniform(-.17, .17), -d/2+R.uniform(-.14, .10), R.uniform(.50, .62)), (.055, .004), R.choice((g45_HUSK, '#BFA064', '#D9C48E')), .001) for _ in range(12)]; [g45_tong(mb, R, .10+.20*i, -d/2, .218, .088, .215, b) for i, b in enumerate(('#D9A03A', '#A8342E', '#4E6A8E'))]; return mb
def p_g45_bales(R):
    """Il carico di domani: due telai da spalla con le pile legate, il bilanciere sopra, il telo cerato gia' piegato."""
    mb = MB()
    for s_, B_ in ((-1, ('#A8342E', '#D9A03A')), (1, ('#3E7A4E', '#4E6A8E'))):
        with put(mb, s_*.36, 0, 0, 4*s_):
            for y in (-.20, .20): [g45_cane(mb, (sx*.24, y, 0), (sx*.24, y, .94), .020) for sx in (-1, 1)]; [g45_cane(mb, (-.27, y, z), (.27, y, z), .016) for z in (.09, .92)]
            [g45_cane(mb, (sx*.24, -.23, z), (sx*.24, .23, z), .015) for sx in (-1, 1) for z in (.09, .92)]; box(mb, R, (0, 0, .11), (.46, .40, .022), '#A9803F', 0, bev=.004)
            [g45_tong(mb, R, -.145+.145*i, -.10+.19*j, .122+.232*k, .078, .222, B_[(i+j+k) % 2]) for i in range(3) for j in range(2) for k in range(3)]
            for x in (-.12, .12): tube(mb, [(x, -.215, .10), (x, -.222, .45), (x, -.215, .82), (x, 0, .845), (x, .215, .82), (x, .22, .45), (x, .215, .10)], .010, col=ROPE, n=6, reg=PLASTER, k=2)
    tube(mb, [(-.95, 0, .955), (-.36, 0, .975), (.36, 0, .975), (.95, 0, .955)], .026, .020, '#A8743E', 9, W_PAINT[1], 4); folded(mb, R, .36, -.02, 1.0, .34, .28, 3, ('#6E7A4A', '#7E8A56')); return mb
def ev_tea_shop(R):
    """Arriva la foglia dalla porta di destra e gira la stanza: appassisce, si tosta, si rulla, si setaccia, si pressa, si incarta, si pesa e parte dalla porta di sinistra."""
    rm = Room('ev_tea_shop'); X, Y, h = 4.0, 3.1, 2.95; D1, D2 = X+1.75, X-1.75; b = rm.g['Base']
    F = vale_room(rm, R, X, Y, h, [('WallFront', D1, '#2F6E4E', '#7A4E2C', 'outside'), ('WallFront', D2, '#2F6E4E', '#7A4E2C', 'outside_side')], [('WallFront', X, 1.1, 1.25, 1.1, JADEV), ('WallLeft', 3.1, 1.15, .95, .95, JADEV), ('WallRight', 3.1, 1.15, .95, .95, JADEV)], '#5E4A34', {'*': '#B2C492', 'WallBack': '#9DB684'}, dado=.36, floor='slab', fcol=('#A88468', '#9A785E', '#B49074', '#8E7460', '#A48A72'), n=5, planks=('#8A7048', '#9A7E54', '#7E6640'))
    on_wall(rm, F, 'WallBack', p_g45_firing_stove(R, h), X+2.42, out=.03); on_wall(rm, F, 'WallBack', p_g45_press(R), X-.95, out=.04)
    on_wall(rm, F, 'WallRight', p_g45_wither_rack(R), 4.58, out=.05); m = p_g45_sieve(R); rm.put(m, 3.33, .28); rm.put(p_g45_rolling(R), 1.10, -.10, 4)
    on_wall(rm, F, 'WallFront', p_g45_packing(R), X, out=.12); on_wall(rm, F, 'WallLeft', p_g45_cake_rack(R), Y+1.80, out=.04); rm.put(p_g45_sale_desk(R), -2.98, -.15, 90); rm.put(p_g45_bales(R), -3.62, -2.08, 90)
    for x, y, k in ((1.10, -.05, 0), (.67, 1.15, 1)): m = p_g45_sky_trays(R) if k == 0 else p_g45_sky_trays(R, ((0, 0, .46, .33), (.02, .02, .70, .40))); rm.put(m, x if k else .67, y, 40*k, 2.78, 'Ceiling', False)
    m = MB(); g45_backbasket(m, R); rm.put(m, 2.88, -2.70, 200, solid=.9); m = MB(); g45_backbasket(m, R, r=.22, h=.48, k=90); rm.put(m, 3.62, -.45, 160, solid=.9)
    m = MB(); prop(m, 'basket', 'g45_picker', lambda o, Q: (wick(o, [(0, .010, .5), (.15, .004, .7), (.20, .10, 1), (.215, .19, 1), (.20, .19, .8), (.17, .10, .5)], '#C49A54', n=20), g45_mound(o, Q, 0, 0, .14, .36, .36, .08, g45_FRESH, 70), tube(o, [(-.20, 0, .18), (-.14, 0, .36), (.14, 0, .36), (.20, 0, .18)], .010, col='#8E6430', n=6, reg=PLASTER)), 0, 0, 0, 0); rm.put(m, 2.72, -2.10, 30, solid=False)
    [on_wall(rm, F, 'WallFront', p_charm(R, .9), t, 2.2, .06, False) for t in (D1-.95, D2+.95)]; on_wall(rm, F, 'WallLeft', p_scroll(R, .52, 1.10, 0), .95, 2.42, .03, False)
    for x, y, w, d, k, c in ((1.1, -.85, 1.5, .5, 40, g45_WILT), (2.4, 1.35, 2.2, .4, 46, g45_FRESH), (2.75, -1.6, .8, 1.3, 50, g45_FRESH), (3.0, .1, .5, .9, 24, g45_DRY)): g45_leaves(b, R, lambda u, v: (x+w*(u-.5), y+d*(v-.5), .020), k, c)
    m = MB(); prop(m, 'picture', 'g45_first_leaf', g45_first_leaf, 0, 0, 0, 0); on_wall(rm, F, 'WallBack', m, X-3.02, 1.36, .045, False); rm.put(p_silk_mat(R, 1.25, .70, '#6E4A2E'), -1.75, -2.55, 0, .012, solid=False)
    ridge_lights(rm, R, ((-1.55, -.55, h-.12, .38), (2.35, -1.35, h-.12, .42), (-1.0, 1.50, h-.12, .36)), .88); rm.light('omni', (2.42, 1.62, .55), '#FF8A3A', 2.6, 5., True); return rm
ROOMS.update(ev_tea_shop=ev_tea_shop); THEME_OF.update(ev_tea_shop='g45_shop')
# ---------- casa del te': si entra, ci si siede, si ascolta
def g45_flat(mb, P, z, col, q=1.):
    """Sagoma piatta che guarda in su."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])) < 0: P = P[::-1]
    with tint(mb, col): mb.add([(x, y, z) for x, y in P], [tuple(range(len(P)))], [uv(PLASTER, .5+.4*x, .5+.4*y) for x, y in P], [q]*len(P), smooth=False)
def p_g45_kettle_island(R, H=2.92, ro=1.28, ri=.84, T=1.88):
    """Il banco a ferro di cavallo in lacca rossa cresciuto attorno alla grande caldaia di rame: fuoco sotto, tre cannelle, una corona di teiere in caldo, la canna che sale al soffitto. Apice verso +X."""
    mb = MB(); h = .96; C_ = lambda a, r, z: Vector((r*math.cos(a), r*math.sin(a), z)); A = lambda u: lerp(-T, T, u); DK, TOP = '#6E2018', '#54301F'
    with tint(mb, TOP): sheet(mb, lambda u, v: C_(A(u), lerp(ri-.05, ro+.07, v), h), 40, 3, W_PAINT[1], 1., lambda u, v: (tri_wave(u*5), .2+.3*v), flip=True)
    with tint(mb, g45_LACQ): sheet(mb, lambda u, v: C_(A(u), ro, lerp(.10, h-.05, v)), 40, 2, PLASTER, lambda u, v: .80+.20*v)
    with tint(mb, DK): sheet(mb, lambda u, v: C_(A(u), ri, lerp(0, h, v)), 40, 1, PLASTER, .8, flip=True); sheet(mb, lambda u, v: C_(A(u), ri-.05+.0*v, h-.07+.07*v), 40, 1, PLASTER, .9, flip=True)
    with tint(mb, '#3A2018'): sheet(mb, lambda u, v: C_(A(u), ro+.015+.02*(1-v), .115*v), 40, 1, PLASTER, .9)
    for r, z, t, c in ((ro+.065, h-.035, .036, TOP), (ro+.012, h-.105, .012, g45_GOLD), (ro+.012, .165, .012, g45_GOLD), (ri-.05, h-.02, .016, TOP)): tube(mb, [C_(A(i/30), r, z) for i in range(31)], t, col=c, n=7, reg=PLASTER, k=1)
    for s_ in (-1, 1): a = s_*T; P = [C_(a, ri, 0), C_(a, ro, 0), C_(a, ro, h-.01), C_(a, ri, h-.01)]; quad_ = P if s_ > 0 else P[::-1]; o = tint(mb, g45_LACQ); o.__enter__(); quad(mb, quad_[::-1], PLASTER, .9); o.__exit__(None, None, None); seg(mb, R, tuple(C_(a, ri-.05, h-.03)), tuple(C_(a, ro+.09, h-.03)), (.05, .07), TOP, .014)
    k = 13
    for i in range(k+1):
        a = lerp(-T+.02, T-.02, i/k)
        if abs(a) < .22: continue
        seg(mb, R, tuple(C_(a, ro+.014, .12)), tuple(C_(a, ro+.014, h-.10)), (.055, .040), DK, .010)
        if i < k:
            m = a+T/k
            if abs(m) < .30: continue
            with put(mb, *C_(m, ro+.006, .535), 90+math.degrees(m)): evh_shape(mb, evh_ell(0, 0, .115, n=26), -.004, g45_GOLD); evh_shape(mb, evh_ell(0, 0, .100, n=26), -.007, '#B8402C'); [evh_shape(mb, [(.0+.030*math.sin(t), .030*math.cos(t)), (.090*math.sin(t+.30), .090*math.cos(t+.30)), (.040*math.sin(t+.85), .040*math.cos(t+.85))], -.010, g45_GOLD) for t in (1.0472*q for q in range(6))]
    bx = (ro+ri)/2                                                                                   # la caldaia
    with put(mb, bx, 0, 0, 90): g45_hearth_drum(mb, R, lambda z: .385+.012*math.sin(math.pi*z/.66), .66, '#6A6670', .62, .36, ('#8E8A94', '#A49CA0', '#7E7A86'), 14, .23)
    turn(mb, [(.40, .640, .7), (.43, .66, 1), (.42, .69, 1), (.395, .705, .8), (.425, .78, .9), (.480, .93, 1), (.485, 1.08, 1.05), (.440, 1.26, 1.1), (.340, 1.42, 1.05), (.235, 1.54, 1), (.175, 1.61, .85), (.185, 1.625, 1), (.205, 1.66, 1.1), (.165, 1.72, 1), (.085, 1.765, .9), (.080, 1.80, .8)], COPPER, (bx, 0, 0), PLASTER, 40, sm=1)
    for z, r in ((.700, .404), (.930, .486), (1.26, .446)): turn(mb, [(r, z-.016, .8), (r+.012, z, 1.2), (r, z+.016, .9)], BRASS, (bx, 0, 0), PLASTER, 40)
    [soft(mb, tuple(Vector((bx, 0, 1.165))+C_(a, .474, 0)), (.024, .024, .024), BRASS, 2, 0, 7, 5, reg=PLASTER) for a in (.349*q for q in range(18))]
    turn(mb, [(.080, 1.78, .8), (.078, H, 1)], '#8A5238', (bx, 0, 0), PLASTER, 20); [turn(mb, [(.080, z-.018, .7), (.098, z, 1.15), (.080, z+.018, .8)], BRASS, (bx, 0, 0), PLASTER, 20) for z in (1.80, 2.14, 2.50)]
    turn(mb, [(.36, 1.385, .6), (.565, 1.385, .7), (.575, 1.400, 1), (.565, 1.415, 1.05), (.33, 1.415, .9)], '#6E3E28', (bx, 0, 0), W_PAINT[1], 36); ring_rod(mb, (bx, 0, 1.475), .560, .008, BRASS, 36); [rod(mb, tuple(Vector((bx, 0, 1.41))+C_(a, .560, 0)), tuple(Vector((bx, 0, 1.475))+C_(a, .560, 0)), .006, BRASS, n=6) for a in (.5236*q for q in range(12))]
    for i in range(7): a = .8976*i+.45; g45_teapot(mb, R, bx+.465*math.cos(a), .465*math.sin(a), 1.416, ('#A8342E', '#4E7A6E', '#C98A3E', '#5E4A6E', '#E6D9B8', '#3E5A7E', '#7E4E34')[i], .78, math.degrees(a)+80)
    for a in (1.25, -1.25):                                                                              # cannelle d'ottone sopra il banco
        d = C_(a, 1, 0); p = Vector((bx, 0, 1.13)); q = p+d*.60; rod(mb, p+d*.46, q, .017, BRASS, n=10); tube(mb, [q, q+d*.035+Vector((0, 0, -.01)), q+d*.045+Vector((0, 0, -.060))], .015, .012, BRASS, 8, PLASTER, 3); rod(mb, q-d*.035, q-d*.035+Vector((0, 0, .060)), .008, BRASS); rod(mb, q-d*.035+Vector((-d.y*.035, d.x*.035, .06)), q-d*.035+Vector((d.y*.035, -d.x*.035, .06)), .010, '#6E3E28'); tea_glass(mb, R, *(q+d*.045)[:2], h, '#C9843A')
    at = lambda a, r=bx: C_(a, r, h)
    for a, r, s in ((.98, .98, 1.15), (-1.22, 1.02, 1.0)): p = at(a, r); turn(mb, [(0, 0, .6), (.105, 0, .7), (.125, .02, 1), (.120, .085, 1), (.100, .095, .8), (.090, .06, .5), (0, .05, .5)], '#5E4A44', tuple(p), PLASTER, 22); iron_kettle(mb, R, p.x, p.y, h+.090, s, a=math.degrees(a)+20)
    for a, c in ((1.42, '#A8342E'), (1.62, '#D9C48E')): crock(mb, R, *at(a, 1.12), 1.05, c)
    for a, k_ in ((-.80, 6), (-1.56, 8)):
        with put(mb, *at(a, 1.10), math.degrees(a)+90): box(mb, R, (0, 0, .012), (.40, .24, .022), '#3E2218', 0, bev=.006); [tea_glass(mb, R, -.145+.095*(i % 4), -.05+.10*(i//4), .024, R.choice(('#C9843A', '#A8B45A', '#D9A24A'))) for i in range(k_)]
    p = at(.74, 1.17); prop(mb, 'dried', 'g45_kaki_plate', lambda m, Q: (turn(m, [(0, 0, .7), (.05, 0, .8), (.105, .020, 1), (.102, .026, 1.05), (.055, .010, .8), (0, .008, .8)], '#4E7A6E', reg=PLASTER, n=24), [turn(m, [(0, 0, .7), (.028, .002, .85), (.033, .012, 1), (.026, .022, 1), (0, .020, 1)], c, (.050*math.cos(t)*(i > 0), .050*math.sin(t)*(i > 0), .010+.018*(i == 0)), PLASTER, 11) for i, (t, c) in enumerate(((0, '#C9642A'), (.2, '#B8521E'), (1.46, '#D9782E'), (2.7, '#C9642A'), (3.97, '#B8521E'), (5.2, '#D9782E')))]), *p, 0)
    p = at(-.62, 1.14); prop(mb, 'coins', 'g45_bowl', lambda m, Q: (bowl(m, 0, 0, 0, .070, '#3E5A7E'), [turn(m, [(0, 0, .8), (.015, 0, .9), (.016, .003, 1), (0, .004, 1)], BRASS, (Q.gauss(0, .020), Q.gauss(0, .020), .018+.004*i), PLASTER, 10) for i in range(9)]), *p, 0)
    p = at(1.12, 1.20); prop(mb, 'tool', 'g45_ladle', lambda m, Q: (rod(m, (-.22, 0, .012), (.02, 0, .040), .008, g45_CANE, n=7), turn(m, [(0, 0, .7), (.034, 0, .8), (.036, .060, 1), (.030, .060, .8), (.029, .010, .5), (0, .010, .5)], '#B4953F', (.045, 0, 0), PLASTER, 16)), p.x, p.y, h, math.degrees(1.12)+95); return mb
def g45_teapot(mb, R, x, y, z, col, s=1., a=0):
    """Teiera piccola tonda, col manico alto."""
    with put(mb, x, y, z, a, s=s):
        turn(mb, [(0, 0, .6), (.050, 0, .7), (.082, .035, .95), (.080, .070, 1), (.045, .100, 1), (.040, .106, .8), (.030, .116, 1), (.010, .122, 1), (.012, .136, 1.05), (0, .142, 1)], col, reg=PLASTER, n=20, sm=1); tube(mb, [(.070, 0, .045), (.108, 0, .062), (.124, 0, .098)], .015, .008, col, 7, PLASTER, 3); tube(mb, [(-.060, 0, .088), (-.055, 0, .150), (0, 0, .180), (.055, 0, .150), (.050, 0, .096)], .006, col='#A8804E', n=6, reg=PLASTER, k=3)
def p_g45_moon_table(R, r=.52, h=.33, col=g45_LACQ):
    """Tavolino tondo di lacca, bordo d'oro, tre piedi a zampa curva."""
    mb = MB(); turn(mb, [(r*.80, h-.075, .6), (r*.96, h-.060, .8), (r, h-.030, 1), (r, h-.010, 1.05), (r*.96, h, 1.05), (0, h, 1.)], col, reg=PLASTER, n=44); ring_rod(mb, (0, 0, h-.022), r+.002, .006, g45_GOLD, 44); ring_rod(mb, (0, 0, h+.0005), r*.80, .003, g45_GOLD, 40)
    for a in (.5, 2.0708, 3.6416, 5.2124): c, s = math.cos(a), math.sin(a); curve_seg(mb, R, (r*.74*c, r*.74*s, h-.06), (r*1.04*c, r*1.04*s, h*.55), (r*.80*c, r*.80*s, .015), (.060, .060), tuple_hex(col, .80), 5); soft(mb, (r*.80*c, r*.80*s, 0), (.085, .085, .040), g45_GOLD, 2.2, 0, 10, 6)
    return mb
def g45_terrace_game(m, Q):
    """Il gioco delle terrazze: si sale di gradino in gradino, sassi bianchi contro sassi scuri. Partita a meta'."""
    turn(m, [(0, 0, .6), (.185, 0, .7), (.200, .008, 1), (.200, .022, 1.05), (.160, .022, .9), (.158, .036, 1), (.118, .036, .9), (.116, .050, 1), (.076, .050, .9), (.074, .064, 1), (.036, .064, .9), (.034, .078, 1.05), (0, .078, 1.05)], '#8A5A34', reg=W_PAINT[1], n=36)
    for r0, r1, z, c in ((.162, .194, .0226, '#5E8A4A'), (.120, .154, .0366, '#86A85A'), (.078, .112, .0506, '#B8BC5E'), (.038, .070, .0646, '#D9B45A')): [g45_flat(m, [(q*math.cos(t), q*math.sin(t)) for q, t in ((r0, a), (r1, a), (r1, a+.36), (r0, a+.36))], z, c) for a in (.5236*i+.08 for i in range(12))]
    soft(m, (0, 0, .076), (.044, .044, .006), '#F0E6CC', 2, 0, 14, 4); PZ = lambda r, i, z, w: soft(m, (r*math.cos(.5236*i+.26), r*math.sin(.5236*i+.26), z), (.026, .024, .014), '#F2ECDC' if w else '#3E3A4A', 2.2, .06, 9, 6)
    [PZ(*q) for q in ((.178, 0, .023, 1), (.178, 1, .023, 1), (.178, 3, .023, 0), (.178, 6, .023, 0), (.178, 9, .023, 1), (.137, 0, .037, 1), (.137, 2, .037, 0), (.137, 5, .037, 0), (.137, 7, .037, 1), (.137, 10, .037, 1), (.095, 1, .051, 0), (.095, 4, .051, 0), (.095, 8, .051, 1), (.054, 6, .065, 0), (.054, 11, .065, 1))]; [soft(m, (x, y, 0), (.026, .024, .014), c, 2.2, .06, 9, 6) for x, y, c in ((.235, .05, '#F2ECDC'), (.255, .02, '#F2ECDC'), (.240, -.02, '#F2ECDC'), (-.235, .02, '#3E3A4A'), (-.250, -.02, '#3E3A4A'))]
def g45_valley_sketch(m, Q):
    """Il ricordo di un ospite: la valle vista da questo tavolo, dipinta su carta fino a meta'; il fiume e' ancora bianco."""
    w, h = .40, .28; box(m, Q, (0, 0, .001), (w+.05, h+.05, .007), '#8A5A34', 0, bev=.002); g45_flat(m, [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], .0086, '#F2EAD6')
    X_ = [lerp(-w/2+.01, w/2-.01, i/16) for i in range(17)]; hill = lambda x, a, b, c, d: a+b*math.sin(c*x+d)
    for z, y0, y1, c in ((.0090, lambda x: .015, lambda x: .080+.045*abs(math.sin(x*17+.6))**1.5, '#8FB0C4'), (.0094, lambda x: -.01, lambda x: hill(x, .035, .022, 15, 1.2), '#6E9A8A')): g45_flat(m, [(x, y0(x)) for x in X_]+[(x, y1(x)) for x in X_[::-1]], z, c)
    for j, c in enumerate(('#5E8A3E', '#86A84E', '#B4C062')): g45_flat(m, [(x, -.100+.034*j+.25*max(0, -x)) for x in X_[:9]]+[(x, -.072+.034*j+.25*max(0, -x)) for x in X_[:9][::-1]], .0098, c)
    [tube(m, [(x, -.09+.030*j+.22*(x-.02), .0098) for x in X_[9:]], .0010, col='#5A4A40', n=4, reg=PLASTER, k=1) for j in range(3)]; soft(m, (.115, .102, .007), (.034, .034, .004), '#D9543A', 2, 0, 14, 4)
    rod(m, (.10, -.05, .017), (.27, -.11, .012), .0052, g45_CANE, n=7); rod(m, (.10, -.05, .017), (.075, -.041, .013), .006, '#3A3230', .001, 7); [(turn(m, [(0, 0, .7), (.024, .002, .9), (.032, .014, 1.05), (.024, .009, .8), (0, .006, .8)], '#EFE6D6', (.262, .10-.062*i, 0), PLASTER, 12), soft(m, (.262, .10-.062*i, .004), (.036, .034, .007), c, 2, .05, 10, 4)) for i, c in enumerate(('#5E8A3E', '#5E8EB0', '#D9543A'))]
def p_g45_zither(R, L=1.42):
    """Cetra lunga su due cavalletti: tavola a schiena d'asino, tredici corde, ponticelli in diagonale, fiocchi rossi."""
    mb = MB(); W, zt = .27, .60; f = lambda u, v: Vector((L*(u-.5), W*(v-.5)*(1-.12*abs(2*u-1)**2), zt+.045*(1-(2*v-1)**2)-.05*max(0, abs(2*u-1)-.86)))
    with tint(mb, '#7E3A24'): sheet(mb, f, 22, 8, W_PAINT[1], 1., lambda u, v: (tri_wave(u*1.6), .2+.25*v)); sheet(mb, lambda u, v: f(u, v)*1.0+Vector((0, 0, -.075-.045*(1-(2*v-1)**2))), 10, 2, W_PAINT[1], .6, flip=True)
    for s_ in (0, 1):
        with tint(mb, '#54241A'): sheet(mb, lambda u, v: f(u, s_)+Vector((0, 0, -.075*(1-v))), 22, 1, W_PAINT[1], .85, flip=bool(s_)); sheet(mb, lambda u, v: (f(s_, u)+Vector((0, 0, -(.075+.045*(1-(2*u-1)**2))*(1-v)))), 8, 1, W_PAINT[1], .85, flip=not s_)
    for i in range(13):
        v = .10+.80*i/12; ub = .30+.38*i/12; p0, p1, pb = f(.07, v)+Vector((0, 0, .006)), f(.93, v)+Vector((0, 0, .006)), f(ub, v)+Vector((0, 0, .034)); rod(mb, p0, pb, .0016, '#EADFC6', n=3); rod(mb, pb, p1, .0016, '#EADFC6', n=3); [seg(mb, R, tuple(pb-Vector((0, 0, .001))), tuple(f(ub, v)+Vector((0, s_*.011, 0))), (.010, .005), '#F0E2C0', .001) for s_ in (-1, 1)]
    for u in (.07, .93): tube(mb, [f(u, j/8)+Vector((0, 0, .004)) for j in range(9)], .006, col=g45_GOLD, n=6, reg=PLASTER, k=1)
    for sx in (-1, 1):
        x = sx*L*.32
        for sy in (-1, 1): seg(mb, R, (x-.09, sy*.13, .525), (x+.09, sy*.15, 0), (.034, .034), '#4A241A', .008); seg(mb, R, (x+.09, sy*.13, .525), (x-.09, sy*.15, 0), (.034, .034), '#4A241A', .008)
        [box(mb, R, (x+q, 0, .518), (.034, .32, .030), '#4A241A', 1, bev=.006) for q in (-.09, .09)]; rod(mb, (x, -.14, .262), (x, .14, .262), .012, '#4A241A')
    [tube(mb, [f(.985, .3+.2*i)+Vector((0, 0, -.02)), f(.985, .3+.2*i)+Vector((.03, 0, -.08)), f(.985, .3+.2*i)+Vector((.022, 0, -.20-.03*i))], .008, .004, '#C93A2A', 5, PLASTER, 3) for i in range(3)]; return mb
def p_g45_drum(R, r=.27, L=.34):
    """Tamburo rosso su treppiede, con le due bacchette posate di traverso sulla pelle."""
    mb = MB(); z = .42; turn(mb, [(r*.93, z, .7), (r*1.10, z+L*.5, 1), (r*.95, z+L, 1)], g45_LACQ, reg=PLASTER, n=34, sm=3); turn(mb, [(r*.96, z+L-.045, .8), (r*.98, z+L-.01, 1), (r*.94, z+L+.006, 1.02), (0, z+L+.008, 1.02)], '#EADDBE', reg=PLASTER, n=34); turn(mb, [(r*.94, z, .7), (r*.99, z+.045, .9), (r*.97, z+.05, .8)], '#EADDBE', reg=PLASTER, n=34)
    [soft(mb, (r*q*math.cos(a), r*q*math.sin(a), zz), (.024, .024, .020), BRASS, 2, 0, 7, 5, reg=PLASTER) for zz, q in ((z+L-.035, .985), (z+.018, .965)) for a in (.314*i for i in range(20))]
    for a in (.4, 2.494, 4.589): c, s = math.cos(a), math.sin(a); curve_seg(mb, R, (r*1.02*c, r*1.02*s, z+.10), (r*1.45*c, r*1.45*s, .30), (r*1.18*c, r*1.18*s, 0), (.045, .045), '#4A241A', 5)
    ring_rod(mb, (0, 0, .20), r*1.12, .014, '#4A241A', 24); [(rod(mb, (-.17, y0, z+L+.020), (.13, y1, z+L+.020), .010, '#D9B078', n=8), soft(mb, (.145, y1, z+L+.004), (.040, .036, .036), '#A8342E', 2, 0, 9, 6)) for y0, y1 in ((-.05, .05), (.07, .10))]; return mb
def g45_moon_lute(m, Q):
    """Liuto a luna: cassa tonda di acero, manico corto tastato, quattro corde, un nodo rosso al cavigliere. In piedi sulla sua base."""
    r = .205; zc = .30
    with evh_face(m, 0, .030, zc): turn(m, [(0, 0, .7), (r*.96, 0, .8), (r, .012, 1), (r, .052, 1), (r*.965, .062, 1.05), (0, .064, 1.05)], '#D9A45E', reg=W_PAINT[1], n=40); ring_rod(m, (0, 0, .064), r*.955, .005, '#6E2A20', 40); [ring_rod(m, (0, .035, .064), q, .005, c, 24) for q, c in ((.030, g45_LACQ), (.046, g45_GOLD), (.062, '#3E7A4E'))]; [soft(m, (.080*math.cos(a), .035+.080*math.sin(a), .064), (.020, .020, .005), g45_GOLD, 2, 0, 8, 4) for a in (.524*q for q in range(12))]
    box(m, Q, (0, -.006, zc+r+.17), (.042, .036, .40), '#6E2A20', 2, bev=.006); [box(m, Q, (0, -.028, zc+.10+.030*i), (.052, .008, .006), '#F0E2C0', 0, bev=.001) for i in range(12)]; box(m, Q, (0, -.040, zc-.095), (.11, .014, .018), '#6E2A20', 0, bev=.003); [rod(m, (-.017+.0115*i, -.045, zc-.09), (-.013+.0088*i, -.034, zc+r+.35), .0011, '#F2EADA', n=3) for i in range(4)]
    [rod(m, (s_*.018, -.004, zc+r+q), (s_*.075, -.004, zc+r+q+.006), .008, '#4A241A', .011, 8) for s_ in (-1, 1) for q in (.29, .345)]; soft(m, (0, -.004, zc+r+.36), (.060, .040, .055), g45_GOLD, 2.2, 0, 12, 8); [tube(m, [(0, -.028, zc+r+.27), (s_*.03, -.036, zc+r+.21), (s_*.02, -.034, zc+r+.10)], .007, .003, '#C93A2A', 5, PLASTER, 3) for s_ in (-1, 1)]
    for s_ in (-1, 1): seg(m, Q, (s_*.13, .02, .125), (s_*.17, -.07, 0), (.026, .026), '#4A241A', .006); seg(m, Q, (s_*.13, .02, .125), (s_*.17, .12, 0), (.026, .026), '#4A241A', .006); seg(m, Q, (s_*.13, -.040, .150), (s_*.13, .040, .115), (.030, .020), '#4A241A', .004)
    rod(m, (-.15, .02, .110), (.15, .02, .110), .012, '#4A241A')
def g45_flute(m, Q):
    """Flauto traverso di bambu' con le legature rosse e il pendente di giada."""
    g45_cane(m, (-.30, 0, .014), (.30, 0, .014), .0135, '#C9A85A'); [soft(m, (-.20+(.10 if i else 0)+.055*i, 0, .0245), (.013, .010, .006), '#2E2018', 2, 0, 8, 4) for i in range(7)]; [lash(m, (x, 0, .014), .0145, (1, 0, 0), 3, .003, '#C93A2A') for x in (-.27, -.14, .255)]; tube(m, [(.255, -.01, .010), (.30, -.05, .005), (.28, -.09, .005)], .0025, col='#C93A2A', n=4, reg=PLASTER, k=3); turn(m, [(.006, 0, .8), (.018, 0, .9), (.018, .006, 1), (.006, .006, 1)], '#6EA88A', (.275, -.105, 0), PLASTER, 14)
def p_g45_moon_silk(R, w=1.75, h=1.50):
    """Il fondale dei musicanti: seta blu notte, luna piena, monti e terrazze ricamati a strati col filo d'oro. Origine al bastone."""
    mb = MB(); X_ = [lerp(-w/2, w/2, i/28) for i in range(29)]; y = -.05; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    P = [(-w/2, -h), (w/2, -h), (w/2, 0), (-w/2, 0)]; evh_shape(mb, P, y, '#2E4668'); o2 = tint(mb, '#24344E'); o2.__enter__(); quad(mb, [(w/2, y+.004, -h), (-w/2, y+.004, -h), (-w/2, y+.004, 0), (w/2, y+.004, 0)], PLASTER, .8); o2.__exit__(None, None, None)
    evh_shape(mb, evh_ell(.28, -.46, .27, n=40), y-.003, '#5E7A96'); evh_shape(mb, evh_ell(.28, -.46, .225, n=40), y-.006, '#F2E2B0'); evh_shape(mb, evh_ell(.22, -.42, .045, n=16), y-.008, '#E2CC92'); evh_shape(mb, evh_ell(.34, -.54, .030, n=14), y-.008, '#E2CC92')
    H_ = ((lambda x: -.62+.34*max(0, 1-abs(x+.42)*2.2)+.16*max(0, 1-abs(x+.02)*3.)+.10*math.sin(x*3), '#6E90AC'), (lambda x: -.80+.17*math.sin(x*3.4+2.2)+.05*math.sin(x*9), '#3E6E72'), (lambda x: -.98+.12*math.sin(x*2.6-.6), '#2F6A50'))
    for i, (f, c) in enumerate(H_): z = y-.009-.003*i; evh_shape(mb, [(x, -h) for x in (-w/2, w/2)]+[(x, f(x)) for x in X_[::-1]], z, c); tube(mb, [(x, z-.002, f(x)) for x in X_], .0045, col=g45_GOLD, n=5, reg=PLASTER, k=1)
    for j in range(6): f = lambda x, j=j: -1.07-.072*j+.10*math.sin(x*2.6-.6)*(1-j*.13)+.020*math.sin(x*7+j); z = y-.018-.002*j; evh_shape(mb, [(x, -h) for x in (-w/2, w/2)]+[(x, f(x)) for x in X_[::-1]], z, ('#7E9A4A', '#A8B45A', '#5E8A4A', '#C9BC62', '#6E9450', '#8EA652')[j]); tube(mb, [(x, z-.002, f(x)) for x in X_], .0035, col='#EAD79A', n=4, reg=PLASTER, k=1)
    for cx, cz, s in ((-.52, -.22, 1), (.62, -.80, .8), (-.12, -.72, .7)): [evh_shape(mb, evh_ell(cx+dx*s, cz+dz*s, r*s, r*s*.55, 16), y-.031-.001*q, '#EADFC6') for q, (dx, dz, r) in enumerate(((-.10, 0, .09), (.02, .03, .11), (.13, -.005, .08)))]
    mb.cls = o; [box(mb, R, (0, y-.012, z), (w+.03, .044, .05), g45_LACQ, 0, bev=.006) for z in (-.022, -h+.02)]; [box(mb, R, (s_*(w/2), y-.012, -h/2), (.045, .044, h), g45_LACQ, 2, bev=.006) for s_ in (-1, 1)]; rod(mb, (-w/2-.12, y, .035), (w/2+.12, y, .035), .022, '#4A241A'); [soft(mb, (s_*(w/2+.13), y, .005), (.06, .06, .06), g45_GOLD, 2, 0, 12, 8) for s_ in (-1, 1)]
    [tube(mb, [(x, y, .03), (x, y-.02, -.02)], .008, col='#C93A2A', n=5, reg=PLASTER, k=1) for x in (-.6, 0, .6)]; [(tube(mb, [(s_*(w/2+.13), y-.01, 0), (s_*(w/2+.135), y-.015, -.30)], .006, col='#C93A2A', n=5, reg=PLASTER, k=1), soft(mb, (s_*(w/2+.135), y-.015, -.44), (.045, .045, .15), '#C93A2A', 2.6, .08, 9, 7)) for s_ in (-1, 1)]; return mb
def ev_teahouse(R):
    """Si entra sulla passatoia rossa: a sinistra la caldaia che canta, a destra le stuoie davanti alla valle, nell'angolo gli strumenti di stasera."""
    rm = Room('ev_teahouse'); X, Y, h = 4.45, 3.40, 2.92; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); wd = '#8E3E2A'; F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); dx = 1.55; O = (3.75, 4.3, .92, 1.62)     # apertura: centro lungo la parete, larghezza, davanzale, altezza
    fl_planks(b, R, B, .26, ('#6E4630', '#7A4E34', '#644028', '#805638'), 'y'); rim(rm, R, B, None, '#8E8A90')
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            if g == 'WallRight':
                t, w, z, H = O
                for a, c in ((0, t-w/2), (t+w/2, W)):
                    with put(m, a, 0, 0): vale_plaster(m, R, c-a, h, wood=wd, n=1, dado=.34, brace=False)
                with put(m, t-w/2, 0, 0): vale_plaster(m, R, w, z, wood=wd, n=3, dado=.34, brace=False)
                box(m, R, (t, -.02, h-.17), (w+.4, .24, .34), wd, 0, bev=.03); box(m, R, (t, -.10, z), (w+.35, .42, .085), '#8E5C34', 0, bev=.022); [box(m, R, (t+s_*(w/2+.05), -.05, h/2), (.24, .26, h), wd, 2, bev=.03) for s_ in (-1, 1)]; box(m, R, (t+w*.16, -.04, z+H/2+.02), (.16, .18, H), wd, 2, bev=.022)
                with put(m, t, .10, z): panorama(m, R, w, H)
                [curve_seg(m, R, (t+s_*(w/2-.08), -.05, h-.78), (t+s_*(w/2-.12), -.05, h-.42), (t+s_*(w/2-.56), -.05, h-.32), (.10, .10), wd) for s_ in (-1, 1)]
            else: vale_plaster(m, R, W, h, '#EADCB8', wd, 4, dado=.34, brace=g != 'WallFront')
            if g == 'WallBack': lattice_window(m, R, 2.35, 1.30, 1.0, 1.0)
            if g == 'WallFront': door_in(m, R, X-dx, 1.16, 2.12, VERMV, False, JADEV); [lattice_window(m, R, t, 1.02, 1.05, 1.15, JADEV, (3, 3)) for t in (1.05, 5.55)]
    beams_ceiling(rm, R, -X, X, -Y, Y, h, 7, wd, ('#6E4A32', '#7A5438', '#62402A'))
    ix, iy = -2.78, .62; m = p_g45_kettle_island(R, h); rm.put(m, ix, iy, 0, solid=False); [rm.col.append((Matrix.Translation((ix, iy, 0)) @ Matrix.Rotation(a, 4, 'Z'), [.80, -.21, 0], [1.34, .21, .96])) for a in (1.70*q/4 for q in range(-4, 5))]; rm.col.append((Matrix.Translation((ix+1.06, iy, 0)), [-.42, -.42, 0], [.42, .42, 1.9]))
    rm.put(p_tea_wall(R, 3.05, 2.06), -X+.05, iy, 90); on_wall(rm, F, 'WallBack', p_logs(R, .75, 3), .62, out=.06, solid=.9); rm.put(p_big_jar(R, .80, .30, '#4E6E66'), -X+1.42, Y-.42)
    on_wall(rm, F, 'WallFront', p_g45_moon_silk(R), 7.62, 2.46, .04, False); rm.put(p_rug_round(R, 1.02, ('#2E4668', '#D9B45A', '#3E6E72', '#8E3E2A')), -3.22, -2.30, 0, .004, solid=False)     # l'angolo dei musicanti
    rm.put(p_g45_zither(R), -3.12, -2.42, 28); rm.put(p_g45_drum(R), -3.98, -1.55, 0, solid=.9); m = MB(); prop(m, 'instrument', 'g45_moon_lute', g45_moon_lute, 0, 0, 0, 0); rm.put(m, -2.02, -2.98, 168, solid=False); rm.box((-2.2, -3.12, 0), (-1.84, -2.86, .9))
    for x, y, a, c in ((-3.40, -2.92, 28, '#A8342E'), (-3.62, -2.02, 60, '#3E6E72')): m = MB(); pad(m, R, 0, 0, 0, .46, .46, c, 0, g45_GOLD, .11); prop(m, 'instrument', 'g45_flute', g45_flute, 0, 0, .112, 24) if c != '#A8342E' else None; rm.put(m, x, y, a, .012, solid=False)
    vale_mats(rm, R, 3.30, -.62, 1, 4, JADEV)                                                            # le stuoie davanti alla valle
    for k, (tx, ty) in enumerate(((3.36, -1.62), (3.36, .30))):
        m = p_g45_moon_table(R, .50, .33, ('#A8342E', '#2F5E56')[k]); prop(m, *(('toy', 'g45_terraces', g45_terrace_game) if k == 0 else ('picture', 'g45_valley', g45_valley_sketch)), (.0, -.03)[k], (0, -.06)[k], .333, (20, -80)[k]); [cup(m, x, y, .333, c) for x, y, c in (((.33, .22, '#EDE4D0'), (-.34, -.18, '#C9D8D2')) if k == 0 else ((.30, -.26, '#E0CFA8'),))]; g45_teapot(m, R, (-.28, .24)[k], (.27, .32)[k], .333, ('#4E7A6E', '#A8342E')[k], .95, 30+90*k); rm.put(m, tx, ty, 0)
        for a, c, d in (((90, '#A8342E', '#E6C98A'), (182, '#2F6E6A', '#E6D3A8'), (268, '#D9A84A', '#8E3E2A'), (2, '#4E5A8E', '#E6D3A8')) if k == 0 else ((90, '#A8342E', '#E6C98A'), (182, '#2F6E6A', '#E6D3A8'), (2, '#D9A84A', '#8E3E2A'))): m = MB(); pad(m, R, 0, 0, 0, .50, .50, c, 0, d, .12); rm.put(m, tx+.80*math.cos(math.radians(a)), ty+.80*math.sin(math.radians(a)), a+R.uniform(-9, 9), .028, solid=False)
    for k, (tx, ty, a) in enumerate(((.10, 1.18, 20), (-.55, -1.72, 65))):
        m = p_round_table(R, .52, .74, '#7E4630'); tea_things(m, R, .74, k); rm.put(m, tx, ty, a, solid=.78)
        for i in range(3): t = math.radians(a+45+120*i); rm.put(p_woven_stool(R), tx+.78*math.cos(t), ty+.78*math.sin(t), a+45+120*i+R.uniform(-8, 8))
    rm.put(p_rug(R, 3.5, .98, ('#7E2620', '#D9B45A', '#9E3426', '#E2C47A', '#6E1E1A')), 1.55, -1.10, 90, .003, solid=False)
    on_wall(rm, F, 'WallBack', p_stairs(R, 2.7, h, .95, '#6E3826'), 6.05, out=.12); rm.col.pop(); rm.info['stair'] = [[-X+6.05+1.37, Y-.60, 0], [-X+6.05-1.33, Y-.60, h], .9]
    m = MB(); plant(m, R, 0, 0, 0, 1.5, '#D9533F', 1.8); on_wall(rm, F, 'WallRight', m, 6.28, out=.34, solid=.7)
    for t in (1.75, 5.75): m = MB(); [trailing(m, R, dx_, .02, .0, .85, 2) for dx_ in (-.30, 0, .30)]; on_wall(rm, F, 'WallRight', m, t, .98, .30, False)
    m = MB(); box(m, R, (0, 0, 0), (1.75, .045, .045), wd, 0, bev=.01); [drape_at(m, x, .66, 1.02, c, x*7) for x, c in ((-.42, VERMV), (.42, JADEV))]; on_wall(rm, F, 'WallRight', m, 2.35, h-.40, .20, False)
    m = MB(); prop(m, 'boots', 'g45_guest', lambda o, Q: boots(o, Q, 0, 0, 0, '#5E3E2A', 0), 0, 0, 0, 0); rm.put(m, 2.18, -.42, 82, 0, solid=False); on_wall(rm, F, 'WallFront', p_charm(R, .95), X-dx+.98, 2.15, .06, False); on_wall(rm, F, 'WallFront', p_pegs(R, .8, ((-.2, .32, .9, '#4E5E7E'), (.18, .3, .8, '#8A6A48'))), X-dx-.95, 1.80, .06, False)
    RED, AMB = ('#C9442E', '#FFB45E', '#FFE2A0'), ('#D98A2E', '#FFD27A', '#FFEFC0')                                                    # lampioncini rossi al posto delle lanterne della bottega
    for x, y, d, r, H, c, e in ((-.62, -1.55, .30, .20, .44, RED, 1.9), (.10, 1.10, .16, .22, .48, RED, 1.9), (3.05, -1.45, .22, .19, .42, AMB, 1.5), (3.10, .55, .12, .17, .36, RED, 1.3), (-3.05, -2.15, .34, .17, .36, AMB, 1.5)): rm.put(p_pleat_lantern(R, d, r, H, c), x, y, 0, h-.17, 'Ceiling', False); rm.light('omni', (x, y, h-.17-d-H-.24), '#FFB45E', e, 5.)
    rm.put(p_pleat_lantern(R, .46, .13, .28, AMB), -.98, -1.30, 0, h-.17, 'Ceiling', False); rm.light('omni', (ix+1.75, iy, .38), '#FF8A3A', 2.2, 4.4, True); rm.light('omni', (ix-.35, iy, 2.15), '#FFBE78', 1.2, 3.4)
    rm.exits += [dict(to='outside', at=[dx, 0, Y-.14]), dict(to='ev_teahouse_up', at=[-X+6.05-1.33, h, -(Y-.60)])]; rm.info.update(size=[2*X, 2*Y, h], spawn=[dx, .05, Y-.62], cam='corner', sky=1.9); rm.ampia = True; return rm
ROOMS.update(ev_teahouse=ev_teahouse); THEME_OF.update(ev_teahouse='g45_tea')
# ---------- casa della tessitura: il telaio alto riempie la stanza
g45_VALE = ('#2F6A50', '#5E9450', '#A8BC5C', '#E2C46A', '#5E9450', '#2F6A50', '#4E86A8', '#EADFC0')
def g45_vale_cell(i, j, n):
    """Il motivo della casa: terrazze che salgono e scendono, un filo d'oro ogni tanto, l'orlo rosso."""
    if i in (0, n-1): return g45_LACQ
    if i in (1, n-2): return '#E6D3A8'
    q = abs((i*2+3) % 12-6)//2; return g45_VALE[((j+q)//2) % 8] if (j+q) % 16 else '#C9442E'
def g45_weave(mb, f, n, m, cell, q=.003):
    """Tessuto a punti: cell(i, j) = tinta; i punti vicini uguali diventano un solo riquadro."""
    for j in range(m):
        i = 0
        while i < n:
            a, c = i, cell(i, j)
            while i < n and cell(i, j) == c: i += 1
            sheet_cell(mb, f, a/n, i/n, j/m, (j+1)/m, c, q)
def p_g45_draw_loom(R, W=1.50, H=2.50):
    """Telaio a tiro: davanti la tela con le terrazze a meta', in mezzo i licci, sopra la torre con le corde che ricordano il disegno e scendono di lato in mazzi annodati. Chi tesse siede a -Y."""
    mb = MB(); c, c2 = '#8A5230', '#A06A3E'; x_ = W/2
    for sx in (-1, 1):
        for y, h in ((-.86, .98), (.06, H), (.60, H), (1.06, 1.16)): box(mb, R, (sx*x_, y, h/2), (.10, .11, h), c, 2, bev=.016)
        for z, a, b_ in ((.26, -.90, 1.10), (.76, -.90, 1.10)): seg(mb, R, (sx*x_, a, z), (sx*x_, b_, z), (.075, .10), c2, .012)
        for z in (1.62, H-.06): seg(mb, R, (sx*x_, .0, z), (sx*x_, .66, z), (.08, .10), c2, .012)
        curve_seg(mb, R, (sx*x_, -.80, .92), (sx*x_, -.05, 1.0), (sx*x_, .04, 1.72), (.06, .07), c2, 6)
    for y, z in ((.06, H-.02), (.60, H-.02), (.06, 1.62), (.60, 1.62)): seg(mb, R, (-x_-.08, y, z), (x_+.08, y, z), (.08, .10), c, .014)
    [soft(mb, (s_*(x_+.10), y, H-.055), (.07, .09, .09), g45_GOLD, 2.3, 0, 10, 7) for s_ in (-1, 1) for y in (.06, .60)]
    for y, z, r, cc in ((-.86, .90, .050, c2), (-.62, .40, .055, c2), (1.06, 1.06, .060, c2), (1.06, .52, .120, '#C9A46A')): rod(mb, (-x_-.10, y, z), (x_+.10, y, z), r, cc, n=16, reg=W_PAINT[1])
    [rod(mb, (-.60, y, z), (.60, y, z), r, cc, n=18) for y, z, r, cc in ((1.06, .52, .150, '#EADFC6'), (-.62, .40, .115, '#5E9450'))]; [rod(mb, (s_*.60, -.62, .40), (s_*.54, -.62, .40), .117, g45_LACQ, n=18) for s_ in (-1, 1)]
    w = .60; fell = -.24; f = lambda u, v: Vector((lerp(-w, w, u), lerp(-.915, fell, v), .952)) if v > 0 else Vector((lerp(-w, w, u), -.915, .952)); g45_weave(mb, f, 30, 22, lambda i, j: g45_vale_cell(i, j, 30))
    g45_weave(mb, lambda u, v: Vector((lerp(-w, w, u), lerp(-.735, -.918, v), lerp(.42, .945, v))), 30, 14, lambda i, j: g45_vale_cell(i, j-14, 30))
    for i in range(48):                                                                               # ordito: due passi aperti attorno ai licci
        x = lerp(-w+.01, w-.01, i/47); z1 = .955+(.055 if i % 2 else -.045); cc = g45_LACQ if i in (0, 1, 46, 47) else '#EFE6CE'; rod(mb, (x, fell, .953), (x, .10, z1), .0030, cc, n=3); rod(mb, (x, .10, z1), (x, 1.06, 1.12), .0030, cc, n=3); rod(mb, (x, 1.18, 1.05), (x, 1.205, .56), .0030, cc, n=3)
    [seg(mb, R, (s_*.70, -.14, .84), (s_*.70, .02, H-.10), (.030, .045), c2, .006) for s_ in (-1, 1)]; box(mb, R, (0, -.15, .872), (1.44, .055, .065), c, 0, bev=.012); box(mb, R, (0, -.14, 1.075), (1.44, .050, .060), c, 0, bev=.012); [rod(mb, (lerp(-w, w, i/36), -.146, .90), (lerp(-w, w, i/36), -.142, 1.05), .0032, '#D9B46A', n=3) for i in range(37)]
    for k, (y, cc) in enumerate(((.10, g45_LACQ), (.17, '#D9A03A'), (.24, '#2F6A50'), (.31, '#4E6A9A'), (.38, '#E6D3A8'))):      # licci
        dz = (.035 if k % 2 else -.035); [box(mb, R, (0, y, z+dz), (1.30, .018, .034), cc, 0, bev=.004) for z in (.70, 1.24)]; [rod(mb, (lerp(-w, w, (i+k*.2)/21), y, .71+dz), (lerp(-w, w, (i+k*.2)/21), y, 1.23+dz), .0028, cc, n=3) for i in range(22)]; [rod(mb, (s_*.42, y, 1.26+dz), (s_*.30, .20, 1.58), .004, ROPE, n=4) for s_ in (-1, 1)]; rod(mb, (0, y, .69+dz), (-.36+.18*k, -.20, .13), .004, ROPE, n=4); seg(mb, R, (-.36+.18*k, .62, .06), (-.36+.18*k, -.52, .11+.02*(k % 2)), (.075, .026), c2, .006)
    box(mb, R, (0, .50, 1.46), (1.26, .07, .024), '#D9B078', 0, bev=.004)                                 # la torre: tavoletta forata, corde, rullo, mazzi di lato
    for i in range(28): x = lerp(-w, w, i/27); cc = (g45_LACQ, '#E6D3A8', g45_LACQ, '#D9A03A')[i % 4]; rod(mb, (x, .50, 1.00), (x, .50, 1.46), .0030, '#EFE6CE', n=3); rod(mb, (x, .50, 1.47), (x*.62, .33, H+.03), .0042, cc, n=4); q = (i % 7-3)*.022; g_ = i//7; rod(mb, (x*.62, .33, H+.03), (x_+.10, .33, H+.035), .0036, cc, n=3); p = Vector((x_+.17, .06+.17*g_+q*.6, 1.12)); rod(mb, (x_+.10, .33, H+.035), p+Vector((0, 0, .55)), .0042, cc, n=4); rod(mb, p+Vector((0, 0, .55)), p-Vector((q*.3, q*.4, .20)), .0042, cc, n=4)
    rod(mb, (-x_-.02, .33, H+.012), (x_+.12, .33, H+.012), .020, '#D9B078', n=10)
    for g_ in range(4): p = Vector((x_+.17, .06+.17*g_, 1.12)); cc = (g45_LACQ, '#2F6A50', '#D9A03A', '#4E6A9A')[g_]; [lash(mb, tuple(p+Vector((0, 0, z))), .050-.02*(z < 0), (0, 0, 1), 3, .010, cc) for z in (.40, .12, -.14)]; soft(mb, tuple(p-Vector((0, 0, .34))), (.085, .085, .17), cc, 2.6, .10, 10, 8)
    with put(mb, 0, -1.27, 0): box(mb, R, (0, 0, .53), (1.16, .30, .055), c2, 0, bev=.014); [box(mb, R, (s_*.46, 0, .26), (.06, .26, .52), c, 2, bev=.012) for s_ in (-1, 1)]; pad(mb, R, 0, 0, .557, .52, .28, '#4E6A9A', 0, None, .07)
    prop(mb, 'tool', 'g45_shuttle', lambda m, Q: (soft(m, (0, 0, 0), (.30, .055, .036), '#8E4A2A', 2.0, 0, 20, 7), soft(m, (0, 0, .024), (.14, .030, .018), '#D9A03A', 3, 0, 14, 6), tube(m, [(.05, 0, .036), (.13, .05, .010), (.20, .03, .004)], .0018, col='#D9A03A', n=4, reg=PLASTER, k=3)), .20, -.52, .958, 14)
    return mb
def g45_draft(m, Q):
    """La carta del motivo: ogni quadretto un punto, colorato da chi tesseva prima; gli ultimi tre giri sono ancora vuoti."""
    n, k = 16, 14; w, h = .40, .35; box(m, Q, (0, -.003, h/2), (w+.05, .014, h+.05), '#7A4A2C', 0, bev=.004); evh_shape(m, [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)], -.0155, '#F2EAD6')
    for j in range(k-3):
        for i in range(n): x, z = -w/2+w*i/n, h*j/k; evh_shape(m, [(x+.0015, z+.0015), (x+w/n-.0015, z+.0015), (x+w/n-.0015, z+h/k-.0015), (x+.0015, z+h/k-.0015)], -.0162, g45_vale_cell(i, j, n))
    [box(m, Q, (0, -.0160, h*j/k), (w, .0008, .0014), '#B8A888', 0, bev=.0002) for j in range(k-2, k+1)]; tube(m, [(-.12, -.006, h+.02), (0, 0, h+.085), (.12, -.006, h+.02)], .003, col='#C93A2A', n=5, reg=PLASTER, k=1)
def p_g45_box_bed(R, w=2.16, d=1.18, H=2.02):
    """Il letto ad armadio di chi tesse: cassettoni sotto, arco intagliato davanti, tende tessute in casa raccolte ai lati, la mensola coi rocchetti in testata."""
    mb = MB(); c, c2 = '#2C6CA6', '#4488BE'; z0 = .46
    box(mb, R, (0, -d/2, .23), (w-.04, d-.05, .44), '#24527E', 0, bev=.012); box(mb, R, (0, -d/2, z0-.02), (w, d, .05), c2, 0, bev=.012); box(mb, R, (0, -d/2, .04), (w+.02, d+.02, .08), '#1E4266', 0, bev=.010)
    for i in range(3): x = w*((i+.5)/3-.5); box(mb, R, (x, -d-.004, .245), (w/3-.05, .030, .29), c2, 0, bev=.010); box(mb, R, (x, -d-.018, .245), (w/3-.13, .014, .21), c, 0, bev=.006); soft(mb, (x, -d-.038, .230), (.045, .030, .045), BRASS, 2, 0, 9, 6, reg=PLASTER)
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.035), y, z0+(H-z0)/2), (.075, .075, H-z0), c, 2, bev=.012) for y in (-.045, -d+.04)]; box(mb, R, (sx*(w/2-.03), -d/2, z0+.26), (.030, d-.12, .46), c2, 1, bev=.008)
    [box(mb, R, (lerp(-w/2+.10, w/2-.10, (i+.5)/7), -.022, z0+(H-z0)/2), ((w-.20)/7-.006, .024, H-z0-.04), ('#4E8EBE', '#5C9AC8', '#4482B2')[i % 3], 2, bev=.005) for i in range(7)]; box(mb, R, (0, -d/2, H+.015), (w+.14, d+.12, .05), c2, 0, bev=.016); box(mb, R, (0, -d-.03, H+.060), (w+.22, .10, .06), g45_LACQ, 0, bev=.018)
    n = 24; P = [(-w/2+.05, H-.01), (-w/2+.05, H-.34)]+[(lerp(-w/2+.10, w/2-.10, i/n), H-.34+.22*math.sin(math.pi*i/n)**.55) for i in range(n+1)]+[(w/2-.05, H-.34), (w/2-.05, H-.01)]
    for i in range(n): a, b_ = P[2+i], P[3+i]; q = [(a[0], a[1]), (b_[0], b_[1]), (b_[0], H-.01), (a[0], H-.01)]; cut_shape(mb, q, -d+.005, .030, c)
    tube(mb, [(x, -d+.004, z) for x, z in P[2:-2]], .014, col=g45_GOLD, n=6, reg=PLASTER, k=1); [soft(mb, (s_*x, -d+.002, H-.11-.02*k), (.085-.012*k, .024, .060), (g45_GOLD, g45_LACQ, '#5E9450')[k], 2, 0, 11, 6) for k, x in enumerate((.16, .27, .37)) for s_ in (-1, 1)]; soft(mb, (0, -d, H-.115), (.15, .030, .080), g45_LACQ, 2, 0, 16, 8); soft(mb, (0, -d-.012, H-.095), (.07, .020, .045), g45_GOLD, 2, 0, 12, 7)
    with put(mb, .02, -d/2-.01, z0+.005, 90): bedroll(mb, R, 0, 0, 0, .90, w-.30, ('#4E6A9A', '#EADFC0', '#A8342E', '#D9A03A', '#5E9450'))
    for s_ in (-1, 1):                                                                              # tende raccolte: larghe in alto, strette al laccio, aperte in fondo
        k = lambda v: .30+.70*abs(v-.42)**.9*1.5 if v > .42 else .30+.45*(.42-v)/.42; f = lambda u, v, s_=s_: Vector((s_*(w/2-.09-.40*u*min(1, k(v))), -d+.075+.030*math.sin(u*28+v*3)*min(1, k(v)+.2), lerp(z0+.03, H-.06, v))); g45_weave(mb, f if s_ < 0 else (lambda u, v, f=f: f(1-u, v)), 22, 16, lambda i, j, s_=s_: (g45_LACQ, '#8E2A22', g45_LACQ, '#D9A03A', g45_LACQ, '#EADFC0', g45_LACQ, '#8E2A22')[j % 8] if j % 8 in (3, 5) else (g45_LACQ if (i//2) % 2 else '#A83A2E'), .003); z = lerp(z0+.03, H-.06, .42); tube(mb, [(s_*(w/2-.05), -d+.03, z+.05), (s_*(w/2-.15), -d+.030, z-.01), (s_*(w/2-.23), -d+.070, z+.02)], .016, col=g45_GOLD, n=7, reg=PLASTER, k=4)
    x = w/2-.21; box(mb, R, (x, -d/2, 1.32), (.24, d-.20, .035), c2, 1, bev=.008); [turn(mb, [(0, 0, .7), (.030, 0, .8), (.030, .012, 1), (.020, .016, .8), (.034, .05, 1), (.020, .085, .8), (.030, .090, 1), (.030, .10, 1), (0, .10, .9)], cc, (x-.02, -.25-.12*i, 1.338), PLASTER, 14) for i, cc in enumerate((g45_LACQ, '#D9A03A', '#5E9450', '#4E6A9A', '#EADFC0', '#C9698A'))]; return mb
def p_g45_warp_board(R, w=1.34, h=.92):
    """L'orditoio a muro: il filo va avanti e indietro tra i pioli, un colore alla volta, e misura l'ordito della prossima pezza."""
    mb = MB(); c = '#8A5230'; [box(mb, R, (s_*w/2, -.030, 0), (.075, .055, h+.10), c, 2, bev=.012) for s_ in (-1, 1)]; [box(mb, R, (0, -.028, z), (w, .042, .065), c, 0, bev=.012) for z in (-h/2, h/2)]; n = 7; zz = lambda i: h/2-.10-(h-.20)*i/(n-1); pg = [(s_*(w/2), zz(i)) for i in range(n) for s_ in (-1, 1)]
    [(rod(mb, (x, -.05, z), (x, -.155, z+.006), .014, '#D9B078', n=9, reg=W_PAINT[1]), soft(mb, (x, -.158, z-.012), (.036, .024, .036), '#D9B078', 2, 0, 9, 6)) for x, z in pg]
    for k, cc in enumerate((g45_LACQ, '#D9A03A', '#EADFC0', '#5E9450', '#4E6A9A')):
        P = []
        for i in range(n-1): s_ = -1 if i % 2 == 0 else 1; P += [(s_*(w/2+.018), zz(i)+.012), (-s_*(w/2+.018), zz(i+1)+.012)]
        for (x0, za), (x1, zb) in zip(P, P[1:]): y = -.074-.015*k; [rod(mb, (x0, y-.005*q, za+.004*q), (x1, y-.005*q, zb+.004*q), .0032, cc, n=3) for q in (0, 1)]
    box(mb, R, (0, -.10, -h/2-.045), (w*.62, .17, .030), c, 0, bev=.006); [(turn(mb, [(0, 0, .7), (.052, 0, .8), (.046, .08, 1), (.020, .155, 1), (0, .16, .9)], cc, (-.36+.18*i, -.105, -h/2-.030), PLASTER, 14, wob=.04)) for i, cc in enumerate((g45_LACQ, '#D9A03A', '#EADFC0', '#5E9450', '#4E6A9A')) if i != 1]
    prop(mb, 'spool', 'g45_gold', lambda m, Q: (turn(m, [(0, 0, .7), (.030, 0, .8), (.030, .010, 1), (.014, .012, .8), (.014, .078, .8), (.030, .080, 1), (.030, .090, 1), (0, .090, .9)], '#8A5230', reg=W_PAINT[1], n=16), turn(m, [(.014, .013, .7), (.026, .020, 1), (.027, .045, 1.05), (.026, .070, 1), (.014, .077, .8)], '#E2A83A', reg=PLASTER, n=16)), -.18, -.105, -h/2-.030, 0); return mb
def p_g45_cloth_rail(R, L=1.72):
    """Le pezze finite sulla stanga di lacca, pronte per il mercato: terrazze, rombi, righe."""
    mb = MB(); rod(mb, (-L/2, -.17, 0), (L/2, -.17, 0), .026, g45_LACQ, n=12); [(seg(mb, R, (s_*(L/2-.10), 0, -.02), (s_*(L/2-.10), -.17, 0), (.045, .045), '#6A442C', .008), soft(mb, (s_*(L/2+.01), -.17, -.035), (.07, .07, .07), g45_GOLD, 2, 0, 12, 8)) for s_ in (-1, 1)]
    D = (lambda i, j: g45_vale_cell(i, j, 14), lambda i, j: g45_LACQ if (abs(i-6.5)+abs(j % 12-6)) % 6 < 2 else ('#E6D3A8' if (abs(i-6.5)+abs(j % 12-6)) % 6 < 3 else '#34507A'), lambda i, j: ('#E2B24A', '#E2B24A', '#A8342E', '#EADFC0', '#5E9450', '#EADFC0', '#A8342E')[j % 7])
    for k, (x, l) in enumerate(((-.54, 1.05), (.0, .86), (.54, .98))):
        f = lambda u, v, x=x, l=l: Vector((x+.44*(u-.5)*(1-.04*math.sin(math.pi*v)), -.17-.030-.016*math.sin(u*9+x*5)*(1-v), lerp(-l, .012, v))); g45_weave(mb, f, 14, 28, D[k]); g = lambda u, v, x=x: Vector((x+.44*(u-.5), -.17+.030*math.cos(math.pi*(1-v))*-1, .012+.018*math.sin(math.pi*v))); g45_weave(mb, g, 1, 5, lambda i, j, k=k: ('#5E9450', '#34507A', '#E2B24A')[k])
        [rod(mb, (x-.205+.41*i/13, -.203-.016*math.sin((i/13)*9+x*5), -l), (x-.205+.41*i/13, -.205-.016*math.sin((i/13)*9+x*5), -l-.06), .0045, (g45_LACQ, '#E6D3A8')[i % 2], .002, 4) for i in range(14)]
    return mb
def p_g45_bolts(R, w=1.25):
    """La mensola delle pezze arrotolate, accanto alla panca: stoffa finita sotto, tinte della prossima sopra."""
    mb = MB(); c = '#7A4A2E'
    for z, d in ((0, .30), (.36, .26)): box(mb, R, (0, -d/2, z), (w, d, .035), c, 0, bev=.008); [seg(mb, R, (s_*w*.40, -.02, z-.20), (s_*w*.40, -d+.05, z-.02), (.035, .04), c, .006) for s_ in (-1, 1)]
    for z, n, r, C_ in ((.018, 5, .082, ('#2F6A50', '#C93A2A', '#E2B24A', '#34507A', '#5E9450')), (.378, 6, .066, ('#EADFC0', '#C9698A', '#4E86A8', '#D9702A', '#7A4E8E', '#A8BC5C'))):
        for i in range(n):
            x = w*((i+.5)/n-.5); cc = C_[i]; q = tuple_hex(cc, .72); rod(mb, (x, -.015, z+r), (x, -.235, z+r), r, cc, n=16); rod(mb, (x, -.236, z+r), (x, -.262, z+r), .016, '#D9B078', n=8)
            for rr in (.35, .62, .88): ring_rod(mb, (x, -.236, z+r), r*rr, .0035, q, 14, 'y')
            tube(mb, [(x+r*.98, -.03, z+r), (x+r*1.02, -.03, z+r*.5), (x+r*.9, -.03, z+.004)], .004, col=q, n=4, reg=PLASTER, k=2); [ring_rod(mb, (x, y, z+r), r*1.01, .005, g45_GOLD if i % 2 else '#EFE6CE', 16, 'y') for y in (-.06, -.19)]
    return mb
def g45_first_ribbon(m, Q):
    """Il primo nastro tessuto da mani piccole: storto, un punto saltato, tenuto in cornice come i broccati."""
    w, h = .20, .52; box(m, Q, (0, -.008, h/2), (w, .012, h), '#EADFC6', 2, bev=.001); [box(m, Q, (s_*w/2, -.014, h/2), (.028, .030, h+.028), '#3E6080', 2, bev=.005) for s_ in (-1, 1)]; [box(m, Q, (0, -.014, z), (w+.04, .032, .028), '#3E6080', 0, bev=.005) for z in (0, h)]
    f = lambda u, v: Vector((.085*(u-.5)*(1+.16*math.sin(v*11)+.08*math.sin(v*23))+.014*math.sin(v*7), -.018, .05+.42*v)); g45_weave(m, f, 6, 24, lambda i, j: '#EADFC6' if (i, j) in ((3, 9), (4, 9), (2, 16)) else (g45_LACQ, '#D9A03A', '#4E6A9A', '#5E9450')[(j//(2+(j > 12))) % 4], .0016); [rod(m, (-.02+.012*i, -.018, .05), (-.024+.015*i, -.018, .026), .002, '#D9A03A', n=4) for i in range(4)]
def g45_yarn(col):
    """Gomitolo a giri incrociati."""
    def f(m, Q): r = .062; soft(m, (0, 0, 0), (2*r, 2*r, 2*r), tuple_hex(col, .85), 2, 0, 14, 9); [tube(m, [tuple(Vector((0, 0, r))+(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b_, 3, 'X') @ Vector((r*1.02*math.cos(t), r*1.02*math.sin(t), 0)))) for t in (.5236*i for i in range(13))], .0045, col=col, n=4, reg=PLASTER, k=1) for a, b_ in ((0, .5), (.7, 1.0), (1.5, .8), (2.3, 1.2), (3.0, .6), (.3, 1.5))]; tube(m, [(r, 0, .02), (.12, .03, .004), (.17, -.02, .004), (.21, .02, .004)], .003, col=col, n=4, reg=PLASTER, k=3)
    return f
def p_g45_skein_pegs(R, w=.46):
    """Assicella coi pioli: le matasse d'indaco e di robbia appena strizzate finiscono di asciugare accanto alle pezze. Origine ai pioli."""
    mb = MB(); box(mb, R, (0, -.022, .02), (w, .036, .085), '#5E3A24', 2, bev=.008)
    for x, c, L in ((-.12, '#2E4A86', .60), (.11, '#A8342E', .52)): rod(mb, (x, -.03, .012), (x, -.165, .030), .012, '#A8744A', n=8); hank(mb, R, x, .012, L, c, 10, .072)
    return mb
def ev_weaver_house(R):
    """Lana e seta girano la stanza: ruota, orditoio, telaio, stanga delle pezze. Si mangia sul tappeto e si dorme dietro le tende."""
    rm = Room('ev_weaver_house'); X, Y, h, zr = 3.15, 2.75, 2.6, 4.3; D = X+1.10
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, VERMV, '#6E4628', 'outside')], [('WallFront', 1.45, 1.05, 1.1, 1.1, VERMV), ('WallLeft', 1.5, 1.1, .95, .95, VERMV)], '#4A2E20', {'*': '#4A6CB0', 'WallBack': '#3E60AC'}, floor='x', fcol=('#9A6A44', '#8A5C3A', '#A8784E', '#7E5434'), top='x', zr=zr, n=4)
    on_wall(rm, F, 'WallBack', p_vale_range(R, 1.9, .80, .78, '#8E5238', True, h, False), 1.25, out=.03); on_wall(rm, F, 'WallRight', p_skein_rack(R), 1.95, out=.14); on_wall(rm, F, 'WallLeft', p_spinning_wheel(R), 2.75, out=.36)
    rm.put(p_rug(R, 2.5, 1.6, ('#4E6480', '#E0C890', '#A8402E', '#8AA0B0', '#5E7894')), -.85, -.45, 0, .003, solid=False); rm.put(p_low_table_ev(R, .95, .68), -.95, -.45, 6); cushions(rm, R, -.95, -.45, .85, .70, (5, 95, 185, 275), ('#B8402C', '#E4D4AE', '#4E6A8E', '#D8B26A'))
    on_wall(rm, F, 'WallFront', p_pegs(R, .7, ((-.16, .32, .9, '#7A3E4A'), (.17, .3, .8, '#4E6A5E'))), D+.95, 1.8, .06, False); flower_pot(rm, R, F, 'WallLeft', .50, .50, '#E2A03A'); on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 1), 2.75, 2.3, .03, False)
    ridge_lights(rm, R, ((-.95, -.45, h+.05, .20), (.55, .75, h+.05, .18), (.95, -2.05, h+.05, .10)), .92); rm.light('omni', (-X+1.25, 1.55, .7), '#FF8A3A', 2.2, 5., True); return rm
ROOMS.update(ev_weaver_house=ev_weaver_house); THEME_OF.update(ev_weaver_house='g45_weave')
@enrich('ev_weaver_house')
def _(rm, R, F):                                                                                        # misure finali: 7,24 x 6,32
    X, Y = 3.62, 3.16; place_at(rm, p_g45_draw_loom(R), 2.35, -1.10); place_at(rm, p_g45_box_bed(R), 2.36, Y-.18); place_at(rm, p_g45_warp_board(R), -X+.05, .16, 90, 1.68, 'WallLeft', False); place_at(rm, p_g45_cloth_rail(R, 1.62), .37, -Y+.05, 180, 2.02, 'WallFront', False)
    m = MB(); prop(m, 'chart', 'g45_draft', g45_draft, 0, 0, 0, 0); place_at(rm, m, .95, Y-.05, 0, 1.30, 'WallBack', False); m = MB(); prop(m, 'keepsake', 'g45_ribbon', g45_first_ribbon, 0, 0, 0, 0); place_at(rm, m, .52, Y-.05, 0, 1.26, 'WallBack', False)
    m = p_rice_basket(R, .27, .30, False, '#C9698A'); [soft(m, (.13*math.cos(a), .13*math.sin(a), .255), (.12, .12, .12), c, 2, .03, 12, 8) for a, c in ((0, g45_LACQ), (1.26, '#D9A03A'), (2.5, '#5E9450'), (3.8, '#4E6A9A'), (5.0, '#EADFC0'))]; place_at(rm, m, .30, -Y+.38, solid=.85)
    for k, c, x, y in ((0, '#D9A03A', .78, -2.62), (1, '#4E6A9A', -2.35, .92), (2, '#A8342E', 1.05, -.15)): m = MB(); prop(m, 'ball', f'g45_{k}', g45_yarn(c), 0, 0, 0, 0); place_at(rm, m, x, y, 70*k, .004, solid=False)
    place_at(rm, p_g45_bolts(R), X-.05, -1.95, -90, 1.42, 'WallRight', False); place_at(rm, p_g45_skein_pegs(R), X-.05, -2.80, -90, 1.96, 'WallRight', False)
# ---------- casa sul pendio: due fuochi, uno cuoce e uno scalda il letto
def p_g45_kang_duct(R, L=1.12, d=.80, h=.45):
    """Il condotto di sasso che porta il fumo caldo dalla vasca sotto il letto-panca: serranda di legno per dosare il tepore, sportellino della cenere, i panni ad asciugare sopra."""
    mb = MB()
    with tint(mb, '#5E565A'): quad(mb, [(-L/2, -d+.06, 0), (L/2, -d+.06, 0), (L/2, -d+.06, h-.05), (-L/2, -d+.06, h-.05)], PLASTER, .6)
    with put(mb, 0, -d+.08, 0), tint(mb, ROCKV): stone_field(mb, R, -L/2, L/2, -.02, h-.06, .12, row=(.13, .17), wd=(.18, .36))
    n = 3; [tile(mb, R, rect_poly(-L/2+L*i/n, -L/2+L*(i+1)/n, -d-.05, 0), R.choice(('#8E8A94', '#A09AA2', '#AAA49E')), S_PAINT, h, bev=.028, h=.09, gap=.008) for i in range(n)]
    box(mb, R, (-.16, -d+.12, h+.10), (.30, .030, .26), '#7A4E2C', 2, bev=.006); [box(mb, R, (-.16+s_*.17, -d+.12, h+.07), (.045, .055, .17), '#5E3A22', 2, bev=.008) for s_ in (-1, 1)]; tube(mb, [(-.22, -d+.10, h+.225), (-.16, -d+.09, h+.285), (-.10, -d+.10, h+.225)], .010, col=IRONC, n=7, reg=PLASTER, k=3)
    box(mb, R, (.26, -d-.055, .20), (.20, .030, .20), '#4A4746', 2, bev=.006); rod(mb, (.31, -d-.07, .20), (.31, -d-.105, .20), .009, BRASS); [soft(mb, (.175, -d-.062, z), (.03, .025, .04), IRONC, 2, 0, 7, 5) for z in (.12, .25)]
    folded_stack(mb, R, .30, -.30, h+.006, 3, .34, .28, PADS); return mb
def p_g45_clay_flue(R, H=3.1):
    """La canna del letto-panca: il fumo ha gia' ceduto il calore e sale dall'angolo lontano dal fuoco."""
    mb = MB(); turn(mb, [(.155, 0, .7), (.150, .06, .9), (.120, .16, 1), (.112, H*.5, 1), (.106, H, .9)], '#B06A48', reg=PLASTER, n=18, wob=.04); [turn(mb, [(.112, z-.022, .7), (.134, z, 1), (.112, z+.022, .8)], '#8E5038', reg=PLASTER, n=18) for z in (.55, 1.15, 1.75)]; return mb
def p_g45_pit_hood(R, bx=.46, by=.53, z0=1.27, z1=1.80, dy=.24, yw=1.02, xd=.70, zd=.45):
    """Cappa di terracotta sopra la vasca: raccoglie il fumo e lo manda, lungo la parete, dentro il condotto del letto. Origine al centro della vasca; yw = asse della canna, xd e zd = dove entra nel condotto."""
    mb = MB(); r = .105
    def P(t, v, q=0.):
        c, s_ = math.cos(t), math.sin(t); k = max(abs(c), abs(s_))**.72; w = v**.80
        return Vector((lerp(bx*c/k, r*c, w)*(1-q), lerp(by*s_/k, r*s_, w)*(1-q)+dy*w, lerp(z0, z1, v)-q*.3*(1-v)))
    with tint(mb, '#B06A48'): sheet(mb, lambda u, v: P(6.2832*u, v), 40, 8, PLASTER, lambda u, v: .74+.26*v+.10*n3((u*7, v*3, 2.), 1.4), lambda u, v: (tri_wave(u*3), .1+.7*v))
    with tint(mb, '#3A2820'): sheet(mb, lambda u, v: P(6.2832*u, v*.98, .05), 32, 4, PLASTER, .7, flip=True)
    tube(mb, [P(6.2832*i/32, .0)+Vector((0, 0, .006)) for i in range(33)], .028, col='#8E5038', n=7, reg=PLASTER, k=1)
    L = [(0, dy, z1-.03), (0, dy+.02, z1+.10), (.02, yw-.26, z1+.20), (.10, yw-.04, z1+.24), (.24, yw, z1+.245), (xd-.20, yw, z1+.245), (xd-.05, yw, z1+.20), (xd, yw, z1+.06), (xd, yw, z1-.10), (xd, yw, zd)]; tube(mb, L, r*.94, col='#B06A48', n=14, reg=PLASTER, k=3)
    for z in (z1-.12, 1.12): turn(mb, [(r*.92, -.024, .7), (r*1.17, 0, 1), (r*.92, .024, .8)], '#8E5038', (xd, yw, z), PLASTER, 16)
    turn(mb, [(r*1.55, 0, .8), (r*1.5, .05, 1), (r*.95, .11, .9)], '#8E5038', (xd, yw, zd), PLASTER, 18, wob=.04); turn(mb, [(r*.92, -.03, .7), (r*1.2, 0, 1), (r*.92, .03, .8)], '#8E5038', (0, dy, z1), PLASTER, 18)
    zc = next(P(-1.5708, v/60).z for v in range(61) if P(-1.5708, v/60).y >= 0); ring_rod(mb, (0, 0, zc+.004), .036, .010, IRONC, 14); [tube(mb, [P(a, .42, -.02), P(a, .42, -.02)+Vector((0, 0, .05)), (.10*sg, .02, 2.64)], .009, col=IRONC, n=6, reg=PLASTER, k=2) for a, sg in ((.35, 1), (2.79, -1))]
    return mb
def p_g45_straw_mat(R, w=1.30, d=.80, c=('#D9BE7C', '#C4A25E'), b='#4E6A46'):
    """Stuoia di giunco intrecciata a spina, orlo di tela cucito."""
    mb = MB(); n, m = round(w/.055), round(d/.055); f = lambda u, v: Vector((w*(u-.5), d*(v-.5), .012+.003*n3((u*5, v*4, w), 1.)))
    g45_weave(mb, f, n, m, lambda i, j: c[((i+(j if (j//6) % 2 else -j)) % 6) // 3], .004); [box(mb, R, (0, s_*(d/2-.012), .012), (w+.012, .050, .013), b, 0, bev=.004) for s_ in (-1, 1)]; [box(mb, R, (s_*(w/2-.012), 0, .012), (.050, d, .012), b, 0, bev=.004) for s_ in (-1, 1)]
    return mb
def p_g45_kaki_curtain(R, w=1.62, n=12):
    """La tenda dei cachi: dodici file sbucciate a mano, in alto quelle di ieri ancora lucide, in basso quelle gia' brune con la loro polvere di zucchero. Origine alla trave."""
    mb = MB(); g45_cane(mb, (-w/2-.10, 0, -.12), (w/2+.10, 0, -.12), .024); [lash(mb, (s_*w*.40, 0, -.05), .055, (1, 0, 0), 4, .011) for s_ in (-1, 1)]; [rod(mb, (s_*w*.40, 0, .06), (s_*w*.40, 0, -.12), .010, ROPE, n=6) for s_ in (-1, 1)]
    for i in range(n):
        x = -w/2+w*(i+.5)/n; k = 9-(i*5+2) % 4; y = .035*(-1)**i; rod(mb, (x, 0, -.10), (x, y, -.16-.115*k), .0045, ROPE, n=4)
        for j in range(k): c = ('#F6983A', '#F69034', '#F4862C', '#F27C26', '#EE7222', '#EA6A20', '#E6621E', '#E25C1E', '#DE561E')[min(8, j+(i % 3))]; z = -.24-.115*j; a = 2.4*j+i; dx, dy = .016*math.cos(a), y*(j/k)+.016*math.sin(a); soft(mb, (x+dx, dy, z), (.078-.0025*j, .078-.0025*j, .072-.0022*j), c, 2.3, .06, 10, 6); soft(mb, (x+dx, dy, z+.062-.002*j), (.050, .050, .012), '#6E6A36', 1.2, .1, 8, 3)
    return mb
def g45_seed_terraces(m, Q):
    """La carta della famiglia: ogni terrazza e' una fila di semi incollati, riso, fagioli, miglio, te'; una e' rimasta nuda, e' quella che riposa quest'anno."""
    w, h = .66, .46; box(m, Q, (0, -.003, h/2), (w, .014, h), '#8E6A48', 0, bev=.002); [box(m, Q, (s_*w/2, -.018, h/2), (.036, .038, h+.036), '#5E3A24', 2, bev=.006) for s_ in (-1, 1)]; [box(m, Q, (0, -.018, z), (w+.05, .040, .036), '#5E3A24', 0, bev=.006) for z in (0, h)]; X_ = [lerp(-w/2+.02, w/2-.02, i/16) for i in range(17)]
    f = lambda j, x: .035+.062*j+.050*math.sin(x*6.2+.5+j*.18)*(.4+.12*j)
    evh_shape(m, [(x, f(6, x)) for x in X_]+[(X_[-1], h-.02), (X_[0], h-.02)], -.0158, '#A8C4D0')
    for j, (c, k, s) in enumerate((('#7A3A2A', 24, .021), ('#F2E8CC', 38, .013), ('#5E7E3E', 30, .016), ('#8E6A48', 0, 0), ('#E2B24A', 44, .010), ('#EDE2C4', 38, .013))):
        evh_shape(m, [(x, f(j, x)+.004) for x in X_]+[(x, f(j+1, x)-.004) for x in X_[::-1]], -.0158, tuple_hex(c, .78)); tube(m, [(x, -.017, f(j, x)) for x in X_], .0035, col='#4E3A2A', n=4, reg=PLASTER, k=1)
        for q in range(k): x = lerp(-w/2+.035, w/2-.035, (q+Q.uniform(.2, .8))/k); [soft(m, (x+Q.uniform(-.004, .004), -.018, lerp(f(j, x), f(j+1, x), t)-s*.3), (s, s*.6, s*.72), Q.choice((c, tuple_hex(c, 1.12), tuple_hex(c, .88))), 2, 0, 5, 3) for t in (.30, .68)]
    [soft(m, (.20+.016*math.cos(a), -.018, h-.075+.016*math.sin(a)), (.016, .010, .016), '#D9702A', 2, 0, 6, 4) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]; tube(m, [(-.20, -.008, h+.014), (0, 0, h+.10), (.20, -.008, h+.014)], .004, col=ROPE, n=5, reg=PLASTER, k=1)
def g45_top(m, Q):
    """Trottola di bosso a fasce e la sua cordicella."""
    with put(m, 0, 0, .038, 0, 0, 62): turn(m, [(0, -.058, .7), (.006, -.050, .9), (.016, -.030, 1), (.046, .004, 1), (.050, .016, 1.05), (.040, .026, 1), (.012, .030, .9), (.007, .064, 1), (0, .066, 1)], '#D9A45E', reg=W_PAINT[1], n=24); turn(m, [(.0475, .0045, 1), (.0512, .010, 1), (.0505, .017, 1)], '#B8402C', reg=PLASTER, n=24); turn(m, [(.030, -.0155, 1), (.038, -.005, 1)], '#3E7A4E', reg=PLASTER, n=24)
    tube(m, [(.06, .03, .004), (.10, .08, .004), (.04, .11, .004), (-.04, .08, .004), (-.10, .10, .004), (-.13, .05, .004)], .0032, col='#C9A46A', n=5, reg=PLASTER, k=4)
def g45_years(m, Q):
    """Il filo degli anni: un nodo per ogni raccolto e appeso al nodo cio' che quell'anno ha dato, un guscio, un campanellino, un nocciolo, un bottone."""
    box(m, Q, (0, -.020, .60), (.36, .040, .045), '#7A4E2C', 0, bev=.010); C_ = ('#C93A2A', '#D9A84A', '#3E7A4E', '#E6D3A8', '#4E6A8E')
    for i in range(4):
        x = -.126+.084*i; k = (6, 7, 5, 3)[i]; tube(m, [(x, -.045, .60), (x+.006, -.046, .60-.078*k), (x, -.046, .575-.078*k-.04)], .0045, col=C_[0], n=5, reg=PLASTER, k=3); soft(m, (x, -.048, .605), (.022, .022, .022), C_[1], 2, 0, 8, 5)
        for j in range(k): z = .53-.078*j; soft(m, (x+.001*j, -.046, z), (.022, .020, .018), C_[0], 2, .05, 8, 5); t = (i*3+j) % 4; (soft(m, (x, -.054, z-.040), (.036, .026, .034), ('#EADBB8', '#8E5A34', '#5E7A46', '#D98A3A')[(i+j) % 4], 2, .06, 9, 6) if t < 2 else turn(m, [(0, 0, .8), (.018, .002, 1), (.013, .022, 1), (.004, .030, 1), (0, .030, 1)], BRASS, (x, -.052, z-.036), PLASTER, 12) if t == 2 else ring_rod(m, (x, -.052, z-.022), .014, .004, C_[2+(i+j) % 3], 12, 'y'))
def p_g45_peeling(R):
    """Il lavoro di stasera: il cesto dei cachi da sbucciare, il catino dei nudi, le bucce a spirale sul telo, il coltellino posato."""
    mb = MB(); n = 18; f = lambda u, v: Vector((.86*(u-.5)+.02*math.sin(v*9), .56*(v-.5)+.02*math.sin(u*8), .010+.006*math.sin(u*19)*math.sin(v*15))); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#D9CCAA'): both_sheet(mb, f, 14, 10, .003)
    mb.cls = o; wick(mb, [(0, .012, .5), (.14, .010, .7), (.19, .08, 1), (.20, .13, 1), (.185, .13, .8), (.15, .05, .5)], '#B98A4A', (-.22, .04, 0), 20); [kaki(mb, R, -.22+q*math.cos(a), .04+q*math.sin(a), .150+dz, .042) for q, a, dz in [(.10, 1.047*i, 0) for i in range(6)]+[(0, 0, .020), (.045, .5, .070), (.045, 2.6, .068), (.045, 4.7, .070)]]
    turn(mb, [(0, .014, .6), (.09, .012, .7), (.155, .055, 1), (.160, .062, 1.05), (.145, .060, .85), (.085, .024, .6), (0, .022, .6)], '#5E7E72', (.17, .08, 0), PLASTER, 28); [soft(mb, (.17+.065*math.cos(a)*(i > 0), .08+.065*math.sin(a)*(i > 0), .030), (.074, .074, .062), '#F0A050', 2.3, .05, 11, 7) for i, a in enumerate((0, .3, 1.56, 2.8, 4.07, 5.33))]
    for x, y, a in ((.02, -.18, 0), (.20, -.17, 2), (-.12, -.20, 4), (.32, -.06, 1)): tube(mb, [(x+(.012+.0045*i)*math.cos(a+.62*i), y+(.012+.0045*i)*math.sin(a+.62*i), .020+.004*abs(math.sin(i*.8))) for i in range(12)], .0065, .003, '#E2782A', 5, PLASTER, 1)
    knife(mb, R, .10, -.10, .020, 30); return mb
def p_g45_harvest_pegs(R, w=1.05):
    """I pioli di chi sale alle terrazze: due cappelli larghi di canna coi nastri, il falcetto, la fascia per la gerla."""
    mb = MB(); box(mb, R, (0, -.022, 0), (w, .044, .10), '#7A5030', 0, bev=.012); X_ = (-.36, -.02, .22, .42); [(rod(mb, (x, -.03, 0), (x, -.12, .03), .012, '#A8743E', n=9), soft(mb, (x, -.128, .018), (.030, .026, .030), '#A8743E', 2, 0, 9, 6)) for x in X_]
    for x, z, r, c, rb in ((-.36, -.13, .245, '#D2AA66', '#C93A2A'), (-.02, -.20, .215, '#C49A54', '#3E7A4E')):
        with evh_face(mb, x, -.050-.02*(x > -.1), z-.10, 6): wick(mb, [(r, 0, .8), (r*1.01, .010, 1), (r*.72, .050, 1), (r*.36, .105, 1), (.02, .165, 1.05), (0, .168, 1)], c, n=26, rep=3); ring_rod(mb, (0, 0, .006), r, .008, '#8E6430', 26); [rod(mb, (.02*math.cos(a), .02*math.sin(a), .167), (r*math.cos(a), r*math.sin(a), .012), .0035, '#8E6430', n=4) for a in (.524*q for q in range(12))]
        tube(mb, [(x-.05, -.17, z-.02), (x, -.13, .02), (x+.05, -.17, z-.02)], .007, col=rb, n=5, reg=PLASTER, k=3); [tube(mb, [(x+s_*r*.55, -.08, z-.24), (x+s_*r*.42, -.075, z-.42), (x+s_*r*.50, -.08, z-.56)], .009, .005, rb, 5, PLASTER, 3) for s_ in (-1, 1)]
    x = .22; tube(mb, [(x-.03, -.085, -.06), (x, -.10, .02), (x+.03, -.085, -.06)], .005, col=ROPE, n=5, reg=PLASTER, k=2); rod(mb, (x, -.08, -.05), (x+.01, -.08, -.24), .014, '#8A5A34', n=9); P = [(x+.01+.15*math.sin(t), -.08, -.36+.13*math.cos(t)) for t in (lerp(-.1, 2.7, i/10) for i in range(11))]; [cut_shape(mb, [a, b_, (lerp(b_[0], x+.01, .15), lerp(b_[1], -.36, .15)), (lerp(a[0], x+.01, .15), lerp(a[1], -.36, .15))][::-1], -.082, .005, STEEL) for a, b_ in (((p[0], p[2]), (q[0], q[2])) for p, q in zip(P, P[1:]))]
    x = .42; [tube(mb, [(x+q, -.115, .02), (x+q*1.8-.02, -.11, -.30), (x+q*1.5-.01, -.105, -.58)], .012, .010, ('#C93A2A', '#D9A84A', '#C93A2A')[i], 6, PLASTER, 3) for i, q in enumerate((-.03, 0, .03))]; return mb
@enrich('ev_slope_house')
def _(rm, R, F):                                                                                        # misure finali: 7,13 x 6,67. Il fuoco della vasca scalda il letto; quello nella roccia cuoce e asciuga i cachi
    X, Y = 3.56, 3.33; place_at(rm, p_g45_kang_duct(R), -1.16, Y-.03); place_at(rm, p_g45_clay_flue(R), 3.40, 3.17, 0, .44, 'Base', False)
    m = p_g45_kaki_curtain(R); m.hung = True; place_at(rm, m, -2.50, -1.66, 0, 2.66, 'Ceiling', False); place_at(rm, p_g45_peeling(R), -.42, -2.16, 14, .024, solid=False)
    m = MB(); prop(m, 'picture', 'g45_seeds', g45_seed_terraces, 0, 0, 0, 0); place_at(rm, m, -.80, -Y+.05, 180, 1.24, 'WallFront', False); m = MB(); prop(m, 'keepsake', 'g45_years', g45_years, 0, 0, 0, 0); place_at(rm, m, X-.05, .88, -90, 1.14, 'WallRight', False)
    m = MB(); prop(m, 'toy', 'g45_top', g45_top, 0, 0, 0, 0); place_at(rm, m, .70, .30, 0, .012, solid=False); place_at(rm, p_g45_harvest_pegs(R), X-.05, -2.12, -90, 1.98, 'WallRight', False)
    m = MB(); g45_backbasket(m, R, r=.23, h=.50, cols=g45_FRESH, k=80); place_at(rm, m, 3.20, -1.18, 200, solid=.9); m = MB(); prop(m, 'dried', 'g45_kaki_string', g45_kaki_string, 0, 0, 0, 0); place_at(rm, m, -1.04, 2.72, 80, .458, solid=False)
    place_at(rm, p_g45_pit_hood(R), -2.276, 2.07, solid=False); j47_cut(rm, 'rug')
    for x, y, rz, w, d in ((1.03, -2.62, 2, 1.25, .80), (2.36, -2.36, -7, .95, .70), (.95, .92, 0, 2.30, .72)): place_at(rm, p_g45_straw_mat(R, w, d), x, y, rz, .006, solid=False)
def g45_kaki_string(m, Q):
    """Una filza di cachi gia' secchi, legata per il viaggio."""
    [soft(m, (-.11+.055*i, .012*(-1)**i, 0), (.060, .056, .040), c, 2.3, .08, 10, 6) for i, c in enumerate(('#A84A22', '#98441F', '#B8521E', '#8A3E1E', '#A84A22'))]; tube(m, [(-.16, 0, .010), (-.06, .02, .040), (.05, -.01, .040), (.15, .01, .012), (.19, .04, .004)], .004, col=ROPE, n=5, reg=PLASTER, k=3)
THEME_OF.update(ev_slope_house='g45_slope')
