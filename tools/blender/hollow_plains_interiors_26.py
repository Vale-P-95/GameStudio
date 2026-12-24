# Quarta revisione delle stanze, gruppo F (eseguito da hollow_plains_interiors.py): quattro case di Stillmere, sottaceti, canne, pesce affumicato, bucato e trapunte.
# Coordinate prima di grow(), come nei file 8, 19 e 20.
def f26_cloth(mb, f, col, a, b):
    """Panno a due facce di un colore solo sulla superficie f(u, v)."""
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, col): both_sheet(mb, f, a, b, .003)
    mb.cls = o
def f26_peg(mb, R, x, y, z): box(mb, R, (x, y, z), (.018, .026, .070), '#C9A070', 2, bev=.003)
def f26_shirt(mb, R, x, y, z, s, col, trim='#F3EBD8'):
    """Camicina stesa per le spalle: corpo svasato, maniche larghe, orlo e scollo chiari."""
    ph = x*9
    f26_cloth(mb, lambda u, v: Vector((x+s*(u-.5)*(.24+.09*v), y-.014-.012*math.sin(u*14+ph)*v, z-s*.34*v+s*.03*math.sin(math.pi*u)*(1-v)*-1)), col, 12, 7)
    for q in (-1, 1): f26_cloth(mb, (lambda u, v, q=q: Vector((x+q*s*(.11+.13*u), y-.012-.008*math.sin(v*9+ph), z-s*(.10*u+.105*v)-.004))) if q > 0 else (lambda u, v, q=q: Vector((x+q*s*(.24-.13*u), y-.012-.008*math.sin(v*9+ph), z-s*(.10*(1-u)+.105*v)-.004))), col, 5, 3)
    tube(mb, [(x+s*(t-.5)*.33, y-.017-.012*math.sin(t*14+ph), z-s*.34) for t in (i/10 for i in range(11))], .006, col=trim, n=5, reg=PLASTER, k=1); tube(mb, [(x-s*.055, y-.020, z-.002), (x, y-.026, z-s*.055), (x+s*.055, y-.020, z-.002)], .0055, col=trim, n=5, reg=PLASTER, k=3); [soft(mb, (x, y-.026, z-s*(.10+.06*i)), (.013, .008, .013), '#7E5A3A', 2, 0, 7, 5) for i in range(2)]
def f26_sock(mb, x, y, z, col, s=1., q=1):
    tube(mb, [(x, y, z), (x, y-.004, z-.07*s), (x+q*.004, y-.006, z-.125*s), (x+q*.028*s, y-.008, z-.155*s), (x+q*.070*s, y-.008, z-.160*s)], .021*s, .018*s, col, 9, PLASTER, 3); [tube(mb, [(x+.0235*s*math.cos(a), y-.004*q_+.0235*s*math.sin(a), z-.018*s-.036*s*q_) for a in (6.2832*i/10 for i in range(11))], .004, col='#F3EBD8', n=4, reg=PLASTER, k=1) for q_ in (0, 1)]; soft(mb, (x+q*.070*s, y-.008, z-.180*s), (.034*s, .036*s, .038*s), '#F3EBD8', 2, 0, 9, 6)
# ---------- casa dei sottaceti
def f26_sign(mb, k, x, y, z, s=.03):
    """Disegnino al posto del nome: sole, pesce, fiore, luna. Ogni bambino ha il suo vaso."""
    D = lambda cx, cz, r, c, dy=0., n=12: flat_poly(mb, [(cx+r*math.cos(6.2832*i/n), cz+r*math.sin(6.2832*i/n)) for i in range(n)], c, y-dy)
    if k == 0: [flat_poly(mb, [(x+s*.5*math.cos(a-.22), z+s*.5*math.sin(a-.22)), (x+s*.95*math.cos(a), z+s*.95*math.sin(a)), (x+s*.5*math.cos(a+.22), z+s*.5*math.sin(a+.22))], '#D98A2E', y) for a in (6.2832*i/8 for i in range(8))]; D(x, z, s*.45, '#D98A2E', .0006)
    elif k == 1: flat_poly(mb, [(x-s*.8, z), (x-s*.3, z-s*.42), (x+s*.25, z-s*.36), (x+s*.55, z), (x+s*.25, z+s*.36), (x-s*.3, z+s*.42)], '#3F6E9A', y); flat_poly(mb, [(x+s*.45, z), (x+s*.95, z-s*.42), (x+s*.95, z+s*.42)], '#3F6E9A', y)
    elif k == 2: [D(x+s*.5*math.cos(a), z+s*.5*math.sin(a), s*.30, '#B8432F', 0, 8) for a in (6.2832*i/5+.3 for i in range(5))]; D(x, z, s*.26, '#D9A23A', .0008, 9)
    else: D(x, z, s*.75, '#6E3E5E'); D(x+s*.34, z+s*.16, s*.60, '#EFE3C4', .0006)
def p_kids_brine(R, w=1.0, d=.46, h=.50):
    """Il tavolino dei quattro figli: ognuno mette sotto sale il suo vaso, col disegno al posto del nome; cetrioli, sale, aneto e il panchetto per arrivarci."""
    mb = MB(); T = '#5E8E92'; [box(mb, R, (0, -d/2+d*(i+.5)/3, h-.022), (w, d/3-.004, .044), R.choice(('#C99A5E', '#D2A66A', '#BE8E54')), 0, bev=.010) for i in range(3)]; [seg(mb, R, (sx*(w/2-.10), sy*(d/2-.09), h-.04), (sx*(w/2-.05), sy*(d/2-.03), .0), (.052, .052), T, .010) for sx in (-1, 1) for sy in (-1, 1)]
    for sy in (-1, 1): box(mb, R, (0, sy*(d/2-.07), h-.075), (w-.18, .030, .065), T, 0, bev=.008)
    for k, (x, c, r) in enumerate(((-.38, '#6E8A3E', .066), (-.20, '#A83E5A', .058), (-.03, '#C98A2E', .054), (.12, '#8A9A3E', .046))):
        pickles(mb, R, x, .10, h, c, .23-.024*k, r); box(mb, R, (x, .10-r*1.06-.006, h+.075), (.070, .004, .068), '#EFE3C4', 0, bev=.001); f26_sign(mb, k, x, .10-r*1.06-.0088, h+.075)
    turn(mb, [(0, 0, .6), (.07, .003, .7), (.115, .045, 1), (.122, .055, 1.05), (.108, .050, .8), (.06, .015, .5), (0, .012, .5)], '#E9DFC8', (.34, .05, h), PLASTER, 24); cuke_heap(mb, R, .34, .05, h+.020, 9, .070)
    bowl(mb, -.13, -.11, h, .062, '#8A5A3E', '#F6F1E6'); rod(mb, (-.13, -.11, h+.03), (-.06, -.17, h+.10), .006, '#C99A5E', .008, 8); [cuke(mb, R, x, y, h, a, .115, .018) for x, y, a in ((.10, -.12, 25), (.16, -.07, 70), (-.32, -.12, -12))]
    for i in range(6): a = -.25+.10*i; tube(mb, [(-.42+.012*i, -.17, h+.006), (-.36+.012*i, -.12, h+.010), (-.30+.02*i, -.04+.012*i, h+.012)], .0028, col='#6E8A3E', n=4, reg=PLASTER, k=2); [soft(mb, (-.30+.02*i+.016*math.cos(q), -.04+.012*i+.016*math.sin(q), h+.008), (.012, .012, .009), '#C9B440', 2, 0, 5, 4) for q in (0, 1.6, 3.1, 4.7)]
    with put(mb, .12, -.44, 0, 8): box(mb, R, (0, 0, .150), (.40, .22, .034), MUST, 0, bev=.010); [box(mb, R, (s_*.155, 0, .068), (.034, .19, .136), '#B8863A', 2, bev=.008) for s_ in (-1, 1)]; box(mb, R, (0, 0, .07), (.28, .026, .05), '#B8863A', 0, bev=.006); [soft(mb, (q*.05, .012, .167), (.052, .085, .003), '#8A5E3A', 2, .1, 9, 4) for q in (-1, 1)]
    return mb
def p_press_crock(R, r=.25, h=.60):
    """L'orcio grande di casa: gres a due smalti con le onde, foglie di cavolo in salamoia, asse e sasso di torrente; accanto il piccolo col panno e il mestolo."""
    mb = MB(); turn(mb, [(0, .0, .5), (r*.80, 0, .6), (r*.86, .02, .8), (r*1.0, h*.30, .95), (r*1.05, h*.55, 1)], '#C9B48A', reg=PLASTER, n=34, sm=2); turn(mb, [(r*1.05, h*.55, .95), (r*1.02, h*.80, 1), (r*.93, h*.93, 1), (r*1.0, h*.97, 1.05), (r*1.0, h, 1.1), (r*.88, h, .8), (r*.86, h*.86, .45), (0, h*.86, .45)], '#5E6E3A', reg=PLASTER, n=34, sm=1)
    tube(mb, [((r*1.058)*math.cos(a), (r*1.058)*math.sin(a), h*.42+.022*math.sin(a*9)) for a in (6.2832*i/72 for i in range(73))], .008, col='#3F5E7A', n=5, reg=PLASTER, k=1); [ring_rod(mb, (0, 0, h*q), r*1.045, .006, '#3F5E7A', 34) for q in (.34, .50)]
    for i in range(9): a = .7*i; soft(mb, (r*.55*math.cos(a), r*.55*math.sin(a), h*.88), (.20, .15, .05), R.choice(('#A8B86A', '#8EA452', '#C2C888')), 2, .22, 12, 6)
    [box(mb, R, (0, q*.085, h*.98+.020), (r*1.62 if q else r*1.80, .080, .026), '#A87C4C', 0, bev=.006) for q in (-1, 0, 1)]; box(mb, R, (0, 0, h*.98+.044), (.05, .25, .024), '#8E6238', 1, bev=.006); soft(mb, (.01, 0, h+.040), (.24, .19, .125), '#8E9490', 2.2, .10, 20, 12, S_PAINT[0])
    for q in (-1, 1): tube(mb, [(q*r*1.0, -.05, h*.76), (q*(r+.055), -.03, h*.80), (q*(r+.055), .03, h*.80), (q*r*1.0, .05, h*.76)], .016, col='#5E6E3A', n=8, reg=PLASTER, k=3)
    x, y = -.40, -.10; turn(mb, [(0, 0, .5), (.10, 0, .6), (.140, .09, .95), (.142, .20, 1), (.115, .28, 1), (.118, .30, 1)], '#A8503A', (x, y, 0), PLASTER, 26, 2); turn(mb, [(.150, .245, .8), (.138, .275, 1), (.120, .287, .85), (.128, .305, 1), (.08, .322, 1), (0, .326, 1)], '#F0E6D0', (x, y, 0), PLASTER, 26, wob=.05); ring_rod(mb, (x, y, .287), .126, .007, '#7E5A30', 22); rod(mb, (x-.13, y-.02, .345), (x+.15, y-.03, .338), .009, '#C99A5E', n=8); turn(mb, [(0, -.02, .6), (.035, -.012, .9), (.042, .012, 1), (.034, .010, .6), (0, -.005, .5)], '#C99A5E', (x+.17, y-.03, .345), n=14)
    return mb
def f26_dill(mb, R, x, y, z, k=9, L=.42):
    """Mazzo d'aneto a testa in giu': gambi sottili e ombrelle gialle."""
    for i in range(k):
        a = 2.4*i; q = .10*math.sqrt((i+.5)/k); l = L*R.uniform(.80, 1.05); p = Vector((x+q*1.5*math.cos(a), y+q*math.sin(a), z-l)); tube(mb, [(x+q*.15*math.cos(a), y+q*.15*math.sin(a), z+.05), (x+q*.5*math.cos(a), y+q*.5*math.sin(a), z-l*.5), p], .0038, .0028, R.choice(('#7E9A46', '#6E8A3E')), 4, PLASTER, 2)
        for j in range(8): b = .785*j+i; e = p+Vector((.036*math.cos(b), .036*math.sin(b), -.030)); rod(mb, p, e, .0018, '#8EA452', n=3); soft(mb, tuple(e-Vector((0, 0, .008))), (.022, .022, .013), R.choice(('#D9BE46', '#C9AE3A', '#B8AA4A')), 2, 0, 6, 4)
        for t in (.35, .6): c = Vector((x+q*.6*math.cos(a), y+q*.6*math.sin(a), z-l*t)); [tube(mb, [c, c+Vector((.045*math.cos(b+a), .045*math.sin(b+a), -.05))], .0028, .001, '#6E8A3E', 3, PLASTER, 1) for b in (0, 1.6, 3.2)]
    lash(mb, (x, y, z), .020, (0, 0, 1), 4, .006, '#B8432F')
def p_dill_beam(R, xs=(-.48, -.16, .16, .48), r=.085):
    """Le scorte per la salamoia legate alla trave dell'altalena: aneto a mazzi e trecce d'aglio. L'origine e' l'asse della trave."""
    mb = MB()
    for i, x in enumerate(xs):
        ring_rod(mb, (x, 0, 0), r+.008, .009, ROPE, 18, 'x'); ring_rod(mb, (x+.018, 0, 0), r+.008, .009, ROPE, 18, 'x'); d = .20+.05*(i % 2); rod(mb, (x, -.01, -r), (x, -.01, -d), .006, ROPE, n=6)
        if i % 2 == 0: f26_dill(mb, R, x, -.01, -d, 9, .40+.05*(i % 3))
        else:
            tube(mb, [(x, -.01, -d+.03), (x, -.01, -d-.44)], .013, .008, '#C9B88A', 6, PLASTER, 1); lash(mb, (x, -.01, -d), .020, (0, 0, 1), 3, .006, '#B8432F')
            for j in range(11): a = 2.4*j; p = (x+.036*math.cos(a), -.01+.036*math.sin(a), -d-.075-.036*j); soft(mb, p, (.066, .066, .058), ('#F2ECDF', '#E9DCD6', '#E2CFD2')[j % 3], 2, .08, 11, 7); soft(mb, (p[0], p[1], p[2]+.050), (.020, .020, .026), '#D9CDB0', 2, 0, 6, 4)
    return mb
def p_tiny_wash(R, w=2.7):
    """La corda del bucato piccolo sotto il timpano: una camicina e un paio di calze per figlio, dal piu' grande alla culla."""
    mb = MB(); sg = lambda x: -.14*(1-(2*x/w)**2); y = -.10
    for q in (-1, 1): rod(mb, (q*w/2, .02, 0), (q*w/2, y-.03, .02), .013, IRONC, n=8); ring_rod(mb, (q*w/2, y, .015), .022, .007, ROPE, 12, 'x')
    tube(mb, [(w*(i/16-.5), y, sg(w*(i/16-.5))) for i in range(17)], .0075, col=ROPE, n=6, reg=PLASTER, k=1); x = -w/2+.26
    for i, (s, c, k) in enumerate(((1.32, '#5E8E92', '#C9583E'), (1.12, '#C9583E', MUST), (.92, '#E6C86A', PLUM), (.70, '#F0E6D4', '#5E8E92'))):
        f26_shirt(mb, R, x, y, sg(x)-.004, s, c, '#F3EBD8' if c != '#F0E6D4' else '#C97A8A'); [f26_peg(mb, R, x+q*s*.095, y-.016, sg(x+q*s*.095)-.004) for q in (-1, 1)]; x += .235*s+.055
        [(f26_sock(mb, x+.075*j*s, y-.012, sg(x)-.010, k, .62+.42*s, 1), f26_peg(mb, R, x+.075*j*s, y-.018, sg(x))) for j in (0, 1)]; x += .060*s+.215*(.55+.35*s)
    return mb
@enrich('marsh_pickle_home')
def _(rm, R, F):
    rm.put(p_kids_brine(R), -1.30, -2.12, 180); rm.put(p_press_crock(R), .98, 1.98, 0)
    rm.put(p_dill_beam(R), .52, .328, 0, 2.94, 'Ceiling', False); on_wall(rm, F, 'WallLeft', p_tiny_wash(R), 2.40, 2.86, out=.05, solid=False)
    rm.put(p_mat(R, 2.7, 1.75, '#C9B26A', '#5E8A5A', 1), 1.52, -.22, 90, .003, solid=False); rm.light('omni', (-1.3, -1.35, 1.55), '#FFC98A', 1.0, 3.2)
# ---------- casa delle canne
def p_moses_weave(R):
    """La seconda culla a meta' lavoro: cesta ovale fitta, cappotta ancora a coste nude, un capo di vimini che avanza; la cuffietta e' gia' pronta. A terra il catino con le verghe a mollo e i ferri."""
    mb = MB(); W = '#8A6240'; z = .34; a_, b_ = .43, .27
    [seg(mb, R, (sx*.30, sy*.20, z-.03), (sx*.36, sy*.26, .0), (.045, .045), W, .009) for sx in (-1, 1) for sy in (-1, 1)]; [box(mb, R, (sx*.30, 0, z-.045), (.05, .50, .045), W, 1, bev=.009) for sx in (-1, 1)]; [box(mb, R, (0, sy*.12, z-.014), (.78, .10, .026), '#A07850', 0, bev=.007) for sy in (-1, 1)]
    P = lambda a, k=1., q=0.: Vector((a_*k*math.cos(a), b_*k*math.sin(a), z+q)); f = lambda t: .80+.22*t
    with stretch(mb, 1., b_/a_, 1.): wick(mb, [(0, z, .6), (a_*.74, z, .7), (a_*.82, z+.03, .9), (a_*.94, z+.12, 1), (a_*1.02, z+.23, 1), (a_*1.0, z+.24, 1), (a_*.90, z+.12, .6), (a_*.72, z+.03, .45), (0, z+.03, .4)], '#D2AC6A', n=54)
    for t, c in ((.10, '#4F9486'), (.17, '#B4543C')): tube(mb, [P(6.2832*i/40, .915+.60*t, t) for i in range(41)], .008, col=c, n=5, reg=PLASTER, k=1)
    for i in range(24):                                                                                 # ritti ancora liberi sul lato dei piedi
        a = 1.75+(6.2832-3.5)*i/23; L = R.uniform(.12, .26); o = P(a, 1.0, .22); tube(mb, [o, o+Vector((.03*math.cos(a), .03*math.sin(a), L*.5)), o+Vector((R.uniform(.03, .08)*math.cos(a), R.uniform(.03, .08)*math.sin(a), L))], .0065, .0045, R.choice(('#E0BE7E', '#C9A05E', '#B8945A')), 6, PLASTER, 2)
    for k, x in enumerate((.02, .12, .22, .32)):                                                        # coste della cappotta
        y0 = b_*1.02*math.sqrt(max(.05, 1-(x/a_)**2)); H = .34-.035*k; tube(mb, [(x-.10*(math.sin(math.pi*i/12)), -y0*math.cos(math.pi*i/12), z+.22+H*math.sin(math.pi*i/12)) for i in range(13)], .0095, col='#B8864A', n=7, reg=PLASTER, k=1)
    for j in range(7):                                                                                 # tessuto gia' salito dal fondo della cappotta
        t = .06+.075*j; Q = []
        for k in range(17): u = k/16; x = lerp(.13, .335, u); y0 = b_*1.02*math.sqrt(max(.05, 1-(x/a_)**2)); H = .34-.035*(x-.02)/.10; an = math.pi*t; Q.append((x-.10*math.sin(an)+0, y0*math.cos(an)*-1+.006*(1 if k % 4 < 2 else -1), z+.22+H*math.sin(an)))
        for q in (1, -1): tube(mb, [(x, y*q, zz) for x, y, zz in Q], .013, col=('#D2AC6A', '#C49A58')[j % 2], n=5, reg=PLASTER, k=1)
    tube(mb, [P(4.3, 1.02, .24), P(4.35, 1.25, .20), P(4.5, 1.55, .02), (-.02, -.52, .10), (.16, -.62, .012), (.40, -.55, .010), (.46, -.40, .010)], .0060, .0035, '#E0BE7E', 6, PLASTER, 5)
    soft(mb, (-.06, 0, z+.045), (.60, .36, .10), '#F0E6D4', 3, .05, 22, 10); soft(mb, (.18, 0, z+.12), (.20, .24, .07), '#D9E0C8', 3, .05, 16, 8); q = P(3.14, 1.10, .40); soft(mb, (q.x, q.y, q.z), (.125, .125, .105), '#E6B85A', 2, .04, 16, 10); ring_rod(mb, (q.x, q.y, q.z+.022), .058, .011, '#F3EBD8', 18); soft(mb, (q.x, q.y, q.z+.096), (.038, .038, .036), '#F3EBD8', 2, .1, 9, 6); tube(mb, [P(3.14, 1.01, .22), P(3.14, 1.06, .32), q], .0075, .006, '#C9A05E', 6, PLASTER, 2)
    x, y = .30, -.50; turn(mb, [(0, 0, .5), (.15, 0, .6), (.185, .09, 1), (.192, .10, 1.05), (.172, .095, .8), (.14, .03, .4)], '#5E8A92', (x, y, 0), PLASTER, 30); turn(mb, [(0, .070, 1), (.163, .070, .9)], '#6E8E90', (x, y, 0), PLASTER, 26); [tube(mb, [(x+(.115+.010*k)*math.cos(t), y+(.115+.010*k)*math.sin(t), .078+.007*k+.008*math.sin(2*t+k)) for t in (6.2832*i/18 for i in range(17))], .0055, col=('#D9BE7E', '#C9A05E')[k % 2], n=5, reg=PLASTER, k=1) for k in range(4)]
    box(mb, R, (-.28, -.48, .006), (.34, .20, .008), '#B4543C', 0, Matrix.Rotation(.2, 4, 'Z'), .003); rod(mb, (-.40, -.52, .022), (-.30, -.50, .022), .012, '#6E4630', n=9); box(mb, R, (-.235, -.487, .020), (.13, .022, .005), STEEL, 0, Matrix.Rotation(.2, 4, 'Z'), .002); rod(mb, (-.34, -.43, .020), (-.26, -.415, .020), .013, '#C99A5E', n=9); rod(mb, (-.26, -.415, .020), (-.15, -.395, .018), .006, IRONC, .001, 7); return mb
def p_sun_weave(R, K=((0, 0, .34, '#2F6E7A', '#E9D3A0'), (.50, -.20, .20, '#D9A23A', '#8E3A2E'), (-.47, -.24, .17, '#8A9A3E', '#E9D3A0'))):
    """Soli di canna intrecciata, uno per ogni inverno di lavoro: cuore a spirale, raggi piatti alternati, orlo legato."""
    mb = MB()
    for x, z, r, ca, cb in K:
        rod(mb, (x, .03, z+.02), (x, -.045, z+.03), .009, IRONC, n=7); n = 32 if r > .3 else 24
        with put(mb, x, -.022, z, 0, 90):
            wick(mb, [(0, .020, 1.05), (r*.22, .018, 1), (r*.24, .016, .8), (r*.46, .012, 1), (r*.50, .004, .8)], cb, n=40); wick(mb, [(r*.24, .019, 1), (r*.34, .017, 1)], ca, n=40)
            for i in range(n):
                a = 6.2832*i/n; l = r*(1. if i % 2 else .88); w = r*.048*(32/n); e = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-e.y, e.x, 0)); q0, q1, q2 = e*r*.44, e*l*.86, e*l
                with tint(mb, (ca, cb, '#C99A58', cb)[i % 4]): both(mb, [q0-s*w*.7+Vector((0, 0, .006)), q0+s*w*.7+Vector((0, 0, .006)), q1+s*w*1.25+Vector((0, 0, .016)), q2+Vector((0, 0, .006)), q1-s*w*1.25+Vector((0, 0, .016))], [(0, 1, 2, 3, 4)], [uv(PLASTER, .4, .3+.1*j) for j in range(5)], [.78, .78, 1., .95, 1.])
            tube(mb, [(r*.72*math.cos(6.2832*i/n), r*.72*math.sin(6.2832*i/n), .014+.010*(i % 2)) for i in range(n+1)], .0055, col='#8A5E30', n=5, reg=PLASTER, k=1)
    return mb
def p_basket_ribs(R, L=1.45, H=.34):
    """Scheletri di ceste appesi al caldo del tetto: cerchio, coste e i primi giri. Origine al soffitto."""
    mb = MB(); pole(mb, R, (-L/2-.08, 0, -H), (L/2+.08, 0, -H), .026, '#8A7050', .08); [(rod(mb, (q*L*.42, 0, .30), (q*L*.42, 0, -H), .009, ROPE, n=6), lash(mb, (q*L*.42, 0, -H), .036, (1, 0, 0), 4, .009)) for q in (-1, 1)]
    for i, (x, r, h, c, k) in enumerate(((-.50, .15, .22, '#E0BE7E', 4), (-.12, .19, .17, '#C98A4E', 2), (.27, .13, .30, '#D2AC6A', 6), (.58, .11, .16, '#A8703E', 3))):
        d = .15+.07*(i % 2); z = -H-d; tube(mb, [(x-r, 0, z), (x-r*.55, 0, z+d*.75), (x, 0, z+d+.028), (x+r*.55, 0, z+d*.75), (x+r, 0, z)], .008, col='#8A5E30', n=6, reg=W_PAINT[1], k=3); ring_rod(mb, (x, 0, z), r, .010, '#8A5E30', 24)
        rib = lambda a, t: Vector((x+r*math.cos(a)*math.cos(t*1.45), r*math.sin(a)*math.cos(t*1.45), z-h*math.sin(t*1.5708))); [tube(mb, [rib(6.2832*j/12, q/5) for q in range(6)], .0055, col=c, n=5, reg=PLASTER, k=1) for j in range(12)]
        for q in range(k): t = 1-.09-.085*q; tube(mb, [rib(6.2832*j/24, t)*1.+Vector((0, 0, .004*(1 if j % 4 < 2 else -1))) for j in range(25)], .0075, col=('#4F9486' if q == k-1 else tuple_hex(c, .9)), n=5, reg=PLASTER, k=1)
    return mb
@enrich('marsh_reed_home')
def _(rm, R, F):
    rm.put(p_moses_weave(R), 2.02, -.22, -70); on_wall(rm, F, 'WallLeft', p_sun_weave(R), .80, 1.60, out=.07, solid=False); rm.put(p_basket_ribs(R), -.55, .98, 6, 3.32, 'Ceiling', False)
# ---------- casa del pesce affumicato
def f26_chips(mb, R, x, y, z, r, cols, k=34):
    for i in range(k): a = 2.4*i; q = r*math.sqrt((i+.5)/k); box(mb, R, (x+q*math.cos(a), y+q*math.sin(a), z+.055*(1-(q/r)**2)+R.uniform(0, .012)), (R.uniform(.030, .055), R.uniform(.020, .032), .011), R.choice(cols), 0, Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'X'), .002)
def p_chip_bench(R, w=1.28, h=.46):
    """I tre fumi di casa: cesti di trucioli d'ontano, melo e quercia sulla panca, davanti a ognuno un filetto col colore che da'; la fetta mancante e' quella buona. In testa il ceppo con l'accetta."""
    mb = MB(); W = '#8A5E3C'; [box(mb, R, (0, -.105+.21*i, h-.024), (w, .205, .046), R.choice((W, '#98693F')), 0, bev=.011) for i in range(2)]
    for sx in (-1, 1): [seg(mb, R, (sx*(w/2-.16), q*.10, h-.05), (sx*(w/2-.10), q*.19, 0), (.055, .055), SEAT, .011) for q in (-1, 1)]; box(mb, R, (sx*(w/2-.13), 0, .16), (.04, .30, .045), SEAT, 1, bev=.008)
    box(mb, R, (0, 0, .16), (w-.28, .045, .045), SEAT, 0, bev=.008)
    for x, cs, fc in ((-.43, ('#C9683E', '#D98050', '#B8583A'), '#E08A4A'), (-.03, ('#A84A3A', '#8E3A30', '#C06A52'), '#C9583A'), (.37, ('#D9BE8A', '#C9A870', '#B8945E'), '#A86A34')):
        with put(mb, x, .075, h): wick(mb, [(0, .004, .6), (.10, 0, .7), (.135, .07, 1), (.150, .115, 1.05), (.140, .110, .8), (.11, .03, .45), (0, .02, .4)], '#C99A58', n=32); ring_rod(mb, (0, 0, .115), .148, .008, '#8A5E30', 26); f26_chips(mb, R, 0, 0, .085, .125, cs)
        with put(mb, x, -.135, h, R.uniform(-6, 6)):
            box(mb, R, (0, 0, .010), (.26, .095, .018), '#C99A66', 0, bev=.005); soft(mb, (-.02, 0, .019), (.18, .064, .026), fc, 2.4, .03, 16, 8); [box(mb, R, (-.075+.030*j, 0, .0445), (.004, .050, .003), tuple_hex(fc, .72), 1, bev=.0005) for j in range(5)]
            if x > -.1 and x < .1: soft(mb, (.095, .002, .019), (.022, .058, .022), tuple_hex(fc, 1.15), 2.6, .03, 9, 6)
    x = -w/2-.30; turn(mb, [(0, 0, .5), (.20, 0, .6), (.175, .06, .9), (.170, .30, 1), (.178, .37, 1), (.170, .385, 1)], '#7E5A3E', (x, 0, 0), W_PAINT[2 % len(W_PAINT)], 20, wob=.06); turn(mb, [(.172, .384, .8), (.12, .388, 1), (.07, .388, .85), (0, .389, 1)], '#D2A870', (x, 0, 0), ENDS[0], 20)
    with put(mb, x+.01, -.03, .415, 25, 0, 0): rod(mb, (-.02, 0, .0), (-.30, .0, .215), .013, '#A87C4C', .016, 9, W_PAINT[1]); box(mb, R, (.0, 0, .015), (.095, .032, .055), IRONC, 0, Matrix.Rotation(-.65, 4, 'Y')); box(mb, R, (.022, 0, -.020), (.055, .012, .095), STEEL, 2, Matrix.Rotation(-.65, 4, 'Y') if False else None, .004)
    f26_chips(mb, R, x-.05, -.27, .008, .17, ('#C9683E', '#D9BE8A', '#A84A3A'), 16); [pole(mb, R, (-.30+.13*i, -.02, .195), (.06+.13*i, .05, .200), .034, R.choice(('#8E6A4A', '#A8764E')), .12) for i in range(3)]; return mb
def p_smoke_poles(R, L=1.55, H=.52):
    """Due pertiche sotto il tetto: davanti il pescato di ieri ancora d'argento, dietro quello gia' d'oro; in mezzo un mazzo d'alloro. Origine al soffitto."""
    mb = MB(); W = '#7E5A3E'
    for s_ in (-1, 1): x = s_*L*.43; box(mb, R, (x, 0, -H), (.05, .52, .055), W, 1, bev=.010); [tube(mb, [(x, q*.20, -H+.02), (x, q*.10, -H+.26), (x, 0, -.10)], .009, col=ROPE, n=6, reg=PLASTER, k=2) for q in (-1, 1)]; rod(mb, (x, 0, -.12), (x, 0, .34), .010, ROPE, n=6); lash(mb, (x, 0, -.10), .020, (0, 0, 1), 4, .009)
    fish_rail(mb, R, (-L/2-.06, -.18, -H+.055), (L/2+.06, -.18, -H+.055), 5, SILVER, .30); fish_rail(mb, R, (-L/2-.06, .18, -H+.055), (L/2+.06, .18, -H+.055), 6, GOLDF, .31); return mb
def p_fish_measure(R, w=1.06, h=.62):
    """Tavola delle misure: tre sagome di pesce dalla piu' piccola alla piu' grande, le tacche e i segni di gesso delle prese buone; la conchiglia segna il record di famiglia."""
    mb = MB(); [box(mb, R, (0, -.022, -h/2+h*(i+.5)/4), (w-.01*(i % 2), .034, h/4-.004), R.choice(('#E0CFA8', '#D6C298', '#E6D8B6')), 0, bev=.006) for i in range(4)]; [box(mb, R, (s_*(w/2-.06), -.044, 0), (.050, .022, h+.05), SEAT, 2, bev=.008) for s_ in (-1, 1)]
    for z, L, c, k in ((.205, .30, '#C9583E', 2), (.045, .46, '#4E78A0', 3), (-.165, .62, '#D98A3E', 1)):
        x = -w/2+.10+L*.60; fish_painted(mb, x, z, L, -1, c, -.0425); x1 = x+L*.42; [box(mb, R, (x1+.030+.022*q, -.041, z), (.006, .004, .060), '#5A4232', 2, Matrix.Rotation(.12, 4, 'Y'), .001) for q in range(k)]
    n = 16; [box(mb, R, (-w/2+.12+(w-.24)*i/n, -.042, -h/2+.040+(.012 if i % 4 == 0 else 0)), (.005, .005, .030+(.024 if i % 4 == 0 else 0)), '#5A4232', 2, bev=.001) for i in range(n+1)]
    for i in range(7): a = math.radians(-60+20*i); seg(mb, R, (w/2-.150, -.052, -.265+.055), (w/2-.150+.070*math.sin(a), -.050, -.265+.055+.070*math.cos(a)), (.017, .014), ('#F3E6D6', '#E2B8A4')[i % 2], .004)
    for s_ in (-1, 1): tube(mb, [(s_*(w/2-.06), -.050, h/2-.02), (s_*(w/2-.10), -.030, h/2+.10), (0, -.010, h/2+.20)], .008, col=ROPE, n=6, reg=PLASTER, k=3)
    rod(mb, (0, .05, h/2+.195), (0, -.035, h/2+.21), .011, IRONC, n=8); return mb
def p_alder_crib(R, w=.92, d=.36, h=.58):
    """La scorta d'ontano: gabbia di pertiche legate coi ciocchi rossi, sopra il mantice piccolo, i guanti e l'esca nel coccio."""
    mb = MB(); r = .058
    for sx in (-1, 1): [pole(mb, R, (sx*w/2, -y, 0), (sx*w/2, -y, h+.10), .028, '#7E6246', .08) for y in (.03, d-.03)]; [seg(mb, R, (sx*w/2, -.03, z), (sx*w/2, -d+.03, z), (.032, .036), SEAT, .008) for z in (.05, h+.02)]; [lash(mb, (sx*w/2, -y, h+.02), .036, (0, 0, 1), 3, .008) for y in (.03, d-.03)]
    for y in (.06, d-.06): pole(mb, R, (-w/2, -y, .05), (w/2, -y, .05), .024, '#7E6246', .06)
    for q in range(5):
        n = 7-q % 2
        for i in range(n): x = (i-(n-1)/2)*2*r*1.04; z = .075+r+q*r*1.70; y = R.uniform(-.025, .025); c = R.choice(('#9A6A48', '#8A5E40', '#A8744E')); pole(mb, R, (x, .0+y*.3-.01, z), (x, -d+y, z), r*R.uniform(.86, 1.02), c, .16); soft(mb, (x, -d+y-.003, z-r*.74), (r*1.5, .012, r*1.48), ('#D97A4A', '#E0905E', '#C9683E')[(i+q) % 3], 2, .05, 11, 5)
    z = h+.055; [box(mb, R, (0, -d*(i+.5)/2, z), (w+.12, d/2-.005, .030), '#9A6C44', 0, bev=.008) for i in range(2)]; z += .015
    with put(mb, -.22, -.18, z, 14): soft(mb, (0, 0, .012), (.26, .19, .055), '#8E4A32', 3, .03, 18, 9); [soft(mb, (0, 0, q), (.29, .205, .018), '#A8764A', 3.4, 0, 20, 5) for q in (0, .062)]; rod(mb, (.13, 0, .038), (.27, 0, .032), .016, BRASS, .008, 10); [seg(mb, R, (-.13, 0, q+.009), (-.25, 0, q+.009+(q-.03)*.4), (.034, .016), '#A8764A', .005) for q in (0, .062)]; [soft(mb, (.10*math.cos(a), .078*math.sin(a), .078), (.010, .010, .007), BRASS, 2, 0, 6, 4) for a in (.785*i for i in range(8))]
    turn(mb, [(0, 0, .6), (.045, 0, .7), (.062, .05, 1), (.058, .09, 1), (.064, .10, 1), (.052, .098, .7), (.050, .07, .5), (0, .07, .5)], '#4E78A0', (.12, -.12, z), PLASTER, 20, 1); [tube(mb, [(.12+.02*math.cos(a), -.12+.02*math.sin(a), z+.07), (.12+.05*math.cos(a), -.12+.05*math.sin(a), z+.13)], .004, .002, '#D9BE8A', 4, PLASTER, 1) for a in (.7*i for i in range(9))]
    for x, y, a in ((.31, -.14, 20), (.33, -.25, -15)):
        with put(mb, x, y, z, a): soft(mb, (0, 0, 0), (.11, .085, .035), '#C9A06A', 2.6, .06, 14, 7); [soft(mb, (-.065, -.027+.018*j, .003), (.070, .019, .024), '#C9A06A', 2.4, .04, 8, 6) for j in range(4)]; soft(mb, (-.01, .052, .003), (.060, .024, .024), '#C9A06A', 2.4, .04, 8, 6); soft(mb, (.055, 0, 0), (.036, .098, .042), '#C9583E', 3, .03, 12, 6)
    return mb
@enrich('marsh_smoke_home')
def _(rm, R, F):
    rm.put(p_chip_bench(R), -2.02, -.78, 12); rm.put(p_smoke_poles(R), -.45, -1.05, 4, 3.38, 'Ceiling', False)
    on_wall(rm, F, 'WallFront', p_fish_measure(R), 4.68, 1.46, out=.06, solid=False); rm.put(p_alder_crib(R), 1.36, -2.20, 180); rm.light('omni', (-1.9, -1.35, 1.6), '#FFC98A', .9, 3.4)
# ---------- casa della lavandaia
def p_suds_tub(R, r=.33, h=.36):
    """Tinozza del bucato a mano: doghe rosate, schiuma alta, asse zigrinata, il lembo di una trapunta a stelle che esce; sapone di lavanda e mestone."""
    mb = MB(); z0 = .16; [seg(mb, R, (.29*math.cos(a), .29*math.sin(a), 0), (.19*math.cos(a), .19*math.sin(a), z0+.05), (.050, .050), '#8A6A52', .010) for a in (.52, 2.62, 4.71)]; n = 20
    turn(mb, [(0, z0, .5), (r*.86, z0, .7), (r, z0+h, 1), (r*.92, z0+h, .85), (r*.86, z0+h*.70, .5), (0, z0+h*.70, .5)], '#C98A8E', reg=W_PAINT[1], n=36)
    for i in range(n): a = 6.2832*i/n; tube(mb, [((r*.862)*math.cos(a), (r*.862)*math.sin(a), z0+.005), ((r*1.003)*math.cos(a), (r*1.003)*math.sin(a), z0+h-.004)], .0030, col='#8E5A5E', n=4, reg=PLASTER, k=1)
    [ring_rod(mb, (0, 0, z0+h*q), r*(.862+.141*q)+.003, .011, BRASS, 36) for q in (.16, .80)]
    for i in range(30): a = 2.4*i; q = r*.80*math.sqrt((i+.5)/30); s = R.uniform(.055, .115); soft(mb, (q*math.cos(a), q*math.sin(a), z0+h*.80+.045*(1-q/r)-s*.2), (s, s, s*.8), ('#F6F4F0', '#EEF2F6', '#F2E9F2')[i % 3], 2, .03, 10, 7)
    with put(mb, .05, .15, z0+h*.45, 0, 22): box(mb, R, (0, 0, .24), (.30, .020, .50), '#D9BE94', 2, bev=.006); [box(mb, R, (q*.155, 0, .24), (.032, .036, .54), '#A87E5E', 2, bev=.008) for q in (-1, 1)]; box(mb, R, (0, 0, .50), (.34, .038, .05), '#A87E5E', 0, bev=.010); [rod(mb, (-.138, -.012, .06+.022*i), (.138, -.012, .06+.022*i), .0085, '#A8B8BE', n=6) for i in range(17)]
    H = .40; quilt_sheet(mb, lambda u, v: (lambda t, w: Vector((-.17+w, -(r+.012)*math.cos((-.17+w)/r*.95)-.012*math.sin(w*30)*max(0, t)-(.012 if t > 0 else -.13*abs(t)), z0+h+.014-(H*t if t > 0 else .10*abs(t)))))(lerp(-.45, 1, v), .34*(u-.5)), 24, 28, 3)
    with put(mb, .27, -.20, z0+h, 35): soft(mb, (0, 0, .004), (.105, .062, .042), '#B8A4D0', 4, .03, 14, 8); [box(mb, R, (.03*q, 0, .0465), (.010, .035, .003), '#9A84BA', 1, bev=.001) for q in (-1, 0, 1)]
    rod(mb, (-.26, .18, z0+h*.6), (-.44, .30, z0+h+.42), .017, '#C9A070', .014, 10, W_PAINT[1]); soft(mb, (-.45, .305, z0+h+.40), (.045, .045, .05), '#B8607A', 2, 0, 10, 7); [soft(mb, (x, y, .012), (s, s, s*.55), '#F2F2F4', 2, .03, 9, 5) for x, y, s in ((.02, -.42, .060), (.07, -.45, .045), (.13, -.40, .035))]
    x, y = .58, -.02; wick(mb, [(0, 0, .6), (.17, 0, .7), (.215, .10, 1), (.235, .20, 1.05), (.220, .195, .8), (.18, .05, .4)], '#D2A866', (x, y, 0), 38); ring_rod(mb, (x, y, .20), .232, .010, '#8A5E30', 30); [soft(mb, (x+dx, y+dy, z), (.22, .19, .09), c, 2.6, .16, 14, 8) for dx, dy, z, c in ((-.06, .05, .10, '#8E7EB0'), (.07, -.04, .11, '#F4EDE0'), (-.04, -.07, .15, '#E9C9C4'), (.04, .07, .165, '#7E9A72'))]; return mb
def p_linen_airer(R, w=1.5, d=.56, H=.78):
    """Lo stendino a carrucola: due testate curve, quattro pertiche, lenzuolini, la trapuntina della culla e le calze. Origine al soffitto."""
    mb = MB(); C_ = '#B8607A'; Y = (-d/2, -d/6, d/6, d/2); zy = lambda y: -H-.10*(1-(2*y/d)**2)*-1-.10
    for s_ in (-1, 1):
        x = s_*(w/2-.10); P = [(x, d*(i/8-.5), zy(d*(i/8-.5))) for i in range(9)]; [seg(mb, R, a, b, (.026, .058), C_, .006) for a, b in zip(P, P[1:])]; tube(mb, [(x, 0, zy(0)+.03), (x, 0, -.16)], .008, col=ROPE, n=6, reg=PLASTER, k=1); ring_rod(mb, (x, 0, -.11), .046, .013, '#8A6A52', 18, 'x'); rod(mb, (x-.02, 0, -.11), (x+.02, 0, -.11), .014, BRASS, n=10); rod(mb, (x, 0, -.07), (x, 0, .40), .011, IRONC, n=7)
    tube(mb, [(-w/2+.10, .046, -.11), (0, .035, -.085), (w/2-.10, .046, -.11)], .007, col=ROPE, n=6, reg=PLASTER, k=4)
    for y in Y: rod(mb, (-w/2, y, zy(y)), (w/2, y, zy(y)), .015, '#D2AE7E', n=10, reg=W_PAINT[1]); [soft(mb, (s_*(w/2+.006), y, zy(y)-.022), (.030, .044, .044), '#8A6A52', 2, 0, 9, 6) for s_ in (-1, 1)]
    def hang_(y, x, ww, L, col, tr=None, L2=.16):
        z = zy(y)+.017
        def f(u, v): t = v*(L+L2)-L2; q = max(-1, min(1, t/.03)); return Vector((x+ww*(u-.5)*(1-.05*max(0, t)/L), y-.019*q-.014*math.sin(u*15+x*7)*min(1, abs(t)*4), z-max(0, abs(t)-.012)))
        if col == 'q': quilt_sheet(mb, f, 26, 34, 3)
        else: f26_cloth(mb, f, col, 16, 16); tr and [tube(mb, [f(i/12, vv)+Vector((0, -.004, 0)) for i in range(13)], .0055, col=tr, n=4, reg=PLASTER, k=1) for vv in (.90, .95)]
    hang_(Y[0], -.33, .46, .50, '#F6F1E8', '#8E7EB0'); hang_(Y[1], .28, .50, .44, 'q'); hang_(Y[2], -.26, .52, .56, '#E9C9C4', '#B8607A'); hang_(Y[3], .30, .48, .60, '#F6F1E8', '#5E7EA8')
    for i, c in enumerate(('#B8607A', '#B8607A', '#7E9A72', '#7E9A72')): x = .08+.105*i+.05*(i > 1); f26_sock(mb, x, Y[0]-.020, zy(Y[0])-.015, c, .92); f26_peg(mb, R, x, Y[0]-.004, zy(Y[0]))
    return mb
def p_memory_easel(R, s=.84):
    """La trapunta del villaggio in prova sul cavalletto: ogni quadro viene dal vestito di un vicino; uno manca ancora, segnato a gesso e tenuto da uno spillo. Ai piedi la cesta degli scampoli."""
    mb = MB(); W = '#A8764A'; zc = .98; [seg(mb, R, (q*.40, -.20, 0), (q*.17, .055, 1.62), (.045, .036), W, .009) for q in (-1, 1)]; seg(mb, R, (0, .46, 0), (0, .085, 1.50), (.042, .036), tuple_hex(W, .9), .009); box(mb, R, (0, .040, 1.52), (.42, .042, .055), W, 0, bev=.010); tube(mb, [(0, -.10, .42), (0, .10, .36), (0, .35, .40)], .006, col=ROPE, n=5, reg=PLASTER, k=3)
    n = 4; c = s/n
    with put(mb, 0, -.075, zc, 0, -9):
        box(mb, R, (0, -.018, -s/2-.045), (s+.08, .085, .032), W, 0, bev=.009); box(mb, R, (0, .012, 0), (s+.05, .022, s+.05), '#8E7E9E', 0, bev=.006); y = -.004
        for i in range(n):
            for j in range(n):
                x, z = -s/2+c*(i+.5), -s/2+c*(j+.5); k = (i*5+j*3) % 7; a, b = QU[(i+2*j) % 6], ('#F4EDE0', QU[(i+2*j+3) % 6])[(i+j) % 2]
                if (i, j) == (2, 1):
                    [box(mb, R, (x+dx*c*.40+(q-1)*.05*(dz != 0), y-.001, z+dz*c*.40+(q-1)*.05*(dx != 0)), (.026 if dz else .005, .002, .026 if dx else .005), '#F4EDE0', 0, bev=.0003) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for q in range(3)]; rod(mb, (x, y, z), (x+.012, y-.045, z+.012), .0022, STEEL, n=5); soft(mb, (x+.012, y-.045, z+.006), (.014, .014, .014), '#B8443A', 2, 0, 8, 6); continue
                with put(mb, x, y-.006, z, 0, 0, R.uniform(-2.5, 2.5)):
                    e = c*.95; box(mb, R, (0, 0, 0), (e, .010, e), a, 0, bev=.003); T = lambda P, cc: flat_poly(mb, [(p*e, q*e) for p, q in P], cc, -.0062)
                    if k in (0, 5): [T([(-.5+.25*q+.03, -.47), (-.5+.25*q+.13, -.47), (-.5+.25*q+.13, .47), (-.5+.25*q+.03, .47)], b) for q in range(4)]
                    elif k == 1: [T([(p*.27+.075*math.cos(t), q*.27+.075*math.sin(t)) for t in (6.2832*m/9 for m in range(9))], b) for p in (-1, 0, 1) for q in (-1, 0, 1)]
                    elif k == 2: T([(-.46, -.46), (.46, -.46), (.46, .46)], b)
                    elif k == 3: T([(0, -.46), (.46, 0), (0, .46), (-.46, 0)], b); flat_poly(mb, [(0, -.22*e), (.22*e, 0), (0, .22*e), (-.22*e, 0)], a, -.0068)
                    elif k == 4: [T([(p, q), (p+.23, q), (p+.23, q+.23), (p, q+.23)], b) for p in (-.46, 0) for q in (-.23, .23)]+[T([(p, q), (p+.23, q), (p+.23, q+.23), (p, q+.23)], b) for p in (-.23, .23) for q in (-.46, 0)]
                    else: [T([(0, 0), (.44*math.cos(t-.30), .44*math.sin(t-.30)), (.46*math.cos(t), .46*math.sin(t)), (.44*math.cos(t+.30), .44*math.sin(t+.30))], b) for t in (6.2832*m/6 for m in range(6))]
        spool(mb, R, -.30, -.026, -s/2-.030, '#B8443A', .55); spool(mb, R, -.22, -.026, -s/2-.030, '#5E7EA8', .55); [ring_rod(mb, (.24+.034*q, -.034, -s/2-.022), .015, .004, STEEL, 12) for q in (0, 1)]; [rod(mb, (.24+.034*q, -.034, -s/2-.022), (.36-.014*q, -.028, -s/2-.020), .004, STEEL, .001, 6) for q in (0, 1)]
    x, y = .42, -.36; wick(mb, [(0, 0, .6), (.12, 0, .7), (.155, .08, 1), (.165, .15, 1.05), (.150, .145, .8), (.12, .04, .4)], '#B8864A', (x, y, 0), 32); ring_rod(mb, (x, y, .15), .163, .008, '#7E5230', 26)
    for i in range(11): a = 2.4*i; q = .10*math.sqrt(i/11); box(mb, R, (x+q*math.cos(a), y+q*math.sin(a), .12+.010*i), (R.uniform(.09, .15), R.uniform(.08, .13), .007), QU[i % 6], 0, Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(-.45, .45), 4, 'X'), .002)
    box(mb, R, (.12, -.42, .006), (.12, .11, .006), QU[4], 0, Matrix.Rotation(.5, 4, 'Z'), .002); box(mb, R, (.16, -.52, .006), (.10, .10, .006), QU[3], 0, Matrix.Rotation(1.1, 4, 'Z'), .002); return mb
@enrich('marsh_wash_home')
def _(rm, R, F):
    rm.put(p_suds_tub(R), -.32, 1.62, 6); rm.put(p_linen_airer(R), -.30, .98, 0, 3.32, 'Ceiling', False); rm.put(p_memory_easel(R), -1.05, -1.48, 152)
