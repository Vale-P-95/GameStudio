# Quarta revisione delle stanze, gruppo H (eseguito da hollow_plains_interiors.py): forno, casa della tintora, casa degli anziani e bottega d'angolo di Eight Vales.
# Nessuna di queste stanze passa da grow(): le misure sono quelle finali, quindi quasi tutto sta su pareti e travi.
class evh_face:
    """Sposta l'origine su una parete e gira l'asse Z verso chi guarda (-Y): serve a tornire dischi e intagli frontali."""
    def __init__(s, mb, x, y, z, a=0): s.mb = mb; s.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Rotation(math.pi/2, 4, 'X')
    def __enter__(s): s.o = s.mb.M.copy(); s.mb.M = s.o @ s.m
    def __exit__(s, *e): s.mb.M = s.o
def evh_shape(mb, P, y, col, q=1.):
    """Sagoma piatta verso -Y, punti (x, z) in qualunque verso."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])) < 0: P = P[::-1]
    with tint(mb, col): mb.add([(x, y, z) for x, z in P], [tuple(range(len(P)))], [uv(PLASTER, .5+.3*x, .5+.3*z) for x, z in P], [q]*len(P), smooth=False)
def evh_ell(x, z, a, b=None, n=18, t0=0., t1=6.2832): b = b or a; return [(x+a*math.cos(lerp(t0, t1, i/n)), z+b*math.sin(lerp(t0, t1, i/n))) for i in range(n if t1-t0 > 6.2 else n+1)]
def evh_move(rm, g, piece, a, b):
    """Rimette altrove un pezzo gia' fuso nel gruppo g: lo ritrova dalla forma e dalla posa di prima; a e b = (x, y, z, gradi)."""
    M = lambda q: Matrix.Translation(q[:3]) @ Matrix.Rotation(math.radians(q[3]), 4, 'Z'); W = M(a); D = M(b) @ W.inverted(); V = rm.g[g].v; Q = [W @ v for v in piece.v]; n = len(Q); K = [n*k//24 for k in range(24)]
    for i in range(len(V)-n+1):
        if (V[i]-Q[0]).length < .015 and all((V[i+k]-Q[k]).length < .03 for k in K):
            for j in range(i, i+n): V[j] = D @ V[j]
            return True
    print('Error: pezzo da spostare non trovato', g); return False
# ---------- forno
def p_loaf_moulds(R, w=.56):
    """Due regoli coi sei stampi da dolce della luna: palette di pero intagliate, ognuna col suo disegno, appese per il manico."""
    mb = MB(); W = '#6E4628'
    for r_ in (0, 1):
        z0 = -.50*r_; box(mb, R, (0, -.022, z0), (w, .044, .075), W, 0, bev=.010)
        for i in range(3):
            x = -w/2+.10+(w-.20)*i/2; k = i+3*r_; c = ('#B07A46', '#9A6638', '#C08A52')[(i+r_) % 3]; rod(mb, (x, -.03, z0+.005), (x, -.085, z0+.018), .009, '#C99A5E', n=8, reg=W_PAINT[1]); tube(mb, [(x-.010, -.062, z0-.075), (x, -.066, z0+.022), (x+.010, -.062, z0-.075)], .004, col='#B0463A', n=5, reg=PLASTER, k=2)
            with put(mb, x, -.062, z0-.07, 0): box(mb, R, (0, 0, -.055), (.034, .026, .13), c, 2, bev=.008); soft(mb, (0, 0, -.315), (.158, .040, .212), c, 4.5, .02, 22, 10, reg=W_PAINT[1], dark=.85)
            with evh_face(mb, x, -.0835, z0-.279):
                turn(mb, [(0, .001, .62), (.048, .001, .62), (.060, .0045, .80), (.066, .0045, 1.05), (.068, 0, .9)], tuple_hex(c, .62), n=26); L = tuple_hex(c, 1.30)
                if k == 0: [soft(mb, (.024*math.cos(a), .024*math.sin(a), .000), (.028, .028, .009), L, 2, 0, 9, 5) for a in (1.0472*q for q in range(6))]; soft(mb, (0, 0, .003), (.020, .020, .010), L, 2, 0, 9, 5)
                elif k == 1: soft(mb, (-.004, 0, 0), (.070, .070, .010), L, 2, 0, 18, 6); soft(mb, (.018, .008, .001), (.056, .056, .012), tuple_hex(c, .62), 2, 0, 18, 6)
                elif k == 2: [tube(mb, [(.010*math.cos(a), .010*math.sin(a), .004), (.044*math.cos(a), .044*math.sin(a), .004)], .0055, .003, L, 6, PLASTER, 1) for a in (.7854*q for q in range(8))]; soft(mb, (0, 0, 0), (.030, .030, .011), L, 2, 0, 10, 5)
                elif k == 3: [tube(mb, [(-.042, -.022+.018*q, .003), (-.018, -.008+.018*q, .003), (.010, -.026+.018*q, .003), (.040, -.012+.018*q, .003)], .0040, col=L, n=5, reg=PLASTER, k=4) for q in range(4)]
                elif k == 4: tube(mb, [(0, -.044, .003), (.003, 0, .003), (0, .044, .003)], .004, .003, L, 5, PLASTER, 3); [soft(mb, (s_*.016, -.026+.020*q, 0), (.030, .013, .008), L, 2, 0, 9, 5) for q in range(4) for s_ in (-1, 1)]
                else: tube(mb, [((.004+.0028*j)*math.cos(.5*j), (.004+.0028*j)*math.sin(.5*j), .003) for j in range(15)], .0045, col=L, n=5, reg=PLASTER, k=2)
    return mb
def p_vale_orders(R, w=1.04, h=.70):
    """La tavola delle consegne: otto ganci coi nastri delle otto valli e un filo di gettoni di pasta cotta per ogni cesto; l'ottavo gancio e' ancora vuoto."""
    mb = MB(); W = '#7E5030'; [box(mb, R, (0, -.018, h*((i+.5)/4-.5)), (w-.06, .028, h/4-.005), R.choice(('#D8BC88', '#CDB07A', '#E0C696')), 0, bev=.005) for i in range(4)]
    [box(mb, R, (s_*(w/2-.02), -.028, 0), (.065, .052, h+.04), W, 2, bev=.012) for s_ in (-1, 1)]; [box(mb, R, (0, -.032, s_*(h/2-.01)), (w+.10, .060, .065), W, 0, bev=.014) for s_ in (-1, 1)]
    cs = ('#B8402C', '#3E7A4E', '#4E6A8E', '#E2A83A', '#8A4A6E', '#5E8E8A', '#C9693A', '#F0E2C4'); ks = (4, 3, 5, 2, 3, 4, 2, 0)
    for i in range(8):
        x = -w/2+.155+(w-.31)*(i % 4)/3; z = h*.5-.10-(i//4)*h*.455; c = cs[i]
        evh_shape(mb, [(x-.052, z-.020), (x+.052, z-.020), (x+.052, z+.024), (x+.036, z+.002+.022), (x-.052, z+.024)], -.0345, c); [tube(mb, [(x+s_*.012, -.040, z-.012), (x+s_*.034, -.043, z-.055), (x+s_*.026, -.040, z-.095)], .006, .003, c, 5, PLASTER, 3) for s_ in (-1, 1)]
        tube(mb, [(x, -.030, z), (x, -.075, z-.004), (x, -.082, z+.020)], .005, col=IRONC, n=6, reg=PLASTER); soft(mb, (x, -.042, z-.011), (.024, .014, .022), BRASS, 2, 0, 9, 6, reg=PLASTER)
        if ks[i]:
            tube(mb, [(x-.004, -.070, z), (x, -.066, z-.045*ks[i]-.03)], .0022, col='#C9B07A', n=4, reg=PLASTER, k=1)
            for j in range(ks[i]):
                with evh_face(mb, x+.004*(-1)**j, -.056-.004*(j % 2), z-.052-.043*j): turn(mb, [(.034, 0, .7), (.038, .007, 1), (.030, .015, 1), (.010, .012, .9), (0, .012, .9)], ('#D9A456', '#C98E42', '#E2B468')[j % 3], n=14); soft(mb, (0, 0, .010), (.012, .012, .006), '#B8402C', 2, 0, 7, 4)
    box(mb, R, (w*.22, -.050, -h/2-.012), (.30, .075, .022), W, 0, bev=.006); rod(mb, (w*.14, -.058, -h/2+.006), (w*.24, -.052, -h/2+.006), .008, '#F2EADA', n=8); [soft(mb, (w*.30+.03*q, -.055, -h/2), (.036, .036, .014), '#D9A456', 2.4, 0, 12, 6) for q in (0, 1)]
    return mb
def p_noodle_rack(R, L=1.62, d=.60, H=.42):
    """Telaio di canne legato alle travi con tre file di tagliatelle fresche ad asciugare; l'origine e' al soffitto."""
    mb = MB(); c = '#B8924E'; X_ = L/2-.12
    for s_ in (-1, 1):
        rod(mb, (s_*X_, -d/2-.07, -H-.030), (s_*X_, d/2+.07, -H-.030), .018, c, .016, 12)
        for r_ in (-1, 1): rod(mb, (s_*X_, r_*d*.42, .03), (s_*X_, r_*d*.42, -H-.01), .006, ROPE, n=6); lash(mb, (s_*X_, r_*d*.42, -H-.030), .025, (0, 1, 0), 4, .006)
    for i in range(3):
        y = (i-1)*d/2*.92; rod(mb, (-L/2, y, -H), (L/2, y, -H), .015, tuple_hex(c, 1.06), .014, 12); [ring_rod(mb, (x, y, -H), .0165, .003, '#8E6A34', 12, 'x') for x in (-L*.36, -L*.05, L*.28)]; n = 34; col = ('#FFE9B0', '#F6C766', '#DCDD96')[i]
        for j in range(n):
            x = lerp(-X_+.05, X_-.05, j/(n-1))+R.uniform(-.006, .006)
            if j in (11, 12, 23): continue
            a, b = (.36+.05*math.sin(j*.7+i)+R.uniform(-.03, .03) for _ in (0, 1)); q = R.uniform(-.010, .010); tube(mb, [(x+q, y-.026, -H-a), (x, y-.030, -H-a*.45), (x, y-.019, -H+.006), (x, y, -H+.020), (x, y+.019, -H+.006), (x, y+.030, -H-b*.45), (x-q, y+.026, -H-b)], .0062, .0050, R.choice((col, tuple_hex(col, .93), tuple_hex(col, 1.05))), 5, PLASTER, 1)
    return mb
def p_flour_sieves(R):
    """Tre setacci di faggio e crine appesi in scala, con la paletta della farina."""
    mb = MB(); box(mb, R, (0, -.020, .02), (.72, .040, .07), '#6E4628', 0, bev=.010)
    for x, r, z, c in ((-.20, .185, -.27, '#C99A5E'), (.16, .135, -.20, '#B98448'), (.17, .100, -.50, '#D9B078')):
        if r > .11: rod(mb, (x, -.03, .02), (x, -.10, .035), .010, '#C99A5E', n=8, reg=W_PAINT[1]); tube(mb, [(x-.03, -.055, z+r*.95), (x, -.075, .036), (x+.03, -.055, z+r*.95)], .005, col=ROPE, n=5, reg=PLASTER, k=2)
        else: tube(mb, [(x-.02, -.050, z+r*.95), (x, -.055, z+r+.065), (x+.02, -.050, z+r*.95)], .004, col=ROPE, n=5, reg=PLASTER, k=2)
        with evh_face(mb, x, -.012, z):
            turn(mb, [(r*.95, .0, .6), (r, .004, .9), (r*1.01, .070, 1), (r*.97, .074, 1), (r*.955, .066, .8), (r*.95, .020, .6)], c, reg=W_PAINT[1], n=34); turn(mb, [(r*.96, .018, .9), (0, .018, 1)], '#EFE4CC', reg=PLASTER, n=28); [ring_rod(mb, (0, 0, q), r*1.012, .0045, '#8E5E34', 30) for q in (.016, .058)]
            m = max(6, round(r/.021)); [(rod(mb, (t, -u, .021), (t, u, .021), .0016, '#A88A5E', n=4), rod(mb, (-u, t, .023), (u, t, .023), .0016, '#A88A5E', n=4)) for t, u in ((r*.95*(-1+2*(j+.5)/m), r*.95*math.sqrt(max(0, 1-(-1+2*(j+.5)/m)**2))) for j in range(m))]
    rod(mb, (-.33, -.03, .02), (-.33, -.075, .03), .008, '#C99A5E', n=8, reg=W_PAINT[1])
    return mb
def p_yoke_baskets(R):
    """Il bilanciere delle consegne appoggiato ai pioli: due cesti pieni gia' legati, il telo a quadri e il nastro della valle."""
    mb = MB(); zp = .98; [(rod(mb, (s_*.30, 0, zp-.03), (s_*.30, -.235, zp-.010), .015, '#6E4628', n=9, reg=W_PAINT[1]), soft(mb, (s_*.30, -.24, zp-.012), (.034, .034, .040), '#6E4628', 2, 0, 9, 6)) for s_ in (-1, 1)]; tube(mb, [(-.60, -.20, zp+.015), (-.30, -.20, zp+.025), (0, -.20, zp+.045), (.30, -.20, zp+.025), (.60, -.20, zp+.015)], .021, col='#C29A54', n=12, reg=W_PAINT[1], k=4)
    for s_, rb, c in ((-1, '#3E7A4E', '#C9543A'), (1, '#E2A83A', '#4E6A8E')):
        x, y, r, H = s_*.285, -.22, .185, .30
        for z in (.05, .16, .285): ring_rod(mb, (x, y, z), r*(.93+.33*z), .011, '#96682F', 26)
        turn(mb, [(0, .010, .5), (r*.86, .004, .7), (r*.98, H*.35, 1), (r*1.04, H, 1), (r*.98, H, .8), (r*.90, H*.55, .5)], '#C0924E', (x, y, 0), n=26)
        [rod(mb, (x+r*.88*math.cos(a), y+r*.88*math.sin(a), .015), (x+r*1.045*math.cos(a), y+r*1.045*math.sin(a), H), .0065, '#D9B470', n=5) for a in (6.2832*q/22 for q in range(22))]
        [bun(mb, R, x+q*math.cos(a), y+q*math.sin(a), H-.055+dz, 1.05, ('#E8C07A', '#F2E6CC')[(k+(s_ > 0)) % 2]) for k, (q, a, dz) in enumerate([(.105, 1.0472*j+.3, 0) for j in range(6)]+[(0, 0, .040)])]
        f = lambda u, v: Vector((x+.30*(u-.5)*(1-.1*v), y-.20*(1-v)-.0+(.10*v), H+.012+.055*math.sin(math.pi*min(1, u))*v+(-.16*(1-v)**2)+.010*math.sin(u*14)*(1-v)))
        for i in range(4):
            for j in range(4): sheet_cell(mb, f, i/4, (i+1)/4, j/4, (j+1)/4, (c, '#F2E8D2')[(i+j) % 2])
        for a in (.52, 2.62, 4.71): p = (x+r*1.05*math.cos(a), y+r*1.05*math.sin(a), H-.02); rod(mb, p, (x, -.20, zp-.055), .0055, ROPE, n=6); soft(mb, (p[0], p[1], p[2]-.015), (.026, .026, .030), ROPE, 2, 0, 8, 6)
        lash(mb, (x, -.20, zp+.018), .027, (1, 0, 0), 5, .007); [tube(mb, [(x, -.225, zp-.03), (x+q*.03, -.235, zp-.10), (x+q*.018, -.228, zp-.18)], .008, .004, rb, 5, PLASTER, 3) for q in (-1, 1)]
    return mb
# ---------- casa della tintora
def p_swatch_panel(R, w=.76, h=.82):
    """Il quadro delle ricette: nove prove di colore cucite sulla tela, e accanto a ognuna la foglia, il fiore o la radice da cui viene. Origine in alto."""
    mb = MB(); W = '#6E4628'; soft_card(mb, -w/2+.01, w/2-.01, -h+.01, -.01, -.021, '#EADDBE'); [box(mb, R, (s_*(w/2-.02), -.022, -h/2), (.050, .044, h+.03), W, 2, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (0, -.024, z), (w+.05, .048, .050), W, 0, bev=.010) for z in (-.02, -h+.02)]
    P = (('#34508A', 'leaf'), ('#B23A30', 'root'), ('#E0B02E', 'sprig'), ('#7A4A86', 'berry'), ('#5E8A4A', 'leaf'), ('#D9803A', 'skin'), ('#C9698A', 'petal'), ('#7A5A3E', 'nut'), ('#5E9AA0', 'sprig'))
    for i, (c, k) in enumerate(P):
        x = -w/2+.135+(w-.27)*(i % 3)/2-.012; z = -.135-(h-.255)*(i//3)/2; a = R.uniform(-5, 5); y = -.024
        with put(mb, x, 0, z, 0):
            o = getattr(mb, 'cls', None); mb.cls = CLOTH_
            with tint(mb, c): both_sheet(mb, lambda u, v: Vector((-.075+.105*u+.004*math.sin(v*9), y-.004-.007*math.sin(u*7+i)*(1-v), -.080+.150*v+.004*math.sin(u*25))), 8, 6, .002)
            mb.cls = o; [box(mb, R, (q, y-.012, .066), (.020, .004, .005), '#B0463A', 0, bev=.001) for q in (-.062, .018)]
            G = lambda t: (.058+.006*math.sin(t*3), y-.006, -.070+.135*t); g = '#6E8A4A'; tube(mb, [G(t/4) for t in range(5)], .0028, .002, '#7A6A3E', 5, PLASTER, 2)
            if k in ('leaf', 'sprig'): [soft(mb, (G(t)[0]+s_*.014, y-.008, G(t)[2]), (.026, .005, .011) if k == 'leaf' else (.012, .008, .012), (g, tuple_hex(g, 1.25))[q % 2] if k == 'leaf' else ('#E2BE4A', '#D9A83A')[q % 2], 2, 0, 8, 4) for q, t in enumerate((.2, .36, .52, .68, .84, 1.)) for s_ in (-1, 1)]
            elif k == 'root': [tube(mb, [(.058, y-.008, .02), (.058+s_*.014, y-.010, -.02), (.058+s_*.020, y-.008, -.070)], .0055, .0015, '#A8483A', 5, PLASTER, 3) for s_ in (-1, -.2, 1)]; [soft(mb, (.058+s_*.014, y-.008, .035+.02*q), (.026, .005, .012), g, 2, 0, 8, 4) for q in (0, 1) for s_ in (-1, 1)]
            elif k == 'berry': [soft(mb, (.058+.014*math.cos(2.4*q), y-.010, -.02+.013*q), (.017, .014, .017), '#4A2E5E', 2, 0, 8, 6) for q in range(6)]
            elif k == 'petal': [soft(mb, (.058+.016*math.cos(q), y-.010, .035+.016*math.sin(q)), (.021, .007, .021), '#E08AA4', 2, 0, 9, 5) for q in (.3, 1.56, 2.8, 4.07, 5.33)]; soft(mb, (.058, y-.014, .038), (.012, .010, .012), '#E2B24A', 2, 0, 7, 5)
            else: soft(mb, (.058, y-.012, -.030), (.040, .020, .044), '#D98A42' if k == 'skin' else '#6A4A30', 2.2, .06, 12, 8); tube(mb, [(.058, y-.012, .012), (.060, y-.010, .040)], .004, .002, '#B08A52', 5, PLASTER, 2)
    return mb
def p_pigment_bench(R, w=.92, d=.32, h=.50):
    """Panchetto del colore: polveri nelle ciotole, il mortaio, il quaderno delle prove; sotto due orci di bagno con le gocciature."""
    mb = MB(); W = '#8A5E3A'; [box(mb, R, (0, -d*(.25+.5*i), h-.02), (w, d/2-.004, .040), (W, tuple_hex(W, 1.1))[i], 0, bev=.008) for i in (0, 1)]; [box(mb, R, (s_*(w/2-.07), -d/2, h/2-.02), (.045, d-.04, h-.04), '#6E4628', 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, -d/2, .10), (w-.16, .05, .045), '#6E4628', 0, bev=.008)
    for x, y, c in ((-.36, -.10, '#34508A'), (-.22, -.21, '#C9543A'), (-.09, -.10, '#E0B02E')): bowl(mb, x, y, h, .072, '#C9B79A'); turn(mb, [(.056, .034, .8), (.030, .054, 1), (0, .066, 1)], c, (x, y, h), reg=PLASTER, n=16); [soft(mb, (x+R.uniform(-.09, .09), y+R.uniform(-.07, .05), h-.001), (.020, .016, .003), c, 2, .2, 7, 3) for _ in range(3)]
    turn(mb, [(0, 0, .6), (.052, 0, .8), (.046, .014, 1), (.072, .060, 1), (.078, .088, 1), (.064, .088, .8), (.040, .036, .5), (0, .028, .5)], '#9A98A0', (.10, -.17, h), n=22); rod(mb, (.095, -.175, h+.040), (.150, -.115, h+.165), .012, '#C2BEC0', .017, 12)
    with put(mb, .32, -.16, h, -12): box(mb, R, (0, 0, .010), (.23, .165, .020), '#6E4430', 0, bev=.004); [box(mb, R, (s_*.055, 0, .024), (.104, .150, .010), '#EFE3C4', 0, bev=.003) for s_ in (-1, 1)]; [box(mb, R, (-.055, .045-.030*q, .0305), (.060, .016, .003), ('#34508A', '#B23A30', '#E0B02E', '#5E8A4A')[q], 0, bev=.001) for q in range(4)]; [box(mb, R, (.055, .052-.020*q, .0300), (.075-.02*(q % 3 == 2), .0035, .002), '#4A3A30', 0, bev=.0005) for q in range(6)]
    for x, c, r in ((-.20, '#34508A', .135), (.16, '#B23A30', .115)):
        turn(mb, [(0, 0, .6), (r*.70, 0, .7), (r, r*.9, 1), (r*.98, r*1.7, 1), (r*.86, r*2.1, .9), (r*.92, r*2.2, 1.05), (r*.80, r*2.2, .8), (r*.78, r*1.9, .4)], '#8A6A56', (x, -d/2-.02, 0), n=26, sm=1); turn(mb, [(0, r*2.02, 1), (r*.79, r*2.02, .9)], c, (x, -d/2-.02, 0), reg=PLASTER, n=20)
        for a in (-2.2, -1.75, -1.2, -.7): q = lambda s: (x+r*s*math.cos(a), -d/2-.02+r*s*math.sin(a)); L = R.uniform(.5, 1.3); tube(mb, [(*q(.90), r*2.2), (*q(.96), r*2.0), (*q(1.02), r*1.6), (*q(1.03), r*(1.55-L*.6))], .010, .006, c, 6, PLASTER, 3)
    return mb
def p_shibori_cloth(R, w=.98, h=1.16):
    """Telo d'indaco annodato e tinto: rosoni bianchi in file sfalsate, bordo crema, canna in alto e in basso."""
    mb = MB(); f = lambda u, v: Vector((w*(u-.5), -.055-.016*math.sin(u*15+1.)*(.25+.75*v), -h*v)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for a, b, c in ((0, .055, '#EFE4CC'), (.055, .36, '#2E4A84'), (.36, .68, '#36568F'), (.68, .945, '#2A4478'), (.945, 1, '#EFE4CC')):
        with tint(mb, c): both_sheet(mb, lambda u, v: f(1-u, lerp(a, b, v)), 28, 6)
    mb.cls = o; T = lambda u, v, y=.0105: tuple(f(min(1, max(0, u)), v)+Vector((0, -y, 0)))
    for r_ in range(5):
        for k in range(4 if r_ % 2 == 0 else 3):
            u0 = (.14+.24*k) if r_ % 2 == 0 else (.26+.24*k); v0 = .155+.172*r_; s = R.uniform(.9, 1.08); C_ = ('#E8E6DC', '#BFD0E0')
            for q, t in ((.030, .0046), (.058, .0036)): tube(mb, [T(u0+q*s*math.cos(a)*(1+.10*math.sin(5*a+k))/w, v0+q*s*math.sin(a)*(1+.10*math.cos(4*a))/h) for a in (6.2832*j/18 for j in range(19))], t, col=C_[q > .05], n=4, reg=PLASTER, k=1, caps=False)
            [tube(mb, [T(u0+.036*s*math.cos(a)/w, v0+.036*s*math.sin(a)/h), T(u0+.053*s*math.cos(a)/w, v0+.053*s*math.sin(a)/h)], .0034, .0016, C_[0], 4, PLASTER, 1) for a in (.6283*j for j in range(10))]; soft(mb, T(u0, v0+.008, .008), (.018, .006, .018), C_[0], 2, .1, 8, 4)
    for z, r, e in ((.010, .017, .10), (-h-.006, .014, .05)): rod(mb, (-w/2-e, -.055, z), (w/2+e, -.055, z), r, '#B8924E', n=12); [ring_rod(mb, (x, -.055, z), r+.001, .003, '#8E6A34', 12, 'x') for x in (-w*.52, w*.2, w*.52)]
    tube(mb, [(-w*.42, -.050, .02), (0, -.012, .17), (w*.42, -.050, .02)], .006, col=ROPE, n=6, reg=PLASTER, k=1); soft(mb, (0, -.018, .155), (.030, .030, .030), BRASS, 2, 0, 9, 6, reg=PLASTER); return mb
def p_dyer_pegs(R, w=1.12):
    """I pioli della tintora: il grembiule macchiato di ogni tinta, il cappello largo da lavatoio, le fasce per i capelli."""
    mb = MB(); box(mb, R, (0, -.022, 0), (w, .044, .095), JADEV, 0, bev=.012); [(rod(mb, (x, -.03, 0), (x, -.115, .022), .012, '#C99A5E', n=9, reg=W_PAINT[1]), soft(mb, (x, -.118, .010), (.030, .026, .030), '#C99A5E', 2, 0, 9, 6)) for x in (-.40, 0, .22, .42)]
    X0 = -.30; hw = lambda v: lerp(.085, .115, min(1, v/.28)) if v < .28 else lerp(.150, .235, min(1, (v-.28)/.25)) if v < .53 else .235+.02*(v-.53); f = lambda u, v: Vector((X0+(2*u-1)*hw(v), -.075-.016*math.sin(u*12)*(.2+v), -.09-.80*v)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    with tint(mb, '#D9C7A0'): both_sheet(mb, lambda u, v: f(1-u, v), 20, 22)
    for u, v, r, c in ((.30, .62, .045, '#34508A'), (.44, .70, .030, '#34508A'), (.70, .55, .038, '#B23A30'), (.62, .84, .050, '#C9698A'), (.25, .88, .036, '#E0B02E'), (.52, .40, .026, '#5E8A4A'), (.80, .74, .028, '#7A4A86'), (.46, .93, .024, '#B23A30')): p = f(u, v); k = [(r*(1+.22*math.sin(3*a+u*9))*math.cos(a), r*(1+.22*math.cos(2*a+v*7))*math.sin(a)) for a in (6.2832*j/12 for j in range(12))]; W_ = [f(min(1, max(0, u+x/(2*hw(v)))), min(1, v+z/.80))+Vector((0, -.0085, 0)) for x, z in k]; tn = tint(mb, c); tn.__enter__(); mb.add([p+Vector((0, -.0085, 0))]+W_, [(0, 1+(j+1) % 12, 1+j) for j in range(12)], [uv(PLASTER, .4, .4)]*13, [1.]*13, smooth=False); tn.__exit__(None, None, None)
    mb.cls = o; tube(mb, [f(0, .005), (X0-.05, -.095, -.02), (-.40+.09, -.105, .030), (X0+.05, -.095, -.02), f(1, .005)], .007, col='#B89E70', n=6, reg=PLASTER, k=3); [tube(mb, [f(u, .30), (X0+s_*.24, -.08, -.42), (X0+s_*.235, -.085, -.66)], .007, .004, '#B89E70', 5, PLASTER, 3) for u, s_ in ((0, -1), (1, 1))]
    with evh_face(mb, .22, -.045, -.17):
        for i in range(11): t0, t1 = i/11, (i+1)/11; g = lambda t: .015+(.085*(1-t/.42)**.6 if t < .42 else 0)+.020*max(0, t-.42); turn(mb, [(.215*t1, g(t1), .85), (.215*(t0+t1)/2, g((t0+t1)/2)+.006, 1), (max(0, .215*t0-.002), g(t0), .85)], ('#DDBE78', '#CBA85E')[i % 2], reg=PLASTER, n=28)
        ring_rod(mb, (0, 0, .034), .094, .012, '#34508A', 24)
    for q, c in ((-.030, '#C9698A'), (.0, '#E0B02E'), (.030, '#4E8E8A')):
        with put(mb, .44+q, -.085-.010*(q > 0), .012, 8*q/.03): drape(mb, .050, .46+4*q*q*60-.6*q, c, 0, 0, 1, .012, q*40)
    return mb
def p_silk_drops(R, K=((0, 0, .16, '#D8583A'), (.36, .30, .34, '#F0B040'), (-.08, .46, .25, '#5E86C0'))):
    """Tre lumi a goccia ricoperti con gli avanzi di seta tinta: stecche in vista, cappello d'ottone, perla in fondo. Origine al soffitto."""
    mb = MB()
    for x, y, d, c in K:
        r, H = .125, .32; z = -d; rod(mb, (x, y, .03), (x, y, z), .0055, ROPE, n=6); turn(mb, [(.046, z-.020, .8), (.040, z, 1), (.014, z+.016, 1), (0, z+.026, 1)], BRASS, (x, y, 0), reg=PLASTER, n=16); g = lambda t: r*math.sin(math.pi*t**1.55)**.85*.92+.030*(1-t)
        n = 12; Q = [(t, g(t), z-.016-H*t) for t in (j/10 for j in range(11))]
        for j, ((t0, r0, z0), (t1, r1, z1)) in enumerate(zip(Q, Q[1:])):
            with glow(mb, tuple_hex(c, 1.18) if 3 <= j <= 7 else c): lathe(mb, [(r1, z1, .92), (r0, z0, .92)], PLASTER, (x, y, 0), n=n)
        [tube(mb, [(x+(q[1]+.002)*math.cos(a), y+(q[1]+.002)*math.sin(a), q[2]) for q in Q], .0038, col='#6E4628', n=5, reg=PLASTER, k=1) for a in (6.2832*i/n for i in range(0, n, 2))]; soft(mb, (x, y, z-H-.045), (.032, .032, .034), BRASS, 2, 0, 9, 6, reg=PLASTER); tube(mb, [(x, y, z-H-.03), (x+.004, y, z-H-.12)], .005, .003, c, 5, PLASTER, 1)
    mb.hung = True; return mb
# ---------- casa degli anziani
def p_bed_drawings(R, L=5.35):
    """Sopra i sette letti una cordicella con sette disegni a tempera, uno per bambino, fermati con le mollette."""
    mb = MB(); N = 7; X_ = lambda i: lerp(-2.37, 2.37, i/6); S = lambda x: -.045*math.sin(math.pi*((x/L+.5)*4 % 1))
    tube(mb, [(lerp(-L/2, L/2, j/48), -.02, S(lerp(-L/2, L/2, j/48)*.9999)) for j in range(49)], .005, col=ROPE, n=5, reg=PLASTER, k=1); [(rod(mb, (x, .13, .0), (x, -.03, .0), .009, '#6E4628', n=8), soft(mb, (x, -.03, -.012), (.026, .022, .026), '#6E4628', 2, 0, 8, 6)) for x in (-L/2, -L/4, 0, L/4, L/2)]
    for i in range(N):
        x = X_(i); w, h = (.34, .27) if i % 2 == 0 else (.27, .33); a = (4, -3, 2, -5, 3, -2, 5)[i]
        with put(mb, x, -.028, S(x)-.004, 0):
            o = mb.M.copy(); mb.M = o @ Matrix.Rotation(math.radians(a), 4, 'Y'); y = -.004; soft_card(mb, -w/2, w/2, -h, 0, y, ('#F4ECD6', '#EFE2C2', '#F2E8D0')[i % 3]); s = lambda P, c, k=1: evh_shape(mb, [(px*w, -h+pz*h) for px, pz in P], y-.0022*k, c); E = lambda px, pz, r, c, k=1, b=None: evh_shape(mb, evh_ell(px*w, -h+pz*h, r, b), y-.0022*k, c); ln = lambda P, c, t=.0035: tube(mb, [(px*w, y-.004, -h+pz*h) for px, pz in P], t, col=c, n=4, reg=PLASTER, k=2)
            if i == 0: s([(-.42, .08), (.42, .08), (.42, .30), (.1, .36), (-.42, .26)], '#6E9A4A'); E(.0, .60, .050, '#E8A22E'); [ln([(.0+.20*math.cos(q), .60+.25*math.sin(q)), (.29*math.cos(q), .60+.35*math.sin(q))], '#E8A22E', .0045) for q in (.785*j for j in range(8))]
            elif i == 1: s([(-.42, .10), (.42, .10), (.30, .42), (.12, .30), (-.08, .72), (-.30, .34)], '#5E7A9A'); s([(-.17, .555), (.0, .56), (-.08, .72)], '#FBF8F0', 2); E(.24, .80, .022, '#C9442E'); ln([(-.42, .10), (-.1, .16), (.2, .09), (.42, .13)], '#4E8A5E', .007)
            elif i == 2: s([(-.24, .12), (.24, .12), (.24, .48), (-.24, .48)], '#E2B45A'); s([(-.34, .46), (.34, .46), (.18, .76), (-.18, .76)], '#B8402C'); s([(-.05, .12), (.07, .12), (.07, .36), (-.05, .36)], '#6E4628', 2); E(.16, .33, .014, '#5E8EB0', 2); ln([(.12, .76), (.15, .84), (.10, .90)], '#8A8A8A')
            elif i == 3: ln([(0, .06), (.02, .30), (0, .56)], '#5E8A3E', .006); [E(.0+.19*math.cos(q), .64+.155*math.sin(q), .030, '#D9607A') for q in (1.0472*j for j in range(6))]; E(0, .64, .026, '#E8B23A', 2); s([(.02, .26), (.16, .40), (.26, .38), (.14, .27)], '#5E8A3E'); s([(.0, .18), (-.16, .32), (-.26, .28), (-.14, .19)], '#5E8A3E')
            elif i == 4: s([(.10, .92), (.28, .66), (.06, .38), (-.10, .68)], '#C9442E'); s([(.10, .92), (.08, .65), (.28, .66)], '#E8B23A', 2); ln([(.06, .38), (-.04, .28), (-.02, .18), (-.16, .10), (-.36, .08)], '#4E4A46'); [E(px, pz, .010, '#4E6A8E') for px, pz in ((-.03, .26), (-.06, .15))]
            elif i == 5: s([(-.44, .08), (.44, .08), (.44, .26), (-.44, .26)], '#5E9AB0'); s([(-.30, .34), (.32, .34), (.20, .18), (-.20, .18)], '#8A5230', 2); s([(.02, .38), (.02, .88), (.30, .42)], '#F0B45A'); s([(-.02, .38), (-.02, .80), (-.24, .42)], '#D9603A'); ln([(0, .34), (0, .90)], '#5E3E28')
            else: s([(-.47, .04), (.47, .04), (.47, .96), (-.47, .96)], '#33466E'); E(-.10, .58, .062, '#F4E2A0', 2); E(-.02, .63, .052, '#33466E', 3); [E(px, pz, .009, '#F4E2A0', 2) for px, pz in ((.26, .78), (.34, .48), (.12, .28), (-.36, .30), (.22, .60))]
            for q in (-w*.32, w*.32): box(mb, R, (q, -.012, -.006), (.016, .020, .052), '#C99A5E', 2, bev=.003)
            mb.M = o
    return mb
def p_lucky_mobile(R, L=2.36, drop=.36):
    """Una canna posata sulle catene del tetto regge il cerchio dei sette portafortuna di carta piegata; z = 0 e' il dorso delle catene."""
    mb = MB(); c = '#B8924E'; rod(mb, (-L/2, 0, .024), (L/2, 0, .024), .024, c, .021, 12); [ring_rod(mb, (x, 0, .024), .025, .004, '#8E6A34', 12, 'x') for x in (-.72, -.30, .26, .70)]; [lash(mb, (s_*(L/2-.13), 0, .024), .032, (1, 0, 0), 4, .008) for s_ in (-1, 1)]
    r, z = .31, -drop; lash(mb, (0, 0, .024), .030, (1, 0, 0), 4, .007); rod(mb, (0, 0, 0), (0, 0, z+.20), .006, ROPE, n=6); soft(mb, (0, 0, z+.17), (.040, .040, .045), '#B8402C', 2, 0, 11, 8)
    ring_rod(mb, (0, 0, z), r, .010, c, 34); ring_rod(mb, (0, 0, z+.012), r, .006, '#B8402C', 34); [rod(mb, (r*math.cos(a), r*math.sin(a), z), (0, 0, z+.19), .0035, ROPE, n=5) for a in (0, 1.571, 3.142, 4.712)]
    for i, k in enumerate(('#A8342E', '#3E7A4E', '#4E6A8E', '#D8B26A', '#8A4A6E', '#5E8E8A', '#C9593A')):
        a = 6.2832*i/7+.3; x, y = r*math.cos(a), r*math.sin(a); d = .13+.07*(i*3 % 4); s = .050; q = z-d-s*1.3; rod(mb, (x, y, z), (x, y, q-s*1.3-.03), .0025, ROPE, n=4); n = 8; V = [(x, y, q+s*1.35)]+[(x+s*(1 if j % 2 else .62)*math.cos(6.2832*j/n+a), y+s*(1 if j % 2 else .62)*math.sin(6.2832*j/n+a), q) for j in range(n)]+[(x, y, q-s*1.35)]
        with tint(mb, k): mb.add(V, [(0, 1+j, 1+(j+1) % n) for j in range(n)]+[(n+1, 1+(j+1) % n, 1+j) for j in range(n)], [uv(PLASTER, .4, .4)]*(n+2), [1.1]+[1., .82]*(n//2)+[.75], smooth=False)
        soft(mb, (x, y, q-s*1.35-.030), (.020, .020, .022), BRASS, 2, 0, 9, 6, reg=PLASTER); [tube(mb, [(x, y, q-s*1.35-.028), (x+.008*math.cos(e), y+.008*math.sin(e), q-s*1.35-.095)], .0035, .002, k, 4, PLASTER, 1) for e in (0, 1.57, 3.14, 4.71)]
    return mb
def p_story_shelf(R, w=.92):
    """La mensola delle storie: sette caselle col rotolo di ognuno, il lume da notte di carta, gli occhiali posati sul racconto lasciato a meta'."""
    mb = MB(); W = '#7A4E2C'; d = .21; H = .17; [box(mb, R, (0, -d/2, z), (w, d, .026), W, 0, bev=.007) for z in (0, H)]; n = 7; [box(mb, R, (-w/2+w*i/n, -d/2, H/2), (.018, d-.01, H-.02), tuple_hex(W, 1.12), 2, bev=.004) for i in range(n+1)]; box(mb, R, (0, -.010, H/2), (w-.02, .012, H-.02), '#4A3020', 0, bev=.002); [curve_seg(mb, R, (s_*w*.36, -.02, -.17), (s_*w*.36, -.04, -.04), (s_*w*.36, -.17, -.016), (.028, .034), W, 5) for s_ in (-1, 1)]
    for i, c in enumerate(('#A8342E', '#3E7A4E', '#4E6A8E', '#D8B26A', '#8A4A6E', '#5E8E8A', '#C9593A')):
        x = -w/2+w*(i+.5)/n
        if i == 4: continue
        rod(mb, (x, -.03, .056), (x, -d-.012, .056), .036, c, n=16); rod(mb, (x, -d-.010, .056), (x, -d-.018, .056), .026, '#EFE3C4', n=14); rod(mb, (x, -d-.012, .056), (x, -d-.045, .056), .009, '#6E4026', n=8, reg=W_PAINT[1]); soft(mb, (x, -d-.050, .045), (.022, .018, .022), BRASS, 2, 0, 8, 6, reg=PLASTER); tube(mb, [(x+.014, -d-.024, .062), (x+.022, -d-.030, .01), (x+.016, -d-.026, -.045)], .0045, .002, tuple_hex(c, 1.2), 5, PLASTER, 3)
    z = H+.013
    turn(mb, [(0, 0, .6), (.082, .004, .9), (.082, .020, 1), (0, .020, .8)], '#5E3420', (-.29, -.11, z), n=20)
    with glow(mb, '#FFC476'): lathe(mb, [(.062, .020, .8), (.076, .055, .95), (.078, .13, 1), (.064, .175, .95), (.040, .185, .8)], PLASTER, (-.29, -.11, z), n=18)
    [ring_rod(mb, (-.29, -.11, z+q), rr, .0030, '#A87E40', 20) for q, rr in ((.045, .074), (.080, .079), (.115, .080), (.150, .074))]; turn(mb, [(.046, .183, .8), (.050, .190, 1), (.040, .198, 1), (.030, .190, .7)], '#5E3420', (-.29, -.11, z), n=16)
    with put(mb, .06, -.125, z, 6):                                                                     # il rotolo aperto, quello della quinta casella
        with tint(mb, '#F0E4C6'): both_sheet(mb, lambda u, v: Vector((.30*(u-.5), .135*(v-.5), .008+.020*abs(2*u-1)**6)), 14, 4, .0015)
        [rod(mb, (s_*.155, -.080, .022), (s_*.155, .080, .022), .020, '#8A4A6E', n=12) for s_ in (-1, 1)]; [box(mb, R, (-.105+.026*q, .004, .0115), (.0045, .098-.022*(q % 3 == 1), .002), '#4A3A30', 1, bev=.0005) for q in range(6)]; [ring_rod(mb, (.055+.050*q, -.01, .016), .020, .0028, BRASS, 14) for q in (0, 1)]; rod(mb, (.075, -.01, .018), (.085, -.01, .018), .0025, BRASS, n=5)
    clay_mug(mb, R, .36, -.11, z, '#7E9A7E', -50); return mb
def p_elder_pegs(R, w=1.10):
    """Le cose dei due vecchi, sempre in coppia: due cappelli di paglia, due bastoni col manico consumato, due borsellini."""
    mb = MB(); box(mb, R, (0, -.022, 0), (w, .044, .090), '#7A4E2C', 0, bev=.012); [soft(mb, (s_*(w/2-.05), -.046, -.016), (.030, .012, .030), BRASS, 2, 0, 9, 6, reg=PLASTER) for s_ in (-1, 1)]
    for x, r, cs, rb, z in ((-.34, .200, ('#DDBE78', '#CBA85E'), '#A8342E', -.13), (.035, .165, ('#CDAE72', '#B99656'), '#3E5E7A', -.16)):
        rod(mb, (x, -.03, 0), (x, -.10, .018), .011, '#C99A5E', n=8, reg=W_PAINT[1])
        with evh_face(mb, x, -.048, z):
            for i in range(11): t0, t1 = i/11, (i+1)/11; g = lambda t: .012+.105*(1-t); turn(mb, [(r*t1, g(t1), .85), (r*(t0+t1)/2, g((t0+t1)/2)+.006, 1), (max(0, r*t0-.002), g(t0), .85)], cs[i % 2], reg=PLASTER, n=28)
            ring_rod(mb, (0, 0, .070), r*.50, .007, rb, 24)
        [tube(mb, [(x+s_*r*.45, -.075, z-r*.35), (x+s_*.05, -.085, z-r-.10), (x+s_*.018, -.080, z-r-.20)], .005, .003, rb, 5, PLASTER, 3) for s_ in (-1, 1)]
    for x, c, L in ((.385, '#6E4630', .80), (.485, '#A87A4A', .74)):
        rod(mb, (x, -.03, 0), (x, -.125, .018), .011, '#C99A5E', n=8, reg=W_PAINT[1]); y = -.095; tube(mb, [(x+.075, y, -.045), (x+.066, y, .010), (x+.030, y, .042), (x-.004, y, .020), (x-.012, y, -.06), (x-.006, y, -L*.5), (x-.012, y, -L)], .0145, .0100, c, 9, W_PAINT[1], 5, .06); turn(mb, [(0, -L-.012, .7), (.014, -L-.010, .9), (.014, -L+.030, 1), (.010, -L+.034, .9)], BRASS, (x-.012, y, 0), reg=PLASTER, n=12)
    for x, c in ((.245, '#A8342E'), (.300, '#3E5E7A')): tube(mb, [(x, -.05, -.02), (x, -.066, -.10), (x, -.064, -.18)], .004, col=ROPE, n=5, reg=PLASTER, k=2); soft(mb, (x, -.066-.02*(x > .25), -.285), (.085, .050, .100), c, 2.4, .08, 14, 9); lash(mb, (x, -.066-.02*(x > .25), -.185), .018, (0, 0, 1), 3, .004)
    return mb
def p_height_cane(R, H=1.92):
    """La canna delle altezze: un nodo di seta per ogni bambino, sempre un po' piu' su, e le tacche degli anni passati."""
    mb = MB(); y = -.05; c = '#B8984E'; Z = [0, .27, .56, .86, 1.17, 1.49, 1.75, H]
    for a, b in zip(Z, Z[1:]): turn(mb, [(.034, a+.004, .85), (.030, a+.03, 1), (.030, b-.03, 1), (.035, b-.006, .95), (.034, b, .7)], R.choice((c, tuple_hex(c, 1.08), '#A8A05A')), (0, y, 0), reg=W_PAINT[1], n=16)
    turn(mb, [(.034, H-.001, .7), (0, H, .5)], '#E2CC92', (0, y, 0), n=14); [(seg(mb, R, (0, 0, z), (0, y+.02, z), (.030, .024), '#6E4628', .006), lash(mb, (0, y, z), .036, (0, 0, 1), 3, .006)) for z in (.40, 1.60)]
    for i, (k, z) in enumerate(zip(('#A8342E', '#3E7A4E', '#4E6A8E', '#D8B26A', '#8A4A6E', '#5E8E8A', '#C9593A'), (1.36, 1.24, 1.10, 1.01, .90, .78, .66))):
        lash(mb, (0, y, z), .036, (0, 0, 1), 2, .007, k); s_ = 1 if i % 2 else -1; [tube(mb, [(s_*.034, y-.020, z), (s_*(.075+.012*q), y-.036, z-.030-.012*q), (s_*(.066+.02*q), y-.030, z-.10-.02*q)], .007, .003, k, 5, PLASTER, 3) for q in (0, 1)]; [box(mb, R, (0, y-.030, z-.055*q), (.030, .010, .005), '#4A3020', 0, bev=.001) for q in (1, 2)]
    return mb
# ---------- bottega d'angolo
def evh_shut(mb, R, x, y, z, L, col, alt, a=0):
    """Ombrello di carta chiuso, appeso per l'uncino: z e' il piolo, la punta sta in basso."""
    with put(mb, x, y, z, a):
        tube(mb, [(-.045, 0, -.055), (-.050, 0, -.010), (-.024, 0, .020), (.004, 0, .004), (0, 0, -.06), (0, 0, -.20)], .0105, col='#7A4E2C', n=8, reg=W_PAINT[1], k=4); n = 14; P = [(-.18, .046), (-.21, .050), (-.21-L*.18, .049), (-.21-L*.50, .040), (-.21-L*.86, .026), (-.21-L, .017)]; V, U, S_ = [], [], []
        for zz, r in P:
            for j in range(2*n): e = math.pi*j/n+.16*zz/L; q = r*(1 if j % 2 else .72); V.append((q*math.cos(e), q*math.sin(e), zz)); U.append(uv(PLASTER, .2+.05*(j % 8), .4+zz*.3)); S_.append(1. if j % 2 else .66)
        for i in range(len(P)-1):
            with tint(mb, alt if i in (1, 3) else col): mb.add(V[i*2*n:(i+2)*2*n], [(j, 2*n+j, 2*n+(j+1) % (2*n), (j+1) % (2*n)) for j in range(2*n)], U[i*2*n:(i+2)*2*n], S_[i*2*n:(i+2)*2*n], smooth=False)
        with tint(mb, alt): mb.add(V[:2*n], [tuple(range(2*n))], U[:2*n], [.8]*2*n, smooth=False)
        turn(mb, [(0, -.27-L, .7), (.010, -.265-L, .9), (.012, -.23-L, 1), (.020, -.215-L, 1), (.020, -.20-L, .9)], '#6E4628', n=12); ring_rod(mb, (0, 0, -.21-L*.34), .048, .0055, '#EFE0B8', 18); box(mb, R, (.0, -.054, -.21-L*.34-.030), (.030, .003, .050), '#EFE3C4', 2, bev=.001)
def p_shut_parasols(R, w=1.12):
    """Rastrelliera degli ombrelli finiti: sette chiusi in fila per grandezza, ognuno col cartellino, e sopra i puntali di ricambio."""
    mb = MB(); W = '#7A3A2A'; box(mb, R, (0, -.022, 0), (w, .044, .100), W, 0, bev=.012); box(mb, R, (0, -.070, .085), (w+.04, .140, .026), W, 0, bev=.008); [curve_seg(mb, R, (s_*(w/2-.05), -.02, -.03), (s_*(w/2-.05), -.035, .05), (s_*(w/2-.05), -.115, .07), (.026, .030), W, 5) for s_ in (-1, 1)]
    for i, (c, a, L) in enumerate((('#B8402C', '#F0E2C0', .66), ('#3A7A56', '#E9D9B0', .62), ('#4E6A8E', '#F0E2C0', .58), ('#E2B24A', '#B8402C', .54), ('#C9698A', '#F2E8D0', .50), ('#5E8E8A', '#E9D9B0', .45), ('#8A4A6E', '#F0E2C0', .40))):
        x = -w/2+.105+(w-.21)*i/6; rod(mb, (x-.024, -.03, -.010), (x-.024, -.130, .006), .009, '#C99A5E', n=8, reg=W_PAINT[1]); evh_shut(mb, R, x, -.095, -.012, L, c, a, R.uniform(-14, 14))
    for i in range(6): x = -w/2+.12+(w-.24)*i/5; turn(mb, [(.026, 0, .8), (.028, .012, 1), (.012, .024, 1), (.014, .050, 1), (.004, .085, 1), (0, .090, 1)], (BRASS, '#6E4628', '#A8804E')[i % 3], (x, -.070, .098), n=14)
    return mb
def p_umbrella_bench(R, w=.98, d=.44, h=.72):
    """Il banco dell'ombrellaio: uno scheletro di canne con la carta incollata solo su meta', la colla di riso, i pennelli, i rotoli di carta; sotto le stecche in fascio."""
    mb = MB(); W = '#8A5E3A'; [box(mb, R, (0, -d*(i+.5)/3, h-.02), (w, d/3-.004, .042), (W, '#9A6C44', '#7E5434')[i], 0, bev=.008) for i in range(3)]; [box(mb, R, (sx*(w/2-.06), y, h/2-.02), (.060, .060, h-.04), '#6E4628', 2, bev=.010) for sx in (-1, 1) for y in (-.05, -d+.05)]; box(mb, R, (0, -d/2, .16), (w-.08, d-.06, .028), W, 0, bev=.006); box(mb, R, (0, -d+.03, h-.09), (w-.12, .026, .09), '#6E4628', 0, bev=.008)
    cx, cy, r, zt = -.17, -.23, .30, h+.44; turn(mb, [(0, h, .6), (.070, h, .8), (.070, h+.022, 1), (.026, h+.034, 1), (.020, h+.070, .9)], '#5E3E28', (cx, cy, 0), n=18); rod(mb, (cx, cy, h+.03), (cx, cy, zt+.03), .010, '#A8804E', n=9, reg=W_PAINT[1]); turn(mb, [(.024, -.03, .8), (.026, 0, 1), (.012, .030, 1), (0, .040, 1)], '#6E4628', (cx, cy, zt), n=14); turn(mb, [(.022, -.235, .8), (.026, -.215, 1), (.020, -.195, .9)], '#6E4628', (cx, cy, zt), n=14); n = 16
    P = lambda q, a: Vector((cx+r*q*math.cos(a), cy+r*.72*q*math.sin(a), zt-.20*q**1.4))
    for i in range(n):
        a0, a1 = 6.2832*i/n, 6.2832*(i+1)/n; tube(mb, [P(.05, a0)-Vector((0, 0, .006)), P(.55, a0)-Vector((0, 0, .006)), P(1.0, a0)-Vector((0, 0, .006))], .0042, .003, '#C9A25A', 5, PLASTER, 2); rod(mb, (cx, cy, zt-.21), P(.55, a0)-Vector((0, 0, .008)), .0032, '#B58A48', n=5)
        if 7 <= i <= 13:                                                                                # la carta gia' incollata
            for q0, q1, c in ((.06, .32, '#F0E2C0'), (.32, .78, '#B8402C'), (.78, 1.02, '#F0E2C0')):
                with tint(mb, c): V = [P(q0, a0), P(q1, a0), P(q1, a1), P(q0, a1)]; mb.add(V+V, [(0, 1, 2, 3), (7, 6, 5, 4)], [uv(PLASTER, .4+.1*j, .4) for j in range(4)]*2, [.98]*4+[.7]*4, smooth=False)
    tube(mb, [P(1.0, 6.2832*i/32) for i in range(33)], .0030, col='#B0463A', n=5, reg=PLASTER, k=1)
    turn(mb, [(0, 0, .6), (.045, 0, .8), (.060, .030, 1), (.055, .070, 1), (.060, .078, 1), (.050, .078, .8), (.046, .055, .5)], '#5E8E8A', (.20, -.31, h), n=18); turn(mb, [(0, .060, 1), (.047, .060, .95)], '#F4EEDC', (.20, -.31, h), reg=PLASTER, n=16); rod(mb, (.19, -.31, h+.05), (.255, -.27, h+.20), .006, '#C99A5E', n=7, reg=W_PAINT[1]); turn(mb, [(0, 0, .6), (.010, .0, .8), (.012, .035, 1), (.007, .040, 1)], '#4A3A30', (.33, -.36, h+.004), n=8)
    for i, c in enumerate(('#B8402C', '#E2B24A', '#4E6A8E', '#F0E2C0', '#3A7A56')): x, z = ((.24, .026), (.295, .026), (.350, .026), (.268, .073), (.323, .073))[i]; rod(mb, (x+.05, -.035, h+z), (x+.05, -.245-.02*(i % 2), h+z), .026, c, n=14); rod(mb, (x+.05, -.24-.02*(i % 2), h+z), (x+.05, -.251-.02*(i % 2), h+z), .010, '#4A3020', n=8)
    for k, (x, m) in enumerate(((-.28, 11), (.02, 9))): [rod(mb, (x-.20, -.12-.022*(j % 4)-.02*k, .185+.018*(j//4)), (x+.26, -.13-.022*(j % 4)-.02*k, .185+.018*(j//4)), .0085, R.choice(('#D2B06A', '#C09A54', '#DEC084')), n=6) for j in range(m)]
    [lash(mb, (x, -.155, .200), .048, (1, 0, 0), 3, .006, '#B0463A') for x in (-.36, .16)]
    turn(mb, [(0, .174, .5), (.080, .174, .7), (.098, .26, 1), (.105, .37, 1), (.096, .37, .8), (.085, .24, .5)], '#B98A4A', (.36, -.22, 0), n=20); [ring_rod(mb, (.36, -.22, z), .100, .007, '#96682F', 20) for z in (.22, .29, .365)]; [rod(mb, (.36+.05*math.cos(2.4*j), -.22+.05*math.sin(2.4*j), .20), (.36+.085*math.cos(2.4*j), -.22+.085*math.sin(2.4*j), .52+.012*(j % 3)), .0055, ('#D2B06A', '#C09A54')[j % 2], n=5) for j in range(14)]
    return mb
def p_tea_cakes(R, w=.98, h=.98):
    """La parete dei te' pressati: graticcio di canne con otto forme incartate, sigillate e datate, e una aperta che mostra le foglie. Origine in alto."""
    mb = MB(); c = '#B8924E'
    for i in range(4): x = -w/2+.05+(w-.10)*i/3; rod(mb, (x, -.030, .03), (x, -.030, -h), .013, c, n=10)
    for k in range(3):
        z = -.235-(h-.36)/2*k; rod(mb, (-w/2-.03, -.052, z-.125), (w/2+.03, -.052, z-.125), .012, tuple_hex(c, 1.06), n=10); rod(mb, (-w/2-.03, -.090, z-.112), (w/2+.03, -.090, z-.112), .009, c, n=9); [lash(mb, (-w/2+.05+(w-.10)*i/3, -.042, z-.125), .026, (1, 0, 1), 3, .005) for i in range(4)]
        [rod(mb, (s_*(w/2-.0), -.045, z-.125), (s_*(w/2-.0), -.095, z-.110), .007, c, n=7) for s_ in (-1, 1)]
        for i in range(3):
            x = -w/2+.05+(w-.10)*(i+.5)/3; q = i+3*k; r = .116; pc = ('#EFE2C0', '#E2CFA0', '#D9B48A', '#F2E8D0', '#C9D2B0', '#E8D8B4', '#E6C9A0', '#EFE2C0', '#D8DCC0')[q]; ic = ('#B8402C', '#3A6E4E', '#4E5E8E', '#B8402C', '#3A6E4E', '#8A4A6E', '#B8642C', '#4E5E8E', '#B8402C')[q]
            with evh_face(mb, x, -.058, z, R.uniform(-9, 9)):
                if q != 4:
                    turn(mb, [(0, 0, .7), (r*.80, .002, .7), (r, .014, .95), (r*.96, .030, 1), (r*.70, .038, 1), (0, .040, 1)], pc, reg=PLASTER, n=28, wob=.02); ring_rod(mb, (0, 0, .035), r*.80, .0022, ic, 28); soft(mb, (0, .0, .036), (.062, .062, .007), ic, 2, 0, 16, 5)
                    tube(mb, [(0, -.022, .043), (.002, 0, .043), (0, .024, .043)], .0022, col=pc, n=4, reg=PLASTER, k=1); [soft(mb, (s_*.010, -.010+.013*j, .041), (.018, .008, .004), pc, 2, 0, 7, 4) for j in range(3) for s_ in (-1, 1)]
                    [box(mb, R, (r*.62*math.cos(a), r*.62*math.sin(a), .040), (.004, .018, .002), '#4A3A30', 1, Matrix.Rotation(a+1.571, 4, 'Z'), .0005) for a in (-2.2, -1.88, -1.57, -1.26, -.94)]; box(mb, R, (.052, .052, .038), (.022, .022, .004), '#C9442E', 0, Matrix.Rotation(.2, 4, 'Z'), .001)
                else:
                    turn(mb, [(r*1.02, .003, .8), (r*1.06, .010, 1), (r*.92, .012, .8)], pc, reg=PLASTER, n=22, wob=.10); turn(mb, [(r*.90, .008, .7), (r*.92, .024, 1), (r*.80, .034, 1), (0, .034, .95)], '#4E3A26', reg=PLASTER, n=24, wob=.03); [soft(mb, (e*math.cos(a), e*math.sin(a), .031), (.026, .007, .007), ('#5E4A2C', '#6E5E34', '#3E2E20', '#7A6A3E')[j % 4], 2, .2, 6, 3) for j, (e, a) in enumerate((r*.78*math.sqrt((j+.5)/70), 2.4*j) for j in range(70))]
    tube(mb, [(-w*.44, -.045, .02), (0, -.012, .12), (w*.44, -.045, .02)], .006, col=ROPE, n=6, reg=PLASTER, k=1); rod(mb, (-w/2-.05, -.040, .012), (w/2+.05, -.040, .012), .015, c, n=10); return mb
FURNITURE.update({f.__name__[2:]: f for f in (p_loaf_moulds, p_vale_orders, p_noodle_rack, p_flour_sieves, p_yoke_baskets, p_swatch_panel, p_pigment_bench, p_shibori_cloth, p_dyer_pegs, p_silk_drops, p_bed_drawings, p_lucky_mobile, p_story_shelf, p_elder_pegs, p_height_cane, p_shut_parasols, p_umbrella_bench, p_tea_cakes)})
@enrich('ev_bakery')
def _(rm, R, F):                                                                                        # la mattina delle consegne: sette valli servite, il bilanciere pronto per l'ottava
    relight(rm, 1.08); evh_move(rm, 'WallRight', p_scroll(R, .52, 1.10, 1), (3.47, .03, 2.35, -90), (3.47, -1.77, 2.41, -90)); evh_move(rm, 'Base', p_peel(R), (-.25, -2.69, 0, 180), (3.02, -.97, 0, -90))   # il rotolo copriva la finestra, la pala era infilata nel muro
    on_wall(rm, F, 'WallFront', p_loaf_moulds(R, .52), 4.13, 2.04, out=.04, solid=False); on_wall(rm, F, 'WallFront', p_vale_orders(R), .90, 1.72, out=.04, solid=False); on_wall(rm, F, 'WallLeft', p_flour_sieves(R), .58, 1.98, out=.04, solid=False)
    rm.put(p_noodle_rack(R), .52, -.56, 0, 2.75, 'Ceiling', False); on_wall(rm, F, 'WallFront', p_yoke_baskets(R), 3.98, out=.05); rm.light('omni', (2.3, -1.75, 1.95), '#FFCC90', 1.1, 3.2); rm.light('omni', (-.4, -1.75, 1.8), '#FFD2A0', .8, 2.8)
@enrich('ev_balcony_house')
def _(rm, R, F):                                                                                        # sotto casa la tintora prova i colori: il quadro delle ricette, le polveri, il grembiule che li racconta tutti
    relight(rm, 1.10); rm.put(p_swatch_panel(R), .52, 1.745, 0, 1.72, 'Base', False); rm.put(p_pigment_bench(R), .56, 1.70); on_wall(rm, F, 'WallFront', p_shibori_cloth(R), 2.25, 2.16, out=.05, solid=False)
    on_wall(rm, F, 'WallRight', p_dyer_pegs(R), 4.56, 2.02, out=.05, solid=False); rm.put(p_silk_drops(R), 1.62, .55, 0, 2.80, 'Ceiling', False); rm.light('omni', (1.7, .85, 2.1), '#FFC88E', 1.6, 3.6); rm.light('omni', (.5, 1.0, 1.7), '#FFDDB4', .8, 2.6)
@enrich('ev_elders_house')
def _(rm, R, F):                                                                                        # due vecchi e sette bambini: i disegni sopra i letti, la canna delle altezze, la storia lasciata a meta'
    relight(rm, 1.08); on_wall(rm, F, 'WallBack', p_bed_drawings(R), 3.13, 1.42, out=.14, solid=False); rm.put(p_lucky_mobile(R), 1.05, .92, 0, 2.755, 'Ceiling', False); on_wall(rm, F, 'WallRight', p_story_shelf(R), .95, 1.32, out=.05, solid=False); rm.light('omni', (2.78, 2.12, 1.66), '#FFBE78', 1.1, 2.8, True)
    on_wall(rm, F, 'WallRight', p_elder_pegs(R), 4.62, 2.02, out=.05, solid=False); on_wall(rm, F, 'WallLeft', p_height_cane(R), 3.10, out=.10, solid=False); evh_move(rm, 'WallLeft', p_scroll(R, .52, 1.10, 2), (-3.12, .75, 2.3, 90), (-3.12, 1.86, 2.34, 90))   # il rotolo finiva dietro il montante
@enrich('ev_corner_shop')
def _(rm, R, F):                                                                                        # l'ombrellaio lascia a meta' un ombrello per servire il te'
    relight(rm, 1.08); on_wall(rm, F, 'WallRight', p_umbrella_bench(R), .66, out=.10); rm.light('omni', (3.0, 2.2, 1.75), '#FFD09A', 1.3, 3.0); on_wall(rm, F, 'WallFront', p_shut_parasols(R), .92, 2.06, out=.05, solid=False)
    on_wall(rm, F, 'WallLeft', p_tea_cakes(R), .78, 2.14, out=.06, solid=False); rm.light('omni', (-2.85, -2.0, 1.85), '#FFD09A', .9, 2.8)
