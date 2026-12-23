# Interni del borgo di Eight Vales (tavola 10): casa sul pendio e casa del te'. Eseguito da hollow_plains_interiors.py.
# Le stanze nascono gia' alle misure finali (docs/REGOLE.md 3.11): niente voce in SPACE. Tinte comuni alla valle: giada, vermiglio, ardesia, crema, cachi.
JADEV, VERMV, SLATEV, CREAMV, KAKI = '#3A7A56', '#B8402C', '#5E6A7C', '#E6D3A8', '#E2782A'
PADS = ('#A8342E', '#3E7A4E', '#4E6A8E', '#E4D4AE', '#C9593A', '#6E8A5E', '#D8B26A')
ROCKV = '#A29CA4'
def moss_bits(mb, R, pts, s=1.):
    """Ciuffi di muschio e foglioline nelle fughe della roccia."""
    for x, y, z in pts:
        for _ in range(9): soft(mb, (x+R.gauss(0, .055)*s, y+R.uniform(-.03, .01), z+R.gauss(0, .025)*s), (.070*s*R.uniform(.6, 1.2), .050*s, .036*s), R.choice(('#6E8A3E', '#5A7834', '#86A04C', '#4C6A32')), 2, .22, 8, 5)
def trailing(mb, R, x, y, z, L=.9, k=3):
    """Tralcio che pende: rami sottili con foglie sfalsate."""
    for i in range(k):
        l = L*R.uniform(.55, 1.); dx, ph = R.uniform(-.16, .16), R.uniform(0, 6); P = [(x+dx*t*1.4+.035*math.sin(t*7+ph), y-.03-.10*math.sin(min(1, t*3)*1.57)*(1-.4*t), z-l*t+.05*math.sin(min(1, t*4)*3.14)) for t in (j/8 for j in range(9))]; tube(mb, P, .007, .003, '#5E6A34', 5, PLASTER, 2)
        for j in range(int(l*46)): t = R.random(); q = P[min(8, int(t*9))]; leaf(mb, R, Vector((q[0]+R.uniform(-.03, .03), q[1]-.012, q[2]+R.uniform(-.05, .05))), R.uniform(.055, .10), ('#5E8A3A', '#7EA24C', '#476E30', '#93AE58'))
def rock_wall(mb, R, w, h, gaps=(), vines=5):
    """Fianco della montagna lasciato a vista: massi grandi, fughe scure, muschio e tralci."""
    with tint(mb, '#7E7480'): quad(mb, [(0, -.075, -.1), (w, -.075, -.1), (w, -.075, h), (0, -.075, h)], PLASTER, .8)
    with tint(mb, ROCKV): stone_field(mb, R, 0, w, -.12, h, .20, row=(.42, .78), wd=(.55, 1.30)); [soft(mb, (R.uniform(.2, w-.2), -.13, q), (R.uniform(.34, .60), .22, R.uniform(.26, .42)), R.choice((ROCKV, '#948E9A', '#AEA49E')), 3.2, .16, 16, 10) for q in (R.uniform(.05, .3) for _ in range(6))]
    ok = lambda x: not any(a < x < b for a, b in gaps)
    moss_bits(mb, R, [(x, -.19, z) for x, z in ((R.uniform(.1, w-.1), R.uniform(.1, h-.1)) for _ in range(64)) if ok(x) or z > 1.7], 1.2)
    for i in range(vines): trailing(mb, R, lerp(.25, w-.25, (i+R.uniform(.2, .8))/vines), -.18, h-R.uniform(.02, .12), R.uniform(.6, 1.25), 3)
def p_hearth_niche(R, w=1.05, h=.95):
    """Nicchia del focolare nella roccia: spalle e architrave di masso, letto di brace, mensola con pentole."""
    mb = MB(); d = .64
    with tint(mb, '#6A5650'): quad(mb, [(-w/2, -.36, 0), (w/2, -.36, 0), (w/2, -.36, h), (-w/2, -.36, h)], PLASTER, .62)
    for sx in (-1, 1):
        z = 0
        while z < h-.05: q = min(R.uniform(.26, .40), h-z); soft(mb, (sx*(w/2+.13), -d/2-.02, z-.01), (R.uniform(.34, .42), d+.06, q+.03), R.choice((ROCKV, '#8E8894', '#B0A8A0')), 4.6, .07, 18, 10); z += q
    soft(mb, (0, -d/2-.04, h-.02), (w+.62, d+.14, .30), '#A49CA0', 5, .06, 26, 11); box(mb, R, (0, -d/2-.09, h+.285), (w+.72, d+.12, .06), '#7A5030', 0, bev=.016); [soft(mb, (x, -d/2, -.02), (w/3+.02, d+.02, .22), R.choice((ROCKV, '#8E8894')), 5, .05, 14, 8) for x in (-w/3, 0, w/3)]
    with put(mb, 0, -.52, .22): embers(mb, R, w-.16, .24, 26, .07, .7)
    with put(mb, 0, -.52, .27): flame(mb, R, .30, .15, 5)
    for x, k in ((-.52, 0), (-.24, 1), (.06, 0), (.34, 2), (.60, 0)):
        if k == 1: iron_kettle(mb, R, x, -d/2-.05, h+.315, .95, a=-60)
        else: crock(mb, R, x, -d/2-.05, h+.315, R.uniform(1., 1.45))
    [log(mb, R, (x, -d-.02, .26), (x+R.uniform(-.1, .1), -.42, .32), .034, .028, wob=.1, seg=1) for x in (-.2, .05, .22)]; moss_bits(mb, R, [(x, -d-.10, h+.10) for x in (-.55, -.2, .45)], .9); return mb
def pad(mb, R, x, y, z, w, l, col, rz=0, deco=None, t=.095):
    """Cuscino o materassino trapuntato: bordo cucito, bottoni, fiori ricamati."""
    with put(mb, x, y, z, rz):
        soft(mb, (0, 0, 0), (w, l, t), col, 5, .018, 22, 9); P = [(sx*w*.47, sy*l*.47, t*.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; tube(mb, P, .0085, col=tuple_hex(col, .70), n=5, reg=PLASTER, k=1)
        d = deco or tuple_hex(col, 1.35); nx, ny = max(2, round(w/.22)), max(2, round(l/.22))
        for i in range(nx):
            for j in range(ny):
                u, v = w*((i+.5)/nx-.5), l*((j+.5)/ny-.5); u *= .86; v *= .86; zz = t*(1-.10*((2*u/w)**4+(2*v/l)**4))-.004
                if (i+j) % 2: soft(mb, (u, v, zz-.004), (.020, .020, .012), tuple_hex(col, .62), 2, 0, 8, 5)
                else: [soft(mb, (u+.024*math.cos(a), v+.024*math.sin(a), zz-.003), (.026, .026, .007), d, 2, 0, 8, 4) for a in (1.257*q for q in range(5))]; soft(mb, (u, v, zz-.002), (.018, .018, .010), '#E2B24A', 2, 0, 7, 4)
def bedroll(mb, R, x, y, z, w=.72, l=1.20, cols=PADS, rz=0, folded=True):
    """Letto da terra rifatto: materasso crema, trapunta di pezze cucite con orlo e risvolto, due cuscini in testa."""
    with put(mb, x, y, z, rz):
        soft(mb, (0, 0, 0), (w, l, .085), '#EADCBC', 6, .012, 22, 9); hem, *C = R.sample(cols, 4); n = 5; m = max(5, round(l*.66/(w/n))); W, D = w*.97, l*.68; y0 = -l*.5+.01; quilt = R.randrange(3)
        soft(mb, (0, y0+D/2, .050), (W+.03, D+.02, .058), tuple_hex(hem, .92), 7, .010, 24, 8)
        for i in range(n):
            for j in range(m):
                c = C[(i+j) % 3] if quilt == 0 else C[abs(i-n//2) % 3] if quilt == 1 else C[(i*2+j*j) % 3]; c = tuple_hex(c, R.uniform(.88, 1.06)); u, v = W*.93*((i+.5)/n-.5), y0+D*.04+D*.92*(j+.5)/m
                soft(mb, (u, v, .086), (W*.93/n+.010, D*.92/m+.010, .030), c, 9, .012, 12, 5)
                if (i+j) % 2 == 0: d = tuple_hex(c, 1.45) if quilt != 1 else '#EBD9A8'; [soft(mb, (u+.020*math.cos(q), v+.020*math.sin(q), .111), (.022, .022, .006), d, 2, 0, 6, 4) for q in (.4, 1.97, 3.54, 5.11)]; soft(mb, (u, v, .113), (.014, .014, .007), '#D9A84A', 2, 0, 6, 4)
        if folded: soft(mb, (0, y0+D+.030, .082), (W+.02, .13, .062), '#F0E4C8', 4, .02, 22, 8); tube(mb, [(-W/2, y0+D-.035, .118), (0, y0+D-.035, .126), (W/2, y0+D-.035, .118)], .007, col=hem, n=6, reg=PLASTER, k=2)
        for q, (dy, c) in enumerate(((.405, R.choice(('#F0E4C8', '#D9C9A2', '#C9D2C0'))), (.330, C[0]))): soft(mb, (R.uniform(-.02, .02), l*dy, .080+.045*q), (w*(.74-.18*q), .17, .115-.02*q), c, 3.2, .05, 18, 9)
def p_kang(R, L=4.0, d=1.42, h=.44, beds=5, cloth=JADEV):
    """Pedana riscaldata: zoccolo di pietra, telaio di legno, legna sotto, stuoia bordata e letti in fila."""
    mb = MB(); W_ = '#8A5C36'
    with tint(mb, ROCKV): stone_field(mb, R, -L/2+.02, L/2-.02, 0, .15, .14, -d+.18, row=(.14, .15), wd=(.24, .46))
    k = max(3, round(L/.95))
    with tint(mb, '#2E241E'): quad(mb, [(-L/2, -d+.42, .02), (L/2, -d+.42, .02), (L/2, -d+.42, h-.08), (-L/2, -d+.42, h-.08)], PLASTER, .5)
    for i in range(k+1): box(mb, R, (lerp(-L/2+.07, L/2-.07, i/k), -d+.10, h/2-.02), (.13, .15, h-.06), W_, 2, bev=.016)
    for i in range(k):
        a, b = lerp(-L/2+.07, L/2-.07, i/k)+.12, lerp(-L/2+.07, L/2-.07, (i+1)/k)-.12
        if i % 2 == 0:
            for r_ in range(2): [turn_log(mb, R, x, -d+.24, .205+.085*r_, .043*R.uniform(.85, 1.05)) for x in (a+.05+.095*q+.047*(r_ % 2) for q in range(int((b-a)/.095)-(r_ % 2)))]
        else: soft(mb, ((a+b)/2-.10, -d+.27, .155), (.30, .22, .20), '#B08A54', 3, .05, 16, 9); soft(mb, ((a+b)/2+.20, -d+.26, .155), (.20, .20, .15), '#8A5A40', 3, .05, 14, 8)
    n = max(5, round(L/.30)); [box(mb, R, (-L/2+L*(i+.5)/n, -d/2, h-.035), (L/n-.005, d, .055), R.choice((W_, '#94663E', '#7E5230')), 1, bev=.010) for i in range(n)]
    box(mb, R, (0, -d-.005, h-.055), (L+.06, .085, .13), '#7A4E2C', 0, bev=.020)
    for q, c, z in ((.05, cloth, .001), (.09, '#C9A45A', .005), (.115, tuple_hex(cloth, 1.12), .009)): mb_quad(mb, [(-L/2+q, -d+q+.03, h+z), (L/2-q, -d+q+.03, h+z), (L/2-q, -q, h+z), (-L/2+q, -q, h+z)], c)
    [soft(mb, (-L/2+.17+(L-.34)*i/(L/.13), -d+.165, h+.007), (.050, .030, .006), '#D9BC72', 2, 0, 7, 4) for i in range(int(L/.13)+1)]
    for i in range(beds): bedroll(mb, R, lerp(-L/2+.48, L/2-.48, i/max(1, beds-1)), -d/2-.02+R.uniform(-.015, .015), h+.010, min(.74, (L-.3)/beds-.06), 1.12, rz=R.uniform(-1.6, 1.6))
    return mb
def p_fire_pit(R, w=1.35, d=1.15, h=.34, pot_=True, top=2.35):
    """Focolare di sasso a vasca: brace viva, catena da una trave, bollitore di ferro appeso, attrezzi."""
    mb = MB(); t = .22
    for x, y, rz, L in face_sides(-w/2, w/2, -d/2, d/2):
        with put(mb, x, y, 0, rz), tint(mb, ROCKV): stone_field(mb, R, -.02, L+.02, -.02, h-.06, .13, row=(.13, .17), wd=(.20, .40))
    for a, b, c, e in ((-w/2-.06, w/2+.06, -d/2-.06, -d/2+t), (-w/2-.06, w/2+.06, d/2-t, d/2+.06), (-w/2-.06, -w/2+t, -d/2+t, d/2-t), (w/2-t, w/2+.06, -d/2+t, d/2-t)):
        lx = b-a > e-c; n = max(2, round((b-a if lx else e-c)/.36))
        for i in range(n): u, v = (i/n, (i+1)/n); tile(mb, R, rect_poly(lerp(a, b, u), lerp(a, b, v), c, e) if lx else rect_poly(a, b, lerp(c, e, u), lerp(c, e, v)), R.choice(('#8E8A94', '#A09AA2', '#7E7A86', '#AAA49E')), S_PAINT, h, bev=.028, h=.09, gap=.008)
    with put(mb, 0, 0, .10): embers(mb, R, w-.50, d-.50, 34, .075, .8)
    for i in range(5): a = 1.257*i+.3; log(mb, R, (.34*math.cos(a), .27*math.sin(a), .16), (.05*math.cos(a), .05*math.sin(a), .30), .036, .028, wob=.12, seg=1)
    with put(mb, 0, 0, .17): flame(mb, R, .36, .19, 6)
    if pot_:
        chain(mb, [(0, 0, top), (0, 0, .98)], .040); tube(mb, [(0, 0, .99), (0, 0, .90), (.02, 0, .87), (.045, 0, .90)], .009, col=IRONC, n=6, reg=PLASTER); iron_kettle(mb, R, 0, 0, .52, 1.25)
    tube(mb, [(w/2+.02, -.34, h+.02), (w/2+.10, .05, h+.03), (w/2+.12, .36, h+.03)], .010, col=IRONC, n=6, reg=PLASTER); return mb
def iron_kettle(mb, R, x, y, z, s=1., col='#4A4440', a=0):
    """Bollitore di ghisa della tavola: pancia schiacciata, becco ad S, manico alto ad arco."""
    with put(mb, x, y, z, a, s=s):
        turn(mb, [(0, 0, .5), (.085, 0, .6), (.128, .035, .9), (.140, .085, 1), (.118, .135, 1), (.070, .160, .95), (.066, .168, .7), (.072, .172, 1), (.030, .192, 1), (0, .196, 1)], col, n=26, sm=1); soft(mb, (0, 0, .192), (.034, .034, .032), '#5E5650', 2, 0, 9, 6); turn(mb, [(.141, .078, .7), (.146, .085, 1.1), (.141, .092, .8)], tuple_hex(col, 1.25), n=26)
        tube(mb, [(.115, 0, .055), (.175, 0, .075), (.195, 0, .125), (.225, 0, .150)], .026, .012, col, 9, PLASTER); tube(mb, [(-.095, 0, .135), (-.118, 0, .235), (-.060, 0, .315), (.060, 0, .315), (.112, 0, .235), (.090, 0, .135)], .0085, col='#5A524A', n=7, reg=PLASTER)
        rod(mb, (-.040, 0, .322), (.040, 0, .322), .014, '#7A5232', reg=W_PAINT[1])
def kaki(mb, R, x, y, z, r=.040):
    """Cachi: frutto lobato lucido con il calice secco."""
    soft(mb, (x, y, z-r), (2*r, 2*r, 1.7*r), R.choice((KAKI, '#D8661E', '#EE8C36')), 2.3, .05, 12, 8); [soft(mb, (x+.018*math.cos(a), y+.018*math.sin(a), z+r*.62), (.026, .026, .008), '#6E6A36', 2, 0, 6, 4) for a in (.8, 2.37, 3.94, 5.5)]
def p_drying_rail(R, w=1.8, kinds=('kaki', 'herb', 'kaki', 'pepper', 'herb', 'kaki'), out=.30, brackets=True):
    """Pertica sotto la trave con file di cachi, mazzi d'erbe, peperoncini e mais."""
    mb = MB(); pole(mb, R, (-w/2-.06, -out, 0), (w/2+.06, -out, .01), .030, '#7E5A36', .08)
    if brackets: [(box(mb, R, (sx*(w/2-.08), -out/2, .045), (.07, out+.10, .07), '#6E4A2C', 1, bev=.012), lash(mb, (sx*(w/2-.08), -out, .01), .042, (1, 0, 0), 4, .009)) for sx in (-1, 1)]
    for i, k in enumerate(kinds):
        x = -w/2+w*(i+.5)/len(kinds)
        if k == 'kaki':
            for dx in (-.055, .055):
                L = R.uniform(.34, .60); n = int(L/.095); tube(mb, [(x+dx, -out, -.02), (x+dx+.008, -out, -L)], .0035, col='#C9B07A', n=4, reg=PLASTER, k=2); [kaki(mb, R, x+dx+R.uniform(-.012, .012), -out+R.uniform(-.010, .010), -.10-.088*j) for j in range(n)]
        elif k == 'pepper':
            for j in range(26): z = -.08-.017*j; a = j*2.4; p = Vector((x+.022*math.cos(a), -out+.022*math.sin(a), z)); d = Vector((.045*math.cos(a), .045*math.sin(a), -.075)); tube(mb, [p, p+d*.5+Vector((0, 0, .008)), p+d], .0115, .003, R.choice(('#B8261E', '#CE3A24', '#982018')), 7, PLASTER, 1)
            tube(mb, [(x, -out, 0), (x, -out, -.52)], .005, col='#C9B07A', n=4, reg=PLASTER, k=1)
        elif k == 'corn': 
            for j in range(5): a = 1.257*j; p = Vector((x+.035*math.cos(a), -out+.035*math.sin(a), -.12)); turn(mb, [(0, -.17, .7), (.018, -.155, .9), (.026, -.08, 1), (.022, 0, 1), (0, .01, .8)], '#E2B040', tuple(p), n=12); [leaf(mb, R, p+Vector((0, 0, .01)), .10, ('#D9C48A', '#C9B070')) for _ in range(3)]
        else: bunch(mb, R, x, -out, 0, R.choice(('#6E8A46', '#8A9A4E', '#A8894A', '#7A7AA0')), R.uniform(.42, .58), .17)
    return mb
def p_charm(R, L=.85):
    """Filza portafortuna di seta vermiglia con nodi e nappe."""
    mb = MB(); tube(mb, [(0, -.05, 0), (.004, -.05, -L)], .007, col='#C93A2A', n=6, reg=PLASTER, k=2)
    for j in range(5):
        z = -.12-.13*j; [tube(mb, [(sg*.008, -.05, z), (sg*.052, -.052, z+.030), (sg*.058, -.052, z-.014), (sg*.008, -.05, z-.030)], .010, col=R.choice(('#C93A2A', '#B02A22')), n=6, reg=PLASTER, k=3) for sg in (-1, 1)]; soft(mb, (0, -.056, z-.012), (.030, .024, .024), '#D9A84A', 2, 0, 9, 6)
    [tube(mb, [(0, -.05, -L+.02), (dx, -.05+dy, -L-.18)], .0045, .003, '#C93A2A', 4, PLASTER, 1) for dx, dy in ((R.uniform(-.030, .030), R.uniform(-.016, .016)) for _ in range(16))]; return mb
def _hex_lantern(R, drop=.5, s=1., wood='#6E4426', tassel=VERMV):
    """Lanterna esagonale della tavola: telaio di legno, carta accesa, cappello a falde, nappa."""
    mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop)], .006, col=IRONC, n=5, reg=PLASTER, k=1); ring_rod(mb, (0, 0, -drop-.012), .024, .005, BRASS, 14, 'y')
    with put(mb, 0, 0, -drop-.03, s=s):
        H = .30; r0, r1 = .115, .135; pt = lambda r, i, z: Vector((r*math.cos(math.pi*i/3), r*math.sin(math.pi*i/3), z))
        turn(mb, [(.175, -.085, .8), (.178, -.074, 1), (.10, -.040, 1), (.045, -.022, 1), (.030, 0, 1), (0, .006, 1)], wood, n=6); [soft(mb, tuple(pt(.178, i, -.088)), (.030, .030, .026), BRASS, 2, 0, 7, 5) for i in range(6)]
        with glow(mb, '#FFFFFF'):
            mb.t = None; Z = ((-.095, r1*.93, '#B9520F'), (-.17, (r0+r1)/2*.97, '#FFBE4A'), (-.25, (r0+r1)/2*.95, '#FFE9A6'), (-.33, r0*.98, '#EE8420'), (-H-.085, r0*.92, '#A8440E')); V = [pt(r, i, z) for z, r, _ in Z for i in range(6)]; K = [hx(c) for _, _, c in Z for i in range(6)]
            mb.add(V, [(6*j+(i+1) % 6, 6*j+i, 6*j+6+i, 6*j+6+(i+1) % 6)[::-1] for j in range(4) for i in range(6)], [uv(PLASTER, .4, .4)]*30, K, smooth=False)
        for i in range(6):
            seg(mb, R, pt(r1, i, -.085), pt(r0, i, -H-.09), (.018, .018), wood, .004); a, b = pt(r1, i, -.10), pt(r1, i+1, -.10); c, e = pt(r0, i, -H-.08), pt(r0, i+1, -H-.08); seg(mb, R, a, b, (.018, .022), wood, .004); seg(mb, R, c, e, (.020, .026), wood, .004); m0, m1 = (a+b)/2, (c+e)/2; seg(mb, R, m0, m1, (.007, .007), wood, .002); seg(mb, R, a.lerp(c, .32), b.lerp(e, .32), (.007, .007), wood, .002)
        turn(mb, [(0, -H-.135, .7), (.050, -H-.125, .9), (.105, -H-.098, 1), (.105, -H-.088, .8), (0, -H-.088, .6)], wood, n=6); soft(mb, (0, 0, -H-.175), (.036, .036, .040), BRASS, 2, 0, 10, 7); [tube(mb, [(0, 0, -H-.17), (.016*math.cos(a), .016*math.sin(a), -H-.21), (.020*math.cos(a), .020*math.sin(a), -H-.33)], .0042, .003, tassel, 4, PLASTER, 1) for a in (.393*q for q in range(16))]
    return mb
p_hex_lantern = _hung(_hex_lantern)
def p_low_table_ev(R, w=1.12, d=.78, h=.36, col='#7A4E2E'):
    """Tavolino basso con frutta, te' e lettere."""
    mb = MB(); n = 5; [box(mb, R, (0, -d/2+d*(i+.5)/n, h-.025), (w, d/n-.004, .05), R.choice((col, '#86583A', '#6E4428')), 0, bev=.010) for i in range(n)]; [box(mb, R, (sx*(w/2-.03), 0, h-.028), (.06, d+.02, .062), col, 1, bev=.012) for sx in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*(w/2-.11), sy*(d/2-.10), h/2-.03), (.085, .085, h-.05), col, 2, bev=.016)
        box(mb, R, (sx*(w/2-.11), 0, .10), (.05, d-.24, .05), col, 1, bev=.010)
    turn(mb, [(0, h, .6), (.08, h+.002, .8), (.155, h+.045, 1), (.150, h+.050, .8), (.075, h+.014, .5), (0, h+.012, .5)], '#5E6E62', (.02, .02, 0), n=30, sm=1); [kaki(mb, R, .02+.07*math.cos(a), .02+.07*math.sin(a), h+.062, .042) for a in (.2, 1.46, 2.7, 3.97, 5.2)]; kaki(mb, R, .02, .02, h+.115, .042)
    return mb
def p_rice_basket(R, r=.24, h=.30, lid=True, fill='#E8D9A8'):
    """Cesto di vimini colmo di riso, coperchio posato di traverso."""
    mb = MB(); wick(mb, [(0, .01, .5), (r*.80, 0, .7), (r*.98, h*.30, 1), (r, h*.62, 1), (r*.88, h, 1), (r*.80, h*.98, .8), (r*.80, h*.80, .5)], '#B98A4A'); tube(mb, [(r*.89*math.cos(6.2832*i/24), r*.89*math.sin(6.2832*i/24), h) for i in range(25)], .013, col='#96682F', n=6, reg=PLASTER, k=1)
    soft(mb, (0, 0, h*.72), (r*1.60, r*1.60, h*.34), fill, 2, .05, 22, 9); [soft(mb, (q*math.cos(a), q*math.sin(a), h*.72+h*.345*(1-(q/r)**2*.86)), (.011, .006, .005), R.choice((fill, '#F6ECC8', '#D2BC82')), 2, 0, 5, 3) for q, a in ((r*.74*R.random()**.5, R.uniform(0, 6.28)) for _ in range(150))]
    if lid:
        with put(mb, -r*.55, .05, h*.93, 20, 0, -24): wick(mb, [(0, .075, 1), (r*.45, .065, 1), (r*.86, .025, 1), (r*.95, 0, .9), (r*.84, .004, .5), (0, .045, .4)], '#C2924E'); soft(mb, (0, 0, .072), (.05, .05, .035), '#96682F', 2, 0, 9, 6)
    return mb
def crock(mb, R, x, y, z, s=1., col=None, lid=True):
    """Vaso di coccio panciuto con coperchio e legatura."""
    c = col or R.choice(('#7E4E34', '#96603E', '#6A4636', '#A9744A', '#5E5048')); jar(mb, x, y, z, c, .20*s, .085*s, .72); 
    if lid: turn(mb, [(.070*s, .195*s, .8), (.074*s, .203*s, 1), (.030*s, .222*s, 1), (.014*s, .226*s, .9), (.018*s, .243*s, 1), (0, .246*s, 1)], tuple_hex(c, .82), (x, y, z), n=16)
def p_jar_shelves(R, w=1.9, n=3, d=.32, gap=.40, col='#7A5030'):
    """Scaffale di coccio, tazze e ceste della casa sul pendio: fianchi pieni, ripiani spessi."""
    mb = MB(); H = n*gap; [box(mb, R, (sx*(w/2), -d/2, H/2), (.055, d, H+.08), col, 2, bev=.012) for sx in (-1, 0, 1)]
    for k in range(n+1): box(mb, R, (0, -d/2, k*gap), (w+.06, d, .045), col, 0, bev=.012)
    for k in range(n):
        for hf in (-1, 1):
            x0, x1 = (-w/2+.06, -.05) if hf < 0 else (.05, w/2-.06); q = (k*2+(hf > 0)) % 5; z = k*gap+.023; L = x1-x0
            if q == 0: [crock(mb, R, x0+L*(i+.5)/4, -d/2+R.uniform(-.02, .02), z, R.uniform(1.0, 1.35)) for i in range(4)]
            elif q == 1: [clay_mug(mb, R, x0+L*(i+.5)/5, -d*.66+.13*j, z, R.choice(('#E6DCC6', '#C9D2CE', '#D9C4A0')), R.uniform(0, 360)) for i in range(5) for j in range(2)]
            elif q == 2: [reed_basket(mb, R, 'round' if False else 'bowl', x0+L*(i+.5)/2, -d/2, z, .92) for i in range(2)]; [soft(mb, (x0+L*(i+.5)/2+R.uniform(-.07, .07), -d/2+R.uniform(-.06, .06), z+.065), (.075, .07, .06), ('#E8D9A8', KAKI)[i], 2, .1, 9, 6) for i in range(2) for _ in range(6)]
            elif q == 3: folded_stack(mb, R, x0+L*.28, -d/2, z, 5, .30, .25, PADS); crock(mb, R, x0+L*.72, -d/2, z, 1.5)
            else: [jar(mb, x0+L*(i+.5)/3, -d/2, z, R.choice(('#4E6E66', '#7E8E96', '#8E4A34')), R.uniform(.20, .28), .075, .5, '#C9A06A') for i in range(3)]
    return mb
def vale_plaster(mb, R, w, h, col=CREAMV, wood='#7A5030', n=3, foot='#9A948E', dado=.42, brace=True):
    """Parete della valle: zoccolo di sasso, intonaco crema mosso, travi larghe."""
    with tint(mb, col): plaster_wall(mb, R, w, h, 0, foot=.80, st=.22)
    if dado:
        with tint(mb, foot): stone_field(mb, R, 0, w, -.10, dado, .10, row=(.17, .25), wd=(.26, .52), top_jag=.08)
    frame_in(mb, R, w, h, 0, n, wood, .17, brace)
def lattice_window(mb, R, x, z, w, h, frame='#7A4E2C', bars=(3, 2), sill=None):
    window_in(mb, R, x, z, w, h, frame, muntins=bars, sill=sill)
def ridge_lights(rm, R, Q, k=1.):
    """Lanterne appese con la loro luce: (x, y, altezza del gancio, calata)."""
    for x, y, z, d in Q: rm.put(p_hex_lantern(R, d), x, y, R.uniform(-20, 20), z, 'Ceiling', False); rm.light('omni', (x, y, z-d-.30), '#FFB45E', 1.7*k, 5.4)
def p_scroll(R, w=.52, h=1.12, kind=0):
    """Rotolo dipinto appeso: monti e nebbia, ramo di cachi o gru, bordo di seta e bastoncino."""
    mb = MB(); silk = ('#8A3A30', '#3E6A56', '#4E5E7E', '#7A5A3A')[kind % 4]; f = lambda x0, x1, z0, z1, y, c: soft_card(mb, x0, x1, z0, z1, y, c)
    f(-w/2, w/2, -h, 0, -.030, silk); f(-w/2+.05, w/2-.05, -h+.12, -.12, -.036, '#F0E6CC'); [rod(mb, (-w/2-.04, -.035, z), (w/2+.04, -.035, z), .015, '#6E4026', reg=W_PAINT[1]) for z in (0, -h)]; [soft(mb, (sx*(w/2+.045), -.035, -h), (.035, .035, .035), BRASS, 2, 0, 9, 6) for sx in (-1, 1)]; tube(mb, [(-w*.3, -.03, 0), (0, -.02, .11), (w*.3, -.03, 0)], .004, col='#8A3A30', n=5, reg=PLASTER, k=1)
    L = lambda pts, c, y: mb.add([(x*w, y, z*h) for x, z in pts], [tuple(range(len(pts)))], [uv(PLASTER, .3+.3*x, .5+.3*z) for x, z in pts], [hx(c)]*len(pts), smooth=False); o, mb.t = getattr(mb, 't', None), None
    if kind % 3 == 0:
        L([(-.38, -.62), (.38, -.62), (.38, -.44), (.20, -.33), (.08, -.40), (-.08, -.22), (-.22, -.36), (-.38, -.42)], '#A9BAC0', -.038); L([(-.38, -.76), (.38, -.76), (.38, -.60), (.22, -.52), (.02, -.62), (-.18, -.50), (-.38, -.58)], '#6E8E8A', -.040); L([(-.38, -.86), (.38, -.86), (.38, -.80), (.05, -.74), (-.38, -.70)], '#4E6E56', -.042); mb.t = o; soft(mb, (w*.2, -.040, -h*.22), (.075, .006, .075), '#C9543A', 2, 0, 16, 7)
    elif kind % 3 == 1:
        mb.t = o; tube(mb, [(-w*.36, -.042, -h*.30), (-w*.05, -.044, -h*.40), (w*.18, -.044, -h*.58), (w*.30, -.042, -h*.74)], .009, .003, '#5E4434', 6, PLASTER, 4); [kaki(mb, R, x*w, -.052, z*h, .032) for x, z in ((-.08, -.46), (.12, -.60), (.20, -.70), (-.2, -.40))]; [leaf(mb, R, Vector((x*w, -.045, z*h)), .10, ('#5E7A3E', '#8A8A3E')) for x, z in ((-.25, -.30), (.02, -.40), (.14, -.50), (.26, -.66), (-.05, -.36), (.22, -.60))]
    else:
        mb.t = o; soft(mb, (0, -.044, -h*.46), (.17, .012, .11), '#FAF6EA', 2.2, .05, 16, 8); tube(mb, [(.06, -.045, -h*.43), (.13, -.046, -h*.34), (.09, -.046, -h*.25)], .013, .007, '#FAF6EA', 7, PLASTER, 4); soft(mb, (.085, -.048, -h*.24), (.034, .012, .026), '#C9382A', 2, 0, 9, 6); [tube(mb, [(x, -.045, -h*.52), (x+.01, -.045, -h*.68)], .005, col='#3A3634', n=5, reg=PLASTER, k=1) for x in (-.02, .03)]; soft(mb, (-.09, -.047, -h*.47), (.09, .012, .055), '#3E3A3A', 2.2, .1, 12, 7); [tube(mb, [(x, -.043, -h*.86), (x+.02, -.043, -h*.70)], .005, .002, '#5E7A4E', 5, PLASTER, 2) for x in (-.16, -.13, .10, .14, .17)]
    return mb
def soft_card(mb, x0, x1, z0, z1, y, c):
    with tint(mb, c): quad(mb, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], PLASTER, 1.); quad(mb, [(x1, y+.004, z0), (x0, y+.004, z0), (x0, y+.004, z1), (x1, y+.004, z1)], PLASTER, .8)
# ---------- casa sul pendio (casa verde del borgo)
def ev_slope_house(R):
    rm = Room('ev_slope_house'); X, Y, h, zr = 3.1, 2.9, 2.62, 4.55; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); wd = '#7A5030'; F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); dx = .90
    fl_slabs(b, R, B, .50, ('#A39C96', '#928C94', '#B2A89C', '#8A8690', '#A69A90'), .45, .016); under(b, B, '#4E4640', -.04); rim(rm, R, B, None, ROCKV); dust(b, R, dx, -1.5, .006, 2.2, 1.8, ground='#A39C96', k=0); moss_bits(b, R, [(-X+R.uniform(.1, .5), R.uniform(-2.6, -.6), .0) for _ in range(9)], .7)
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            if g == 'WallLeft': rock_wall(m, R, W, h+.10); box(m, R, (W/2, -.02, h+.06), (W+.1, .26, .22), wd, 0, bev=.03)
            else: vale_plaster(m, R, W, h, wood=wd, n=3 if g != 'WallFront' else 4, brace=g != 'WallFront')
            if g == 'WallRight': [lattice_window(m, R, t, 1.18, .92, .92) for t in (2.9,)]
            if g == 'WallFront': door_in(m, R, X-dx, 1.12, 2.10, '#2F6E4E', False, wd); lattice_window(m, R, X+1.75, 1.10, .95, .95, sill='#D9533F')
    thatch_in(rm, R, X, Y, h, zr, 'y', wood=wd, planks=('#8E6440', '#7E5636', '#9A704A', '#86603E'), smoke=.25)
    for y in (-1.45, 0, 1.45): m = rm.g['Ceiling']; box(m, R, (0, y, h+.05), (2*X, .20, .22), wd, 0, bev=.03); box(m, R, (0, y, (h+zr)/2), (.16, .16, zr-h-.1), wd, 2, bev=.02); [seg(m, R, (sg*.95, y, h+.12), (sg*.10, y, h+1.0), (.11, .11), wd) for sg in (-1, 1)]
    for g, y, sg in (('WallBack', Y, 1), ('WallFront', -Y, -1)): gable_x(rm.g[g], R, X, y, h, zr, sg, CREAMV, wd)
    L = 3.9; kx = X-L/2-.03; on_wall(rm, F, 'WallBack', p_kang(R, L, 1.40, .44, 5), X+kx, out=.10); on_wall(rm, F, 'WallBack', p_jar_shelves(R, 1.75, 2, .30, .42), X+kx-.55, 1.38, .06, False); on_wall(rm, F, 'WallBack', p_drying_rail(R, 1.45, ('kaki', 'herb', 'pepper', 'kaki')), X+kx+1.15, 2.30, .06, False)
    on_wall(rm, F, 'WallLeft', p_hearth_niche(R), Y-.42 if F['WallLeft'][1] > 0 else Y+.42, out=.02); rm.put(p_fire_pit(R, 1.35, 1.10, .34, True, h-.12), -X+1.20, 1.72, 90); m = MB(); pole(m, R, (0, 0, 0), (1.75, .02, .01), .055, wd, .10); rm.put(m, -X+.05, 1.72, 0, h-.12, 'WallLeft', False)
    on_wall(rm, F, 'WallLeft', p_drying_rail(R, 1.5, ('kaki', 'kaki', 'herb', 'kaki', 'corn')), 1.65, 2.18, .16, False)
    rm.put(p_rug(R, 2.7, .95, ('#8A3A30', '#E0C890', '#3E6A56', '#C98A5A', '#A04A3A')), kx+.25, .62, 0, .003, solid=False)
    for rx, ry in ((-1.45, -1.05),):
        rm.put(p_rug_round(R, 1.32, ('#A83A30', '#E2D2A8', '#4E6A8E', '#C9593A')), rx, ry, 0, .004, solid=False); rm.put(p_low_table_ev(R), rx, ry, 8, solid=True); m = MB(); jug(m, R, -.33, .16, .36, '#4A4440', .20, 30); [cup(m, x, y, .36, c) for x, y, c in ((-.30, -.17, '#E6DCC6'), (.34, .20, '#C9D2CE'), (.36, -.14, '#D9C4A0'))]; rm.put(m, rx, ry, 8, solid=False)
        for i, (a, c, q) in enumerate(((95, '#3E7A4E', '#E6C98A'), (178, '#B8402C', '#E6D3A8'), (250, '#E4D4AE', '#B8402C'), (296, '#A8342E', '#E0B45A'), (2, '#4E6A8E', '#E6D3A8'))): m = MB(); pad(m, R, 0, 0, 0, .50, .50, c, 0, q, .12); rm.put(m, rx+.93*math.cos(math.radians(a)), ry+.76*math.sin(math.radians(a)), a+R.uniform(-9, 9), .012, solid=False)
    rm.put(p_big_jar(R, .86, .33, '#5A4438'), -X+.55, -2.38); m = MB(); plant(m, R, 0, 0, 0, 1.35, '#7A5AB8', 1.7); rm.put(m, -X+1.15, -2.52, solid=.7); m = MB(); plant(m, R, 0, 0, 0, 1.25, '#D9533F', 1.4); rm.put(m, X-.38, -Y+.45, solid=.7)
    on_wall(rm, F, 'WallRight', p_futon_chest(R), 2.05, out=.05); on_wall(rm, F, 'WallRight', p_drying_rail(R, 1.3, ('herb', 'kaki', 'corn', 'kaki')), 1.0, 2.26, .06, False); on_wall(rm, F, 'WallFront', p_charm(R), X-dx+1.02, 2.0, .06, False); on_wall(rm, F, 'WallFront', p_pegs(R, .7, ((-.16, .30, .85, '#7E6A4E'), (.17, .26, .55, STRAWC))), X-dx-1.35, 1.78, .06, False); on_wall(rm, F, 'WallRight', p_boot_bench(R, 1.05, PADS[4]), 4.75, out=.10)
    ridge_lights(rm, R, ((1.35, -.10, h+.05, .30), (-1.35, -1.45, h+.05, .22))); rm.light('omni', (-X+1.20, 1.72, .80), '#FF8A3A', 2.6, 5.6, True)
    rm.exits += [dict(to='outside', at=[dx, 0, Y-.14])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[dx, .05, Y-.62], cam='corner', sky=2.4); rm.ampia = True; return rm
def gable_x(m, R, X, y, h, zr, sg, col, wood):
    """Timpano interno su una parete corta: intonaco e due saette sotto il colmo."""
    P = [(-X, y, h), (X, y, h), (0, y, zr)]; P = P if sg > 0 else [P[1], P[0], P[2]]
    with tint(m, col): m.add(P, [(0, 1, 2)], [uv(PLASTER, .1, .1), uv(PLASTER, .9, .1), uv(PLASTER, .5, .8)], [.92, .92, .80], smooth=False)
    e = -sg*.05; [seg(m, R, (s_*X*.98, y+e, h+.06), (0, y+e, zr-.08), (.16, .15), wood) for s_ in (-1, 1)]; seg(m, R, (0, y+e, h), (0, y+e, zr-.1), (.15, .15), wood); [seg(m, R, (s_*X*.42, y+e, h), (s_*X*.42, y+e, lerp(h, zr, .56)), (.12, .13), wood) for s_ in (-1, 1)]
def p_towel_stand(R, w=.80, h=.86):
    """Cavalletto con panni stesi, ricamo sul bordo."""
    mb = MB(); [(box(mb, R, (sx*w/2, -.02, h/2), (.05, .05, h), '#7A4E2C', 2, bev=.010), box(mb, R, (sx*w/2, -.02, .035), (.06, .40, .06), '#7A4E2C', 1, bev=.012)) for sx in (-1, 1)]; [rod(mb, (-w/2-.05, -.02, z), (w/2+.05, -.02, z), .018, '#8A5C36', reg=W_PAINT[1]) for z in (h-.03, .38)]
    for x, c, L_, W_ in ((-.17, '#E6D3A8', .52, .34), (.20, '#6E8A5E', .44, .30)):
        for sg in (-1, 1):
            with put(mb, x, -.02+sg*.022, h-.008): drape(mb, W_, L_*(1 if sg < 0 else .8), c, 0, 0, 2, .012, 3+x)
        [soft(mb, (x-W_*.36+W_*.72*i/6, -.058, h-L_*.88), (.022, .010, .022), '#B8402C', 2, 0, 7, 5) for i in range(7)]
    return mb
def p_futon_chest(R, w=1.45, d=.56, h=.62):
    """Cassettone basso coi ferri battuti e la pila di trapunte ripiegate sopra, come nella tavola."""
    mb = MB(); c = '#7A3E2A'; box(mb, R, (0, -d/2, h/2), (w-.03, d-.03, h-.04), '#6A3424', 0, bev=.012); box(mb, R, (0, -d/2, h-.02), (w+.05, d+.05, .05), c, 0, bev=.014); box(mb, R, (0, -d/2, .04), (w+.03, d+.03, .08), '#5A2E20', 0, bev=.014)
    for i in range(3):
        for j in range(2): x, z = w*((i+.5)/3-.5), .10+(h-.16)*(j+.5)/2; box(mb, R, (x, -d-.004, z), (w/3-.04, .03, (h-.16)/2-.03), c, 0, bev=.008); [box(mb, R, (x+s_*(w/6-.045), -d-.022, z), (.05, .008, (h-.16)/2-.05), IRONC, 2, bev=.002) for s_ in (-1, 1)]; tube(mb, [(x-.05, -d-.02, z+.02), (x-.05, -d-.045, z-.012), (x+.05, -d-.045, z-.012), (x+.05, -d-.02, z+.02)], .006, col=IRONC, n=6, reg=PLASTER); soft(mb, (x, -d-.022, z+.010), (.06, .012, .045), IRONC, 2, 0, 10, 6)
    folded_stack(mb, R, -w*.24, -d/2, h+.005, 7, .58, .44, PADS); folded_stack(mb, R, w*.20, -d/2, h+.005, 4, .52, .42, PADS[::-1]); crock(mb, R, w*.42, -d*.35, h+.005, 1.1, '#4E6E66'); return mb
# ---------- casa del te'
def panorama(mb, R, w, h, seed=3):
    """La valle oltre la grande apertura, a piani distanti: cielo, nevi, cime azzurre, pini, terrazze di riso, fiume. La profondita' si muove con chi cammina."""
    WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True; S = random.Random(seed)
    def strip(y, lo, hi, c0, c1, n=48, W=None):
        W = W or w*(1+y*.62); xs = [-W/2+W*i/n for i in range(n+1)]; z0, z1 = [lo(x/W) for x in xs], [hi(x/W) for x in xs]
        cc = lambda c, i: hx(c) if isinstance(c, str) else c(i/n-.5)
        mb.add([(x, y, z) for x, z in zip(xs, z0)]+[(x, y, z) for x, z in zip(xs, z1)], [(i, i+1, n+2+i, n+1+i) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+2), [cc(c0, i) for i in range(n+1)]+[cc(c1, i) for i in range(n+1)], smooth=False)
    with glow(mb, '#FFFFFF'):
        mb.t = None; Hh = h*1.55; ridge = lambda pts, j=.0, f=17.: (lambda u: (lambda k: lerp(pts[k][1], pts[k+1][1], (u-pts[k][0])/(pts[k+1][0]-pts[k][0])))(max(i for i in range(len(pts)-1) if pts[i][0] <= u+1e-6))*h+j*h*n3((u*f, seed, 0), 1.))
        strip(3.4, lambda u: -.6*h, lambda u: .55*h, '#EAF0E6', '#BFDCEB'); strip(3.4, lambda u: .55*h, lambda u: Hh, '#BFDCEB', '#5EA2D8')
        for x, z, s_ in ((-.30, .92, 1.), (.22, 1.06, 1.3), (.02, .74, .8), (.40, .70, .9)):                       # nubi a sbuffi
            for _ in range(9): a, q = S.uniform(-.5, .5), S.uniform(.10, .24)*h*s_; cx, cz = x*w*3+a*h*.8*s_, z*h+S.uniform(-.04, .05)*h; mb.add([(cx, 3.32, cz)]+[(cx+q*1.5*math.cos(t), 3.33, cz+q*.7*math.sin(t)) for t in (6.2832*i/14 for i in range(14))], [(0, 1+i, 1+(i+1) % 14) for i in range(14)], [uv(PLASTER, .4, .4)]*15, [hx('#FFFDF4')]+[hx('#F2F4EE') if i < 8 else hx('#D2DEE6') for i in range(14)], smooth=False)
        A = ridge(((-.5, .42), (-.36, .66), (-.27, .56), (-.12, .92), (-.04, .80), (.06, 1.02), (.16, .74), (.26, .84), (.38, .56), (.5, .64)), .035, 26); strip(2.9, lambda u: -.4*h, lambda u: A(u)-.20*h*(.6+.8*abs(n3((u*22, 4, 0), 1.))), '#A6C2D2', '#6E96B8', 90); strip(2.9, lambda u: A(u)-.20*h*(.6+.8*abs(n3((u*22, 4, 0), 1.))), A, lambda u: hx('#C6D8E4') if math.sin(u*70) > 0 else hx('#9FBCD2'), '#FFFFFF', 90)
        A2 = ridge(((-.5, .62), (-.38, .50), (-.24, .60), (-.10, .40), (.04, .30), (.18, .42), (.32, .62), (.5, .74)), .05, 20); strip(2.3, lambda u: -.4*h, A2, '#A9C4B8', '#5E8AA0', 80)
        A3 = ridge(((-.5, .50), (-.34, .44), (-.18, .28), (-.02, .13), (.10, .12), (.26, .32), (.40, .46), (.5, .52)), .04, 15); strip(1.7, lambda u: -.4*h, A3, '#9DB86E', '#4E8060', 80)
        W3 = w*(1+1.7*.62)
        for _ in range(74):                                                                              # pini sul crinale
            u = S.uniform(-.5, .5); 
            if abs(u-.03) < .09: continue
            x, z, q = u*W3, A3(u)-S.uniform(0, .12)*h, S.uniform(.07, .15)*h; c = hx(S.choice(('#2E6248', '#3C7450', '#26543E')))
            for j in range(3): zz = z+q*.30*j; ww = q*(.24-.055*j); mb.add([(x-ww, 1.66, zz), (x+ww, 1.66, zz), (x, 1.66, zz+q*.48)], [(0, 1, 2)], [uv(PLASTER, .4, .4)]*3, [tuple(.8*v for v in c)]*2+[c], smooth=False)
        rv = lambda v: .03+.055*math.sin(v*5)                                                               # fiume di giada in fondo alla valle
        W4 = w*(1+1.5*.62); n = 14; mb.add([(W4*(rv(i/n)+sg*lerp(.085, .012, i/n)), 1.5, h*lerp(-.18, .13, i/n)) for i in range(n+1) for sg in (-1, 1)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)], [uv(PLASTER, .4, .4)]*(2*n+2), [hx('#D6F0E2') if i % 3 == 0 else hx('#58B49E') for i in range(n+1) for sg in (-1, 1)], smooth=False)
        for sd in (-1, 1):                                                                               # terrazze sui due versanti
            for k in range(9):
                y = 1.36-.12*k; Wk = w*(1+y*.62); top = lambda u, k=k: h*(.40-.062*k+(abs(u)-.30)*(.52+.03*k)+.012*math.sin(u*38+k*1.7)); a, b_ = (.10+.012*k, .54)
                nn = 26; us = [sd*lerp(a, b_, i/nn) for i in range(nn+1)]; us = us if sd > 0 else us[::-1]; lo = [top(u)-.056*h for u in us]; hi = [top(u) for u in us]
                g0, g1 = ('#5E8A34', '#A8CC58') if (k+(sd > 0)) % 3 else ('#6E9A4A', '#CFE8D8'); mb.add([(u*Wk, y, z-.12*h) for u, z in zip(us, lo)]+[(u*Wk, y, z) for u, z in zip(us, lo)]+[(u*Wk, y, z) for u, z in zip(us, hi)], [(i+q, i+1+q, nn+2+i+q, nn+1+i+q) for q in (0, nn+1) for i in range(nn)], [uv(PLASTER, .4, .4)]*(3*nn+3), [hx('#4E6E34')]*(nn+1)+[hx(g0)]*(nn+1)+[hx(g1)]*(nn+1), smooth=False)
    mb.sky = o
def slate_canopy(mb, R, w, z, d=.72, drop=.34, col=SLATEV):
    """Tettoia d'ardesia sopra gli scaffali del banco: lastre sfalsate su travetti."""
    a = math.atan2(drop, d); L = math.hypot(d, drop); rows = 5
    [seg(mb, R, (x, -.02, z-.05), (x, -d-.02, z-drop-.05), (.07, .08), '#6E4628') for x in (-w/2+.05+(w-.10)*i/max(2, round(w/.8)) for i in range(max(2, round(w/.8))+1))]; box(mb, R, (0, -d+.02, z-drop-.045), (w+.08, .09, .09), '#6E4628', 0, bev=.014)
    for j in range(rows):
        t = (j+.5)/rows; x = -w/2-.06-(j % 2)*.09
        while x < w/2+.02: ww = R.uniform(.17, .27); ww = min(ww, w/2+.08-x); box(mb, R, (x+ww/2, -d*(1-t)-.02, z-drop*(1-t)+.008+R.uniform(-.004, .006)), (max(.05, ww-.008), L/rows*1.38, .026), R.choice((col, '#6E7A8C', '#4E5A6E', '#77808C', '#566478')), 1, Matrix.Rotation(R.gauss(0, .012), 4, 'Z') @ Matrix.Rotation(a+.05, 4, 'X'), .007); x += ww
def tea_glass(mb, R, x, y, z, col='#C9843A'): turn(mb, [(0, 0, .6), (.026, 0, .8), (.033, .05, 1), (.031, .052, .8), (.026, .040, .6), (0, .040, .9)], col, (x, y, z), n=14)
def copper_urn(mb, R, x, y, z, s=1., a=0):
    """Bollitore di rame lucidato: riflessi dipinti, becco lungo, manico di canna."""
    with put(mb, x, y, z, a, s=s):
        turn(mb, [(0, 0, .5), (.115, 0, .6), (.120, .015, 1), (.145, .06, .80), (.165, .13, 1.05), (.150, .20, 1.15), (.100, .255, 1), (.070, .275, .85), (.074, .285, 1.1), (.035, .310, 1.05), (.012, .316, .8), (.022, .338, 1.1), (0, .346, 1)], COPPER, n=30, sm=2); turn(mb, [(.166, .120, .8), (.171, .130, 1.3), (.166, .140, .9)], BRASS, n=30)
        tube(mb, [(.13, 0, .08), (.20, 0, .12), (.225, 0, .20), (.275, 0, .265)], .030, .013, COPPER, 10, PLASTER); tube(mb, [(-.10, 0, .24), (-.135, 0, .38), (0, 0, .455), (.135, 0, .38), (.10, 0, .24)], .012, col='#A8804E', n=8, reg=PLASTER); [lash(mb, (.02*i, 0, .452), .014, (1, 0, 0), 2, .005, '#7E5A34') for i in (-2, 0, 2)]
def p_tea_counter(R, L=3.6, d=.74, h=.98):
    """Banco della casa da te': pannelli incorniciati, piano spesso, bollitori di rame, vassoi di bicchieri."""
    mb = MB(); c = '#7E4E2C'; n = max(3, round(L/.72)); box(mb, R, (0, 0, h/2-.02), (L-.06, d-.10, h-.10), '#6E4226', 0, bev=.01); box(mb, R, (0, 0, .055), (L+.02, d-.02, .11), '#5E3820', 0, bev=.016); box(mb, R, (0, 0, h-.035), (L+.14, d+.12, .07), '#94623A', 0, bev=.020); box(mb, R, (0, -.01, h-.095), (L+.05, d+.03, .05), '#6E4226', 0, bev=.014)
    for sy in (-1, 1):
        for i in range(n+1): box(mb, R, (-L/2+.05+(L-.10)*i/n, sy*(d/2-.045), h/2-.03), (.085, .05, h-.20), c, 2, bev=.012)
        for i in range(n):
            x = -L/2+.05+(L-.10)*(i+.5)/n; ww = (L-.10)/n-.13; box(mb, R, (x, sy*(d/2-.055), h/2-.03), (ww, .03, h-.36), '#96643C', 2, bev=.010); [box(mb, R, (x, sy*(d/2-.035), h/2-.03+s_*(h/2-.17)), (ww+.06, .03, .05), c, 0, bev=.008) for s_ in (-1, 1)]; soft(mb, (x, sy*(d/2-.030), h/2-.045), (.05, .014, .05), '#C9A24E', 2, 0, 10, 7)
    for sx in (-1, 1): [box(mb, R, (sx*(L/2-.02), y, h/2-.03), (.04, d/2-.10, h-.30), '#96643C', 2, bev=.010) for y in (-d/4+.02, d/4-.02)]
    z = h; copper_urn(mb, R, -L*.36, .08, z, 1.25, 160); copper_urn(mb, R, L*.33, .10, z, 1.45, 200)
    for x, y, k in ((-.10*L, -.10, 8), (.13*L, -.08, 10)): box(mb, R, (x, y, z+.012), (.52, .30, .022), '#5E3A22', 0, bev=.006); [box(mb, R, (x, y+s_*.145, z+.030), (.52, .012, .036), '#6E4628', 0, bev=.004) for s_ in (-1, 1)]; [tea_glass(mb, R, x-.20+.10*(i % 5), y-.055+.11*(i//5), z+.024, R.choice(('#C9843A', '#A8B45A', '#D9A24A'))) for i in range(k)]
    crock(mb, R, -.22*L, .16, z, 1.1, '#4E6E66'); crock(mb, R, .44*L, -.14, z, .9, '#8E4A34'); return mb
def p_tea_wall(R, L=3.3, H=2.1):
    """Parete di vasetti, tazze, mestoli e latte dietro il banco, sotto la tettoia d'ardesia."""
    mb = MB(); c = '#6E4628'; d = .30; n = 4; g = .42; z0 = .92
    box(mb, R, (0, -.20, z0/2), (L, .40, z0), '#7A4E2C', 0, bev=.014); box(mb, R, (0, -.21, z0+.02), (L+.06, .46, .05), '#94623A', 0, bev=.014); k = max(3, round(L/.62))
    for i in range(k): x = -L/2+L*(i+.5)/k; box(mb, R, (x, -.405, z0/2+.02), (L/k-.05, .025, z0-.16), '#8A5A34', 2, bev=.010); soft(mb, (x+L/k*.28, -.425, z0*.62), (.030, .030, .030), BRASS, 2, 0, 8, 6)
    [box(mb, R, (-L/2+L*i/3, -d/2, z0+(H-z0)/2+.03), (.05, d, H-z0), c, 2, bev=.010) for i in range(4)]
    for r_ in range(3):
        z = z0+.045+(H-z0-.05)*r_/3+(.0 if r_ else 0); box(mb, R, (0, -d/2, z-.02), (L, d, .036), c, 0, bev=.009) if r_ else None
        for q in range(3):
            x0 = -L/2+L*q/3+.06; W_ = L/3-.12; t = (r_*3+q) % 4
            if t == 0: [crock(mb, R, x0+W_*(i+.5)/6, -d*.5+R.uniform(-.02, .02), z, R.uniform(.80, 1.0), R.choice(('#A8402E', '#C98A3E', '#4E6E66', '#7E4E34', '#D9C4A0'))) for i in range(6)]
            elif t == 1: [clay_mug(mb, R, x0+W_*(i+.5)/7, -d*.70+.13*j, z, R.choice(('#EDE4D0', '#C9D8D2', '#E0CFA8')), R.uniform(0, 360), .95) for i in range(7) for j in range(2)]
            elif t == 2: [(box(mb, R, (x0+W_*(i+.5)/5, -d*.5, z+.085), (.125, .13, .17), cc, 2, bev=.010), box(mb, R, (x0+W_*(i+.5)/5, -d*.5-.068, z+.085), (.080, .006, .075), '#EADBB4', 0, bev=.002), box(mb, R, (x0+W_*(i+.5)/5, -d*.5, z+.178), (.115, .12, .02), tuple_hex(cc, .8), 0, bev=.006)) for i, cc in enumerate(R.sample(('#A8402E', '#3A6E52', '#C9A24E', '#4E5E7E', '#7E4A2E', '#B8703A'), 5))]
            else: [(rod(mb, (x0+W_*(i+.5)/6, -.05, z+.30), (x0+W_*(i+.5)/6, -.055, z+.12), .007, '#A8804E', reg=W_PAINT[1]), soft(mb, (x0+W_*(i+.5)/6, -.06, z+.055), (.060, .030, .070), '#A8804E', 2, 0, 10, 7)) for i in range(6)]; [turn(mb, [(0, 0, .6), (.05, 0, .8), (.085, .045, 1), (.080, .047, .8), (.045, .010, .5), (0, .010, .5)], '#D9D2C0', (x0+W_*(i+.5)/3, -d*.62, z+.016*j), n=18) for i in range(3) for j in range(4)]
    slate_canopy(mb, R, L+.20, H+.42, .80, .34); return mb
def p_square_stove(R, pipe=3.0, bend=.0):
    """Stufetta di ghisa della tavola: sportello con la brace a vista, bollitore sopra, tubo che sale."""
    mb = MB(); w, d, h = .62, .54, .74; c = '#34302F'; [box(mb, R, (sx*(w/2-.06), sy*(d/2-.06), .06), (.07, .07, .13), c, 2, bev=.012) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, 0, .12+(h-.12)/2), (w-.04, d-.04, h-.14), c, 2, bev=.018); [box(mb, R, (0, 0, z), (w+.03, d+.03, .045), '#4A4644', 0, bev=.012) for z in (.14, h-.01)]
    with put(mb, 0, -d/2+.012, .40):
        box(mb, R, (0, -.018, 0), (.40, .03, .36), '#4A4442', 2, bev=.010)
        with glow(mb, '#FFFFFF'): mb.t = None; P = [(-.13, -.036, -.10), (.13, -.036, -.10), (.13, -.036, .10), (-.13, -.036, .10), (0, -.036, -.03)]; mb.add(P, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .4, .4)]*5, [hx('#C8480F')]*2+[hx('#7A2408')]*2+[hx('#F09030')], smooth=False)
        [box(mb, R, (x, -.042, 0), (.014, .012, .22), '#3A3838', 2, bev=.003) for x in (-.09, -.045, 0, .045, .09)]; [box(mb, R, (0, -.044, z), (.28, .014, .020), '#4A4442', 0, bev=.004) for z in (-.11, .11)]; rod(mb, (.17, -.03, -.03), (.17, -.075, -.03), .009, BRASS); [soft(mb, (-.185, -.040, z-.015), (.03, .025, .05), '#544E4C', 2, 0, 7, 5) for z in (-.10, .10)]
    with put(mb, 0, -d/2-.05, .47): flame(mb, R, .001, .001, 0)
    P = [(.10, .12, h), (.10, .12, pipe)]; turn(mb, [(.088, 0, .7), (.088, pipe-h, 1)], '#4A423E', (.10, .12, h), n=18); [turn(mb, [(.092, -.016, .7), (.102, 0, 1.15), (.092, .016, .8)], '#5E524A', (.10, .12, z), n=18) for z in (h+.03, 1.35, 2.05, 2.7) if z < pipe]; iron_kettle(mb, R, -.12, -.06, h+.012, 1.05, a=150); return mb
def p_woven_stool(R, s=.36, h=.44, col='#7A4E2E'):
    """Sgabello quadro della tavola: telaio tondo, seduta di paglia intrecciata a quarti."""
    mb = MB(); a = s/2-.03; [rod(mb, (sx*(a+.025), sy*(a+.025), 0), (sx*a, sy*a, h-.01), .022, col, .020, reg=W_PAINT[1]) for sx in (-1, 1) for sy in (-1, 1)]; [rod(mb, (sx*(a+.015), -a, z), (sx*(a+.015), a, z), .012, col, reg=W_PAINT[1]) for sx in (-1, 1) for z in (.15,)]; [rod(mb, (-a, sy*(a+.015), .20), (a, sy*(a+.015), .20), .012, col, reg=W_PAINT[1]) for sy in (-1, 1)]
    for q in range(4):
        with put(mb, 0, 0, 0, 90*q):
            for i in range(9): r = s/2*(i+.6)/9; tube(mb, [(-r, -r, h-.004*(i % 2)), (0, -r-.004, h+.006), (r, -r, h-.004*(i % 2))], .0125, col=R.choice(('#D2AE6A', '#C49C56', '#DEC080')), n=6, reg=PLASTER, k=1)
    return mb
_ws = p_woven_stool; p_woven_stool = _movable('stool', _ws) if '_movable' in globals() else _ws
def tea_things(m, R, h, k):
    """Quel che resta sul tavolo: teiera, tazze, ramo fiorito, dolcetti."""
    jug(m, R, -.12, .10, h, R.choice(('#4E6E66', '#7E4E34', '#5E6A7C')), .20, 40*k); [cup(m, x, y, h, c) for x, y, c in ((.20, .16, '#EDE4D0'), (-.24, -.14, '#C9D8D2'), (.18, -.22, '#E0CFA8'))[:2+k % 2]]; turn(m, [(0, 0, .6), (.035, 0, .8), (.055, .05, 1), (.030, .11, .9), (.022, .14, 1), (.028, .155, 1.1), (.018, .15, .5), (0, .14, .3)], '#D9D2C0', (.04, .02, h), n=20, sm=1)
    for i in range(4): a = 1.6*i+k; P = [(.04, .02, h+.13), (.04+.04*math.cos(a), .02+.04*math.sin(a), h+.24), (.04+.10*math.cos(a), .02+.10*math.sin(a), h+.34)]; tube(m, P, .004, .002, '#6E5230', 4, PLASTER, 2); [soft(m, (lerp(P[1][0], P[2][0], t)+R.uniform(-.015, .015), lerp(P[1][1], P[2][1], t)+R.uniform(-.015, .015), lerp(P[1][2], P[2][2], t)), (.026, .026, .022), R.choice(('#E8A0A8', '#F4DCD8', '#D9707E')), 2, .1, 7, 5) for t in (.1, .4, .7, 1.)]
def ev_teahouse(R):
    rm = Room('ev_teahouse'); X, Y, h = 4.45, 3.40, 2.92; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); wd = '#74492A'; F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); dx = 1.55; O = (3.75, 4.3, .92, 1.62)     # apertura: centro lungo la parete, larghezza, davanzale, altezza
    fl_planks(b, R, B, .21, ('#A06C40', '#B07A4A', '#94623A', '#A87448', '#8A5A36'), 'x'); rim(rm, R, B, None, '#8E8A90'); fl_z = .012
    with put(b, 0, 0, fl_z): fl_slabs(b, R, rect_poly(-X, -X+1.75, -Y, -Y+1.55), .40, ('#8E8A90', '#A09A98', '#7E7A84'), .4, .014)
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
            else: vale_plaster(m, R, W, h, wood=wd, n=4, dado=.34, brace=g != 'WallFront')
            if g == 'WallBack': lattice_window(m, R, 2.35, 1.30, 1.0, 1.0)
            if g == 'WallFront': door_in(m, R, X-dx, 1.16, 2.12, VERMV, False, JADEV); [lattice_window(m, R, t, 1.02, 1.05, 1.15, JADEV, (3, 3)) for t in (1.05, 5.55)]
    beams_ceiling(rm, R, -X, X, -Y, Y, h, 7, wd, ('#8A5E3A', '#96683F', '#7E5434'))
    rm.put(p_tea_wall(R, 3.25, 2.06), -X+.05, .85, 90); rm.put(p_tea_counter(R, 3.25), -X+1.95, .85, 90); rm.put(p_square_stove(R, h), -X+.62, -Y+.68, 90); rm.put(p_logs(R, .75, 3), -X+.55, -Y+1.42, 90, solid=.9); m = p_basket(R, .22, .28, 'logs'); rm.put(m, -X+1.35, -Y+.38)
    rm.put(p_rug(R, 3.7, 2.7, ('#7E3A34', '#D9BE8A', '#4E6480', '#C98A5A', '#93463A')), 1.35, -.35, 0, .003, solid=False)
    for k, (tx, ty, a) in enumerate(((.05, .95, 20), (2.95, 1.05, -12), (3.05, -1.55, 34), (-.95, -1.75, 5))):
        m = p_round_table(R, .52, .74, '#7E5030'); tea_things(m, R, .74, k); rm.put(m, tx, ty, a, solid=.78)
        for i in range(4 if k != 1 else 3): t = math.radians(a+45+90*i); rm.put(p_woven_stool(R), tx+.78*math.cos(t), ty+.78*math.sin(t), a+45+90*i+R.uniform(-8, 8))
    on_wall(rm, F, 'WallBack', p_stairs(R, 2.7, h, .95, '#7E4E2C'), 6.05, out=.12); rm.col.pop(); rm.info['stair'] = [[-X+6.05+1.37, Y-.60, 0], [-X+6.05-1.33, Y-.60, h], .9]
    for t, z in ((1.35, 0),): m = MB(); plant(m, R, 0, 0, 0, 1.5, '#D9533F', 1.8); on_wall(rm, F, 'WallRight', m, 5.62+.42, out=.34, solid=.7)
    for t in (1.75, 5.75): m = MB(); [trailing(m, R, dx_, .02, .0, .85, 2) for dx_ in (-.30, 0, .30)]; on_wall(rm, F, 'WallRight', m, t, .98, .30, False)
    m = MB(); box(m, R, (0, 0, 0), (1.75, .045, .045), wd, 0, bev=.01)
    for x, c in ((-.42, VERMV), (.42, JADEV)):
        with put(m, x, -.03, -.01): drape(m, .66, 1.05, c, 0, 0, 2, .025, x*7)
        [soft(m, (x-.26+.052*i, -.085, -.93), (.034, .012, .034), '#D9B45A', 2, 0, 7, 5) for i in range(11)]
    on_wall(rm, F, 'WallRight', m, 2.35, h-.40, .20, False)
    on_wall(rm, F, 'WallBack', p_drying_rail(R, 1.5, ('herb', 'kaki', 'herb', 'pepper')), .90, 2.46, .06, False); rm.put(p_barrel(R, .30, .74), -X+1.0, Y-.40); on_wall(rm, F, 'WallBack', p_bench(R, 1.35, .36, .44, '#7E5030'), 2.40, out=.12); m = MB(); [pad(m, R, x, -.0, 0, .46, .36, c, 0) for x, c in ((-.40, '#B8402C'), (.10, '#3E7A4E'))]; on_wall(rm, F, 'WallBack', m, 2.42, .45, .30, False)
    on_wall(rm, F, 'WallFront', p_charm(R, .95), X-dx+.98, 2.15, .06, False); on_wall(rm, F, 'WallFront', p_pegs(R, .8, ((-.2, .32, .9, '#4E5E7E'), (.18, .3, .8, '#8A6A48'))), X-dx-.95, 1.80, .06, False)
    ridge_lights(rm, R, ((-1.55, .20, h-.12, .32), (1.45, 1.0, h-.12, .42), (2.9, -1.5, h-.12, .30), (-.9, -1.75, h-.12, .30)), .9); rm.light('omni', (-X+1.55, -Y+.80, .80), '#FF8A3A', 1.0, 3.6, True)
    rm.exits += [dict(to='outside', at=[dx, 0, Y-.14]), dict(to='ev_teahouse_up', at=[-X+6.05-1.33, h, -(Y-.60)])]; rm.info.update(size=[2*X, 2*Y, h], spawn=[dx, .05, Y-.62], cam='corner', sky=1.9); rm.ampia = True; return rm
ROOMS.update(ev_slope_house=ev_slope_house, ev_teahouse=ev_teahouse)
THEME_OF.update(ev_slope_house='bed', ev_teahouse='inn')
