# Terza revisione delle stanze, gruppo B (eseguito da hollow_plains_interiors.py): casa del tamburaio, camera del salatore, stanza sul molo, camere del te', piano col balcone.
# Queste cinque stanze non passano da grow(): le misure sono quelle finali. I pezzi nuovi stanno su pareti, travi e angoli.
def disc_fan(mb, y, r, col, n=32, hole=0., reg=None, wob=0.):
    """Disco piatto verso -Y, con ombra leggera al bordo."""
    P = [(r*(1+wob*math.sin(5*a)+wob*.6*math.sin(9*a+1))*math.sin(a), r*(1+wob*math.sin(5*a)+wob*.6*math.sin(9*a+1))*math.cos(a)) for a in (2*math.pi*i/n for i in range(n))]
    with tint(mb, col): mb.add([(0, y, 0)]+[(x, y, z) for x, z in P], [(0, 1+(i+1) % n, 1+i) for i in range(n)], [uv(reg or PLASTER, .5, .5)]+[uv(reg or PLASTER, .5+.4*x/r, .5+.4*z/r) for x, z in P], [1.04]+[.88]*n, smooth=False)
    return P
def p_harbor_drum(R, r=.46, L=.46, zc=.86):
    """Il grande tamburo del porto sul suo cavalletto: fusto dipinto, pelle borchiata, l'onda ancora a meta', barattoli e pennello a terra."""
    mb = MB(); o = mb.M.copy(); w = '#7A5636'
    mb.M = o @ Matrix.Translation((0, -.10, zc)) @ Matrix.Rotation(math.pi/2, 4, 'X')
    turn(mb, [(r*.90, 0, .7), (r*1.03, L*.22, .9), (r*1.09, L*.5, 1), (r*1.04, L*.78, 1), (r*.94, L, .9)], '#A8503A', reg=W_PAINT[1], n=40, sm=2); turn(mb, [(r*.97, L-.075, .7), (r*.985, L-.03, .95), (r*.96, L+.006, 1.02), (r*.55, L+.014, 1.04), (0, L+.010, 1.04)], '#EADDBE', reg=PLASTER, n=40)
    for z in (.10, L-.115): ring_rod(mb, (0, 0, z), r*(1.0 if z < .2 else 1.005), .014, '#D9A23A', 40)
    for i in range(30): a = 2*math.pi*i/30; soft(mb, (r*.985*math.cos(a), r*.985*math.sin(a), L-.062), (.030, .030, .024), BRASS, 2, 0, 8, 5, reg=PLASTER)
    for i in range(10): a = 2*math.pi*(i+.5)/10; soft(mb, (r*1.085*math.cos(a), r*1.085*math.sin(a), L*.5-.05), (.085, .085, .10), ('#EADFC6', '#4C9A92')[i % 2], 2, 0, 10, 7)
    mb.M = o; yf = -.10-L-.022
    with put(mb, 0, yf, zc): wave_band(mb, R, -r*.74, r*.74, .10, r*.50, SEAG, y=0.); wave_band(mb, R, -r*.84, r*.10, -.08, r*.47, '#D8694A', y=0.); wave_band(mb, R, -r*.62, -r*.10, -.23, r*.26, '#D9A23A', y=0.)
    for y in (-.17, -.10-L+.10):                                                                       # cavalletto: due selle a X con culla
        for s_ in (-1, 1): seg(mb, R, (s_*.50, y, .02), (s_*.30, y, zc-.30), (.085, .075), w, .014); curve_seg(mb, R, (s_*.24, y, zc-r*.98-.03), (s_*.43, y, zc-r*.86), (s_*.545, y, zc-.12), (.075, .075), w, 5); soft(mb, (s_*.545, y, zc-.13), (.085, .085, .075), BRASS, 2, 0, 12, 8, reg=PLASTER)
        box(mb, R, (0, y, .16), (.86, .065, .085), w, 0, bev=.014); box(mb, R, (0, y, zc-r*1.05-.06), (.62, .075, .085), w, 0, bev=.014)
    for s_ in (-1, 1): box(mb, R, (s_*.44, -.10-L/2+.015, .16), (.065, L+.10, .070), w, 1, bev=.012)
    rod(mb, (.24, -.56, .015), (.47, -.535, .56), .015, '#C99A5E', reg=W_PAINT[1]); soft(mb, (.485, -.53, .53), (.105, .105, .105), '#D8694A', 2.2, .04, 14, 9); ring_rod(mb, (.462, -.538, .528), .024, .006, ROPE, 12)
    return mb
def p_wave_pots(R):
    """I due barattoli di colore dell'onda, col pennello dentro."""
    mb = MB()
    for x, y, c in ((-.08, 0, SEAG), (.07, -.06, '#D8694A')): turn(mb, [(.052, 0, .8), (.058, .012, 1), (.056, .095, 1), (.060, .102, 1), (.052, .104, .8), (.050, .080, .7)], '#B08A62', (x, y, 0), n=16); turn(mb, [(0, .084, 1), (.051, .084, 1)], c, (x, y, 0), reg=PLASTER, n=16); soft(mb, (x-.02, y-.05, .040), (.028, .012, .055), c, 2, .1, 9, 7)
    rod(mb, (.07, -.06, .07), (.12, -.10, .27), .006, '#C99A5E', n=7, reg=W_PAINT[1]); return mb
def p_skin_stretch(R, w=.94, h=.96, col='#E6D2A8'):
    """Pelle di tamburo tesa su un telaio di pertiche con la corda a zig-zag."""
    mb = MB(); W = '#8A6240'; y = -.075; [pole(mb, R, (-w/2-.05, y, s_*(h/2-.03)), (w/2+.05, y, s_*(h/2-.03)), .024, W, .08) for s_ in (-1, 1)]; [pole(mb, R, (s_*(w/2-.03), y+.03, -h/2-.05), (s_*(w/2-.03), y+.03, h/2+.05), .024, W, .08) for s_ in (-1, 1)]
    [lash(mb, (sx*(w/2-.03), y+.015, sz*(h/2-.03)), .042, (sx, 0, sz), 4, .008) for sx in (-1, 1) for sz in (-1, 1)]; n = 36; r = min(w, h)/2-.13
    P = disc_fan(mb, y, r, col, n, wob=.045); tube(mb, [(x, y-.004, z) for x, z in P+P[:1]], .010, col=tuple_hex(col, .80), n=6, reg=PLASTER, k=1); disc_fan(mb, y-.004, r*.50, tuple_hex(col, 1.06), 24, wob=.10); T = []
    for i, (x, z) in enumerate(P[::2]): k = max(abs(x)/(w/2-.03), abs(z)/(h/2-.03)); T += [(x, y-.012, z), (x/k, y-.028, z/k)]
    tube(mb, T+T[:1], .0055, col=ROPE, n=5, reg=PLASTER, k=1); return mb
def p_drum_pole(R, L=1.5, H=.25):
    """Pertica appesa alle travi con tamburelli finiti, cerchi e nastri: l'origine e' al soffitto."""
    mb = MB(); pole(mb, R, (-L/2-.08, 0, -H), (L/2+.08, 0, -H), .024, '#8A6240', .08); [(rod(mb, (s_*L*.40, 0, .06), (s_*L*.40, 0, -H), .009, ROPE, n=6), lash(mb, (s_*L*.40, 0, -H), .034, (1, 0, 0), 4, .009)) for s_ in (-1, 1)]
    for i, (x, r, c) in enumerate(((-.60, .150, '#D8694A'), (-.24, .185, SEAG), (.16, .140, '#D9A23A'), (.52, .175, '#7A5E8A'))):
        d = .13+.05*(i % 2); z = -H-d-r; tube(mb, [(x-r*.5, 0, z+r*.86), (x, 0, -H+.030), (x+r*.5, 0, z+r*.86)], .006, col=ROPE, n=5, reg=PLASTER)
        with put(mb, x, 0, z, R.uniform(-14, 14)):
            o = mb.M.copy(); mb.M = o @ Matrix.Rotation(math.pi/2, 4, 'X'); turn(mb, [(r*.90, -.05, .6), (r, -.05, .9), (r*1.02, 0, 1), (r, .05, .95)], c, reg=W_PAINT[1], n=30); turn(mb, [(r*1.03, .030, .8), (r*1.03, .052, 1), (r*.96, .060, 1), (0, .062, 1.03)], '#EADDBE', reg=PLASTER, n=30); turn(mb, [(0, -.048, .8), (r*.97, -.048, .8)], '#EADDBE', reg=PLASTER, n=30); mb.M = o; ring_rod(mb, (0, .045, 0), r*1.01, .008, BRASS, 28, 'y'); ring_rod(mb, (0, -.026, 0), r*1.035, .007, ROPE, 28, 'y'); [soft(mb, (r*.60*math.cos(a), -.066, r*.60*math.sin(a)-r*.15), (r*.30, .010, r*.30), c, 2, 0, 10, 5) for a in (1.0472*j for j in range(6))]; soft(mb, (0, -.066, -r*.22), (r*.44, .010, r*.44), tuple_hex(c, .8), 2, 0, 14, 5)
            for q in (-.03, .03): tube(mb, [(q, 0, -r), (q*1.6+.012, -.01, -r-.10), (q*1.2, 0, -r-.20)], .008, .004, tuple_hex(c, 1.12), 5, PLASTER, 3)
    return mb
def p_salt_ledge(R, w=1.05):
    """Mensola del sale: cristalli rosa e bianchi in ordine di grandezza, vasetti etichettati a fasce, un blocco acceso da una fiammella dietro."""
    mb = MB(); W = '#8A6A4C'; box(mb, R, (0, -.13, 0), (w, .26, .045), W, 0, bev=.012); [curve_seg(mb, R, (s_*(w/2-.13), -.02, -.19), (s_*(w/2-.13), -.05, -.05), (s_*(w/2-.13), -.21, -.028), (.032, .038), W, 5) for s_ in (-1, 1)]; ring_rod(mb, (0, -.255, .035), .001, .001, W, 3); tube(mb, [(-w/2+.02, -.245, .055), (0, -.245, .035), (w/2-.02, -.245, .055)], .008, col=ROPE, n=6, reg=PLASTER)
    def crystal(x, y, z, s, c, k=5):
        for i in range(k):
            a = 6.2832*i/k+x*9; t = 0 if i == 0 else .32; h = s*(1. if i == 0 else R.uniform(.45, .78)); q = s*(.20 if i == 0 else .15); b = Vector((x+(0 if i == 0 else s*.16*math.cos(a)), y+(0 if i == 0 else s*.13*math.sin(a)), z)); d = Vector((t*math.cos(a), t*math.sin(a), 1)).normalized(); rod(mb, b, b+d*h*.76, q, c, q*.92, 6); rod(mb, b+d*h*.75, b+d*h, q*.92, tuple_hex(c, 1.10), .002, 6)
    crystal(-.34, -.13, .02, .33, '#FFC2B2', 7); crystal(-.10, -.12, .02, .22, '#FFF8F2'); crystal(.05, -.16, .02, .14, '#FFD6CA')
    with glow(mb, '#F6A878'): lathe(mb, [(0, .022, .7), (.078, .022, .8), (.092, .07, 1), (.080, .14, 1.), (.050, .19, .95), (0, .205, .9)], PLASTER, (.18, -.12, 0), n=7)
    turn(mb, [(0, .0, .6), (.105, .022, 1), (.105, .036, 1), (0, .036, .8)], '#6E4E36', (.18, -.12, 0), n=18)
    for x, c in ((.34, '#F2EEE6'), (.45, '#E8B4A4')): turn(mb, [(.042, .022, .8), (.047, .035, 1), (.047, .125, 1), (.036, .145, .9), (.040, .155, 1)], '#7FA8A4', (x, -.13, 0), reg=PLASTER, n=18); turn(mb, [(.0475, .045, 1), (.0480, .100, 1)], c, (x, -.13, 0), reg=PLASTER, n=18); turn(mb, [(.041, .152, .8), (.041, .172, 1), (0, .175, 1)], '#A8784A', (x, -.13, 0), n=14)
    return mb
def p_wind_rose(R, r=.40):
    """Rosa dei venti intagliata e dipinta, fatta con il fondo di una botte: doghe, cerchio di ferro, otto punte in rilievo."""
    mb = MB(); n = 7
    for i in range(n):
        x0, x1 = -r+2*r*i/n, -r+2*r*(i+1)/n; xm = (x0+x1)/2; hh = math.sqrt(max(.004, r*r-xm*xm)); box(mb, R, (xm, -.030, 0), (2*r/n-.004, .040, 2*hh-.012), R.choice(('#4E8A8E', '#47808A', '#569296')), 2, bev=.006)
    ring_rod(mb, (0, -.034, 0), r, .020, '#77757C', 44, 'y'); ring_rod(mb, (0, -.054, 0), r*.80, .006, '#EADFC6', 40, 'y'); [soft(mb, (r*.90*math.sin(a), -.055, r*.90*math.cos(a)-.010), (.020, .012, .020), '#D9A23A', 2, 0, 8, 5) for a in (2*math.pi*i/24 for i in range(24)) if True]
    for k, (q, w_, y, cs) in enumerate(((.60, .16, -.060, ('#EADFC6', '#C9B48E')), (.86, .20, -.072, ('#E07A52', '#A8432F')))):
        for i in range(4):
            a = math.pi/2*i+(math.pi/4 if k == 0 else 0); tip = (r*q*math.sin(a), -.056, r*q*math.cos(a))
            for s_ in (-1, 1):
                b = a+s_*math.pi/4; v = (r*w_*1.25*math.sin(b), -.056, r*w_*1.25*math.cos(b)); V = [(0, y-.022, 0), tip, v]
                with tint(mb, cs[(s_+1)//2]): mb.add(V, [(0, 2, 1) if s_ > 0 else (0, 1, 2)], [uv(W_PAINT[1], .4+p[0], .4+p[2]) for p in V], [1.05, .96, .92], smooth=False)
    soft(mb, (0, -.092, -.035), (.070, .040, .070), BRASS, 2, 0, 16, 9, reg=PLASTER); soft(mb, (0, -.050, r*.90-.02), (.060, .040, .055), '#E07A52', 2, 0, 12, 8); return mb
def p_spar_sling(R, L=5.1, xs=(-2.13, 0, 2.13)):
    """Vela a righe arrotolata con pennoni e un remo, posata sulle catene del tetto e legata: z = 0 e' il dorso delle travi."""
    mb = MB(); rod(mb, (-L/2, .12, .050), (L/2, .12, .050), .046, '#A0784E', .036, 14, W_PAINT[1]); rod(mb, (-L/2+.35, -.02, .042), (L/2-.15, -.02, .042), .040, '#8E6844', .034, 14, W_PAINT[1]); a, b = -L/2+.55, L/2-.65; n = 22
    for i in range(n):
        x0, x1 = lerp(a, b, i/n), lerp(a, b, (i+1)/n); q = lambda x: .098+.014*math.sin(x*7)+.010*math.sin(x*17)-(.030 if min(abs(x-t) for t in xs+(-1.1, 1.1)) < .10 else 0)-.05*max(0, abs(2*(x-a)/(b-a)-1)-.88)/.12
        o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, .055, .165)) @ Matrix.Rotation(math.pi/2, 4, 'Y'); turn(mb, [(q(x0), x0, .94), (q((x0+x1)/2)+.004, (x0+x1)/2, 1), (q(x1), x1, .94)], ('#EADFC6', '#EADFC6', '#D8694A')[i % 3], reg=PLASTER, n=16, wob=.03, seed=3); mb.M = o
    for x in (a, b): soft(mb, (x, .055, .105), (.05, .13, .13), '#D9CBAE', 2.2, .1, 14, 9)
    for x in xs+(-1.1, 1.1): lash(mb, (x, .055, .115), .155 if x in xs else .128, (1, 0, 0), 4, .011)
    for x in xs: tube(mb, [(x+.03, -.10, .09), (x+.06, -.13, -.03), (x+.02, -.125, -.16)], .010, .006, ROPE, 6, PLASTER, 3)
    oar(mb, R, (-L/2+.9, -.13, .030), (L/2-1.5, -.13, .035), tip=SEAG); return mb
def p_chart_basket(R, n=9):
    """Cesto alto di vimini con le carte arrotolate e un cannocchiale."""
    mb = MB(); H = .44; turn(mb, [(0, .005, .5), (.125, .008, .8), (.140, .06, .95), (.150, H*.6, 1), (.165, H, 1), (.150, H, .7), (.135, .20, .4)], '#B8905A', n=20, reg=PLASTER)
    for j in range(11): z = .03+.038*j; ring_rod(mb, (0, 0, z), lerp(.134, .166, z/H), .0125, ('#C9A468', '#A87E4C')[j % 2], 20)
    for i in range(n):
        a = 2.4*i; q = .085*math.sqrt(i/n); x, y = q*math.cos(a), q*math.sin(a); t = Vector((x*1.9, y*1.9, 1)).normalized(); b = Vector((x, y, .12)); L = R.uniform(.50, .74); r = R.uniform(.019, .028); c = R.choice(('#EBDDB8', '#DDC898', '#E8D3A2')); rod(mb, b, b+t*L, r, c, n=12); p = b+t*(L-.004); rod(mb, p, p+t*.006, r*.62, '#A88A5A', n=10); ring_rod(mb, b+t*(L*.80), r+.003, .005, ('#B8402C', SEAG, '#D9A23A')[i % 3], 10)
    b, t = Vector((.06, -.09, .22)), Vector((.22, -.28, 1)).normalized(); [rod(mb, b+t*u, b+t*v, r, c, n=14) for u, v, r, c in ((0, .26, .026, '#6E3A2A'), (.25, .28, .029, BRASS), (.28, .40, .021, BRASS), (.40, .43, .026, BRASS))]; return mb
def p_gable_sail(R, w=4.1, h=1.12, ax=.25):
    """Vecchia vela latina stesa sul timpano: ferzi colorati, cuciture, una toppa, inferitura legata al pennone; la cima va al colmo."""
    mb = MB(); cs = ('#D8694A', '#EADFC6', '#4C9A92', '#EADFC6', '#D9A23A', '#EADFC6'); K = 6; f = lambda u, v: Vector((lerp(w*(u-.5), ax, v), -.03-.05*math.sin(math.pi*u)*(1-v)-.016*math.sin(u*21+v*3)*(1-v), h*v-.05*math.sin(math.pi*u)*(1-v)*math.sin(math.pi*min(1, v*4+.0))))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for i in range(K):                                                                                  # ferzi orizzontali: ogni fascia un colore
        with tint(mb, cs[i]): both_sheet(mb, lambda u, v, i=i: f(u, min(.985, lerp(i/K, (i+1)/K, v))), 30, 3)
    mb.cls = o
    for i in range(1, K): tube(mb, [f(j/24, i/K)+Vector((0, -.010, 0)) for j in range(25)], .005, col='#A88E62', n=4, reg=PLASTER, k=1)
    for u in (0, 1): tube(mb, [f(u, j/12*.985)+Vector((0, -.004, 0)) for j in range(13)], .013, col=ROPE, n=6, reg=PLASTER, k=1)
    rod(mb, (-w/2-.10, -.035, -.055), (w/2+.10, -.035, -.055), .036, '#8E6844', .030, 12, W_PAINT[1]); [lash(mb, (lerp(-w/2+.05, w/2-.05, j/10), -.035, -.055), .042, (1, 0, 0), 2, .007) for j in range(11)]
    [lash(mb, (s_*w*.47, -.035, -.055), .050, (1, 0, 0), 5, .010) for s_ in (-1, 1)]; [rod(mb, (s_*w*.47, -.035, -.055), (s_*w*.47, .16, .02), .010, ROPE, n=6) for s_ in (-1, 1)]; rod(mb, (ax, -.03, h*.97), (ax*.6, .02, h+.26), .011, ROPE, n=6); ring_rod(mb, (ax, -.03, h*.985), .032, .009, BRASS, 16, 'y')
    p = f(.36, .20)
    with put(mb, p.x, p.y-.016, p.z, 0): box(mb, R, (0, 0, 0), (.20, .006, .15), '#7FB4AC', 0, bev=.002); [box(mb, R, (sx*.092, -.006, -.055+.027*q), (.024, .005, .006), '#6E5A42', 0, bev=.001) for q in range(5) for sx in (-1, 1)]
    return mb
def p_buoy_pegs(R, w=1.62):
    """Asse coi pioli e i segnali delle nasse: galleggianti torniti, ognuno coi colori di una famiglia."""
    mb = MB(); box(mb, R, (0, -.025, 0), (w, .05, .11), SEAG, 0, bev=.012); box(mb, R, (0, -.054, -.043), (w-.02, .010, .012), '#EADFC6', 0, bev=.003)
    K = ((('#D8694A', '#EADFC6', '#D8694A'), .072, .34, 0), (('#EADFC6', '#3E6E9A', '#D9A23A'), .060, .44, 1), (('#D9A23A', '#A8432F', '#D9A23A'), .088, .28, 2), (('#3E8580', '#EADFC6', '#D8694A'), .064, .40, 1), (('#EADFC6', '#A8432F', '#3E6E9A'), .076, .32, 0))
    for i, (cs, r, L, kind) in enumerate(K):
        x = -w/2+.17+(w-.34)*i/4; rod(mb, (x, -.03, 0), (x, -.155, .025), .014, '#C99A5E', reg=W_PAINT[1]); d = .16+.09*(i % 2); y = -.125; tube(mb, [(x-.012, y, -d), (x-.018, y, -.02), (x, y-.004, .032), (x+.018, y, -.02), (x+.012, y, -d)], .007, col=ROPE, n=6, reg=PLASTER, k=3)
        P = {0: ((.35, 0), (.80, .16), (1, .36), (1, .64), (.80, .84), (.35, 1)), 1: ((.30, 0), (.95, .10), (1, .33), (1, .66), (.95, .90), (.30, 1)), 2: ((.25, 0), (.72, .14), (.98, .38), (.98, .62), (.72, .86), (.25, 1))}[kind]
        for (a, b), c in zip(((0, 2), (2, 3), (3, 5)), cs): turn(mb, [(r*P[j][0], -d-L+L*P[j][1], .96) for j in range(a, b+1)], c, (x, y, 0), reg=W_PAINT[1], n=20, sm=0 if b-a == 1 else 1)
        turn(mb, [(0, -d-L-.09, .7), (.013, -d-L-.09, .8), (.013, -d-L, 1)], '#A87E4C', (x, y, 0), n=9); turn(mb, [(r*.36, -d-.002, 1), (.016, -d+.03, 1), (0, -d+.032, 1)], '#A87E4C', (x, y, 0), n=12); tube(mb, [(x, y, -d-L-.08), (x+.018, y, -d-L-.15), (x+.004, y-.01, -d-L-.21)], .007, .005, ROPE, 5, PLASTER, 3)
    return mb
def p_sea_dado(R, w, h=.72):
    """Zoccolo di assi dipinte con gli avanzi di vernice delle barche: verde mare consumato, regolo crema e un'onda a mano."""
    mb = MB(); n = max(1, round(w/.19)); cs = (SEAG, '#5CA79E', '#45908A', '#68AEA4', '#4C9A92')
    for i in range(n): box(mb, R, (w*(i+.5)/n, -.040, h/2+.01), (w/n-.005, .030, h), R.choice(cs), 2, bev=.004)
    box(mb, R, (w/2, -.055, h+.025), (w, .060, .045), '#E4D6B8', 0, bev=.010); box(mb, R, (w/2, -.050, .05), (w, .045, .10), '#D8CBB0', 0, bev=.008); wave_band(mb, R, .06, w-.06, h*.60, .34, '#EFE6D2', (), -.062); return mb
def p_boat_slip(R):
    """Il banchetto dei modellini: una barchetta in costruzione con le ordinate a vista, il barattolo di corallo, trucioli e coltello."""
    mb = MB(); h = .70; [box(mb, R, (0, -.11+.14*i-.03, h-.02), (1.0, .135, .040), ('#A07C58', '#8E6A48', '#96724E')[i], 0, bev=.008) for i in range(3)]
    for s_ in (-1, 1): box(mb, R, (s_*.38, 0, h-.065), (.07, .38, .05), '#7E6048', 1, bev=.010); [seg(mb, R, (s_*.38, q*.13, h-.07), (s_*.42, q*.21, .01), (.05, .05), '#7E6048', .010) for q in (-1, 1)]; box(mb, R, (s_*.40, 0, .24), (.04, .34, .045), '#7E6048', 1, bev=.008)
    with put(mb, -.06, .01, h+.055, 6):
        L, D = .74, .15; B = lambda t: .135*max(0, 1-(2*t-1)**2)**.62; Z = lambda t: .10*abs(2*t-1)**2.4; tube(mb, [(L*(t-.5), 0, .012+Z(t)*.9) for t in (i/12 for i in range(13))], .013, col='#7E5434', n=7, reg=W_PAINT[1], k=1)
        rib = lambda t, a: Vector((L*(t-.5), B(t)*math.sin(a), .012+Z(t)+D*(1-math.cos(a)))); [tube(mb, [rib(t, math.pi/2*(j/6-1)) for j in range(13)], .0075, col='#D2AE7A', n=6, reg=W_PAINT[1], k=1) for t in (.12, .24, .37, .50, .63, .76, .88)]
        for s_ in (-1, 1): tube(mb, [rib(i/16, s_*math.pi/2) for i in range(17)], .010, col='#8E5E3A', n=6, reg=W_PAINT[1], k=1)
        for a0, a1, c in ((.10, .80, '#D8694A'), (.84, 1.20, '#EADFC6')):
            with tint(mb, c): both_sheet(mb, lambda u, v, a0=a0, a1=a1: rib(u, -lerp(a0, a1, v))+Vector((0, -.010*math.sin(math.pi*u), -.004)), 20, 4)
        with tint(mb, '#D8694A'): both_sheet(mb, lambda u, v: rib(u, lerp(.10, .72, v))+Vector((0, .010*math.sin(math.pi*u), -.004)), 20, 4); [tube(mb, [(s_*(L/2-.004), 0, .10), (s_*(L/2+.012), 0, .19), (s_*(L/2+.006), 0, .28)], .013, col='#7E5434', n=7, reg=W_PAINT[1], k=2) for s_ in (-1, 1)]
        for x in (-.20, .20): box(mb, R, (x, 0, -.012), (.03, .24, .075), '#8E6A48', 1, bev=.006)
    turn(mb, [(.044, 0, .8), (.049, .010, 1), (.047, .080, 1), (.051, .086, 1), (.044, .088, .8), (.042, .066, .7)], '#B08A62', (.41, .09, h), n=16); turn(mb, [(0, .070, 1), (.043, .070, 1)], '#D8694A', (.41, .09, h), reg=PLASTER, n=16); rod(mb, (.41, .09, h+.05), (.455, .13, h+.23), .0055, '#C99A5E', n=7, reg=W_PAINT[1])
    rod(mb, (.27, -.15, h+.012), (.37, -.13, h+.012), .011, '#6E3A2A', n=8); box(mb, R, (.425, -.119, h+.010), (.115, .020, .005), STEEL, 0, Matrix.Rotation(.2, 4, 'Z'), .002); wood_curls(mb, R, -.02, -.02, .80, .32, 14, h+.004) if False else [ring_rod(mb, (R.uniform(-.42, .25), R.choice((-.155, .165))+R.uniform(-.01, .01), h+.012), R.uniform(.010, .017), .0035, '#E2C08A', 9, R.choice('xy')) for _ in range(9)]
    return mb
def p_irori(R, s=.92, H=2.28, hz=.44):
    """Focolare basso dei viaggiatori: cornice di legno lucido, cenere pettinata, braci, bollitore appeso a un gancio di bambu' che scende dalla catena del tetto; tazze sul bordo."""
    mb = MB(); W = '#6E3E26'; b = .125
    for q in (-1, 1): box(mb, R, (0, q*(s/2-b/2), .075), (s, b, .15), W, 0, bev=.014); box(mb, R, (q*(s/2-b/2), 0, .075), (b, s-2*b, .15), tuple_hex(W, 1.10), 1, bev=.014); [soft(mb, (q*(s/2-.03), r*(s/2-.03), .145), (.05, .05, .012), BRASS, 4, 0, 10, 5, reg=PLASTER) for r in (-1, 1)]
    e = s/2-b; mb_quad(mb, [(-e, -e, .070), (e, -e, .070), (e, e, .070), (-e, e, .070)], '#A89E94'); [ring_rod(mb, (0, 0, .072), .185+.045*i, .006, ('#BDB4A8', '#9A9086')[i % 2], 26) for i in range(3)]
    with put(mb, 0, 0, .072): embers(mb, R, .24, .24, 14, .045, .85); [rod(mb, (.17*math.cos(a), .17*math.sin(a), .012), (.03*math.cos(a), .03*math.sin(a), .050), .015, '#4E3A2E', n=8, reg=W_PAINT[1]) for a in (.4, 1.9, 3.3, 4.9)]
    with put(mb, 0, 0, .12): flame(mb, R, .16, .12, 3)
    rod(mb, (0, 0, 1.02), (0, 0, H-.10), .026, '#B8924E', .024, 12); [ring_rod(mb, (0, 0, z), .027, .0055, '#8E6A34', 12) for z in (1.04, 1.32, 1.62, 1.92, H-.14)]; rod(mb, (0, 0, H-.12), (0, 0, H+.02), .008, ROPE, n=6); lash(mb, (0, 0, H-.02), .034, (0, 0, 1), 5, .010)
    rod(mb, (0, 0, .80), (0, 0, 1.06), .009, IRONC, n=8); seg(mb, R, (-.16, 0, 1.075), (.13, 0, 1.115), (.040, .030), W, .010); tube(mb, [(0, 0, .82), (.004, 0, .775), (.030, 0, .755), (.045, 0, .78)], .009, col=IRONC, n=7, reg=PLASTER); kz = hz
    turn(mb, [(0, 0, .6), (.105, .006, .7), (.148, .06, 1), (.140, .125, 1), (.085, .170, 1), (.060, .178, .8), (.064, .190, 1), (0, .205, 1)], '#4A4643', (0, 0, kz), reg=PLASTER, n=26, sm=1); soft(mb, (0, 0, kz+.198), (.032, .032, .032), BRASS, 2, 0, 9, 6, reg=PLASTER); tube(mb, [(.125, 0, kz+.09), (.185, 0, kz+.115), (.205, 0, kz+.165)], .019, .012, '#4A4643', 10, PLASTER); tube(mb, [(-.125, 0, kz+.135), (-.12, 0, kz+.25), (0, 0, kz+.318), (.12, 0, kz+.25), (.125, 0, kz+.135)], .009, col=IRONC, n=7, reg=PLASTER)
    for x, y, c in ((-.12, -s/2+.06, '#C9D2CE'), (.06, -s/2+.065, '#7E9A7E'), (s/2-.06, .10, '#C98A5A')): turn(mb, [(.022, .150, .7), (.036, .165, 1), (.040, .205, 1), (.035, .205, .8), (.030, .172, .6), (0, .170, .6)], c, (x, y, 0), reg=PLASTER, n=16); turn(mb, [(0, .192, 1), (.034, .192, 1)], '#8A9A4A', (x, y, 0), reg=PLASTER, n=14)
    [rod(mb, (-.07+.022*i, s/2-.08, .160), (.16+.022*i, s/2-.04, .160), .0045, IRONC, n=6) for i in (0, 1)]; return mb
def p_paper_fans(R, k=((0, 0, .50, '#B8402C', '#E9DAB4'), (-.45, -.26, .33, '#3A7A56', '#E2CFA0'), (.45, -.26, .33, '#4E6A8E', '#EBD3A0'))):
    """Tre ventagli di carta aperti e fissati al muro: pieghe vere, fascia dipinta, sole di foglia d'oro, nastro al perno."""
    mb = MB(); n = 18; o = getattr(mb, 'cls', None)
    for x0, z0, r, ca, cb in k:
        a = lambda i: math.radians(lerp(-78, 78, i/n)); y = lambda i: -.030-(.020 if i % 2 else 0); P = lambda i, q: (x0+r*q*math.sin(a(i)), y(i)*(.5+.5*q), z0-r*.42+r*q*math.cos(a(i)))
        mb.cls = CLOTH_
        for q0, q1, c in ((.42, .56, ca), (.56, .86, cb), (.86, 1., ca)):
            for i in range(n):
                V = [P(i, q0), P(i+1, q0), P(i+1, q1), P(i, q1)]
                with tint(mb, c): mb.add(V, [(0, 1, 2, 3)], [uv(PLASTER, .4+p[0]*.3, .4+p[2]*.3) for p in V], [.96 if i % 2 else .82]*4, smooth=False)
        mb.cls = o; [rod(mb, P(i, 0), P(i, .46), .0050, '#7A4E2C', .0065, 6) for i in range(0, n+1, 2)]; [seg(mb, R, P(i, 0), P(i, 1.01), (.016, .012), '#5E3420', .003) for i in (0, n)]
        c = P(n//2+3, .70); soft(mb, (c[0], -.056, c[2]-r*.08), (r*.16, .010, r*.16), '#D9A23A', 2, 0, 16, 6); soft(mb, (x0, -.030, z0-r*.42-.014), (.030, .040, .030), BRASS, 2, 0, 9, 6, reg=PLASTER); [tube(mb, [(x0, -.040, z0-r*.42), (x0+s_*.020, -.045, z0-r*.42-.09), (x0+s_*.012, -.040, z0-r*.42-.18)], .007, .004, ca, 5, PLASTER, 3) for s_ in (-1, 1)]
    return mb
def p_pleat_lantern(R, drop=.10, r=.15, H=.34, cols=('#D9622E', '#FFC66E', '#FFE2A0'), wood='#5E3420'):
    """Lampioncino di carta a soffietto: pieghe fitte, fascia di colore, cappelli di legno e nappa."""
    mb = MB(); rod(mb, (0, 0, .02), (0, 0, -drop), .006, IRONC, n=6); z1 = -drop-.035; n = 13; f = lambda t: r*(.52+.48*math.sin(math.pi*lerp(.10, .90, t))); turn(mb, [(r*.55, z1-.014, .8), (r*.62, z1-.004, 1), (r*.56, z1+.010, 1), (0, z1+.036, 1)], wood, n=18); turn(mb, [(0, z1-H-.034, .7), (r*.50, z1-H-.016, .9), (r*.60, z1-H-.004, 1), (r*.50, z1-H+.008, .8)], wood, n=18)
    for i in range(n):
        t0, t1 = i/n, (i+1)/n; c = cols[0] if i in (0, 1, n-1, n-2) else cols[1] if i in (2, 3, n-3, n-4) else cols[2]
        with glow(mb, c): lathe(mb, [(f(t1)*.945, z1-.008-(H-.014)*t1, .80), (f((t0+t1)/2)*1.03, z1-.008-(H-.014)*(t0+t1)/2, 1.), (f(t0)*.945, z1-.008-(H-.014)*t0, .80)], PLASTER, n=20)
    soft(mb, (0, 0, z1-H-.066), (.030, .030, .034), BRASS, 2, 0, 9, 6, reg=PLASTER); [tube(mb, [(0, 0, z1-H-.06), (.014*math.cos(a), .014*math.sin(a), z1-H-.10), (.017*math.cos(a), .017*math.sin(a), z1-H-.19)], .004, .003, cols[0], 4, PLASTER, 1) for a in (.524*q for q in range(12))]
    mb.hung = True; return mb
def p_travel_frame(R):
    """Il telaio da spalla di un viandante: rotolo di coperta, borraccia di zucca, cappello di paglia, bastone col campanello."""
    mb = MB(); W = '#8A5E38'; [seg(mb, R, (s_*.17, -.20, .01), (s_*.14, -.05, .96), (.032, .030), W, .007) for s_ in (-1, 1)]; at = lambda t: (-.20+.15*t, .01+.95*t)
    for t in (.12, .42, .72, .95): y, z = at(t); box(mb, R, (0, y, z), (.32, .024, .035), W, 0, bev=.006)
    y, z = at(.12); box(mb, R, (0, y-.10, z), (.34, .20, .028), W, 0, bev=.006); soft(mb, (0, y-.11, z+.012), (.31, .20, .27), '#5E6A4E', 4, .04, 20, 10); box(mb, R, (0, y-.215, z+.15), (.05, .012, .20), '#6E4430', 2, bev=.004); soft(mb, (0, y-.222, z+.13), (.030, .016, .030), BRASS, 2, 0, 9, 6, reg=PLASTER)
    y, z = at(.52); o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, y-.09, z)) @ Matrix.Rotation(math.pi/2, 4, 'Y'); turn(mb, [(0, -.21, .7), (.070, -.21, .9), (.084, -.17, 1), (.084, .17, 1), (.070, .21, .9), (0, .21, .7)], '#A8432F', reg=PLASTER, n=20); [turn(mb, [(.0855, q-.018, 1), (.0855, q+.018, 1)], '#E4D4AE', reg=PLASTER, n=20) for q in (-.13, 0, .13)]; [ring_rod(mb, (0, 0, q), .088, .008, '#6E4430', 20) for q in (-.075, .075)]; mb.M = o
    turn(mb, [(0, 0, .7), (.045, .01, .9), (.058, .05, 1), (.030, .098, .9), (.040, .128, 1), (.020, .165, 1), (.012, .172, .8), (0, .20, .9)], '#C98A3E', (.205, -.22, .50), n=16, sm=1); tube(mb, [(.205, -.22, .60), (.18, -.14, .70), (.15, -.09, .78)], .006, col='#B0463A', n=5, reg=PLASTER)
    o = mb.M.copy(); y, z = at(.86); mb.M = o @ Matrix.Translation((0, y-.055, z)) @ Matrix.Rotation(math.radians(82), 4, 'X'); [turn(mb, [(.235*(i+1)/9, .115*(1-(i+1)/9), .85), (.235*(i+.4)/9, .115*(1-(i+.4)/9)+.012, 1), (max(0, .235*i/9-.003), .115*(1-i/9), .85)], ('#D9BC74', '#C9A85E')[i % 2], reg=PLASTER, n=26) for i in range(9)]; mb.M = o
    rod(mb, (-.27, -.24, .0), (-.23, -.03, 1.30), .014, '#7A5232', .012, 9, W_PAINT[1]); ring_rod(mb, (-.23, -.035, 1.27), .030, .005, BRASS, 14, 'y'); turn(mb, [(.026, -.05, .8), (.022, -.03, 1), (.014, -.008, 1), (0, 0, 1)], BRASS, (-.20, -.045, 1.245), reg=PLASTER, n=12); return mb
def p_silk_runs(R, x0, xs, z=0., w=.40, col='#C9698A', edge='#E9D9B0', sag=.26, tail=(.62, .50), seed=0, tw=.20):
    """Pezza di seta appena tinta che passa sopra le catene del tetto e fa festone fra l'una e l'altra; z = 0 e' il dorso delle travi, xs la posizione delle travi."""
    mb = MB(); P = []; xs = list(xs); h = .112
    if tail[0]: P += [(xs[0]-h-.012, -tail[0]), (xs[0]-h-.012, -tail[0]*.5), (xs[0]-h-.004, -.02)]
    for a, b in zip(xs, xs[1:]): P += [(a-.05, .014), (a+.05, .014), (a+h+.01, -.010)]+[(lerp(a+h, b-h, t), -sag*4*t*(1-t)-.012) for t in (i/12 for i in range(1, 12))]+[(b-h-.01, -.010)]
    P += [(xs[-1]-.05, .014), (xs[-1]+.05, .014)]
    if tail[1]: P += [(xs[-1]+h+.004, -.02), (xs[-1]+h+.012, -tail[1]*.5), (xs[-1]+h+.012, -tail[1])]
    n = len(P)-1
    def f(u, v): q = min(n-1e-6, u*n); i = int(q); a, b = P[i], P[i+1]; t = q-i; x = lerp(a[0], b[0], t); j = [math.sin(math.pi*(x-c-.11)/(e-c-.22)) for c, e in zip(xs, xs[1:]) if c+.11 < x < e-.11]; k = j[0]**.7 if j else 0; return Vector((x, w*(v-.5)*(1-.08*math.sin(q*.9+seed))*(1-.22*k), lerp(a[1], b[1], t)-tw*2*(v-.5)*k+.010*math.sin(v*9+q*1.3+seed)*(1 if a[1] < -.03 else 0)))
    o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for v0, v1, c in ((0, .10, edge), (.10, .90, col), (.90, 1, edge)):
        with tint(mb, c): both_sheet(mb, lambda u, v, v0=v0, v1=v1: f(u, lerp(v0, v1, v)), n*2, 5 if c == col else 1)
    mb.cls = o; return mb
def p_thread_rail(R, w=1.12):
    """Canna di bambu' con le matasse di seta tinte in scala, dal rosa all'indaco, e i cartellini della prova colore."""
    mb = MB(); cs = ('#E9B4B8', '#D98AA0', '#C9698A', '#A0507E', '#7A4A86', '#5E5A92', '#4E6A8E', '#7FA8B4'); rod(mb, (-w/2-.05, -.10, .02), (w/2+.05, -.10, .02), .017, '#B8924E', .016, 12); [ring_rod(mb, (x, -.10, .02), .018, .004, '#8E6A34', 12) for x in (-.40, -.12, .18, .45)]; [(box(mb, R, (s_*(w/2-.03), -.02, .02), (.07, .035, .13), '#6E4628', 2, bev=.008), rod(mb, (s_*(w/2-.03), -.02, .0), (s_*(w/2-.03), -.12, .0), .010, '#6E4628', n=8)) for s_ in (-1, 1)]
    for i, c in enumerate(cs): x = -w/2+.10+(w-.20)*i/7; L = .40+.05*math.sin(i*2.1); hank(mb, R, x, .028, L, c, 4, .042); box(mb, R, (x+.012, -.150, -L*.52), (.034, .003, .050), '#EFE3C4', 2, Matrix.Rotation(.15*math.sin(i*3), 4, 'Y'), .001)
    return mb
def p_moon_hoop(R, r=.40):
    """Tondo da ricamo grande: seta indaco, luna d'oro pallido, ramo di prugno in fiore ancora da finire con l'ago appeso al filo."""
    mb = MB(); y = -.045; disc_fan(mb, y, r-.012, '#4A5E86', 44); [ring_rod(mb, (0, q, 0), rr, .013, c, 44, 'y') for q, rr, c in ((-.045, r, '#B07A46'), (-.028, r-.010, '#8E5E36'))]; soft(mb, (0, -.050, r-.018), (.050, .040, .060), BRASS, 3, 0, 10, 7, reg=PLASTER); tube(mb, [(-r*.35, -.03, r*.90), (0, -.012, r*1.28), (r*.35, -.03, r*.90)], .007, col='#B0463A', n=6, reg=PLASTER)
    with put(mb, r*.26, 0, r*.26): disc_fan(mb, y-.006, r*.36, '#F0DCA4', 30)
    B = [[(-.80, -.42), (-.46, -.28), (-.12, -.20), (.20, -.02), (.50, .10)], [(-.46, -.28), (-.36, .06), (-.44, .38)], [(-.12, -.20), (.02, .18), (-.02, .50)], [(.20, -.02), (.42, -.20), (.60, -.26)]]; [tube(mb, [(r*a, y-.012, r*b) for a, b in q], .014 if i == 0 else .009, .004, '#5E3A2A', 7, PLASTER, 4) for i, q in enumerate(B)]
    for i, (a, b, s) in enumerate(((-.40, .10, 1.), (-.46, .36, .8), (-.30, -.20, 1.1), (.0, .16, 1.), (-.04, .46, .8), (.22, .02, 1.1), (.50, .12, .85), (.42, -.18, .9), (-.62, -.36, .85), (.10, .32, .6), (-.36, .24, .6))):
        c = ('#F0C4C8', '#E58A9E', '#F6E6DC')[i % 3]; [soft(mb, (r*a+.024*s*math.cos(q), y-.016, r*b+.024*s*math.sin(q)-.015*s), (.030*s, .010, .030*s), c, 2, 0, 8, 4) for q in (1.257*k+i for k in range(5))]; soft(mb, (r*a, y-.021, r*b-.008*s), (.015*s, .010, .015*s), '#E2B24A', 2, 0, 7, 4)
    tube(mb, [(r*.60, y-.014, -r*.26), (r*.66, y-.03, -r*.60), (r*.60, y-.035, -r*1.02), (r*.62, y-.03, -r*1.16)], .003, col='#E58A9E', n=4, reg=PLASTER, k=4); rod(mb, (r*.62, y-.03, -r*1.15), (r*.63, y-.03, -r*1.33), .0035, STEEL, .001, 6); return mb
FURNITURE.update({f.__name__[2:]: f for f in (p_harbor_drum, p_wave_pots, p_skin_stretch, p_drum_pole, p_salt_ledge, p_wind_rose, p_spar_sling, p_chart_basket, p_gable_sail, p_buoy_pegs, p_boat_slip, p_irori, p_paper_fans, p_pleat_lantern, p_travel_frame, p_thread_rail, p_moon_hoop)})
@enrich('nr_drum_house')
def _(rm, R, F):                                                                                        # il tamburo della nebbia e' quasi pronto: manca l'ultima onda
    relight(rm, 1.08); rm.put(p_harbor_drum(R), 1.04, 1.84, 0); rm.put(p_wave_pots(R), .34, 1.62, 0, 0, 'Base', False); rm.light('omni', (.75, .35, 2.0), '#FFD2A0', 1.7, 3.6)
    on_wall(rm, F, 'WallLeft', p_skin_stretch(R, .82, .92), 2.24, 1.66, out=.05, solid=False); rm.put(p_drum_pole(R), 1.95, .55, 14, 2.74, 'Ceiling', False)
    rm.put(p_shaving_horse(R), .75, -2.42, 180); wood_curls(rm.g['Base'], R, .55, -1.95, .9, .5, 16)
@enrich('nr_salt_up')
def _(rm, R, F):                                                                                        # chi scrive le rotte: la vela arrotolata sulle travi, le carte nel cesto, il sale messo in fila
    relight(rm, 1.12); rm.put(p_spar_sling(R), 0, 1.22, 0, 2.505, 'Ceiling', False); on_wall(rm, F, 'WallBack', p_wind_rose(R), 2.40, 1.58, out=.04, solid=False); on_wall(rm, F, 'WallBack', p_salt_ledge(R), .84, 1.32, out=.04, solid=False); rm.light('omni', (-2.18, 2.38, 1.52), '#FFB48A', 1.1, 2.6)
    rm.put(p_chart_basket(R), -.95, -2.38); rm.put(p_rug_oval(R, .82, .56, ('#D8694A', '#EADFC6')), -2.02, 1.02, 12, .004, solid=False); rm.put(p_reed_chair(R, '#8E6E4C', '#D9A23A'), -2.30, 1.18, 62)
@enrich('nr_loft_room')
def _(rm, R, F):                                                                                        # la vela del nonno sul timpano, i segnali delle famiglie, il modellino da finire col bambino
    on_wall(rm, F, 'WallBack', p_gable_sail(R), 3.40, 2.60, out=.17, solid=False); rm.light('omni', (.2, 1.25, 2.75), '#FFE0B4', 1.5, 3.4); on_wall(rm, F, 'WallLeft', p_buoy_pegs(R), 2.95, 2.08, out=.05, solid=False)
    for g, a, b in (('WallLeft', 0, 5.9), ('WallBack', 0, 6.8), ('WallRight', 0, 5.9), ('WallFront', 0, 4.17), ('WallFront', 5.53, 6.8)): x, y, rz, _w = F[g]; q = math.radians(rz); rm.put(p_sea_dado(R, b-a), x+math.cos(q)*a, y+math.sin(q)*a, rz, 0, g, False)
    rm.put(p_boat_slip(R), -.28, -2.62, 180); rm.put(p_rug_round(R, .62, ('#3E6E9A', '#EADFC6', '#D9A23A', '#D8694A')), -1.45, -1.72, 0, .004, solid=False); rm.put(p_reed_chair(R, '#8E6E4C', '#D8694A'), -1.42, 1.62, -128); rm.put(p_rug_oval(R, .78, .46, ('#3E6E9A', '#EADFC6')), -1.88, 1.42, 0, .004, solid=False)
@enrich('ev_teahouse_up')
def _(rm, R, F):                                                                                        # la notte dei viandanti: il bollitore canta, un telaio da spalla aspetta la mattina
    relight(rm, 1.08); rm.put(p_irori(R), -.90, .82, 0); rm.light('omni', (-.90, .82, .42), '#FF8A3E', 1.9, 3.4, True); on_wall(rm, F, 'WallBack', p_paper_fans(R), 2.70, 1.70, out=.05, solid=False)
    on_wall(rm, F, 'WallRight', p_travel_frame(R), 2.62, out=.06)
    rm.light('omni', (2.35, -2.45, 1.75), '#FFC27A', 1.2, 3.2)
    for x, y, r, H, c, l in ((-2.70, 1.85, .16, .36, ('#C9442E', '#FFB45E', '#FFE2A0'), 1.2), (2.70, 1.72, .14, .30, ('#4E8A5E', '#D9D08A', '#FFF0B4'), 1.0), (.90, -1.55, .13, .28, ('#C9442E', '#FFB45E', '#FFE2A0'), .8)): rm.put(p_pleat_lantern(R, .08, r, H, c), x, y, 0, 2.30, 'Ceiling', False); rm.light('omni', (x, y, 2.0), '#FFC27A', l, 3.2)
    for x, y, a, c in ((-.10, .70, 80, '#3E7A4E'), (-1.72, .92, -85, '#B8402C')): m = MB(); pad(m, R, 0, 0, 0, .46, .46, c, 0); rm.put(m, x, y, a, .004, solid=False)
@enrich('ev_balcony_up')
def _(rm, R, F):                                                                                        # la tintora di seta: le pezze ad asciugare sulle travi, le matasse in scala, il ricamo della luna
    relight(rm, 1.18)
    for y, c, e, s, q, t in ((1.14, '#C9698A', '#E9D9B0', (-2, 0, 2), .22, (.46, .40)), (1.70, '#E2B24A', '#8A4A6E', (-2, 0, 2), .20, (.34, .55)), (-1.18, '#4E6A8E', '#E9D9B0', (-2, 0), .20, (.26, .32))): rm.put(p_silk_runs(R, 0, s, 0, .50 if y > 0 else .42, c, e, q, t, y*3), 0, y, 0, 2.458, 'Ceiling', False)
    on_wall(rm, F, 'WallBack', p_thread_rail(R), 2.25, 1.92, out=.05, solid=False); on_wall(rm, F, 'WallLeft', p_moon_hoop(R), .92, 1.50, out=.04, solid=False); rm.light('omni', (-1.7, -1.2, 1.9), '#FFD2A0', 1.5, 3.6); rm.light('omni', (-.6, 1.0, 1.9), '#FFD2A0', 1.2, 3.2)
