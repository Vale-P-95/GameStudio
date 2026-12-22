"""Pezzi della piazza e del cortile dei mestieri (concept hollow-plains-insieme-piazza-mercato e -cortile-mestieri)."""
def rod(mb, R, a, b, r=.018):
    """Barra di ferro in qualunque direzione."""
    nw = WOODS; globals()['WOODS'] = [IRON]
    try: log(mb, R, a, b, r*L3(1, 1.2, 1.8), r*L3(1, 1.2, 1.8), wob=.04, seg=1)
    finally: globals()['WOODS'] = nw
def coping(mb, R, x0, x1, hw, z, w=.55, h=.17):
    """Copertina di lastre a due spioventi, giunti storti, sporge ai lati."""
    n = max(1, round((x1-x0)/(w*L3(1, 1, 2)))); W = (x1-x0)/n; cut = [x0]+[x0+W*(k+R.uniform(-.12, .12)) for k in range(1, n)]+[x1]
    for a, b in zip(cut, cut[1:]):
        g = .008; dz = R.uniform(-.014, .014); e = R.uniform(0, .03); q = R.uniform(.86, 1.10); rs = S_PAINT[R.choice((0, 3, 4, 7))]; S_ = [(-hw-e, 0, .55), (-hw-e-.01, h*.42, .95), (-hw*.62, h*.78, 1.05), (0, h, 1.12), (hw*.62, h*.78, 1.05), (hw+e+.01, h*.42, .95), (hw+e, 0, .55)]; m = len(S_)
        vs = [(x, y, z+dz+zz) for x in (a+g, b-g) for y, zz, _ in S_]; mb.add(vs, [(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)]+[tuple(range(m)), tuple(range(m, 2*m))[::-1]], [uv(rs, .04+.92*u, i/(m-1)) for u in (0, 1) for i in range(m)], [c*q for _ in (0, 1) for *_, c in S_], smooth=False)
def garden_wall(k):
    def go(R):
        """Muro di cinta: 3 m lungo X, alto 2,5 m, spesso 0,4; intonaco caldo sulle due facce, zoccolo di pietra, copertina di lastre."""
        mb = MB(); L, T, H = 3., .20, 2.34; col = {1: '#E2BE92', 2: '#DDB184', 3: '#E6C69C'}[k]
        for y, rz, x in ((-T, 0, -L/2), (T, 180, L/2)):
            with put(mb, x, y, 0, rz):
                with tint(mb, col): plaster_wall(mb, R, L, H+.42+.004*k, -.4, foot=.60)
                with tint(mb, '#CFC0A4'): stone_field(mb, R, 0, L, -.4, .42, .13, row=(.24, .36), wd=(.34, .62))
                if k == 2 and rz == 0: creeper(mb, R, .75, H+.05, 1.5, 1.7, 190, y=-.10)
        with tint(mb, col): [quad(mb, p if sg > 0 else p[::-1], PLASTER, .7) for sg in (-1, 1) for p in [[(sg*L/2, -T, -.4), (sg*L/2, T, -.4), (sg*L/2, T, H), (sg*L/2, -T, H)]]]
        coping(mb, R, -L/2, L/2, T+.13, H); tufts_at(mb, R, -L/2, L/2, -T-.22, -T-.10, 0, L3(26, 12, 5)); tufts_at(mb, R, -L/2, L/2, T+.10, T+.22, 0, L3(20, 9, 4))
        return mb, [((-L/2, -T-.05, -.4), (L/2, T+.05, 2.5))]
    return go
def garden_wall_pillar(R):
    """Pilastro per angoli, testate e cancelli: 0,7 x 0,7 m, alto 2,9."""
    mb = MB(); a = .33; H = 2.58
    for x, y, rz, w in face_sides(-a, a, -a, a):
        with put(mb, x, y, 0, rz), tint(mb, '#D9CBB0'): stone_wall(mb, R, w, H, row=(.26, .38), wd=(.28, .5))
    with put(mb, 0, 0, H), tint(mb, '#D9CBB0'):
        for z0, z1, r0, r1 in ((0, .12, .46, .47), (.12, .30, .44, .10)): vs = [(sx*r, sy*r, z) for z, r in ((z0, r0), (z1, r1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mb.add(vs, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]+[(4, 5, 6, 7), (3, 2, 1, 0)], [uv(S_PAINT[3], .1+.8*((i % 4) in (1, 2)), .1+.8*(i//4)) for i in range(8)], [.8]*4+[1.1]*4, smooth=False)
        boulder(mb, R, (0, 0, .33), (.14, .14, .13), .02)
    tufts_at(mb, R, -.55, .55, -.55, -.42, 0, L3(12, 6, 3)); tufts_at(mb, R, -.55, .55, .42, .55, 0, L3(10, 5, 2))
    return mb, [((-.36, -.36, -.4), (.36, .36, 2.9))]
def well_roofed(R):
    """Pozzo tondo di pietra con tettoia di scandole a due falde, verricello a manovella, secchio appeso e due secchi a terra."""
    mb = MB(); ro, ri, H = .98, .64, .80; n = L3(28, 16, 9)
    with tint(mb, '#8E8272'): drum(mb, R, ro-.06, -.4, H, n=n)
    with tint(mb, '#D6C8AC'): drum_stones(mb, R, ro-.07, -.4, H-.02, .13, row=(.22, .32), wd=(.34, .58))
    ring_w = lambda z, c: [(math.cos(2*math.pi*k/n)*ri, math.sin(2*math.pi*k/n)*ri, z) for k in range(n)]
    with tint(mb, '#8F877C'): mb.add(ring_w(H, 1)+ring_w(-.35, 1), [(k, n+k, n+(k+1) % n, (k+1) % n)[::-1] for k in range(n)], [uv(S_PAINT[2], tri_wave(k/4), z) for z in (0, 1) for k in range(n)], [.62]*n+[.16]*n)
    with tint(mb, '#2F5560'): mb.add([(0, 0, .22)]+ring_w(.22, 1), [(0, 1+k, 1+(k+1) % n) for k in range(n)], [uv(PLASTER, .5, .5)]*(n+1), [.75]+[.45]*n, smooth=False)
    m = L3(13, 11, 7)                                                                            # vera: conci grandi e lisci
    with tint(mb, '#E2D6BC'):
        for k in range(m):
            a0, a1 = 2*math.pi*(k+.02)/m, 2*math.pi*(k+.98)/m; q = R.uniform(.88, 1.08); rs = S_PAINT[R.choice((0, 3, 4, 7))]; dz = R.uniform(-.015, .02); am = (a0+a1)/2; sec = ((ri-.03, H-.06, .45), (ri-.03, H+.10, .9), (ri+.03, H+.15, 1.08), (ro+.02, H+.15, 1.1), (ro+.08, H+.09, .95), (ro+.07, H-.06, .5)); c_ = len(sec)
            vs = [(math.cos(a)*r_, math.sin(a)*r_, z+dz) for a in (a0, am, a1) for r_, z, _ in sec]; mb.add(vs, [(j*c_+i, j*c_+(i+1) % c_, (j+1)*c_+(i+1) % c_, (j+1)*c_+i) for j in (0, 1) for i in range(c_)]+[tuple(range(c_))[::-1], tuple(range(2*c_, 3*c_))], [uv(rs, .06+.44*j, .05+.9*i/(c_-1)) for j in range(3) for i in range(c_)], [c*q for _ in range(3) for *_, c in sec], smooth=False)
    wd = '#8A6240'
    with tint(mb, wd):
        for sg in (-1, 1):
            log(mb, R, (sg*.80, 0, H+.08), (sg*.78, 0, 2.52), .085, .075, wob=.10); [log(mb, R, (sg*.79, 0, 2.02), (sg*.79, sy*.52, 2.36), .045, wob=.08, seg=2) for sy in (-1, 1)]; log(mb, R, (sg*.78, -.80, 2.26), (sg*.78, 0, 2.86), .05, wob=.06, seg=2); log(mb, R, (sg*.78, .80, 2.26), (sg*.78, 0, 2.86), .05, wob=.06, seg=2); log(mb, R, (sg*.78, -.72, 2.34), (sg*.78, .72, 2.34), .055, wob=.06, seg=2)
        log(mb, R, (-1.05, 0, 2.52), (1.05, 0, 2.52), .07, wob=.08)
        log(mb, R, (-.74, 0, 1.52), (.74, 0, 1.52), .10, .10, wob=.05)
        for a in (0, 90): log(mb, R, (-.92, -.24*math.cos(math.radians(a)), 1.52-.24*math.sin(math.radians(a))), (-.92, .24*math.cos(math.radians(a)), 1.52+.24*math.sin(math.radians(a))), .024, wob=.04, seg=1)
    rod(mb, R, (.74, 0, 1.52), (1.02, 0, 1.52)); rod(mb, R, (1.02, 0, 1.52), (1.02, -.20, 1.34)); rod(mb, R, (1.02, -.20, 1.34), (1.22, -.20, 1.34)); rod(mb, R, (-.96, 0, 1.52), (-.74, 0, 1.52))
    if C.lod < 2:
        for k in range(L3(9, 5, 1)): x = -.20+.05*k*L3(1, 1.8, 1); cord(mb, [Vector((x+.05*j/8, math.cos(2*math.pi*j/8)*.115, 1.52+math.sin(2*math.pi*j/8)*.115)) for j in range(9)], .022)
    cord(mb, [Vector((.06, -.115, 1.52)), Vector((.06, -.115, 1.2)), Vector((.06, -.11, 1.10))], .016)
    with put(mb, .06, -.11, .74): pail(mb, R, 0, 0, '#3E7480')
    pail(mb, R, -1.32, -.52, '#4C8794'); pail(mb, R, 1.36, -.62)
    gable_roof(mb, R, -1.18, 1.18, .92, 2.24, 2.92, 'shingle', '#C79A5A', sag=.07, su=.24, sv=.24, T=.09)
    for sg in (-1, 1):
        with put(mb, sg*.98, 0, 2.30, 90*sg), tint(mb, wd): [plank(mb, R, (x, 0, .02+(.62-abs(x)*.80)/2), (.17, .035, .60-abs(x)*.80), long=2) for x in (-.54, -.36, -.18, 0, .18, .36, .54)]
    for k in range(L3(11, 8, 0)):                                                               # lastre attorno
        a = 2*math.pi*(k+R.uniform(-.2, .2))/L3(11, 8, 1); r_ = R.uniform(1.22, 1.36)
        with tint(mb, '#CDBFA2'): boulder(mb, R, (math.cos(a)*r_, math.sin(a)*r_, -.02), (R.uniform(.20, .30), R.uniform(.17, .24), .07), .03)
    for _ in range(L3(70, 26, 8)): a, r_ = R.uniform(0, 6.28), R.uniform(1.02, 1.5); blade(mb, R, (math.cos(a)*r_, math.sin(a)*r_, 0), R.uniform(.10, .26), L3(.022, .04, .09), R.uniform(.3, .8), a, R.choice((0, 1, 2)), .8)
    cushions_(mb, R, [(math.cos(a)*1.10, math.sin(a)*1.10, .02, R.uniform(.08, .15)) for a in (R.uniform(0, 6.28) for _ in range(6))])
    return mb, [((-.98, -.44, -.4), (.98, .44, .95)), ((-.44, -.98, -.4), (.44, .98, .95)), ((-.76, -.76, -.4), (.76, .76, .95)), ((-.90, -.10, .9), (-.68, .10, 2.4)), ((.68, -.10, .9), (.90, .10, 2.4)), ((-1.18, -.92, 2.2), (1.18, .92, 2.9))]
def trough_piece(R):
    """Vasca di pietra piena d'acqua per la fucina, con zoccoli, cannella di ferro su un palo, secchio e catena."""
    mb = MB(); L, D, h = 1.80, .86, .60
    with tint(mb, '#A89E90'):
        for sx in (-1, 1): boulder(mb, R, (sx*.62, 0, .02), (.26, .40, .12), .03)
    n = L3(44, 28, 16); sec = ((0, 0, .10, .45), (.02, .02, .30, .80), (0, 0, .52, .98), (-.02, -.02, .655, 1.12), (-.05, -.05, .69, 1.2), (-.15, -.15, .69, 1.15), (-.18, -.18, .655, .95), (-.20, -.20, .40, .40)); vs, us, cs = [], [], []
    for e, (dx, dy, z, c) in enumerate(sec):
        for i in range(n):
            t = 2*math.pi*(i+.5)/n; g = (abs(math.cos(t))**7+abs(math.sin(t))**7)**(-1/7); x, y = math.cos(t)*g, math.sin(t)*g; w = 1+.022*n3((x*5, y*5, z*7), 1.6, 4)+(R.uniform(-.008, .008) if e in (3, 4) else 0); p = Vector((x*(L/2+dx)*w, y*(D/2+dy)*w, z+(.018*n3((x*4, y*4, 2), 1.5) if 2 < e < 6 else 0))); vs.append(p); us.append(uv(PLASTER, tri_wave((p.x+p.y)/1.3), tri_wave(z/1.1+.1*e))); cs.append(c*R.uniform(.92, 1.05))
    with tint(mb, '#A79F93'): mb.add(vs, [(e*n+i, e*n+(i+1) % n, (e+1)*n+(i+1) % n, (e+1)*n+i) for e in range(len(sec)-1) for i in range(n)], us, cs, smooth=False)
    with tint(mb, '#5E97A6'): quad(mb, [(-L/2+.16, -D/2+.16, h), (L/2-.16, -D/2+.16, h), (L/2-.16, D/2-.16, h), (-L/2+.16, D/2-.16, h)], PLASTER, (.9, .95, 1.))
    with tint(mb, '#6FA0AC'): [mb.add([(x+math.cos(2*math.pi*k/10)*r_, y+math.sin(2*math.pi*k/10)*r_*.8, h+.004) for r_ in (a, a+.018) for k in range(10)], [(k, 10+k, 10+(k+1) % 10, (k+1) % 10) for k in range(10)], [uv(PLASTER, .5, .5)]*20, [1.5]*20, smooth=False) for x, y, a in ((.30, .05, .07), (.30, .05, .15), (.30, .05, .24))] if C.lod < 2 else None
    log(mb, R, (.30, D/2+.14, -.3), (.32, D/2+.13, 1.12), .085, .075, wob=.12)
    rod(mb, R, (.31, D/2+.16, .94), (.30, D/2-.16, .92)); rod(mb, R, (.30, D/2-.16, .93), (.30, D/2-.20, .80)); rod(mb, R, (.22, D/2-.02, 1.0), (.40, D/2-.02, 1.0))
    cord(mb, [Vector((.30, .23, .80)), Vector((.30, .15, .74)), Vector((.30, .08, .59))], .016, '#A9D6E0')
    pail(mb, R, -1.18, .05, '#4C8794'); pail(mb, R, 1.16, -.30)
    cushions_(mb, R, [(x, -D/2-.02, .05, R.uniform(.06, .11)) for x in (-.7, -.1, .75)]); tufts_at(mb, R, -.95, .95, -D/2-.20, -D/2-.05, 0, L3(22, 10, 4)); tufts_at(mb, R, -.95, .95, D/2+.05, D/2+.22, 0, L3(22, 10, 4))
    return mb, [((-L/2, -D/2, -.3), (L/2, D/2, h+.10)), ((.22, D/2+.04, -.3), (.40, D/2+.22, 1.1))]
SQUARE = {"well_roofed": well_roofed, "trough_stone": trough_piece, "garden_wall_250": garden_wall(1), "garden_wall_250_b": garden_wall(2), "garden_wall_250_c": garden_wall(3), "garden_wall_pillar": garden_wall_pillar}
