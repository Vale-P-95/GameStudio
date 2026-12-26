# Interni del borgo di Eight Vales, seconda parte: forno, bottega, mulino, case, bottega del te' e piani di sopra.
RED_CLAY, BLUEV, OCHREV, LILAC = '#B9705A', '#7FA4BE', '#DDB978', '#B094BE'
def vale_room(rm, R, X, Y, h, doors, wins=(), wood='#7A5030', cols=None, foot='#9A948E', dado=.42, floor='slab', fcol=None, top='beams', zr=None, n=3, frame=None, ext='#8E8A90', planks=('#8E6440', '#7E5636', '#9A704A', '#86603E'), hole=None):
    """Guscio di una stanza della valle. doors: (parete, t, tinta, cornice, uscita); wins: (parete, t, z, w, h, cornice). top: 'beams' o l'asse del colmo ('x'/'y')."""
    b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); F = wall_frames(-X, X, -Y, Y); room_box(rm, -X, X, -Y, Y, h); cols = cols or {}
    fields = [B] if hole is None else [rect_poly(-X, hole[0], -Y, Y), rect_poly(hole[1], X, -Y, Y), rect_poly(hole[0], hole[1], -Y, hole[2]), rect_poly(hole[0], hole[1], hole[3], Y)]
    for f in fields:
        if max(p[0] for p in f)-min(p[0] for p in f) < .08 or max(p[1] for p in f)-min(p[1] for p in f) < .08: continue
        if floor == 'slab': fl_slabs(b, R, f, .50, fcol or ('#A39C96', '#928C94', '#B2A89C', '#8A8690', '#A69A90'), .45, .016)
        else: fl_planks(b, R, f, .21, fcol or ('#A06C40', '#B07A4A', '#94623A', '#A87448', '#8A5A36'), floor)
        under(b, f, '#4E4640', -.04)
    rim(rm, R, B, None, ext, hole=hole)
    for g, (x, y, rz, W) in F.items():
        m = rm.g[g]
        with put(m, x, y, 0, rz):
            vale_plaster(m, R, W, h, cols.get(g, cols.get('*', CREAMV)), wood, n if W > 5.6 else max(2, n-1), foot, dado, brace=g != 'WallFront')
            for d in doors:
                if d[0] == g: door_in(m, R, d[1], 1.12, 2.10, d[2], False, d[3])
            for w in wins:
                if w[0] != g: continue
                k = n if W > 5.6 else max(2, n-1); t = (min(k-1, max(0, round(w[1]/(W/k)-.5)))+.5)*W/k        # la finestra sta in mezzo a due montanti
                if w[3] < W/k-.10 and all(abs(t-d[1]) > .75+w[3]/2 for d in doors if d[0] == g): w = (w[0], t, *w[2:])
                lattice_window(m, R, w[1], w[2], w[3], w[4], w[5] if len(w) > 5 else frame or '#7A4E2C', (3, 3) if w[4] > 1.05 else (3, 2))
    if top == 'beams': beams_ceiling(rm, R, -X, X, -Y, Y, h, max(5, round(2*X/1.25)), wood, planks[:3])
    else:
        thatch_in(rm, R, X, Y, h, zr, top, wood=wood, planks=planks, smoke=.15); m = rm.g['Ceiling']; k = 3 if (X if top == 'x' else Y) < 3.4 else 4
        for i in range(k):
            q = (-1+2*(i+.5)/k)*(X if top == 'x' else Y)
            with put(m, 0, 0, 0, 90 if top == 'x' else 0): S = Y if top == 'x' else X; box(m, R, (0, -q if top == 'x' else q, h+.05), (2*S, .19, .21), wood, 0, bev=.03); yy = -q if top == 'x' else q; box(m, R, (0, yy, (h+zr)/2), (.15, .15, zr-h-.1), wood, 2, bev=.02); [seg(m, R, (sg*S*.32, yy, h+.12), (sg*.08, yy, lerp(h, zr, .62)), (.10, .10), wood) for sg in (-1, 1)]
        if top == 'y':
            for g, y, sg in (('WallBack', Y, 1), ('WallFront', -Y, -1)): gable_x(rm.g[g], R, X, y, h, zr, sg, cols.get(g, cols.get('*', CREAMV)), wood)
        else:
            for g, a, sg in (('WallLeft', 90, 1), ('WallRight', -90, 1)):
                with put(rm.g[g], 0, 0, 0, a): gable_x(rm.g[g], R, Y, X, h, zr, sg, cols.get(g, cols.get('*', CREAMV)), wood)
    for g, t, _, _, to in doors:
        x, y = {'WallFront': (X-t, -Y+.14), 'WallBack': (-X+t, Y-.14), 'WallLeft': (-X+.14, -Y+t), 'WallRight': (X-.14, Y-t)}[g]; rm.exits.append(dict(to=to, at=[x, 0, -y]))
    d = doors[0] if doors else None; rm.info.update(size=[2*X, 2*Y, zr or h], cam='corner', sky=2.2 if top != 'beams' else 2.0)
    if d: x, y = {'WallFront': (X-d[1], -Y+.62), 'WallBack': (-X+d[1], Y-.62), 'WallLeft': (-X+.62, -Y+d[1]), 'WallRight': (X-.62, Y-d[1])}[d[0]]; rm.info['spawn'] = [x, .05, -y]
    rm.ampia = True; rm.hole = hole; return F
# ---------- mobili della valle
def steamer(mb, R, x, y, z, r=.17, k=3, lid=True, buns=False):
    """Pila di cestelli di bambu' per la cottura al vapore."""
    for i in range(k):
        zz = z+.085*i; c = R.choice(('#D2AA66', '#C79C56', '#DDB878')); turn(mb, [(r*.96, 0, .6), (r, .004, .9), (r, .078, 1), (r*.95, .080, .9), (r*.93, .02, .5), (0, .018, .5)], c, (x, y, zz), n=22); [ring_rod(mb, (x, y, zz+q), r+.003, .006, '#A87E40', 22, 'z') for q in (.014, .066)]
    zz = z+.085*k
    if lid: turn(mb, [(r*1.02, -.004, .8), (r*1.01, .020, 1), (r*.60, .052, 1), (0, .064, 1)], '#CDA25C', (x, y, zz), n=22, sm=1); [ring_rod(mb, (x, y, zz+.020+.030*(1-q)), r*q, .004, '#A87E40', 20, 'z') for q in (.95, .7, .42)]; tube(mb, [(x-.04, y, zz+.058), (x, y, zz+.095), (x+.04, y, zz+.058)], .008, col='#A87E40', n=6, reg=PLASTER, k=2)
    elif buns: [bun(mb, R, x+r*.55*math.cos(a)*(i > 0), y+r*.55*math.sin(a)*(i > 0), zz-.045) for i, a in enumerate((0, .2, 1.46, 2.71, 3.97, 5.23))]
def bun(mb, R, x, y, z, s=1., col='#F2E6CC'):
    """Panino al vapore con le pieghe raccolte in cima."""
    soft(mb, (x, y, z), (.095*s, .095*s, .062*s), col, 2.3, .03, 14, 8); [tube(mb, [(x+.036*s*math.cos(a), y+.036*s*math.sin(a), z+.048*s), (x+.012*s*math.cos(a+.5), y+.012*s*math.sin(a+.5), z+.064*s)], .006*s, .003, tuple_hex(col, .93), 5, PLASTER, 1) for a in (.785*q for q in range(8))]; soft(mb, (x, y, z+.057*s), (.012*s, .012*s, .010*s), '#C9543A', 2, 0, 6, 4)
def wok(mb, R, x, y, z, r=.27, fill=None, lid=False):
    turn(mb, [(0, -.12, .5), (r*.55, -.09, .7), (r*.95, .01, .9), (r*1.04, .03, 1.1), (r*1.0, .036, 1), (r*.90, .012, .6), (r*.5, -.07, .45), (0, -.095, .4)], '#4A4644', (x, y, z), n=26, sm=1); [tube(mb, [(x+sx*r*1.0, y-.06, z+.03), (x+sx*(r+.075), y-.05, z+.055), (x+sx*(r+.075), y+.05, z+.055), (x+sx*r*1.0, y+.06, z+.03)], .011, col='#5E5854', n=7, reg=PLASTER) for sx in (-1, 1)]
    if fill: soft(mb, (x, y, z-.035), (r*1.62, r*1.62, .07), fill, 2.2, .05, 22, 7); [soft(mb, (x+r*.7*q*math.cos(a), y+r*.7*q*math.sin(a), z+.022), (.045, .035, .022), R.choice(('#C9543A', '#7E9A46', '#E2B24A', '#F0E2C0')), 2, .15, 8, 5) for q, a in ((R.random()**.5, R.uniform(0, 6.28)) for _ in range(22))]
    if lid: turn(mb, [(r*1.0, .03, .7), (r*1.0, .045, 1), (r*.62, .12, 1), (0, .15, 1)], '#8A5A34', (x, y, z), n=24, sm=1); box(mb, R, (x, y, z+.17), (.16, .04, .045), '#6E4628', 0, bev=.010)
def p_vale_range(R, w=2.3, d=.86, h=.80, col=RED_CLAY, hoods=True, tall=2.7, steam=True):
    """Cucina di terra a due bocche: spalla d'argilla rossa, piano piastrellato, wok e cestelli, brace viva nelle bocche, cappa."""
    mb = MB(); n = 2
    with tint(mb, tuple_hex(col, .62)): [quad(mb, q, PLASTER, .6) for q in ([(-w/2+.02, -d+.03, .5), (w/2-.02, -d+.03, .5), (w/2-.02, -d+.03, h), (-w/2+.02, -d+.03, h)],)]
    with tint(mb, col):
        for x, yy, rz, L in ((-w/2, -d, 0, w), (w/2, -d, 90, d), (-w/2, 0, -90, d)):
            with put(mb, x, yy, 0, rz): m_ = max(2, round(L/.22)); [box(mb, R, (L*(i+.5)/m_+(.055 if j % 2 else 0)*(0 < i < m_-1), .06+R.uniform(-.008, .008), .085*j+.050), (L/m_+(.04 if j % 2 and i in (0, m_-1) else -.008), .15, .077), R.choice((col, tuple_hex(col, .86), tuple_hex(col, 1.12), tuple_hex(col, .97))), 0, Matrix.Rotation(R.gauss(0, .012), 4, 'Y'), .016) for j in range(int(h/.085)) for i in range(m_) if not (rz == 0 and .10 < .085*j < .47 and any(abs(L*(i+.5)/m_-w*(q+.5)/n) < .19 for q in range(n)))]
    box(mb, R, (0, -d/2+.03, h/2), (w-.16, d-.16, h-.04), tuple_hex(col, .55), 2, bev=.01)
    k = round(w/.19); r_ = 4; [tile(mb, R, rect_poly(lerp(-w/2-.04, w/2+.04, i/k), lerp(-w/2-.04, w/2+.04, (i+1)/k), lerp(-d-.05, .0, j/r_), lerp(-d-.05, .0, (j+1)/r_)), R.choice(('#4E7E72', '#5E8E80', '#D9C9A2', '#3E6E66', '#8AA898')), S_PAINT, h+.04, bev=.008, h=.045, gap=.006) for i in range(k) for j in range(r_)]
    for q in range(n):
        x = -w/2+w*(q+.5)/n
        with put(mb, x, -d+.045, .30): 
            with tint(mb, '#4A3430'): quad(mb, [(-.24, .035, -.20), (.24, .035, -.20), (.24, .035, .22), (-.24, .035, .22)], PLASTER, .6)
        [soft(mb, (x+.235*math.cos(a), -d-.02, .27+.23*math.sin(a)), (.12, .13, .12), R.choice(('#8E8A94', '#A49CA0')), 3.4, .1, 10, 7) for a in (0, .52, 1.05, 1.57, 2.09, 2.62, 3.14)]
        with put(mb, x, -d-.005, .135): embers(mb, R, .36, .12, 14, .055, .7)
        with put(mb, x, -d-.01, .17): flame(mb, R, .16, .10, 3)
        [log(mb, R, (x+dx, -d-.26, .05), (x+dx*.4, -d+.02, .16), .030, .025, wob=.1, seg=1) for dx in (-.09, .07)]
        if q == 0: wok(mb, R, x, -d*.48, h+.09, .28, '#C98A44'); tube(mb, [(x+.10, -d*.48, h+.09), (x+.34, -d*.36, h+.30)], .012, col='#A8804E', n=7, reg=PLASTER)
        elif steam: wok(mb, R, x, -d*.48, h+.09, .27, '#C9D8D2'); steamer(mb, R, x, -d*.48, h+.10, .20, 4)
        else: wok(mb, R, x, -d*.48, h+.09, .27, lid=True)
    crock(mb, R, 0, -.16, h+.06, 1.2, '#D9C4A0'); crock(mb, R, 0, -.42, h+.06, .8, '#4E6E66')
    if hoods:
        z0 = 1.86; V = [(-w/2-.02, -d+.02, z0), (w/2+.02, -d+.02, z0), (w/2+.02, 0, z0), (-w/2-.02, 0, z0), (-.26, -.40, tall), (.26, -.40, tall), (.26, 0, tall), (-.26, 0, tall)]
        with tint(mb, CREAMV): mb.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], [uv(PLASTER, .1+.8*(i % 4)/3, .1+.7*(i > 3)) for i in range(8)], [.62]*4+[1.]*4, smooth=False); 
        with tint(mb, '#7A6458'): mb.add(V, [(4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], [uv(PLASTER, .1+.8*(i % 4)/3, .1+.7*(i > 3)) for i in range(8)], [.35]*4+[.5]*4, smooth=False)
        box(mb, R, (0, -d, z0+.02), (w+.14, .10, .13), '#7A4E2C', 0, bev=.018); [box(mb, R, (sx*(w/2+.03), -d/2, z0+.02), (.10, d, .13), '#7A4E2C', 1, bev=.018) for sx in (-1, 1)]; [(rod(mb, (x, -d-.055, z0+.0), (x, -d-.085, z0-.02), .007, IRONC), rod(mb, (x, -d-.078, z0-.02), (x, -d-.076, z0-.20), .008, '#A8804E', reg=W_PAINT[1]), soft(mb, (x, -d-.076, z0-.30), (.085, .025, .10), '#6E6A66' if i % 2 else '#A8804E', 2.4, 0, 12, 7)) for i, x in enumerate((-w*.36, -w*.24, -w*.12, w*.14, w*.28))]
    return mb
def _parasol(R, drop=.35, r=.62, col='#B8402C', alt='#E9D9B0', tilt=0):
    """Ombrello di carta aperto, appeso: spicchi tesi, stecche di bambu', fiori dipinti."""
    mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop+.02)], .004, col=ROPEC if 'ROPEC' in globals() else '#C9B07A', n=5, reg=PLASTER, k=1); n = 16
    with put(mb, 0, 0, -drop, 0, tilt):
        P = lambda q, a: (r*q*math.cos(a), r*q*math.sin(a), -.26*q**1.35+.012*math.cos(n*a)*q)
        for i in range(n):
            a0, a1 = 6.2832*i/n, 6.2832*(i+1)/n
            for q0, q1, c in ((.04, .30, alt), (.30, .74, col), (.74, .86, alt), (.86, 1., col)):
                with tint(mb, c): mb.add([P(q0, a0), P(q1, a0), P(q1, a1), P(q0, a1), P(q0, a0), P(q1, a0), P(q1, a1), P(q0, a1)], [(0, 1, 2, 3), (7, 6, 5, 4)], [uv(PLASTER, .2+.5*q, .2+.05*(i % 8)) for q in (q0, q1, q1, q0)*2], [.96]*4+[.70]*4, smooth=False)
            tube(mb, [tuple(Vector(P(.04, a0))-Vector((0, 0, .010))), tuple(Vector(P(1.01, a0))-Vector((0, 0, .008)))], .0045, .0035, '#B58A48', 5, PLASTER, 1); tube(mb, [(0, 0, -.30), tuple(Vector(P(.56, a0))-Vector((0, 0, .012)))], .0032, col='#B58A48', n=4, reg=PLASTER, k=1)
            if i % 3 == 0: f = P(.54, (a0+a1)/2); [soft(mb, (f[0]+.034*math.cos(t), f[1]+.034*math.sin(t), f[2]-.001), (.042, .042, .012), '#F2E4C4', 2, 0, 7, 4) for t in (1.257*k for k in range(5))]; soft(mb, (f[0], f[1], f[2]+.002), (.026, .026, .014), '#D9A84A', 2, 0, 7, 4)
        rod(mb, (0, 0, .05), (0, 0, -.72), .012, '#8A5A34', reg=W_PAINT[1]); turn(mb, [(.030, -.33, .7), (.034, -.30, 1), (.026, -.27, .9)], '#6E4628', n=12); turn(mb, [(.05, -.02, .8), (.045, .02, 1), (.016, .05, 1), (0, .06, 1)], '#6E4628', n=12); tube(mb, [(0, 0, -.70), (0, 0, -.76), (.03, 0, -.785), (.055, 0, -.76)], .011, col='#8A5A34', n=7, reg=PLASTER)
    return mb
p_parasol = _hung(_parasol)
def flat_basket(mb, R, x, y, z, r=.26, fill=None, tilt=0):
    """Graticcio tondo di bambu' con foglie di te', fagioli o fette di cachi al sole."""
    with put(mb, x, y, z, R.uniform(0, 360), tilt):
        wick(mb, [(0, .004, .7), (r*.92, .004, .8), (r, .045, 1), (r*.97, .050, 1), (r*.90, .014, .6), (0, .012, .6)], R.choice(('#D2AA66', '#C49A54'))); tube(mb, [(r*math.cos(6.2832*i/24), r*math.sin(6.2832*i/24), .048) for i in range(25)], .008, col='#A07434', n=6, reg=PLASTER, k=1)
        if fill == 'tea': [soft(mb, (q*math.cos(a), q*math.sin(a), .018+.014*(1-q/r)), (.032, .010, .009), R.choice(('#4E6A30', '#6A8A3E', '#3E5628', '#7E9A4A')), 2, .2, 5, 3, dark=.8) for q, a in ((r*.86*R.random()**.5, R.uniform(0, 6.28)) for _ in range(120))]
        elif fill == 'kaki': [turn(mb, [(0, .0, .8), (.036, .002, .9), (.038, .012, 1), (.030, .017, 1), (0, .016, 1.05)], R.choice((KAKI, '#EE9A44')), (q*math.cos(a), q*math.sin(a), .014), n=11) for q, a in [(0, 0)]+[(r*.36, 1.047*i) for i in range(6)]+[(r*.70, .524*i) for i in range(12)]]
        elif fill: [soft(mb, (q*math.cos(a), q*math.sin(a), .016), (.018, .014, .013), R.choice((fill, tuple_hex(fill, 1.2), tuple_hex(fill, .8))), 2, 0, 6, 4) for q, a in ((r*.86*R.random()**.5, R.uniform(0, 6.28)) for _ in range(130))]
def p_tray_rack(R, w=1.5, n=5, d=.60, gap=.34, fills=('tea', 'tea', 'kaki', 'tea', '#C9A24E')):
    """Castello di canne con i graticci a seccare."""
    mb = MB(); H = n*gap+.22; c = '#A9803F'
    for sx in (-1, 0, 1):
        for y in (-.04, -d+.04): pole(mb, R, (sx*w/2, y, 0), (sx*w/2, y, H+.05), .022, c, .04)
    for k in range(n):
        z = .22+gap*k; [pole(mb, R, (-w/2-.08, y, z), (w/2+.08, y, z), .016, c, .04) for y in (-.04, -d/2, -d+.04)]; [lash(mb, (sx*w/2, y, z), .028, (0, 0, 1), 3, .006) for sx in (-1, 0, 1) for y in (-.04, -d+.04)]; [flat_basket(mb, R, x, -d/2, z+.018, min(.31, w/4-.03), fills[(k+i) % len(fills)]) for i, x in enumerate((-w/4, w/4))]
    return mb
def p_silk_mat(R, w=1.9, d=.95, edge=JADEV):
    """Stuoia di paglia con bordo di seta."""
    mb = MB(); n = round(d/.022); mb_quad(mb, [(-w/2, -d/2, .006), (w/2, -d/2, .006), (w/2, d/2, .006), (-w/2, d/2, .006)], '#C9B47A'); [box(mb, R, (0, -d/2+d*(i+.5)/n, .013), (w-.10, d/n*.88, .010), R.choice(('#D9C58A', '#CDB87A', '#C2AD6E', '#E0CE98')), 0, bev=.003) for i in range(n)]
    for sx in (-1, 1): box(mb, R, (sx*(w/2-.035), 0, .014), (.075, d, .014), edge, 1, bev=.004); [soft(mb, (sx*(w/2-.035), -d/2+d*(i+.5)/9, .020), (.028, .028, .006), '#D9B45A', 2, 0, 7, 4) for i in range(9)]
    return mb
def p_paper_screen(R, n=3, w=.62, h=1.62, wood='#5E3A24', paint=True):
    """Paravento di carta a libro: telaio, griglia fine, ramo fiorito dipinto."""
    mb = MB(); x, y, sg = -n*w*.46, 0, 1
    for i in range(n):
        a = 22*sg
        with put(mb, x, y, 0, a):
            [box(mb, R, (q, 0, h/2+.03), (.045, .036, h), wood, 2, bev=.007) for q in (.0225, w-.0225)]; [box(mb, R, (w/2, 0, z), (w, .036, .05), wood, 0, bev=.007) for z in (.07, .46, h)]; box(mb, R, (w/2, 0, .265), (w-.07, .016, .36), '#7A4E30', 0, bev=.004)
            box(mb, R, (w/2, 0, (h+.46)/2), (w-.08, .008, h-.50), '#F2E8D0', 0, bev=.001)
            [box(mb, R, (w*(j+1)/4, 0, (h+.46)/2), (.010, .022, h-.48), wood, 2, bev=.002) for j in range(3)]; [box(mb, R, (w/2, 0, .48+(h-.5)*(j+1)/6), (w-.07, .022, .010), wood, 0, bev=.002) for j in range(5)]
            if paint:
                P = [(w*.05, -.016, .52+.12*i), (w*.4, -.016, .82+.10*i), (w*.7, -.016, 1.02+.12*i), (w*.95, -.016, 1.12+.10*i)]; tube(mb, P, .010, .004, '#5E4434', 5, PLASTER, 4)
                for _ in range(16): t = R.random(); j = min(2, int(t*3)); c = Vector(P[j]).lerp(Vector(P[j+1]), t*3-j)+Vector((R.uniform(-.07, .07), 0, R.uniform(-.05, .09))); [soft(mb, (c.x+.013*math.cos(e), -.018, c.z+.013*math.sin(e)), (.018, .006, .018), R.choice(('#D9707E', '#E8A0A8', '#C9485A')), 2, 0, 6, 4) for e in (.3, 1.56, 2.8, 4.07, 5.33)]
        x += w*math.cos(math.radians(a)); y += w*math.sin(math.radians(a)); sg = -sg
    return mb
def p_silk_rack(R, w=1.7, h=1.85):
    """Rastrelliera di sete: rotoli inclinati e teli che cadono, tutti a fiori o righe."""
    mb = MB(); c = '#6E4026'; [box(mb, R, (sx*w/2, -.24, h/2), (.07, .50, h), c, 2, bev=.012) for sx in (-1, 1)]; P = ('#B8402C', '#3A7A56', '#4E6A8E', '#E2B24A', '#8A4A6E', '#E6D3A8', '#5E8E8A', '#C9698A'); k_ = 0
    for k in range(4):
        z = .12+k*.44; box(mb, R, (0, -.26, z), (w, .50, .04), c, 0, bev=.010)
        if k == 3: continue
        for i in range(6):
            x = -w/2+.12+(w-.24)*(i+.5)/6; q = P[k_ % 8]; k_ += 3
            for j in range(2): tube(mb, [(x, -.03, z+.09+.135*j), (x, -.50, z+.085+.135*j)], .060, col=P[(k_+j) % 8], n=14, reg=PLASTER, k=1); rod(mb, (x, -.505, z+.085+.135*j), (x, -.53, z+.085+.135*j), .016, '#D9B078', reg=W_PAINT[1]); [ring_rod(mb, (x, -.503, z+.085+.135*j), r, .003, tuple_hex(P[(k_+j) % 8], 1.35), 14, 'y') for r in (.028, .045)]
    for x, q, L in ((-.48, '#B8402C', .95), (0, '#E2B24A', .72), (.48, '#4E6A8E', .88)):
        with put(mb, x, -.535, h-.40): drape(mb, .40, L, q, 0, 0, 2, .020, x*9); 
        [soft(mb, (x+dx, -.575, h-.40-L*t), (.032, .010, .032), tuple_hex(q, 1.5), 2, 0, 7, 5) for t in (.2, .45, .7, .9) for dx in (-.11, .02, .13)]
    return mb
def tooth_gear(mb, R, r, w, n, col='#7E5636', spokes=6, pegs='#A8804E', hub=.10):
    """Ruota dentata di legno sul piano XZ, asse lungo Y."""
    k = 24
    for q, rr in ((-1, r), (1, r)): pass
    for i in range(k):
        a = 6.2832*(i+.5)/k
        with put(mb, r*math.cos(a), 0, r*math.sin(a)): box(mb, R, (0, 0, 0), (.17, w, 6.2832*r/k+.02), R.choice((col, tuple_hex(col, .9), tuple_hex(col, 1.1))), 2, Matrix.Rotation(-a, 4, 'Y'), .010)
    for i in range(spokes): a = 3.1416*i/spokes; box(mb, R, (0, .0, 0), (2*r-.1, w*.62, .12), tuple_hex(col, .92), 0, Matrix.Rotation(-a, 4, 'Y'), .012)
    for i in range(n): a = 6.2832*i/n; tube(mb, [(r*math.cos(a)*1.02, 0, r*math.sin(a)*1.02), ((r+.17)*math.cos(a), 0, (r+.17)*math.sin(a))], .030, .024, pegs, 8, PLASTER, 1)
    turn_y(mb, (0, 0, 0), hub*1.7, w*1.35, '#5E3E28'); [ring_rod(mb, (0, s_*w*.62, 0), hub*1.45, .012, IRONC, 18, 'y') for s_ in (-1, 1)]
def p_mill_gear(R, r=1.02):
    """Ruota grande del mulino sull'albero che entra dal muro, coi denti nella lanterna verticale."""
    mb = MB(); z = 1.32
    with put(mb, 0, -.62, z): tooth_gear(mb, R, r, .17, 28)
    log(mb, R, (0, 0, z), (0, -1.18, z), .13, .13, '#6E4A30', wob=0, seg=1, n=10) if False else tube(mb, [(0, .02, z), (0, -1.20, z)], .125, col='#6E4A30', n=12, reg=W_PAINT[1], k=1); [ring_rod(mb, (0, y, z), .135, .014, IRONC, 20, 'y') for y in (-.12, -.36, -.92, -1.12)]
    [box(mb, R, (sx*.17, -1.16, z/2-.06), (.16, .16, z-.12), '#7A5030', 2, bev=.02) for sx in (-1, 1)]; box(mb, R, (0, -1.16, z-.19), (.56, .20, .14), '#6E4628', 0, bev=.02); box(mb, R, (0, -1.16, .06), (.90, .26, .12), '#6E4628', 0, bev=.02); return mb
def p_millstones(R, h=.74):
    """Due macine sul castello: lanterna sotto, tramoggia vuota sopra, farina vecchia attorno."""
    mb = MB(); r = .66; c = '#7A5030'
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, R, (sx*.56, sy*.56, h/2), (.17, .17, h), c, 2, bev=.02)
        box(mb, R, (sx*.56, 0, h-.08), (.16, 1.3, .17), c, 1, bev=.02); box(mb, R, (0, sx*.56, h-.08), (1.3, .16, .17), c, 0, bev=.02)
    turn(mb, [(r, h, .7), (r+.02, h+.02, 1), (r+.02, h+.19, 1), (r, h+.21, .9), (0, h+.21, .8)], '#A29CA4', n=34); turn(mb, [(r-.02, h+.225, .5), (r, h+.24, 1), (r, h+.44, 1), (r-.03, h+.465, 1), (.16, h+.475, .9), (.13, h+.40, .4), (0, h+.38, .3)], '#B0AAA6', n=34); ring_rod(mb, (0, 0, h+.34), r+.006, .014, IRONC, 34, 'z')
    [tube(mb, [(.20*math.cos(a), .20*math.sin(a), h+.478), (.42*math.cos(a+.30), .42*math.sin(a+.30), h+.478), ((r-.05)*math.cos(a+.45), (r-.05)*math.sin(a+.45), h+.472)], .008, col='#8A8488', n=5, reg=PLASTER, k=2) for a in (.785*i for i in range(8))]
    for i in range(9): a = 6.2832*i/9; rod(mb, (.17*math.cos(a), .17*math.sin(a), .22), (.17*math.cos(a), .17*math.sin(a), h-.14), .022, '#A8804E', reg=W_PAINT[1])
    [turn(mb, [(0, z, .7), (.23, z, .9), (.235, z+.03, 1), (.23, z+.06, 1), (0, z+.06, .9)], '#6E4628', n=20) for z in (.18, h-.16)]
    z = h+.56; V = [(-.40, -.40, z+.46), (.40, -.40, z+.46), (.40, .40, z+.46), (-.40, .40, z+.46), (-.09, -.09, z), (.09, -.09, z), (.09, .09, z), (-.09, .09, z)]
    for a in range(4):
        b_ = (a+1) % 4; q = [V[a+4], V[b_+4], V[b_], V[a]]; quad_w = lambda Q, s_: mb.add(Q, [(0, 1, 2, 3)], [uv(W_PAINT[2], .1, .1), uv(W_PAINT[2], .3, .1), uv(W_PAINT[2], .3, .8), uv(W_PAINT[2], .1, .8)], [s_*.7, s_*.7, s_, s_], smooth=False)
        with tint(mb, '#8A5E38'): quad_w(q, 1.); quad_w([Vector(p)*1 for p in q[::-1]], .55)
        seg(mb, R, V[a], V[b_], (.05, .05), '#6E4628', .008)
    for sx in (-1, 1): [seg(mb, R, (sx*.58, sy*.58, h), (sx*.41, sy*.41, z+.44), (.07, .07), c) for sy in (-1, 1)]
    box(mb, R, (0, -.80, h+.02), (.24, .34, .03), '#8A5E38', 1, Matrix.Rotation(.5, 4, 'X'), .006); [soft(mb, (R.gauss(0, .5), R.gauss(-.3, .5), 0), (R.uniform(.03, .09), R.uniform(.03, .09), .008), '#EDE2C8', 2, .2, 8, 3, dark=.95) for _ in range(46)]; return mb
def p_dead_sacks(R):
    """Sacchi vuoti piegati e appesi: nessuno porta piu' il grano."""
    mb = MB(); pole(mb, R, (-.75, -.08, 0), (.75, -.08, 0), .028, '#7E5A36', .06)
    for i, x in enumerate((-.54, -.18, .18, .54)):
        with put(mb, x, -.10, -.02): drape(mb, .31, R.uniform(.62, .80), R.choice(('#C9B28A', '#B89E74', '#D2BE98')), 0, 0, 2, .030, i*3.)
        lash(mb, (x-.11, -.08, 0), .036, (1, 0, 0), 2, .005); lash(mb, (x+.11, -.08, 0), .036, (1, 0, 0), 2, .005)
    return mb
def p_stair_head(R, w=.95, L=1.55, h=.92, wood='#7A4E2C'):
    """Sbocco della scala: gradini che scendono nel buio e ringhiera sui tre lati; si scende dal lato +X."""
    mb = MB(); d = 1.1; mb_quad(mb, [(-L/2, -w/2, -d), (L/2, -w/2, -d), (L/2, w/2, -d), (-L/2, w/2, -d)], '#3A2A22')
    for a, b in (((-L/2, -w/2), (L/2, -w/2)), ((L/2, w/2), (-L/2, w/2)), ((-L/2, w/2), (-L/2, -w/2)), ((L/2, -w/2), (L/2, w/2))):
        with tint(mb, '#7A5A44'): mb.add([(*b, -d), (*a, -d), (*a, .0), (*b, .0)], [(3, 2, 1, 0), (0, 1, 2, 3)], [uv(PLASTER, .1, .1), uv(PLASTER, .6, .1), uv(PLASTER, .6, .5), uv(PLASTER, .1, .5)], [.25, .25, .85, .85], smooth=False)
    for i in range(6): z = -.17*(i+1)+.03; box(mb, R, (L/2-.13-.245*i, 0, z), (.27, w-.02, .05), '#94623A', 1, bev=.010); box(mb, R, (L/2-.02-.245*i, 0, z+.08), (.025, w-.02, .14), '#7A4E2C', 1, bev=.004)
    def rail(a, b):
        a, b = Vector((*a, 0)), Vector((*b, 0)); D = b-a; k = max(2, round(D.length/.17)); seg(mb, R, a+Vector((0, 0, h)), b+Vector((0, 0, h)), (.075, .06), wood, .012); seg(mb, R, a+Vector((0, 0, .10)), b+Vector((0, 0, .10)), (.05, .05), wood, .008); [turn(mb, [(.014, .10, .7), (.024, .20, 1), (.014, .34, .9), (.018, .60, 1), (.013, h-.04, .8)], '#8A5C36', tuple(a.lerp(b, (i+.5)/k)), n=9) for i in range(k)]
    e = .05; A, B_, C, D_ = (L/2, -w/2-e), (-L/2-e, -w/2-e), (-L/2-e, w/2+e), (L/2, w/2+e); rail(A, B_); rail(B_, C); rail(C, D_); [(box(mb, R, (*p, h/2+.05), (.10, .10, h+.12), wood, 2, bev=.016), soft(mb, (*p, h+.10), (.10, .10, .10), wood, 2.2, 0, 12, 8)) for p in (A, B_, C, D_)]; return mb
def vale_mats(rm, R, x, y, nx, ny, edge=JADEV, a=0):
    for i in range(nx):
        for j in range(ny): rm.put(p_silk_mat(R, 1.80, .90, edge), x+(i-(nx-1)/2)*1.83, y+(j-(ny-1)/2)*.93, 0, 0, solid=False)
def flower_pot(rm, R, F, g, t, out, col, s=1.3, k=1.5): m = MB(); plant(m, R, 0, 0, 0, s, col, k); on_wall(rm, F, g, m, t, out=out, solid=.7)
def rice_basket(rm, F, R, g, t, out=.34, fill='#E8D9A8', lid=True, r=.24): on_wall(rm, F, g, p_rice_basket(R, r, .30, lid, fill), t, out=out, solid=.85)
def cushions(rm, R, x, y, rx, ry, angs, cols):
    for a, c in zip(angs, cols): m = MB(); pad(m, R, 0, 0, 0, .48, .48, c, 0, None, .12); rm.put(m, x+rx*math.cos(math.radians(a)), y+ry*math.sin(math.radians(a)), a+R.uniform(-9, 9), .014, solid=False)
# ---------- forno della piazza
def ev_bakery(R):
    rm = Room('ev_bakery'); X, Y, h = 3.5, 2.75, 2.75; D = X+1.88
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, '#8A5A34', JADEV, 'outside')], [('WallFront', 2.35, 1.05, 1.0, 1.0, JADEV), ('WallRight', 3.6, 1.10, .95, .95, JADEV)], '#6E4628', {'*': '#D9A284', 'WallBack': '#C98468'}, '#9A8E88', .36, fcol=('#B08A72', '#A37C66', '#BC9A80', '#96705E', '#A88E7E'), n=4)
    on_wall(rm, F, 'WallBack', p_vale_range(R, 2.6, .92, .82, RED_CLAY, True, h), 3.75, out=.04); on_wall(rm, F, 'WallBack', p_logs(R, .9, 5), 5.85, out=.10); on_wall(rm, F, 'WallBack', p_bread_rack(R, 1.05, 1.8, 4), 1.35, out=.34)
    rm.put(p_kneading_table(R), .55, -.35, 0); m = MB(); steamer(m, R, .56, .20, 0, .19, 3); rm.put(m, .55, -.35, 0, .84, solid=False)
    on_wall(rm, F, 'WallRight', p_dough_trough(R), 1.35, out=.36); on_wall(rm, F, 'WallRight', p_sack_pile(R, (3, 2, 1), '#E0D0AC'), 4.65, out=.40); on_wall(rm, F, 'WallRight', p_shelf(R, 1.5, 2, .28, .36, '#7A4E2C', fill_pots(('#4E6E66', '#A8402E', '#D9C4A0', '#7E4E34'))), 1.45, 1.55, .02, False)
    on_wall(rm, F, 'WallLeft', p_jar_shelves(R, 1.6, 3, .32, .42), 3.95, .70, .06); on_wall(rm, F, 'WallLeft', p_grain_bin(R, .33, .72), 2.45, out=.42); rice_basket(rm, F, R, 'WallLeft', 1.65, .38); on_wall(rm, F, 'WallLeft', p_drying_rail(R, 1.4, ('corn', 'herb', 'corn', 'pepper')), 1.85, 2.35, .06, False)
    on_wall(rm, F, 'WallFront', p_peel(R), 3.75, out=.06, solid=False); on_wall(rm, F, 'WallFront', p_charm(R, .9), D+.98, 2.15, .06, False); m = p_crate(R, .52, .30, None); [bun(m, R, -.14+.14*i, -.12+.13*j, .24, 1.2, '#E2B878') for i in range(3) for j in range(3)]; on_wall(rm, F, 'WallFront', m, 2.95, out=.42)
    on_wall(rm, F, 'WallFront', p_bench(R, 1.25, .36, .44, '#7E5030'), 1.35, out=.14); m = MB(); steamer(m, R, -.32, 0, 0, .18, 2); flat_basket(m, R, .22, 0, 0, .22, 'kaki'); on_wall(rm, F, 'WallFront', m, 1.35, .45, .33, False)
    on_wall(rm, F, 'WallRight', p_scroll(R, .52, 1.10, 1), 2.72, 2.35, .03, False); on_wall(rm, F, 'WallBack', p_drying_rail(R, 1.2, ('kaki', 'pepper', 'corn', 'herb')), 6.12, 2.3, .06, False)
    dust(rm.g['Base'], R, .5, -.9, .017, 2.2, 1.3, ground='#A37C66', k=260); ridge_lights(rm, R, ((-1.6, -.5, h-.12, .22), (1.9, -.9, h-.12, .22)), .9); rm.light('omni', (.25, 1.35, .75), '#FF8A3A', 2.8, 5.6, True); return rm
# ---------- bottega d'angolo, due porte
def ev_corner_shop(R):
    rm = Room('ev_corner_shop'); X, Y, h = 3.65, 3.0, 2.85; D = X+1.95
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, VERMV, '#7A4E2C', 'outside'), ('WallRight', Y, '#2F6E4E', '#7A4E2C', 'outside_side')], [('WallFront', 2.0, .95, 1.6, 1.25, VERMV), ('WallLeft', 1.6, 1.15, .95, .95, VERMV)], '#6E4628', {'*': OCHREV, 'WallBack': '#D2A964'}, dado=.34, floor='x', n=4)
    on_wall(rm, F, 'WallBack', p_tea_wall(R, 3.3, 2.06), 2.15, out=.02); rm.put(p_tea_counter(R, 2.7, .70, .96), -1.55, 1.05, 0)
    on_wall(rm, F, 'WallBack', p_silk_rack(R, 1.75, 1.9), 5.55, out=.03); on_wall(rm, F, 'WallRight', p_jar_shelves(R, 1.35, 3, .30, .42, '#6E4026'), 5.05-.0, .62, .06); on_wall(rm, F, 'WallRight', p_boot_bench(R, 1.1, PADS[2]), 5.05, out=.08) if False else None
    for i, (fl, z) in enumerate((('kaki', .30), ('#7E9A46', .62), ('#C9543A', .94))): pass
    m = MB()
    for k in range(3):                                                                    # gradinata di ceste davanti alla vetrina
        box(m, R, (0, -.18-.34*k, .74-.24*k-.02), (1.75, .36, .04), '#8A5A34', 0, bev=.010); box(m, R, (0, -.35-.34*k, (.74-.24*k)/2-.02), (1.72, .03, .74-.24*k-.04), '#7A4E2C', 0, bev=.006)
        for i in range(4): flat_basket(m, R, -.64+.43*i, -.18-.34*k, .74-.24*k, .185, ('kaki', '#C9A24E', '#7E9A46', '#B8402C', 'tea', '#E8D9A8', '#8A4A6E')[(k*4+i) % 7])
    on_wall(rm, F, 'WallFront', m, 2.0, out=.02)
    for x, y, d_, c, a, t in ((-1.7, -.75, .32, '#B8402C', '#E9D9B0', 9), (-.35, -.35, .42, '#3A7A56', '#F0E2C0', -8), (1.15, .35, .30, '#4E6A8E', '#E9D9B0', 7), (2.25, -1.15, .40, '#E2B24A', '#B8402C', -10), (.75, -1.55, .26, '#C9698A', '#F2E8D0', 6)): rm.put(p_parasol(R, d_, .60, c, a, t), x, y, R.uniform(0, 360), h-.12, 'Ceiling', False)
    rm.put(p_rug(R, 2.8, 1.8, ('#3E6A56', '#E0C890', '#8A3A30', '#C98A5A', '#5E8A70')), .55, -.55, 0, .003, solid=False); m = p_round_table(R, .46, .70, '#7E5030'); [soft(m, (x, y, .70), (.13, .13, .10), c, 2.4, .06, 12, 8) for x, y, c in ((-.2, .1, '#B8402C'), (.15, .18, '#4E6A8E'), (.05, -.2, '#E2B24A'))]; folded_stack(m, R, -.12, -.10, .70, 5, .30, .24, PADS); rm.put(m, .95, -.25, 20, solid=.8)
    on_wall(rm, F, 'WallLeft', p_trunk(R, 1.05, .55, .62, '#8A3A30'), 3.35, out=.06); on_wall(rm, F, 'WallLeft', p_paper_shelf(R), 3.35, 1.25, .05, False); rice_basket(rm, F, R, 'WallLeft', 2.35, .36, '#C9543A'); flower_pot(rm, R, F, 'WallLeft', .55, .48, '#D9533F'); flower_pot(rm, R, F, 'WallRight', 1.55, .42, '#7A5AB8', 1.2, 1.6)
    on_wall(rm, F, 'WallFront', p_charm(R, .95), D-.98, 2.2, .06, False); on_wall(rm, F, 'WallRight', p_charm(R, .8), Y-1.0, 2.15, .06, False); on_wall(rm, F, 'WallFront', p_big_jar(R, .8, .30, '#4E6E66'), 3.55, out=.42)
    on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 0), 7.0, 2.35, .03, False)
    ridge_lights(rm, R, ((-1.0, .35, h-.12, .28), (2.55, .75, h-.12, .30), (-.55, -1.85, h-.12, .30)), .95); return rm
def p_paper_shelf(R, w=1.3):
    """Mensola con aquiloni, lanterne chiuse e rotoli dipinti."""
    mb = MB(); box(mb, R, (0, -.15, 0), (w, .30, .04), '#7A4E2C', 0, bev=.010); [seg(mb, R, (sx*w*.4, -.02, -.22), (sx*w*.4, -.26, -.03), (.05, .05), '#6E4628') for sx in (-1, 1)]
    for i, c in enumerate(('#B8402C', '#E2B24A', '#3A7A56')): x = -w*.36+.25*i; turn(mb, [(.05, .02, .7), (.10, .05, .9), (.115, .10, 1), (.10, .15, 1), (.05, .18, .8)], c, (x, -.15, 0), n=18, sm=2); [turn(mb, [(.052, z, .8), (.056, z+.012, 1), (.05, z+.022, .8)], '#6E4628', (x, -.15, 0), n=14) for z in (.008, .172)]
    for i in range(7): x = w*.12+.055*(i % 5)+.027*(i//5); tube(mb, [(x, -.04, .045+.05*(i//5)), (x, -.29, .045+.05*(i//5))], .024, col=R.choice(('#F0E4C8', '#E6D3A8', '#D9C9A2')), n=10, reg=PLASTER, k=1); ring_rod(mb, (x, -.18, .045+.05*(i//5)), .026, .004, '#B8402C', 12, 'y')
    P = [(-.18, -.02, .62), (0, -.03, .30), (.18, -.02, .62), (0, -.02, .82)]
    for q, (dx, c, e) in enumerate(((-.32, '#C93A2A', '#E2B24A'), (.30, '#4E6A8E', '#E9D9B0'))): A = [(x*1.35+dx, y, z) for x, y, z in P]; mb_quad(mb, [A[1], A[2], A[3], A[0]], c); seg(mb, R, A[1], A[3], (.010, .010), '#B58A48', .002); seg(mb, R, A[0], A[2], (.010, .010), '#B58A48', .002); soft(mb, (dx, -.035, .60), (.16, .010, .16), e, 2, 0, 16, 7); [tube(mb, [(dx, -.03, .30), (dx+s_*.05, -.04, .18), (dx+s_*.03, -.05, .08)], .008, .003, e, 5, PLASTER, 3) for s_ in (-1, 1)]
    return mb
# ---------- mulino ad acqua: gira, ma nessuno porta il grano (V08)
def ev_water_mill(R):
    rm = Room('ev_water_mill'); X, Y, h = 2.75, 3.1, 3.05
    F = vale_room(rm, R, X, Y, h, [('WallLeft', Y, '#6E8A5E', '#7A4E2C', 'outside')], [('WallFront', 3.9, 1.15, .95, .95), ('WallBack', 1.0, 1.25, .80, .80)], '#6E4A30', {'*': '#D2C6AC', 'WallRight': '#B9B2A6'}, dado=.95, fcol=('#9A948E', '#8A8690', '#A69E92', '#7E7A84'), n=3)
    on_wall(rm, F, 'WallRight', p_mill_gear(R, 1.0), 3.35, out=0); rm.put(p_millstones(R), .55, 1.45, 0); on_wall(rm, F, 'WallBack', p_dead_sacks(R), 4.35, 2.25, .04, False); on_wall(rm, F, 'WallRight', p_grain_bin(R, .34, .9), 5.45, out=.44)
    on_wall(rm, F, 'WallFront', p_stairs(R, 2.75, h, .92, '#7A5030'), 1.75, out=.06); rm.col.pop(); xs = X-1.75; rm.info['stair'] = [[xs-1.42, -Y+.54, 0], [xs+1.36, -Y+.54, h], .88]
    on_wall(rm, F, 'WallLeft', p_scale_bench(R), 5.15, out=.36); on_wall(rm, F, 'WallLeft', p_shelf(R, 1.3, 2, .26, .36, '#7A5030', fill_pots(('#8E5A40', '#6A4636', '#9A8A70'))), 5.2, 1.55, .02, False); m = MB(); [soft(m, (R.uniform(-.25, .25), R.uniform(-.2, .2), .02+.06*i), (.52, .36, .07), R.choice(('#C9B28A', '#B89E74')), 4, .08, 16, 7) for i in range(5)]; on_wall(rm, F, 'WallLeft', m, 1.05, out=.52, solid=.8)
    on_wall(rm, F, 'WallLeft', p_pegs(R, .7, ((-.16, .32, .95, '#8A8E7E'), (.16, .28, .5, STRAWC))), 1.75, 1.85, .06, False); on_wall(rm, F, 'WallBack', p_handcart(R) if 'p_handcart' in globals() else p_crate(R), 1.35, out=.62)
    dust(rm.g['Base'], R, .55, .45, .017, 2.0, 1.2, ground='#8A8690', k=240); ridge_lights(rm, R, ((-1.2, -.6, h-.12, .45), (.35, 2.55, h-.12, .30)), .9); rm.info.setdefault('cam', 'corner')
    rm.exits += [dict(to='ev_mill_loft', at=[xs+1.36, h, Y-.54])]; return rm
def ev_mill_loft(R):
    rm = Room('ev_mill_loft'); X, Y, h, zr = 2.75, 3.1, 2.25, 4.1; hx_ = (X-1.75, X-.20, -Y+.12, -Y+1.07) if False else (.95, 2.50, .75, 1.70); D = X+1.55
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, '#6E8A5E', '#7A4E2C', 'outside')], [('WallBack', 2.75, 1.0, 1.0, 1.0), ('WallLeft', 3.2, 1.0, .85, .85)], '#6E4A30', {'*': '#D2C6AC'}, dado=0, floor='y', fcol=('#A07A50', '#8E6A44', '#B08A5C', '#96704A'), top='y', zr=zr, hole=hx_)
    cx, cy = (hx_[0]+hx_[1])/2, (hx_[2]+hx_[3])/2; rm.put(p_stair_head(R, .95, 1.55), cx, cy, 180, solid=True); rm.exits += [dict(to='ev_water_mill', at=[hx_[0]-.50, 0, -cy])]
    on_wall(rm, F, 'WallRight', p_windlass(R), 4.55, out=.62); m = p_kang(R, 2.05, 1.25, .36, 1, '#6E7A5E'); on_wall(rm, F, 'WallLeft', m, 4.95, out=.06); on_wall(rm, F, 'WallBack', p_sack_pile(R, (2, 1), '#B89E74'), 4.75, out=.42); on_wall(rm, F, 'WallBack', p_trunk(R, .9, .5, .55, '#6E7A5E'), 2.75, out=.06)
    on_wall(rm, F, 'WallLeft', p_dead_sacks(R), 1.45, 1.95, .04, False); on_wall(rm, F, 'WallLeft', p_grain_bin(R, .34, .85), 1.35, out=.46); on_wall(rm, F, 'WallFront', p_crate(R, .55, .34), 1.0, out=.42); on_wall(rm, F, 'WallFront', p_shelf(R, 1.1, 2, .26, .34, '#7A5030', fill_pots(('#8E5A40', '#6A4636'))), 1.35, 1.2, .02, False)
    for x, y in ((-1.1, 2.2), (.4, -1.0)):                                                 # nidi di rondine sulle travi
        m = MB(); wick(m, [(0, -.10, .5), (.08, -.08, .7), (.12, 0, 1), (.10, .01, .8), (.06, -.04, .4), (0, -.05, .4)], '#8A6A48'); [tube(m, [(0, 0, -.02), (.13*math.cos(a), .13*math.sin(a), .02+.02*math.sin(5*a))], .003, col='#C9B07A', n=4, reg=PLASTER, k=1) for a in (.5*i for i in range(13))]; rm.put(m, x, y, 0, h+.27, 'Ceiling', False)
    rm.put(p_rug_round(R, .85, ('#6E7A5E', '#D9C9A2', '#8A5A40')), -.75, -.35, 0, .004, solid=False); rm.put(p_low_table_ev(R, .80, .60, .34), -.75, -.35, 5); cushions(rm, R, -.75, -.35, .78, .68, (185, 268), ('#6E8A5E', '#B8703A'))
    on_wall(rm, F, 'WallRight', p_scroll(R, .52, 1.10, 2), 2.0, 1.95, .03, False)
    dust(rm.g['Base'], R, -.2, 1.3, .017, 2.2, 1.4, ground='#8E6A44', k=200); ridge_lights(rm, R, ((-.8, -.3, h+.05, .15), (1.2, 2.3, h+.05, .12)), .9); return rm
# ---------- casa di Old Tam e Old Edda: sette letti rifatti (EV-1)
def ev_elders_house(R):
    rm = Room('ev_elders_house'); X, Y, h, zr = 3.15, 2.8, 2.6, 4.35; D = X+1.10
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, VERMV, '#7A4E2C', 'outside')], [('WallFront', 1.55, 1.1, 1.0, 1.0, VERMV), ('WallRight', 3.4, 1.15, .9, .9, VERMV)], '#74492C', {'*': '#E2CDB0', 'WallBack': '#D9BFA6'}, fcol=('#A89C92', '#98908E', '#B6AA9A', '#8E8888'), top='x', zr=zr, n=4)
    cols = ('#A8342E', '#3E7A4E', '#4E6A8E', '#D8B26A', '#8A4A6E', '#5E8E8A', '#C9593A'); on_wall(rm, F, 'WallBack', p_kang(R, 5.7, 1.38, .44, 7, '#7A3E4A'), X-.02, out=.08)
    m = MB()
    for i, c in enumerate(cols):                                                            # sopra ogni letto un nome: asticella, nastro e un paio di scarpine
        x = lerp(-2.37, 2.37, i/6); tube(m, [(x, -.02, .06), (x, -.05, .05)], .008, col=BRASS, n=6, reg=PLASTER); box(m, R, (x, -.045, -.10), (.13, .018, .27), '#8A5C36', 2, bev=.006); [soft(m, (x+R.uniform(-.004, .004), -.058, -.02-.045*k), (.05-.012*(k % 2), .006, .014), '#3A2A22', 2.4, .1, 8, 4) for k in range(4)]
        [tube(m, [(x+s_*.01, -.05, -.24), (x+s_*.03, -.055, -.34), (x+s_*.022, -.05, -.46)], .008, .004, c, 5, PLASTER, 3) for s_ in (-1, 1)]; soft(m, (x, -.055, -.245), (.035, .02, .03), c, 2, 0, 8, 5)
    pole(m, R, (-2.62, -.02, .07), (2.62, -.02, .07), .022, '#7E5A36', .05); on_wall(rm, F, 'WallBack', m, X-.02, 1.95, .13, False)
    for i in range(7):                                                                    # sette paia di scarpine in fila davanti alla pedana
        m = MB(); s = .80+.05*((i*3) % 5); [(soft(m, (dx, 0, 0), (.075*s, .19*s, .055*s), cols[i], 3, .03, 12, 6), soft(m, (dx, .02*s, .035*s), (.05*s, .10*s, .022*s), '#4A3430', 2.4, 0, 10, 5)) for dx in (-.05, .05)]; rm.put(m, lerp(-2.39, 2.35, i/6), Y-1.66, R.uniform(-7, 7), .017, solid=False)
    on_wall(rm, F, 'WallLeft', p_hearth_niche(R, .95, .88), 1.95, out=.0); rm.put(p_rug_round(R, 1.25, ('#7A3E4A', '#E2D2A8', '#4E6A5E', '#B8703A')), -.95, -.85, 0, .004, solid=False)
    rm.put(p_low_table_ev(R, 1.25, .74, .36, '#6E4026'), -.95, -.85, 0); m = MB(); [turn(m, [(0, 0, .6), (.035, .0, .7), (.062, .045, 1), (.058, .047, .9), (.030, .012, .5), (0, .010, .5)], cols[i], (.50*math.cos(a)-0, .27*math.sin(a), .36), n=16) for i, a in enumerate(.898*k+.3 for k in range(7))]; rm.put(m, -.95, -.85, 0, solid=False); cushions(rm, R, -.95, -.85, 1.0, .74, (172, 262), ('#7A3E4A', '#4E6A5E'))
    on_wall(rm, F, 'WallRight', p_futon_chest(R, 1.35), 4.65, out=.05); on_wall(rm, F, 'WallRight', p_rocking_chair(R), 2.35, out=.60); on_wall(rm, F, 'WallRight', p_drying_rail(R, 1.3, ('kaki', 'herb', 'kaki', 'herb')), 2.2, 2.25, .06, False) if False else None
    on_wall(rm, F, 'WallFront', p_jar_shelves(R, 1.4, 2, .30, .40), 2.95-.10, 1.05, .05, False); on_wall(rm, F, 'WallFront', p_big_jar(R, .72, .28, '#7A5A48'), 2.95, out=.40); on_wall(rm, F, 'WallFront', p_charm(R, .9), D+.98, 2.05, .06, False); flower_pot(rm, R, F, 'WallFront', .45, .45, '#F0E2D0', 1.25, 1.5); on_wall(rm, F, 'WallLeft', p_logs(R, .7, 3), .55, out=.12)
    on_wall(rm, F, 'WallLeft', p_scroll(R, .52, 1.10, 2), 3.55, 2.3, .03, False)
    ridge_lights(rm, R, ((-1.0, -.85, h+.05, .18), (1.55, .10, h+.05, .22))); rm.light('omni', (-X+.95, -.85, .75), '#FF8A3A', 2.4, 5.2, True); return rm
# ---------- casa rossa del vicolo: chi tesse
def ev_weaver_house(R):
    rm = Room('ev_weaver_house'); X, Y, h, zr = 3.15, 2.75, 2.6, 4.3; D = X+1.10
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, VERMV, '#6E4628', 'outside')], [('WallFront', 1.45, 1.05, 1.1, 1.1, VERMV), ('WallLeft', 1.5, 1.1, .95, .95, VERMV)], '#6A442C', {'*': BLUEV, 'WallBack': '#6E96B4'}, floor='x', fcol=('#9A6A44', '#8A5C3A', '#A8784E', '#7E5434'), top='x', zr=zr, n=4)
    rm.put(p_loom(R), 2.05, -1.05, 0); on_wall(rm, F, 'WallBack', p_vale_range(R, 1.9, .80, .78, '#8E5238', True, h, False), 1.25, out=.03); on_wall(rm, F, 'WallBack', p_kang(R, 2.5, 1.30, .42, 3, '#4E6A8E'), 4.88, out=.06); on_wall(rm, F, 'WallBack', p_jar_shelves(R, 1.35, 2, .28, .38), 4.7, 1.40, .05, False)
    on_wall(rm, F, 'WallRight', p_skein_rack(R), 2.05, out=.02); on_wall(rm, F, 'WallLeft', p_spinning_wheel(R), 2.75, out=.36); on_wall(rm, F, 'WallFront', p_basket(R, .28, .30, 'wool') if False else p_rice_basket(R, .27, .30, False, '#C9698A'), 2.95, out=.34, solid=.8); on_wall(rm, F, 'WallFront', p_drying_rail(R, 1.3, ('pepper', 'herb', 'kaki', 'corn')), 2.95, 2.25, .06, False)
    rm.put(p_rug(R, 2.5, 1.6, ('#4E6480', '#E0C890', '#A8402E', '#8AA0B0', '#5E7894')), -.85, -.45, 0, .003, solid=False); rm.put(p_low_table_ev(R, .95, .68), -.95, -.45, 6); cushions(rm, R, -.95, -.45, .85, .70, (5, 95, 185, 275), ('#B8402C', '#E4D4AE', '#4E6A8E', '#D8B26A'))
    on_wall(rm, F, 'WallFront', p_pegs(R, .7, ((-.16, .32, .9, '#7A3E4A'), (.17, .3, .8, '#4E6A5E'))), D+.95, 1.8, .06, False); on_wall(rm, F, 'WallFront', p_charm(R, .8), D-.95, 2.05, .06, False); flower_pot(rm, R, F, 'WallLeft', .50, .50, '#E2A03A')
    on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 1), 2.75, 2.3, .03, False); on_wall(rm, F, 'WallRight', p_scroll(R, .52, 1.10, 0), 4.6, 2.3, .03, False)
    ridge_lights(rm, R, ((-.95, -.45, h+.05, .20), (1.75, .55, h+.05, .18))); rm.light('omni', (-X+1.25, 1.55, .7), '#FF8A3A', 2.2, 5., True); return rm
# ---------- bottega del te' sul ripiano: asciugatura, cernita, vendita
def ev_tea_shop(R):
    rm = Room('ev_tea_shop'); X, Y, h = 4.0, 3.1, 2.95; D1, D2 = X+1.75, X-1.75
    F = vale_room(rm, R, X, Y, h, [('WallFront', D1, '#2F6E4E', '#7A4E2C', 'outside'), ('WallFront', D2, '#2F6E4E', '#7A4E2C', 'outside_side')], [('WallFront', X, 1.1, 1.25, 1.1, JADEV), ('WallLeft', 3.1, 1.15, .95, .95, JADEV), ('WallRight', 3.1, 1.15, .95, .95, JADEV)], '#6E4A2E', {'*': '#C9D09A', 'WallBack': '#A4B87E'}, dado=.36, floor='x', fcol=('#A8784A', '#94663E', '#B68656', '#8A5E3A'), n=4)
    on_wall(rm, F, 'WallBack', p_tea_wall(R, 3.5, 2.1), 2.35, out=.03); rm.put(p_tea_counter(R, 2.9, .72, .96), -1.55, 1.10, 0); on_wall(rm, F, 'WallBack', p_vale_range(R, 2.0, .84, .78, '#5E7E5E', True, h, False), 6.65, out=.03)
    on_wall(rm, F, 'WallRight', p_tray_rack(R, 1.6, 5), 4.75, out=.05); on_wall(rm, F, 'WallLeft', p_tray_rack(R, 1.35, 5, fills=('tea', 'kaki', '#E2B24A', 'tea')), 5.15-.35, out=.05) if False else None; on_wall(rm, F, 'WallLeft', p_futon_chest(R, 1.35), 1.35, out=.05)
    rm.put(p_rug(R, 3.2, 2.0, ('#4E6E4A', '#E4D4A0', '#8A5A3A', '#C98A5A', '#6E8A5E')), 1.05, -.55, 0, .003, solid=False)
    m = p_table(R, 1.7, .85, .76, '#8A5A34'); [flat_basket(m, R, x, y, .76, .24, 'tea') for x, y in ((-.52, .10), (.05, -.12), (.56, .12))]; crock(m, R, -.12, .27, .76, 1.); clay_mug(m, R, .30, -.26, .76, '#C9D2CE'); rm.put(m, 1.15, -.15, 0); [rm.put(p_woven_stool(R), x, y, a) for x, y, a in ((.75, -.90, 5), (1.60, -.88, -8), (1.2, .62, 3))]
    for i, c in enumerate(('#8A3A30', '#3A6E52', '#B8703A')): m = p_crate(R, .50, .42, None); soft(m, (0, 0, .22), (.42, .42, .20), '#5E7A36', 3, .08, 18, 8); [soft(m, (R.uniform(-.17, .17), R.uniform(-.17, .17), .41), (.04, .014, .012), R.choice(('#4E6A30', '#7E9A4A')), 2, .2, 5, 3) for _ in range(60)]; box(m, R, (0, -.262, .22), (.26, .012, .16), c, 0, bev=.004); on_wall(rm, F, 'WallRight', m, .65+.62*i, out=.40) if i < 2 else rm.put(m, -X+.45, 1.05-.0, 90)
    on_wall(rm, F, 'WallFront', p_scale_bench(R), X, out=.30); on_wall(rm, F, 'WallFront', p_charm(R, .9), D1+.95, 2.2, .06, False); on_wall(rm, F, 'WallFront', p_charm(R, .9), D2-.95, 2.2, .06, False); flower_pot(rm, R, F, 'WallFront', .5, .5, '#E8A0A8'); flower_pot(rm, R, F, 'WallFront', 2*X-.5, .5, '#D9533F')
    m = MB(); box(m, R, (0, 0, 0), (1.9, .04, .04), '#6E4628', 0, bev=.01); [(drape_at(m, x, .58, .62, c, x*5)) for x, c in ((-.62, JADEV), (0, '#E6D3A8'), (.62, JADEV))]; rm.put(m, -1.55, 1.45, 0, h-.50, 'Ceiling', False); on_wall(rm, F, 'WallRight', p_drying_rail(R, 1.3, ('herb', 'herb', 'kaki', 'herb')), 1.35, 2.42, .06, False)
    on_wall(rm, F, 'WallLeft', p_scroll(R, .52, 1.10, 0), 0.95, 2.42, .03, False); on_wall(rm, F, 'WallLeft', p_scroll(R, .52, 1.10, 1), 5.2, 2.42, .03, False)
    ridge_lights(rm, R, ((-1.9, -.7, h-.12, .32), (1.2, -.2, h-.12, .30), (2.9, -1.4, h-.12, .30)), .95); rm.light('omni', (X-1.35, 1.75, .7), '#FF8A3A', 2.2, 5., True); return rm
def drape_at(m, x, w, L, c, ph):
    with put(m, x, -.03, -.01): drape(m, w, L, c, 0, 0, 2, .025, ph)
    [soft(m, (x-w*.38+w*.76*i/7, -.080, -L*.90), (.030, .010, .030), '#D9B45A', 2, 0, 7, 5) for i in range(8)]
# ---------- sopra la casa del te': le stuoie per chi passa la notte
def ev_teahouse_up(R):
    rm = Room('ev_teahouse_up'); X, Y, h, zr = 3.6, 2.75, 2.35, 4.0; H = (-1.35, .20, 1.70, 2.65)
    F = vale_room(rm, R, X, Y, h, [], [('WallLeft', 2.75, .95, 1.2, 1.1, JADEV), ('WallFront', 2.0, .95, 1.1, 1.1, JADEV), ('WallFront', 5.2, .95, 1.1, 1.1, JADEV)], '#74492A', {'*': '#EADBB8', 'WallBack': '#DDC79E'}, dado=0, floor='x', top='x', zr=zr, hole=H, n=4)
    cx, cy = (H[0]+H[1])/2, (H[2]+H[3])/2; rm.put(p_stair_head(R, .95, 1.55), cx, cy, 0); rm.exits += [dict(to='ev_teahouse', at=[H[1]+.50, 0, -cy])]; rm.info['spawn'] = [H[1]+.62, .05, -cy]
    vale_mats(rm, R, 2.1, -.55, 1, 4, '#3A6E52'); vale_mats(rm, R, -1.2, -.95, 2, 3, '#7A3E30')
    for i, y in enumerate((-1.75, -.55)): m = MB(); bedroll(m, R, 0, 0, 0, .84, 1.62); rm.put(m, 2.45, y, 90, .02, solid=.9)
    m = MB(); bedroll(m, R, 0, 0, 0, .84, 1.62); rm.put(m, 2.45, .72, 90, .02, solid=.9)
    rm.put(p_paper_screen(R, 3), 1.05, -2.0, 88); rm.put(p_low_table_ev(R, 1.05, .72, .34, '#6E4026'), -1.55, -.85, 4); cushions(rm, R, -1.55, -.85, .92, .76, (0, 92, 180, 270), ('#B8402C', '#E4D4AE', '#3E7A4E', '#D8B26A'))
    on_wall(rm, F, 'WallRight', p_futon_chest(R, 1.3, .5), .95, out=.05); on_wall(rm, F, 'WallBack', p_jar_shelves(R, 1.5, 2, .28, .38), 1.05, .95, .05, False); on_wall(rm, F, 'WallBack', p_bench(R, 1.3, .36, .40, '#7E5030'), 1.05, out=.10); on_wall(rm, F, 'WallBack', p_washstand(R), 5.55, out=.06)
    flower_pot(rm, R, F, 'WallLeft', .50, .48, '#7A5AB8', 1.25, 1.7); on_wall(rm, F, 'WallLeft', p_charm(R, .8), 4.35, 1.95, .06, False); on_wall(rm, F, 'WallFront', p_pegs(R, .8, ((-.2, .32, .9, '#4E5E7E'), (.2, .28, .5, STRAWC))), 3.6, 1.75, .06, False)
    on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 0), 4.15, 2.05, .03, False); on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 2), 6.65, 2.05, .03, False); on_wall(rm, F, 'WallRight', p_scroll(R, .52, 1.10, 1), 3.6, 2.0, .03, False)
    ridge_lights(rm, R, ((-1.55, -.85, h+.05, .12), (1.9, .1, h+.05, .12)), .95); return rm
# ---------- casa col balcone: cucina sotto, camera e panni tinti sopra
def ev_balcony_house(R):
    rm = Room('ev_balcony_house'); X, Y, h = 3.0, 2.75, 2.8; D = X+.83
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, '#2F6E4E', '#7A4E2C', 'outside')], [('WallFront', 1.35, 1.05, 1.1, 1.05, JADEV), ('WallLeft', 1.5, 1.1, .9, .9, JADEV)], '#7E5434', {'*': LILAC, 'WallBack': '#A084B0'}, dado=.40, fcol=('#A8988E', '#988A88', '#B6A698', '#8A8088'), n=4)
    on_wall(rm, F, 'WallBack', p_vale_range(R, 2.1, .84, .80, '#4E7480', True, h), 1.35, out=.03); on_wall(rm, F, 'WallBack', p_stairs(R, 2.6, h, .92, '#7E5434'), 4.35, out=.06); rm.col.pop(); rm.info['stair'] = [[-X+4.35+1.32, Y-.54, 0], [-X+4.35-1.28, Y-.54, h], .88]; rm.exits += [dict(to='ev_balcony_up', at=[-X+4.35-1.28, h, -(Y-.54)])]
    rm.put(p_rug_oval(R, 1.55, 1.05, ('#6E8A8E', '#E4D4AE', '#8A4A6E')), -.55, -.45, 0, .003, solid=False)
    m = p_table(R, 1.45, .85, .76, '#8A5A34'); steamer(m, R, -.35, .10, .76, .18, 2, False, True); clay_mug(m, R, .20, -.22, .76, '#C9D2CE'); clay_mug(m, R, .48, .18, .76, '#E6DCC6'); jug(m, R, .15, .20, .76, '#4E6E66', .20, 20); rm.put(m, -.55, -.35, 0); [rm.put(p_woven_stool(R), x, y, a) for x, y, a in ((-.95, -1.05, 4), (-.15, -1.02, -7), (-1.58, -.35, 90), (.48, -.30, 88))]
    on_wall(rm, F, 'WallRight', p_jar_shelves(R, 1.6, 3, .32, .42), 3.0, .62, .06); on_wall(rm, F, 'WallRight', p_boot_bench(R, 1.05, PADS[4]), 4.55, out=.08); on_wall(rm, F, 'WallLeft', p_big_jar(R, .80, .30, '#5A4438'), 2.75, out=.40); rice_basket(rm, F, R, 'WallLeft', .55, .45); on_wall(rm, F, 'WallLeft', p_drying_rail(R, 1.4, ('kaki', 'pepper', 'kaki', 'herb')), 3.15, 2.35, .06, False)
    on_wall(rm, F, 'WallRight', p_scroll(R, .52, 1.10, 2), 1.0, 2.3, .03, False)
    on_wall(rm, F, 'WallFront', p_charm(R, .9), D+.95, 2.15, .06, False); flower_pot(rm, R, F, 'WallFront', 2.45, .42, '#D9533F', 1.2); ridge_lights(rm, R, ((-.55, -.35, h-.12, .24), (1.85, -.9, h-.12, .24)), .95); rm.light('omni', (-X+1.35, 1.5, .7), '#FF8A3A', 2.3, 5., True); return rm
def ev_balcony_up(R):
    rm = Room('ev_balcony_up'); X, Y, h, zr = 3.0, 2.75, 2.3, 3.95; H = (-1.45, .10, 1.72, 2.67)
    F = vale_room(rm, R, X, Y, h, [('WallRight', Y, '#2F6E4E', '#7A4E2C', 'outside')], [('WallFront', 3.0, .9, 1.7, 1.15, JADEV), ('WallLeft', 2.6, .95, .95, .95, JADEV)], '#7E5434', {'*': '#E6D6B6', 'WallBack': '#D8BFA8'}, dado=0, floor='x', fcol=('#B07E50', '#9C6C42', '#BC8C5C', '#8E623C'), top='x', zr=zr, hole=H, n=4)
    cx, cy = (H[0]+H[1])/2, (H[2]+H[3])/2; rm.put(p_stair_head(R, .95, 1.55), cx, cy, 0); rm.exits += [dict(to='ev_balcony_house', at=[H[1]+.50, 0, -cy])]
    vale_mats(rm, R, -1.0, -1.95, 1, 1, '#8A4A6E')
    on_wall(rm, F, 'WallLeft', p_kang(R, 2.5, 1.50, .40, 3, '#8A4A6E'), 1.55, out=.06); on_wall(rm, F, 'WallLeft', p_futon_chest(R, 1.2, .5), 4.55, out=.05) if False else on_wall(rm, F, 'WallLeft', p_trunk(R, .95, .52, .58, '#4E6A5E'), 3.55, out=.06)
    m = MB(); pole(m, R, (-1.3, 0, 0), (1.3, 0, .01), .026, '#A9803F', .05); [drape_at(m, x, .52, L_, c, x*4) for x, c, L_ in ((-.92, '#4E6A8E', .95), (-.31, '#C9698A', .80), (.31, '#E2B24A', .90), (.92, '#3A7A56', .76))]; rm.put(m, 1.35, -1.95, 0, 2.18, 'Ceiling', False)
    rm.put(p_rug(R, 2.2, 1.5, ('#8A4A6E', '#E9D9B0', '#4E6A8E', '#C98A5A', '#A0607E')), .55, -.35, 0, .003, solid=False); rm.put(p_low_table_ev(R, .85, .62, .34), .55, -.35, 8); cushions(rm, R, .55, -.35, .78, .66, (10, 100, 190, 280), ('#C9698A', '#E4D4AE', '#4E6A8E', '#D8B26A')); on_wall(rm, F, 'WallBack', p_futon_chest(R, 1.2, .5), 4.9, out=.05)
    on_wall(rm, F, 'WallFront', p_bench(R, 1.6, .38, .42, '#7E5030'), 3.0, out=.08); m = MB(); [pad(m, R, x, 0, 0, .46, .34, c, 0) for x, c in ((-.45, '#C9698A'), (.10, '#3E7A4E'))]; on_wall(rm, F, 'WallFront', m, 3.0, .43, .28, False); on_wall(rm, F, 'WallRight', p_charm(R, .8), Y+1.0, 1.95, .06, False); flower_pot(rm, R, F, 'WallRight', 1.15, .42, '#7A5AB8', 1.2, 1.6); on_wall(rm, F, 'WallBack', p_paper_shelf(R, 1.1), .72, 1.30, .05, False)
    on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 1), 3.75, 2.0, .03, False); on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.10, 0), 5.3, 2.05, .03, False)
    ridge_lights(rm, R, ((.55, -.35, h+.05, .12),), 1.1); return rm
ROOMS.update({f.__name__: f for f in (ev_bakery, ev_corner_shop, ev_water_mill, ev_mill_loft, ev_elders_house, ev_weaver_house, ev_tea_shop, ev_teahouse_up, ev_balcony_house, ev_balcony_up)})
THEME_OF.update(ev_bakery='bakery', ev_corner_shop='store', ev_water_mill='store', ev_mill_loft='store', ev_elders_house='bed', ev_weaver_house='dye', ev_tea_shop='herbs', ev_teahouse_up='bed', ev_balcony_house='inn', ev_balcony_up='bed')
