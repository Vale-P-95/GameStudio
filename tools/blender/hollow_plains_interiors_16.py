# Interni del porto dei Narrows (concept narrows-interni-concept.jpg, porto 09): loft delle reti, case con la galleria, casa delle conchiglie, capanna sotto lo scafo.
# Le stanze nascono gia' alle misure finali (docs/REGOLE.md 3.11): niente voce in SPACE. Tinte comuni al porto: verde mare, corallo, rosa di conchiglia, legno di deriva.
SEAG, CORAL, SHELLP, SAND_, AQUA = '#4C9A92', '#D8694A', '#E3B0A2', '#E9DCC0', '#8FBFB8'
GREYW = ('#9C8E7A', '#8C7F6E', '#AA9C86', '#837766', '#94866F')
POSTG, DEKN = '#8A775E', ('#8E6E50', '#9A7A5A', '#80624A', '#A68662', '#8A6C54')
SEAQ = (SEAG, '#EADFC6', '#D9764F', '#7FB4AC', '#E8D8B4', '#3E8580')
# ---------- il mare oltre i vetri
def sea_col(u, v, s=0.):
    """Colore del dipinto del mare in (u, v) da 0 a 1: cielo, nubi, falesie, orizzonte, acqua che luccica."""
    H = .50; mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a, b))
    if v > H:
        c = mix(hx('#DDEFEA'), hx('#62ACDC'), (v-H)/.45); k = n3((u*3.1+s*3, v*7.5, s), 1.)+.5*n3((u*8+s, v*16, s+4), 1.); c = mix(c, hx('#FFFBF0'), (k-.10)*3.2 if v > H+.06 else 0)
        for cx, w, h, a, b in ((-.02, .34, .30, '#7FA8A0', '#8FA878'), (1.04, .26, .20, '#93BCC0', '#A4BE9C')):
            t = abs(u-cx)/w; top = H+h*max(0, 1-t**1.7)*(1+.20*n3((u*13, s, 2), 1.))
            if t < 1 and v < top: c = mix(hx(a), hx(b), (v-H)/max(.01, top-H)*1.3-.35); c = tuple(q*(1+.35*n3((u*30, v*9, s), 1.)) for q in c)
        return c
    d = (H-v)/H; c = mix(hx('#9AD2DC'), hx('#1F7F9C'), d*1.15); c = tuple(q*(1+.30*n3((u*7/(d+.25), v*60/(d+.35), s), 1.)) for q in c)
    if n3((u*26/(d+.3), v*120/(d+.5), s+9), 1.) > .40-.24*math.exp(-((u-.58)/.15)**2): c = mix(c, hx('#FFFFFF'), .72)
    return c
def sea_pane(mb, w, h, seed=0, lit=1.):
    """Vetro col mare dipinto: maglia fitta, un colore per vertice."""
    WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True; nx, ny = max(12, round(w/.022)), max(12, round(h/.022)); s = (seed*.37) % 1
    try:
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(-w/2+w*i/nx, 0, h*j/ny) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], [uv(PLASTER, .4, .4)]*((nx+1)*(ny+1)), [sea_col(.15+.7*i/nx, .12+.80*j/ny, s) for j in range(ny+1) for i in range(nx+1)], smooth=False)
    finally: mb.sky = o
def sea_disc(mb, r, y=-.045, s=.3):
    """Lo stesso mare in un oblo'."""
    o = getattr(mb, 'sky', False); mb.sky = True; WINDOWS.append((mb.M @ Matrix.Translation((0, y, -r)), 1.7*r, 2*r)); N, K = 64, 22; V = [(0, y, 0)]+[(r*k/K*math.cos(6.2832*i/N), y, r*k/K*math.sin(6.2832*i/N)) for k in range(1, K+1) for i in range(N)]
    with glow(mb, '#FFFFFF'): mb.t = None; mb.add(V, [(0, 1+i, 1+(i+1) % N) for i in range(N)]+[(1+N*k+i, 1+N*k+N+i, 1+N*k+N+(i+1) % N, 1+N*k+(i+1) % N) for k in range(K-1) for i in range(N)], [uv(PLASTER, .4, .4)]*len(V), [sea_col(.5+.42*p[0]/r, .5+.42*p[2]/r, s) for p in V], smooth=False)
    mb.sky = o
def sea_panorama(mb, R, w, h, seed=5):
    """Lo stretto oltre la grande finestra, a piani distanti: cielo, falesie, mare a fasce, una vela. La profondita' si muove con chi cammina."""
    WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True; S = random.Random(seed); Q = uv(PLASTER, .4, .4)
    def grid(y, x0, x1, z0, z1, nx, nz, col): mb.add([(lerp(x0, x1, i/nx), y, lerp(z0(i/nx), z1(i/nx), j/nz)) for j in range(nz+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)], [Q]*((nx+1)*(nz+1)), [col(i/nx, j/nz) for j in range(nz+1) for i in range(nx+1)], smooth=False)
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b)); k_ = lambda v: (lambda u: v*h)
    with glow(mb, '#FFFFFF'):
        mb.t = None; HZ = .52; W = w*3.4
        def sky(u, v): c = mix('#E4F1EA', '#57A4DA', v*1.25); k = n3((u*7, v*5.5, seed), 1.)+.5*n3((u*17, v*13, seed+3), 1.); return mix(c, '#FFFBF0', (k-.06)*3.4*(v > .05))
        grid(3.4, -W/2, W/2, k_(HZ-.05), k_(1.75), 110, 44, sky)
        def cliff(y, x0, x1, side, H_, a, b, c):
            top = lambda u: h*(HZ+H_*max(.02, (1-(u if side < 0 else 1-u)**2.2))*(1+.30*n3((u*9, seed, y), 1.)+.12*n3((u*31, seed, y), 1.)))
            grid(y, x0, x1, k_(HZ-.10), top, 60, 12, lambda u, v: tuple(q*(1+.45*n3((u*34, v*4, y), 1.)) for q in (mix(a, b, v*1.2) if v < .84 else hx(c))))
        cliff(3.1, -W*.52, -W*.10, -1, .55, '#A9CBD0', '#86AEB4', '#94B49A'); cliff(3.0, W*.16, W*.52, 1, .40, '#B2D0D2', '#93B8BC', '#A6C0A4'); cliff(2.5, -W*.52, -W*.24, -1, .95, '#7E8E86', '#A09A84', '#7E9A58')
        for j in range(9):                                                                               # fasce d'acqua, dal fondo a riva
            y = 2.42-.17*j; z1 = HZ-.018-.080*j-.004*j*j; Wj = w*(1+y*.95); ph = j*1.9
            grid(y, -Wj/2, Wj/2, lambda u, z1=z1: h*(z1-.30), lambda u, z1=z1, ph=ph, j=j: h*(z1+(.004+.0022*j)*math.sin(u*(90-6*j)+ph)), 90, 5, lambda u, v, j=j: (lambda c: mix(c, '#B4E0E0', .42) if v > .9 and n3((u*24, j, 1), 1.) > .10 else c)(tuple(q*(1+.34*n3((u*22, v*2+j, seed), 1.)) for q in mix('#86C6D6', '#2489A4', j/8.))))
            for _ in range(20): u = S.gauss(.10, .13) if S.random() < .7 else S.uniform(-.5, .5); q = S.uniform(.006, .020)*(1+.12*j)*w*.6; zz = h*(z1-S.uniform(.005, .07)); mb.add([(u*Wj-q, y-.01, zz), (u*Wj, y-.01, zz-q*.22), (u*Wj+q, y-.01, zz), (u*Wj, y-.01, zz+q*.22)], [(0, 1, 2, 3)], [Q]*4, [hx('#FFFFFF')]*4, smooth=False)
        sx, sz, q = w*.52, h*(HZ-.09), h*.13; mb.add([(sx-q*.8, 2.02, sz+.02), (sx-q*.55, 2.02, sz-q*.18), (sx+q*.55, 2.02, sz-q*.18), (sx+q*.85, 2.02, sz+q*.06)], [(0, 1, 2, 3)], [Q]*4, [hx('#6E4A34')]*4, smooth=False)
        [mb.add([(sx+a*q, 2.01, sz+b*q) for a, b in P], [(0, 1, 2)], [Q]*3, [hx(c)]*3, smooth=False) for P, c in ((((-.52, .10), (.02, .10), (.02, 1.35)), '#F4E6CC'), (((.07, .10), (.62, .14), (.07, 1.1)), '#D9764F'))]
    mb.sky = o
# ---------- conchiglie, coralli, galleggianti, reti
def conch(mb, R, x, y, z, s=1., a=0, col='#EBC0AE'):
    """Grande conchiglia a spirale con spine e labbro rosa."""
    with put(mb, x, y, z+.085*s, a, s=s):
        P = []; rr = []
        for i in range(30): q = .885**i; t = .62*i; P.append((-.13+.30*(1-q)*.98, .085*q*math.cos(t), .085*q*math.sin(t))); rr.append(q)
        tube(mb, P, .080, .006, col, 14, PLASTER, 3); [rod(mb, P[i], tuple(Vector(P[i])+Vector((.01, .15*rr[i]*math.cos(.62*i), .15*rr[i]*math.sin(.62*i)))), .022*rr[i], tuple_hex(col, 1.06), .002, 7) for i in range(1, 15, 2)]
        soft(mb, (-.12, -.075, -.085), (.20, .10, .165), '#F3DACB', 2.2, .10, 16, 10); soft(mb, (-.115, -.112, -.060), (.115, .050, .105), '#D98472', 2.1, .06, 14, 8); rod(mb, (.15, 0, 0), (.26, 0, .0), .016, col, .003, 8)
def coral(mb, R, x, y, z, s=1., col='#EFC4B4'):
    def grow_(p, d, L, r, k):
        q = p+d*L; tube(mb, [p, p.lerp(q, .5)+Vector((R.gauss(0, .008), R.gauss(0, .008), 0))*s, q], r, r*.72, col, 7, PLASTER, 2)
        if k == 0: soft(mb, (q.x, q.y, q.z-r*.8), (r*1.9, r*1.9, r*1.7), tuple_hex(col, 1.08), 2, .05, 8, 5); return
        for i in range(R.choice((2, 2, 3))): grow_(q, (d+Vector((R.uniform(-.75, .75), R.uniform(-.6, .6), R.uniform(0, .4)))).normalized(), L*R.uniform(.62, .85), r*.74, k-1)
    for i in range(3): grow_(Vector((x+R.uniform(-.03, .03)*s, y+R.uniform(-.02, .02)*s, z)), Vector((R.uniform(-.6, .6), R.uniform(-.3, .3), 1)).normalized(), .07*s, .017*s, 3)
def scallop(mb, R, s=.10, col=SHELLP):
    """Valva a ventaglio nel piano XZ, cerniera in basso, coste rilevate."""
    f = lambda u, v: (lambda a, r: Vector((r*math.sin(a), -.20*s*math.sin(math.pi*min(1, v*.92))-.018*s*math.cos(u*62.8)*v, r*math.cos(a)*1.02)))(lerp(-1.25, 1.25, u), s*v*(1+.03*math.cos(u*62.8)))
    [sheet(mb, f, 30, 5, PLASTER, lambda u, v: tuple(q*(.72+.28*v)*(1 if (v*4) % 1 < .6 else .90)*(.93+.07*math.cos(u*62.8)) for q in hx(col)), lambda u, v: (.3+.3*u, .3+.3*v), flip=q) for q in (False, True)]; [box(mb, R, (sg*s*.10, -.02*s, .03*s), (s*.22, s*.08, s*.12), col, 0, bev=.002) for sg in (-1, 1)]
def cork(mb, R, c, col=CORAL, s=1., d=(1, 0, 0)):
    """Galleggiante di sughero dipinto, infilato sulla corda."""
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(Vector(c)) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); turn(mb, [(0, -.055*s, .7), (.036*s, -.055*s, .8), (.048*s, -.042*s, 1), (.050*s, 0, 1.02), (.048*s, .042*s, 1), (.036*s, .055*s, .85), (0, .055*s, .7)], col, reg=PLASTER, n=14); mb.M = o
def net_swag(mb, R, p, q, sg=.22, drop=.45, floats=5, col='#B7A27A', cols=(CORAL, '#EADFC6', CORAL, '#D9B48C')):
    """Festone di rete vera tra due punti, con la corda e i galleggianti."""
    p, q = Vector(p), Vector(q); L = (q-p).length; side_ = Vector((q.y-p.y, p.x-q.x, 0)); side_ = side_.normalized() if side_.length > .01 else Vector((0, -1, 0))
    f = lambda u, v: p.lerp(q, u)+Vector((0, 0, -sg*math.sin(math.pi*u)-drop*v*(math.sin(math.pi*u)**.55)*(.86+.14*math.sin(u*11))))+side_*(.03*math.sin(u*19)*v+.02*v); n, k = max(10, round(L/.075)), max(5, round(drop/.055))
    [tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0042, col=R.choice((col, tuple_hex(col, .88))), n=4, reg=PLASTER, k=1, caps=False) for i in range(n) for s_ in (0, 1)]; tube(mb, [f(i/16, 0) for i in range(17)], .012, col=ROPE, n=6, reg=PLASTER, k=1); tube(mb, [f(i/16, 1) for i in range(17)], .008, col=ROPE, n=5, reg=PLASTER, k=1)
    for i in range(floats): u = (i+.7)/(floats+.4); cork(mb, R, f(u, 0), cols[i % len(cols)], 1.15, (f(u+.02, 0)-f(u-.02, 0)))
    for i in range(floats-1): u = (i+1.1)/(floats+.4); cork(mb, R, f(u, 1), cols[(i+1) % len(cols)], .72, (f(u+.02, 1)-f(u-.02, 1)))
def p_swag(R, w=2., sg=.2, drop=.45, floats=5): mb = MB(); net_swag(mb, R, (-w/2, 0, 0), (w/2, 0, .04), sg, drop, floats); [lash(mb, (s_*w/2, 0, 0), .035, (0, 1, 0), 3) for s_ in (-1, 1)]; return mb
def p_net_sack(R, L=.75, r=.14, kind='cork'):
    """Sacca di rete appesa a un piolo, piena di galleggianti o conchiglie."""
    mb = MB(); f = lambda a, v: Vector((r*math.sin(math.pi*v**1.25)**.8*math.cos(a)+.004, -.15+r*math.sin(math.pi*v**1.25)**.8*math.sin(a), -.08-(L-.08)*v)); n, k = 14, 11
    [tube(mb, [f(6.2832*(i+((j+s_+i) % 2))/n, j/k) for j in range(k+1)], .0042, col='#B7A27A', n=4, reg=PLASTER, k=1, caps=False) for i in range(n) for s_ in (0, 1)]; rod(mb, (0, .02, 0), (0, -.17, .03), .014, '#7E6A54', reg=W_PAINT[1]); tube(mb, [(0, -.15, .02), (0, -.15, -.09)], .012, col=ROPE, n=6, reg=PLASTER)
    for i in range(9): a = 2.4*i; q = r*.45*(i % 3 > 0); c = (q*math.cos(a), -.15+q*math.sin(a), -L*(.42+.055*i)); cork(mb, R, c, (CORAL, '#EADFC6', '#5E9A92')[i % 3], 1.1, (R.gauss(0, 1), R.gauss(0, 1), 1)) if kind == 'cork' else soft(mb, (c[0], c[1], c[2]-.04), (.10, .08, .075), R.choice((SHELLP, '#F0E2CC', '#D9A08E')), 2.2, .12, 10, 7)
    return mb
# ---------- lanterna di bordo, tamburi, padelle
def ship_lantern(mb, R, x, y, z, s=1., metal=BRASS, base='#3E8078'):
    """Lanterna di bordo appoggiata in (x, y, z): base verde mare, vetro acceso, gabbia e cappello d'ottone, anello."""
    with put(mb, x, y, z, s=s):
        turn(mb, [(0, 0, .6), (.085, 0, .7), (.092, .018, 1), (.080, .040, .9), (.070, .060, 1)], base, reg=PLASTER, n=20); turn(mb, [(.074, .060, .8), (.084, .066, 1), (.074, .076, .9)], metal, reg=PLASTER, n=20)
        with glow(mb, '#FFFFFF'):
            mb.t = None; Z = ((.074, .062, '#A8440E'), (.110, .070, '#EE8420'), (.155, .072, '#FFE9A6'), (.200, .068, '#FFBE4A'), (.245, .056, '#B9520F')); n = 16; V = [(rr*math.cos(6.2832*i/n), rr*math.sin(6.2832*i/n), zz) for zz, rr, c in Z for i in range(n)]
            mb.add(V, [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in range(4) for i in range(n)], [uv(PLASTER, .4, .4)]*len(V), [hx(c) for _, _, c in Z for i in range(n)], smooth=True)
        turn(mb, [(.060, .240, .7), (.090, .246, 1), (.086, .258, 1), (.058, .285, 1), (.040, .315, .9), (.044, .330, 1), (.020, .345, 1), (0, .346, .9)], metal, reg=PLASTER, n=20, sm=1)
        for i in range(6): a = 1.0472*i; tube(mb, [(.082*math.cos(a), .082*math.sin(a), .066), (.090*math.cos(a), .090*math.sin(a), .155), (.080*math.cos(a), .080*math.sin(a), .250)], .0045, col=metal, n=5, reg=PLASTER, k=3)
        [ring_rod(mb, (0, 0, q), .088, .0045, metal, 24) for q in (.120, .195)]; ring_rod(mb, (0, 0, .392), .046, .007, metal, 20, 'y')
def _ship_hung(R, drop=.5, s=1.35, metal=BRASS, base='#3E8078'): mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop*.5), (0, 0, -drop+.02)], .010, col=ROPE, n=6, reg=PLASTER); lash(mb, (0, 0, -.03), .03, (0, 0, 1), 3, .008); ship_lantern(mb, R, 0, 0, -drop-.44*s, s, metal, base); return mb
p_ship_lantern = _hung(_ship_hung)
def port_lights(rm, R, Q, k=1., **c):
    for x, y, z, d in Q: rm.put(p_ship_lantern(R, d, **c), x, y, R.uniform(-20, 20), z, 'Ceiling', False); rm.light('omni', (x, y, z-d-.40), '#FFB45E', 1.7*k, 5.4)
def p_wave_drum(R, r=.40, d=.30, col='#8E5A3E'):
    """Tamburo da pescatori appeso: pelle tirata con l'onda dipinta, corde a zig-zag."""
    mb = MB(); tube(mb, [(-r*.5, -.02, r*.86), (0, -.04, r*1.42), (r*.5, -.02, r*.86)], .012, col=ROPE, n=6, reg=PLASTER); turn_y_at(mb, (0, -.02, 0), r, d, col); turn_y_at(mb, (0, -d+.02, 0), r*1.03, .055, '#D8C6A0'); turn_y_at(mb, (0, -d-.012, 0), r*1.0, .026, '#E9DCBE')
    for i in range(14): a, b = .4488*i, .4488*(i+.5); [rod(mb, (r*1.03*math.cos(a), -d+.03, r*1.03*math.sin(a)), (r*1.02*math.cos(q), -.05, r*1.02*math.sin(q)), .008, ROPE, n=5) for q in (b, b-.4488)]
    [ring_rod(mb, (0, y, 0), r*1.03, .012, ROPE, 36, 'y') for y in (-.05, -d+.045)]
    with put(mb, 0, -d+.004, -.10): wave_band(mb, R, -r*.80, r*.80, .02, r*.80, SEAG); wave_band(mb, R, -r*.72, r*.72, -.075, r*.48, '#7FB4AC')
    return mb
def p_floor_drum(R, r=.27, h=.40, paint=SEAG, wood='#9A6A46'):
    """Tamburo da terra: doghe, pelle risvoltata, corde, onda dipinta tutt'intorno, battente."""
    mb = MB(); turn(mb, [(0, .01, .5), (r*.92, .01, .7), (r*.98, .05, .9), (r*1.04, h*.5, 1), (r, h-.03, 1), (0, h-.03, .8)], wood, reg=W_PAINT[1], n=32, sm=1); turn(mb, [(r*1.05, h-.10, .7), (r*1.055, h-.02, 1), (r*1.0, h+.012, 1.05), (r*.5, h+.016, 1.02), (0, h+.012, 1)], '#E9DCBE', reg=PLASTER, n=32)
    rz = lambda z: r*(1.05-.10*abs(z/h-.5)); at_ = lambda a, z, o=.006: ((rz(z)+o)*math.cos(a), (rz(z)+o)*math.sin(a), z)
    for sg, c, z0 in ((1, paint, h*.42), (1, '#EADFC6', h*.33), (1, tuple_hex(paint, .8), h*.25)): tube(mb, [at_(6.2832*i/72, z0+.024*math.sin(9*6.2832*i/72+z0*20), .002) for i in range(73)], .010, col=c, n=5, reg=PLASTER, k=1)
    for i in range(12): a = .5236*i; [tube(mb, [at_(a, h-.09, .012), at_((a+b)/2, h*.5, .014), at_(b, .06, .012)], .007, col=ROPE, n=5, reg=PLASTER, k=2) for b in (a+.2618, a-.2618)]
    [ring_rod(mb, (0, 0, z), rz(z)+.012, .010, ROPE, 36) for z in (.055, h-.10)]; rod(mb, (-.10, -.05, h+.028), (.17, .07, h+.028), .011, '#B98A52', reg=W_PAINT[1]); soft(mb, (.19, .08, h+.008), (.065, .065, .055), CORAL, 2.2, .05, 10, 7); return mb
def pan_hung(mb, R, x, z, r=.17):
    """Padella di ghisa appesa per il manico legato di corda."""
    turn_y_at(mb, (x, -.035, z), r, .045, '#4A4643'); turn_y_at(mb, (x, -.082, z), r*.86, .004, '#2E2B2A'); ring_rod(mb, (x, -.080, z), r*.98, .010, '#5A5552', 30, 'y'); rod(mb, (x, -.05, z+r*.95), (x, -.05, z+r+.20), .017, '#4A4643'); rod(mb, (x, -.05, z+r+.10), (x, -.05, z+r+.26), .021, '#8A6342', reg=W_PAINT[1]); lash(mb, (x, -.05, z+r+.12), .024, (0, 0, 1), 3, .006); ring_rod(mb, (x, -.05, z+r+.30), .032, .006, ROPE, 16, 'y')
def p_pans(R, S=((-.30, .19), (.12, .16), (.44, .12))): mb = MB(); box(mb, R, (.07, -.02, .52), (1.05, .05, .09), '#7E6A54', 0, bev=.014); [(pan_hung(mb, R, x, .52-.32-r, r), rod(mb, (x, 0, .54), (x, -.10, .55), .010)) for x, r in S]; return mb
# ---------- stufa, letti, banchi
def p_port_stove(R, col='#CB8F82', pipe=2.4, side=-1, w=1.10, d=.84, h=.88):
    """Stufa del porto (concept): dado d'argilla rosa smussato dal tempo, bocca ad arco di ghisa con brace, pentolone, canna nera a gomito."""
    mb = MB(); S = lambda c, s, q=1., e=7: soft(mb, c, s, tuple_hex(col, q), e, .05, 28, 12, dark=.78)
    for sx in (-1, 1): S((sx*(w/2-.17), -d/2, 0), (.36, d, h-.04))
    S((0, -.13, 0), (w*.9, .26, h-.04)); S((0, -d/2, h-.30), (w+.02, d+.02, .30)); S((0, -d/2, 0), (w+.10, d+.10, .13), .90); S((0, -d/2, h-.06), (w+.10, d+.08, .09), 1.10, 6)
    with tint(mb, '#4A3428'): quad(mb, [(-w/2+.25, -.26, .1), (w/2-.25, -.26, .1), (w/2-.25, -.26, h-.2), (-w/2+.25, -.26, h-.2)], PLASTER, .5)
    r = w/2-.32; [box(mb, R, ((r+.035)*math.cos(a), -d-.015, .34+(r+.035)*math.sin(a)), (.075, .06, .10), '#4E4846', 2, Matrix.Rotation(-a, 4, 'Y'), .010) for a in (math.pi*(i+.5)/11 for i in range(11))]; [box(mb, R, (s_*(r+.035), -d-.015, .22), (.070, .06, .24), '#4E4846', 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, -d-.03, .105), (2*r+.20, .12, .05), '#4E4846', 0, bev=.012)
    with put(mb, 0, -.48, .125): embers(mb, R, .34, .34, 26, .06, .85); [pole(mb, R, (-.14, y, .05+z), (.14, y+.04, .06+z), .036, '#5A4234') for y, z in ((-.07, 0), (.06, 0), (0, .06))]
    with put(mb, 0, -.48, .18): flame(mb, R, .32, .24, 3)
    x = side*w*.30; tube(mb, [(x, -.22, h), (x, -.22, h+.62), (x, -.19, h+.84), (x, -.06, h+.93), (x, .10, h+.94)], .085, col='#3E3A3A', n=18, reg=PLASTER, k=5); [turn(mb, [(.092, -.03, .8), (.104, 0, 1), (.092, .03, 1)], '#4E4846', (x, -.22, z), n=20) for z in (h+.05, h+.50)]
    turn(mb, [(0, h+.04, .5), (.14, h+.045, .7), (.205, h+.13, 1), (.200, h+.22, 1), (.165, h+.27, .9), (.185, h+.295, 1.1), (.170, h+.30, 1)], '#4A4643', (-x*.75, -.44, 0), n=30, sm=2, reg=PLASTER); turn(mb, [(.180, h+.300, .9), (.120, h+.335, 1), (.03, h+.350, 1), (.028, h+.375, 1.1), (0, h+.38, 1)], '#5A5450', (-x*.75, -.44, 0), n=30, reg=PLASTER); [ring_rod(mb, (-x*.75+s_*.215, -.44, h+.21), .035, .008, '#3E3A3A', 14, 'y') for s_ in (-1, 1)]
    [soft(mb, (x*q, -.62, h+.035), (.085, .070, .068), '#E8C53A', 2, .03, 12, 8) for q in (.8, 1.12)]; [soft(mb, (R.uniform(-.5, .5)*w, -d-R.uniform(.02, .12), 0), (.09, .08, .06), R.choice(('#A99A8E', '#8E8680')), 2.6, .12, 9, 6) for _ in range(5)]; return mb
def p_port_bed(R, w=.98, L=1.95, cols=SEAQ, wood='#8E7356', throw=SEAG):
    """Letto di legno di mare lungo la parete, testata a sinistra: coperta a riquadri, cuscino corallo, plaid ai piedi."""
    mb = MB()
    with put(mb, -L/2, -w/2, 0, 90): patchwork_bed(mb, R, w, L, wood, cols); cushion(mb, (0, -.30, .70), .44, CORAL, -42, 10, .16); folded_stack(mb, R, .05, -L+.28, .66, 2, .62, .30, (throw, '#EADFC6'))
    for x, h in ((-L/2+.0, 1.12), (L/2-.0, .74)): [pole(mb, R, (x, y, 0), (x, y, h), .050, POSTG) for y in (-.03, -w+.03)]; [lash(mb, (x, y, h-.12), .058) for y in (-.03, -w+.03)]
    return mb
def p_window_ledge(R, w=2.7, d=.36, h=.90, n=3):
    """Mensola sotto la finestra con la scaffalatura bassa: libri, coralli, vasi."""
    mb = MB(); box(mb, R, (0, -d/2, h-.03), (w, d+.04, .065), '#8E7A5E', 0, bev=.020); box(mb, R, (0, -d/2, .40), (w-.1, d-.04, .04), '#7E6A52', 0, bev=.012); [box(mb, R, (lerp(-w/2+.05, w/2-.05, i/n), -d/2, h/2), (.07, d-.02, h-.04), '#7E6A52', 2, bev=.014) for i in range(n+1)]; box(mb, R, (0, -d/2, .05), (w-.08, d-.02, .05), '#7E6A52', 0, bev=.012)
    books(mb, R, -w/2+w/n+.10, -.20, .42, .55) if False else None; b = w/n
    for i in range(7): t = .035+.012*(i % 3); hh = .24+.03*(i*7 % 3); box(mb, R, (-w/2+b+.16+.062*i, -.19, .42+hh/2), (t, .19, hh), ('#8E4A3A', '#4E7E78', '#C9A25A', '#6E5A4A', '#A85E44')[i % 5], 2, Matrix.Rotation(.05*(i > 4)*(i-3), 4, 'Y'), .005)
    coral(mb, R, -w/2+b*.5, -.18, .42, 1.25, '#F0CDBE'); conch(mb, R, -w/2+b*1.75, -.20, .42, .8, 160); jar(mb, w/2-b*.72, -.18, .42, '#5E8A7A', .26, .10); jar(mb, w/2-b*.36, -.20, .42, '#A8603E', .20, .085); coil(mb, R, -w/2+b*.5, -.18, .08, .13, ROPE); m_ = w/2-b*.5; crock(mb, R, m_-.14, -.18, .08, .9, '#5E7A74'); crock(mb, R, m_+.16, -.18, .08, .8, '#B8754E'); reed_basket(mb, R, 'bowl', 0, -.18, .08, 1.05)
    return mb
def p_net_table(R, L=1.75, d=.74, h=.78):
    """Banco da rammendo: assi grosse, rete tirata sul bordo con i sugheri, navetta, coltello, rocchetti, lanterna accesa."""
    mb = MB(); [box(mb, R, (0, -d/2+(i-1)*d/3, h-.035), (L+R.uniform(-.03, .03), d/3-.008, .075), R.choice(('#8E6C4C', '#9A7856', '#806044')), 0, bev=.014) for i in range(3)]; [(box(mb, R, (sx*(L/2-.14), -d/2+sy*(d/2-.10), h/2-.04), (.11, .11, h-.08), '#7A5C42', 2, bev=.016), lash(mb, (sx*(L/2-.14), -d/2+sy*(d/2-.10), h-.16), .082)) for sx in (-1, 1) for sy in (-1, 1)]; box(mb, R, (0, -d/2, .22), (L-.3, .10, .07), '#7A5C42', 0, bev=.014)
    f = lambda u, v: (lambda q: Vector((-.05+.85*(u-.5)*(1+.12*v)+.05*math.sin(v*5), -d*.45-min(q, d*.55+.02)-.02*math.sin(u*9)*(q > d*.55), h+.012+.018*abs(math.sin(u*14+v*9)) if q <= d*.55+.02 else h-(q-d*.55-.02)*(.9+.1*math.sin(u*7)))))(v*(d*.55+.55)); n, k = 13, 16
    [tube(mb, [f(min(1, (i+((j+s_+i) % 2))/n), j/k) for j in range(k+1)], .0048, col=R.choice(('#B7A27A', '#A28E68')), n=4, reg=PLASTER, k=1, caps=False) for i in range(n) for s_ in (0, 1)]; [cork(mb, R, f(u, v)+Vector((0, -.03, .02)), c, 1., (1, .2, 0)) for u, v, c in ((.2, .98, CORAL), (.45, .86, '#EADFC6'), (.75, .99, CORAL), (.6, .45, CORAL), (.9, .74, '#EADFC6'))]
    needle(mb, R, -.58, -.44, h+.006, 24, .26); knife(mb, R, .52, -.52, h, 30); spool(mb, R, -.70, -.20, h, '#B08A5A', 1.2); spool(mb, R, -.52, -.14, h, SEAG, 1.0); coil(mb, R, .28, -.16, h, .10, ROPE); ship_lantern(mb, R, .64, -.20, h, 1.05); return mb
def harpoon(mb, R, x, L=2.0, kind=0, y=-.13):
    """Fiocina in piedi contro la rastrelliera, punta in alto."""
    rod(mb, (x, y-.10, .02), (x+R.uniform(-.02, .02), y, L-.30), .017, R.choice(('#9A7650', '#8A6844')), .015, 9, W_PAINT[1]); lash(mb, (x, y, L-.36), .020, (0, 0, 1), 5, .006); z = L-.32; c = '#6E7C84'; rod(mb, (x, y, z), (x, y, z+.14), .010, c)
    b = lambda P: [mb.add([(x+a, y+s_*.004, z+q) for a, q in P], [tuple(range(len(P)))[::-s_]], [uv(PLASTER, .3+a, .3+q) for a, q in P], [.8, 1.]*(len(P)//2)+[1.]*(len(P) % 2), smooth=False) for s_ in (-1, 1)]
    with tint(mb, c):
        if kind == 0: b([(-.040, .12), (0, .09), (.040, .12), (.030, .20), (0, .36), (-.030, .20)])
        elif kind == 1: [b([(dx-.008, .10), (dx+.008, .10), (dx+.006, .30), (dx+.020, .27), (dx, .36), (dx-.020, .27), (dx-.006, .30)]) for dx in (-.045, 0, .045)]; box(mb, R, (x, y, z+.11), (.12, .02, .022), None, 0, bev=.004)
        else: b([(-.012, .08), (.012, .08), (.030, .16), (.012, .20), (.026, .28), (0, .40), (-.012, .20)])
def p_harpoon_rack(R, w=1.9):
    """Rastrelliera del concept: remi dalla pala verde mare e fiocine, tenuti da due correnti legati."""
    mb = MB(); [pole(mb, R, (-w/2, -.075, z), (w/2, -.075, z), .034, '#7E6048', .06) for z in (.62, 1.52)]; [lash(mb, (x, -.075, z), .042, (1, 0, 0), 4) for x in (-w/2+.08, 0, w/2-.08) for z in (.62, 1.52)]; k = 8
    for i in range(k):
        x = lerp(-w/2+.14, w/2-.14, i/(k-1))
        if i in (0, 1, 3): oar(mb, R, (x, -.14, 1.96), (x+.01, -.24, .04), '#A07C54', ('#3E9A94', '#58ABA2', '#3E8580')[i % 3], .17)
        else: harpoon(mb, R, x, 1.98+.08*(i % 3), (0, 1, 2, 0, 1)[i % 5])
    return mb
def p_ice_barrel(R, r=.34, h=.80):
    """Botte col pescato nel ghiaccio."""
    mb = p_barrel(R, r, h)
    for i in range(34): a = 2.4*i; q = r*.80*(i/34)**.5; soft(mb, (q*math.cos(a), q*math.sin(a), h-.05+R.uniform(0, .03)), (.08, .07, .06), R.choice(('#CFE4E8', '#E6F1F0', '#B4D2DC')), 3.4, .14, 7, 5)
    for i in range(6):
        with put(mb, .11*math.cos(1.05*i), .11*math.sin(1.05*i), h+.035+.012*i, 60*i+R.uniform(-15, 15), 78): gold_fish(mb, R, 0, .10, .34, 0, R.choice(SILVER))
    return mb
def p_sea_chest(R, w=.92, d=.50, h=.46, cloth=True):
    mb = p_trunk(R, w, d, h, '#7A5638', '#5A4A3E', '#5A4A3E')
    if cloth: folded_stack(mb, R, -.05, -d/2, h+.02, 2, .52, .34, ('#E8DCC4', SEAG)); 
    return mb
def p_rope_coil(R, r=.26, k=6, col=ROPE):
    mb = MB(); [ring_rod(mb, (R.uniform(-.012, .012), R.uniform(-.012, .012), .024+.040*j), r*(1-.05*j)-.045*q, .023, tuple_hex(col, R.uniform(.88, 1.08)), 30) for j in range(k//2) for q in range(3)]; tube(mb, [(r, 0, .03), (r+.10, .06, .022), (r+.22, -.02, .022), (r+.34, .05, .022)], .021, col=col, n=8, reg=PLASTER); return mb
# ---------- guscio delle case del porto
def port_room(rm, R, X, Y, h, doors, wins=(), walls=None, sea=None, wood=POSTG, band=None, pane=sea_pane, paint=None, **k):
    """Stanza del porto. walls: gruppo -> ('assi', tinte) | ('intonaco', tinta) | ('sasso', tinte), '*' per gli altri; sea = (parete, t, larghezza, davanzale, altezza): grande apertura sul mare."""
    G = globals(); old = G['vale_plaster'], G['view'], G['gable_x']; walls = walls or {'*': ('assi', GREYW)}; cols = {g: v[1] for g, v in walls.items() if v[0] == 'intonaco'}; cols.setdefault('*', next(iter(cols.values()), '#A89880'))
    def skin(m, R, w, h_, col, wd, n, foot, dado, brace=True):
        g = next(q for q in rm.g if rm.g[q] is m); kind, c = walls.get(g, walls.get('*')); keep = [(d[1], .76) for d in doors if d[0] == g]+[(q[1], q[3]/2+.16) for q in wins if q[0] == g]; op = sea[1:] if sea and sea[0] == g else None; P = [(0, w, 0, h_)]
        if op: t, a, z, H = op; P = [(0, t-a/2, 0, h_), (t+a/2, w, 0, h_), (t-a/2, t+a/2, 0, z), (t-a/2, t+a/2, z+H, h_)]; keep.append((t, a/2+.06))
        for a, b, z0, z1 in P:
            if b-a < .05 or z1-z0 < .03: continue
            with put(m, a, 0, 0):
                if kind == 'assi': wall_planks_in(m, R, b-a, z1-z0, c, z0, .25, '#4A443C')
                elif paint and kind in paint: paint[kind](m, R, b-a, z1-z0, c, z0)
                elif kind == 'sasso': rubble_wall(m, R, b-a, h_, c, row=(.18, .30), wd=(.26, .56)) if not op else None
                else:
                    with tint(m, c): plaster_wall(m, R, b-a, z1, z0, foot=.80, st=.22)
        if dado and kind == 'intonaco':
            with tint(m, foot): stone_field(m, R, 0, w, -.10, dado, .10, row=(.17, .25), wd=(.26, .52), top_jag=.08)
        if kind == 'intonaco' or (paint and kind in paint): frame_in(m, R, w, h_, 0, n, wd, .15, brace)
        else: posts(m, R, w, h_, n, wd, .085, brace, keep)
        if band and kind == 'intonaco': [wave_band(m, R, .12, w-.12, z, .34, c_, [(t-q-.05, t+q+.05) for t, q in keep], -.036) for z, c_ in band]
        if op:
            t, a, z, H = op; [pole(m, R, (t+s_*(a/2+.07), -.06, -.02), (t+s_*(a/2+.07), -.06, h_), .10, wd, .06) for s_ in (-1, 1)]; pole(m, R, (t+a*.17, -.02, z), (t+a*.17, -.02, z+H), .070, wd, .05); pole(m, R, (t-a/2-.25, -.07, z+H+.04), (t+a/2+.25, -.07, z+H+.04), .085, wd, .05); [lash(m, (t+s_*(a/2+.07), -.06, z+H+.02), .115, k=4) for s_ in (-1, 1)]; box(m, R, (t, -.06, z-.03), (a+.2, .36, .07), tuple_hex(wd, 1.08), 0, bev=.018)
            with put(m, t, .10, z): sea_panorama(m, R, a, H)
            rod(m, (t-a/2-.34, -.20, z+H+.0), (t+a/2+.34, -.20, z+H+.0), .018, '#6E5A48'); [curtain(m, t+s_*(a/2+.04), z+H, .50, H+.10, '#58A79E', s_, -.21) for s_ in (-1, 1)]
    def gable(m, R, X_, y, h_, zr, sg, col, wd):
        g = next(q for q in rm.g if rm.g[q] is m); kind, c = walls.get(g, walls.get('*')); old[2](m, R, X_, y-sg*.03, h_, zr, sg, col, wd)      # un dito davanti al timpano del tetto
        if kind == 'tronchi':                                                                            # corsi di tronchi fino alla falda
            k = round((zr-h_-.1)/.20); q = (zr-h_)/max(1, k)
            for i in range(k-1): w = X_*(1-(i+.62)/k); [box(m, R, (e*w/2, y-sg*.045, h_+q*(i+.5)), (w-.008, .075, q-.018), R.choice(c), 0, bev=.026) for e in (-1, 1)]
            return
        if kind != 'assi': return
        n = round(2*X_/.25); zz = lambda x: max(h_+.01, zr-(zr-h_)*abs(x)/X_)
        for i in range(n):                                                                               # assi verticali fino alla falda
            a, b = lerp(-X_, X_, i/n)+.004, lerp(-X_, X_, (i+1)/n)-.004; V = [(a, y-sg*.045, h_), (b, y-sg*.045, h_), (b, y-sg*.045, zz(b)), (a, y-sg*.045, zz(a))]
            with tint(m, R.choice(c)): quad(m, V if sg > 0 else [V[q] for q in (1, 0, 3, 2)], W_PAINT[1], R.uniform(.86, 1.), [(0, .1), (0, .9), ((zz(b)-h_)/3.6+.05, .9), ((zz(a)-h_)/3.6+.05, .1)])
    G['vale_plaster'], G['view'], G['gable_x'] = skin, pane, gable
    try: return vale_room(rm, R, X, Y, h, doors, wins, wood, cols, **k)
    finally: G['vale_plaster'], G['view'], G['gable_x'] = old
def port_stairs(rm, R, F, X, Y, h, t, to, col=POSTG, w=.92):
    on_wall(rm, F, 'WallBack', p_stairs(R, 2.6, h, w, col), t, out=.06); rm.col.pop(); rm.info['stair'] = [[-X+t+1.32, Y-.54, 0], [-X+t-1.28, Y-.54, h], .88]; rm.exits += [dict(to=to, at=[-X+t-1.28, h, -(Y-.54)])]
def port_stair_head(rm, R, H, to, wood=POSTG, rz=0):
    """Sbocco della scala sul foro H: si scende dal lato +X, dal lato -X con rz = 180."""
    cx, cy = (H[0]+H[1])/2, (H[2]+H[3])/2; rm.put(p_stair_head(R, .95, 1.55, wood=wood), cx, cy, rz); rm.exits += [dict(to=to, at=[H[0]-.50 if rz else H[1]+.50, 0, -cy])]
# ---------- stanze
def nr_loft_room(R):
    """Casa di pescatori sopra il loft (riquadro sinistro del concept): finestra sul mare, stufa rosa, amaca, tamburo con l'onda."""
    rm = Room('nr_loft_room'); X, Y, h, zr = 3.4, 2.95, 2.40, 4.05; D = X+1.45
    F = port_room(rm, R, X, Y, h, [('WallFront', D, SEAG, '#7E6A54', 'outside')], [('WallFront', 1.5, .95, .95, .95, SEAG), ('WallLeft', 4.35, 1.0, .8, .85, SEAG)], {'*': ('assi', GREYW)}, ('WallBack', 2.75, 2.05, .96, 1.12), n=3, dado=0, floor='x', fcol=DEKN, top='y', zr=zr, planks=GREYW, ext='#7E7668')
    on_wall(rm, F, 'WallBack', p_port_stove(R, pipe=h), .78, out=.04); on_wall(rm, F, 'WallBack', p_window_ledge(R), 2.86, out=.10)
    m = MB(); conch(m, R, -.72, -.22, .98, 1.25, 20); conch(m, R, -.18, -.16, .98, .55, 200, '#F2D8C8'); coral(m, R, .22, -.20, .98, 1.1); ship_lantern(m, R, .78, -.18, .98, 1.1); plant(m, R, 1.12, -.18, .98, .75); on_wall(rm, F, 'WallBack', m, 2.86, 0, .10, False); rm.light('omni', (-X+3.64, Y-.45, 1.25), '#FFB45E', .9, 3.0)
    on_wall(rm, F, 'WallBack', p_swag(R, 1.35, .14, .42, 4), 2.10, 2.28, .20, False); on_wall(rm, F, 'WallBack', p_swag(R, 1.5, .22, .62, 4), 3.62, 2.36, .18, False); on_wall(rm, F, 'WallBack', p_net_sack(R, .95, .15), 4.75, 2.05, .05, False); on_wall(rm, F, 'WallBack', p_barrel(R, .28, .66), 6.15, out=.42); on_wall(rm, F, 'WallBack', p_shelf(R, .95, 2, .26, .36, '#7E6A54', fill_nets), 5.95, 1.25, .06, False)
    on_wall(rm, F, 'WallRight', p_wave_drum(R, .42, .30), 1.05, 1.62, .07, False); on_wall(rm, F, 'WallRight', p_pans(R), 2.35, 1.30, .08, False); on_wall(rm, F, 'WallRight', p_sea_chest(R), 1.75, out=.08); m = MB(); [hank(m, R, x, z, L_, c) for x, z, L_, c in ((-.18, 0, .50, ROPE), (.14, .04, .40, '#8FB0A8'))]; on_wall(rm, F, 'WallRight', m, 3.25, 1.75, .07, False)
    on_wall(rm, F, 'WallRight', p_port_bed(R, .98, 1.95), 4.65, out=.06); on_wall(rm, F, 'WallRight', p_net_sack(R, .70, .13, 'shell'), 3.72, 2.0, .06, False)
    rm.put(p_striped(R, 2.7, 1.85, (SEAG, '#E4D6B4', '#7FB4AC', '#E4D6B4', '#C9785A', '#E4D6B4')), .45, -.10, 0, .004, solid=False)
    m = p_round_table(R, .56, .74, '#8E6C4C'); bowl(m, -.18, .08, .74, .17, '#5E9AA8'); [loaf(m, R, -.18+.06*i-.06, .08+.03*i, .80, .20, 50*i, True) for i in range(3)]; clay_mug(m, R, .22, .20, .74, '#7E6A5A', 40); stub(m, R, .10, -.10, .74); plate(m, R, .16, -.30, .74, food='fish') if False else plate(m, R, .16, -.30, .74); conch(m, R, -.24, -.28, .74, .42, 60); rm.put(m, .40, -.10, 0, solid=.8)
    for a in (35, 155, 320): rm.put(p_stool(R, .19, .45, '#8A6A4C'), .40+.88*math.cos(math.radians(a)), -.10+.88*math.sin(math.radians(a)), a)
    on_wall(rm, F, 'WallLeft', p_hammock(R, 1.95, '#4F9A92', PLASTER), 3.05, 0, .60, True); on_wall(rm, F, 'WallLeft', p_shelf(R, 1.2, 2, .28, .38, '#7E6A54', fill_nets), 1.35, 1.15, .06, False); m = MB(); reed_basket(m, R, 'bowl', -.28, -.22, 0, 1.3); reed_basket(m, R, 'hive', .28, -.24, 0, 1.3); on_wall(rm, F, 'WallLeft', m, 1.1, out=.08)
    on_wall(rm, F, 'WallFront', p_fish_basket(R, .9), 2.65, out=.32); on_wall(rm, F, 'WallFront', p_bench(R, 1.2, .34, .44, '#8A6A4C'), 1.5, out=.08); m = MB(); folded_stack(m, R, -.25, -.18, .45, 3, .40, .28, SEAQ); on_wall(rm, F, 'WallFront', m, 1.5, 0, .08, False); rm.put(p_rope_coil(R), 1.75, 1.25, 30)
    port_lights(rm, R, ((.4, -.10, h+.05, .12), (2.2, 1.2, h+.05, .10), (-2.0, -1.3, h+.05, .10)), 1.0); rm.light('omni', (-X+.78, Y-1.15, .62), '#FF8A3A', 2.3, 4.8, True); return rm
def nr_net_store(R):
    """Magazzino delle reti al piano di sasso: rete enorme in lavorazione, ruota da funi, nasse, galleggianti di vetro."""
    rm = Room('nr_net_store'); X, Y, h = 3.2, 2.8, 2.85; D = X-1.0
    F = port_room(rm, R, X, Y, h, [('WallFront', D, SEAG, '#7E6A54', 'outside')], [('WallFront', 4.7, .95, 1.10, .95, SEAG), ('WallRight', 1.7, 1.0, 1.15, .9, SEAG)], {'*': ('sasso', ('#A49C98', '#948C8C', '#B2A89E', '#8A8488')), 'WallRight': ('assi', GREYW)}, wood='#7A6750', n=3, dado=0, floor='slab', fcol=('#9A948E', '#8A868A', '#A8A098', '#7E7A7E'), ext='#8A8488', planks=GREYW)
    on_wall(rm, F, 'WallBack', p_hung_net(R, 2.5, 2.12, 1.7), 2.0, out=.62, solid=False); rm.box((-X+.6, Y-.95, 0), (-X+3.4, Y, 1.6)); on_wall(rm, F, 'WallBack', p_rope_wheel(R), 4.45, out=.55); on_wall(rm, F, 'WallBack', p_shelf(R, 1.2, 3, .30, .42, '#7E6A54', fill_nets), 5.65, .75, .08)
    on_wall(rm, F, 'WallRight', p_net_table(R), 1.75, out=.08); rm.light('omni', (X-.45, Y-1.1, 1.25), '#FFB45E', 1.0, 3.2); rm.put(p_stool(R, .19, .45, '#8A6A4C'), X-1.25, Y-1.9, 20)
    on_wall(rm, F, 'WallRight', p_harpoon_rack(R, 1.7), 4.05, out=.06); on_wall(rm, F, 'WallLeft', p_traps(R), 1.15, out=.55); on_wall(rm, F, 'WallLeft', p_ice_barrel(R), 2.75, out=.46); on_wall(rm, F, 'WallLeft', p_barrel(R, .33, .78), 3.55, out=.45)
    [on_wall(rm, F, 'WallLeft', p_net_sack(R, L_, .15, k), t, 2.15, .05, False) for t, L_, k in ((3.05, .85, 'cork'), (3.75, .70, 'shell'), (2.35, .75, 'cork'))]; on_wall(rm, F, 'WallFront', p_swag(R, 1.9, .22, .55, 6), 5.0, 2.45, .12, False)
    for x, y, d_, r, c in ((-1.0, -.6, .42, .17, '#4E9A78'), (-.62, -.95, .62, .13, '#5E9AB0'), (-1.42, -.85, .55, .15, '#7FB45E'), (1.6, .5, .40, .16, '#4E9AA0')): rm.put(p_glass_float(R, d_, r, c), x, y, 0, h-.12, 'Ceiling', False)
    rm.put(p_net_heap(R, .46), .95, -.35, 30, solid=.8); rm.put(p_rope_coil(R, .28, 6, '#8FA89A'), -1.7, .55, 200); rm.put(p_rope_coil(R, .24, 6), 1.45, -1.95, 60); on_wall(rm, F, 'WallFront', p_crate(R, .52, .34, None), 3.55, out=.42); rm.put(p_striped(R, 1.5, .85, ('#4C8A84', '#D9CBA8', '#B8614A', '#D9CBA8')), -X+D-.0-2*(D-X), -Y+.85, 0, .004, solid=False)
    port_lights(rm, R, ((-.4, .25, h-.12, .22), (1.5, -.9, h-.12, .26), (-1.9, -1.4, h-.12, .24)), 1.05); return rm
def nr_drum_house(R):
    """Casa rosa di sinistra: la bottega del tamburaio, con pelli tese, cerchi e colori."""
    rm = Room('nr_drum_house'); X, Y, h = 3.1, 2.8, 2.80; D = X+.55; PK = '#DBA496'
    F = port_room(rm, R, X, Y, h, [('WallFront', D, SEAG, '#6E5844', 'outside')], [('WallFront', 1.45, 1.05, 1.05, 1.0, SEAG), ('WallLeft', 3.6, 1.05, .95, .95, SEAG)], {'*': ('intonaco', PK), 'WallBack': ('intonaco', '#CF9486')}, wood='#74604A', band=((1.02, '#F0E2CC'), (.90, SEAG)), n=3, dado=.40, foot='#B0A498', floor='x', fcol=DEKN, ext='#A89C92', planks=('#8E7458', '#9C8062', '#80684E'))
    port_stairs(rm, R, F, X, Y, h, 4.45, 'nr_drum_up', '#74604A')
    on_wall(rm, F, 'WallBack', p_work_bench(R, 2.1), 1.30, out=.06); [on_wall(rm, F, 'WallBack', p_wave_drum(R, r, .20, c), t, z, .06, False) for t, z, r, c in ((.62, 1.85, .30, '#4C8A84'), (1.42, 1.98, .36, '#A8563E'), (2.22, 1.80, .27, '#C99A4A'))]
    m = MB(); box(m, R, (0, -.03, 0), (1.5, .05, .08), '#7E6A54', 0, bev=.014)                      # cerchi di legno curvato appesi
    [(ring_rod(m, (x, -.07-.02*i, -r-.02), r, .013, c, 34, 'y'), rod(m, (x, 0, .02), (x, -.13, .03), .010)) for i, (x, r, c) in enumerate(((-.50, .24, '#C9A06A'), (-.48, .17, '#B08650'), (.05, .28, '#D2AE7A'), (.55, .20, '#B98C56')))]; on_wall(rm, F, 'WallRight', m, 3.35, 2.1, .05, False)
    on_wall(rm, F, 'WallRight', p_shelf(R, 1.4, 2, .30, .42, '#74604A', fill_pigments), 3.35, .75, .06); on_wall(rm, F, 'WallRight', p_sea_chest(R), 4.75, out=.08); on_wall(rm, F, 'WallRight', p_net_sack(R, .7, .13), 4.65, 2.0, .05, False)
    on_wall(rm, F, 'WallLeft', p_hide_rolls(R), 5.05, out=.40) if False else on_wall(rm, F, 'WallRight', p_hide_rolls(R), 2.15, out=.42); on_wall(rm, F, 'WallLeft', p_port_stove(R, '#8FB0A6', h), 1.25, out=.04); on_wall(rm, F, 'WallLeft', p_bench(R, 1.3, .34, .44, '#8A6A4C'), 3.6, out=.08)
    rm.put(p_wavy_rug(R, 1.35, 1.05), -.45, .0, 0, .004, solid=False); rm.put(p_floor_drum(R, .30, .46), -.95, .22, 0); rm.put(p_floor_drum(R, .24, .38, CORAL, '#7E5A40'), -.35, .32, 40); rm.put(p_floor_drum(R, .20, .52, '#C9973E', '#8E6A48'), -1.32, -.32, 80); rm.put(p_stool(R, .19, .42, '#8A6A4C'), .22, -.18, 20)
    on_wall(rm, F, 'WallFront', p_floor_drum(R, .33, .62, '#7A5E8A', '#A87850'), 1.35, out=.48); on_wall(rm, F, 'WallFront', p_barrel(R, .28, .66), .55, out=.42); on_wall(rm, F, 'WallFront', p_swag(R, 1.5, .16, .35, 5), 1.45, 2.42, .12, False); wood_curls(rm.g['Base'], R, -1.6, 1.2, 1.2, .7, 26)
    port_lights(rm, R, ((-.6, .1, h-.12, .22), (1.75, -.9, h-.12, .24)), 1.0); rm.light('omni', (-X+1.15, -Y+1.25, .62), '#FF8A3A', 2.1, 4.6, True); return rm
def nr_drum_up(R):
    """Piano alto della casa rosa: camera con due letti; la porta della galleria coperta da' sulla casa accanto."""
    rm = Room('nr_drum_up'); X, Y, h, zr = 3.1, 2.8, 2.30, 3.95; H = (-1.45, .10, 1.77, 2.72)
    F = port_room(rm, R, X, Y, h, [('WallRight', Y+.70, SEAG, '#6E5844', 'nr_salt_up')], [('WallFront', 1.5, .95, .85, 1.0, SEAG), ('WallFront', 4.6, .95, .85, 1.0, SEAG), ('WallLeft', 3.7, .95, .85, .95, SEAG)], {'*': ('intonaco', '#E8C6B4'), 'WallBack': ('intonaco', '#DDB0A2')}, wood='#74604A', band=((.72, SEAG),), n=4, dado=0, floor='x', fcol=('#A6886A', '#94775C', '#B29474', '#8A6E54'), top='y', zr=zr, planks=('#8E7458', '#9C8062', '#80684E'), hole=H, ext='#A89C92')
    port_stair_head(rm, R, H, 'nr_drum_house', '#74604A')
    on_wall(rm, F, 'WallLeft', p_port_bed(R, 1.0, 1.95), 1.20, out=.06); on_wall(rm, F, 'WallLeft', p_boat_bed(R), 4.45, out=.62) if False else on_wall(rm, F, 'WallLeft', p_port_bed(R, .92, 1.80, ('#C96A4E', '#EADFC6', '#D9A64A', '#E8D8B4', '#8E5A48', '#DCCBA8'), '#7E6448', '#C9973E'), 3.55, out=.06)
    rm.put(p_rug_oval(R, 1.35, .95, (SEAG, '#E9DCC0', CORAL)), .75, -.65, 0, .004, solid=False); rm.put(p_floor_drum(R, .27, .40), .75, -.60, 15); rm.put(p_floor_cushion(R, .60, CORAL, '#F0E2CC'), 1.45, -.25, 30); rm.put(p_floor_cushion(R, .58, SEAG, '#F0E2CC'), .15, -1.15, 80)
    on_wall(rm, F, 'WallBack', p_sea_chest(R, 1.0), 4.55, out=.06); on_wall(rm, F, 'WallBack', p_toy_boats(R, 1.3), 4.55, 1.35, .05, False); on_wall(rm, F, 'WallBack', p_shell_mirror(R), 3.75, 1.5, .05, False); on_wall(rm, F, 'WallBack', p_big_jar(R, .75, .27, '#5E8A84'), 5.75, out=.40)
    on_wall(rm, F, 'WallRight', p_wave_drum(R, .30, .18, '#C99A4A'), 1.1, 1.55, .06, False); on_wall(rm, F, 'WallRight', p_washbench(R), 1.15, out=.08); on_wall(rm, F, 'WallRight', p_net_sack(R, .65, .12, 'shell'), 2.35, 1.95, .05, False); on_wall(rm, F, 'WallRight', p_boot_rack(R), 5.05, out=.10)
    on_wall(rm, F, 'WallFront', p_window_ledge(R, 1.7, .32, .62, 2), 3.05, out=.10); m = MB(); conch(m, R, -.45, -.16, .66, .8, 10); coral(m, R, .10, -.16, .66, .9, '#E8A48E'); ship_lantern(m, R, .55, -.16, .66, 1.); on_wall(rm, F, 'WallFront', m, 3.05, 0, .10, False); rm.light('omni', (0, -Y+.5, 1.0), '#FFB45E', .9, 3.)
    rm.put(p_shell_mobile(R), .75, -.65, 0, h+.10, 'Ceiling', False); port_lights(rm, R, ((1.7, .6, h+.05, .10), (-1.3, -.2, h+.05, .10)), 1.0); return rm
def nr_salt_house(R):
    """Casa di destra: la cucina del salatore, con sale, pesce appeso, barili e stufa azzurra."""
    rm = Room('nr_salt_house'); X, Y, h = 3.2, 2.75, 2.75; D = X-.60
    F = port_room(rm, R, X, Y, h, [('WallFront', D, CORAL, '#7E6A54', 'outside')], [('WallFront', 4.85, 1.05, 1.05, 1.0, CORAL), ('WallRight', 2.6, 1.05, .95, .95, CORAL)], {'*': ('intonaco', '#EAD6B4'), 'WallLeft': ('intonaco', '#9CC2BC')}, wood='#806A50', band=((1.06, '#5E9A9A'),), n=3, dado=.46, foot='#A8A09A', floor='slab', fcol=('#B0A296', '#A0948C', '#BCB0A2', '#968C88'), ext='#A89C92', planks=('#A08A6C', '#8E785C', '#AC9676'))
    port_stairs(rm, R, F, X, Y, h, 4.65, 'nr_salt_up', '#806A50')
    on_wall(rm, F, 'WallBack', p_port_stove(R, '#6E9EA6', h, w=1.25), .95, out=.04); on_wall(rm, F, 'WallBack', p_pans(R), 2.05, 1.25, .06, False); on_wall(rm, F, 'WallBack', p_cuke_table(R, 1.0, .62, .80), 2.15, out=.06) if False else on_wall(rm, F, 'WallBack', p_barrel(R, .28, .66), 2.05, out=.40)
    m = MB(); fish_rail(m, R, (-1.05, -.22, 0), (1.05, -.22, .03), 8, SILVER+('#C98A6A',), .40); on_wall(rm, F, 'WallLeft', m, 2.4, 2.25, .02, False); on_wall(rm, F, 'WallLeft', p_gut_table(R), 2.35, out=.08); on_wall(rm, F, 'WallLeft', p_ice_barrel(R, .33, .76), .85, out=.46); on_wall(rm, F, 'WallLeft', p_wave_tub(R, '#5E9A9A'), 3.85, out=.50)
    on_wall(rm, F, 'WallRight', p_pickle_shelf(R), 1.45, 1.10, .05, False) if False else on_wall(rm, F, 'WallRight', p_blue_dresser(R, 1.2, 1.9, '#5E9A94'), 4.15, out=.06)
    rm.put(p_striped(R, 2.3, 1.5, ('#D8694A', '#EADFC6', '#E3B0A2', '#EADFC6', '#5E9A94', '#EADFC6')), .05, -.25, 0, .004, solid=False)
    m = p_table(R, 1.5, .85, .76, '#9A7A58'); plate(m, R, -.40, -.12, .76); bowl(m, .05, .10, .76, .17, '#D8694A'); [soft(m, (.05+.06*math.cos(a), .10+.06*math.sin(a), .80), (.08, .07, .065), '#E8C53A', 2, .03, 11, 7) for a in (0, 2.1, 4.2)]; clay_mug(m, R, .48, -.20, .76, '#5E9A94', 20); jug(m, R, .45, .18, .76, '#C9B48E', .24, 200); loaf(m, R, -.42, .20, .76, .28, 20); rm.put(m, .05, -.25, 0)
    [rm.put(p_stool(R, .19, .45, '#8E6E4E'), x, y, a) for x, y, a in ((-.40, -.92, 10), (-.30, .43, 30), (1.05, -.20, 0))]
    on_wall(rm, F, 'WallRight', tied_sack_(R, 1.), 3.12, out=.38)
    on_wall(rm, F, 'WallRight', p_swag(R, 1.7, .18, .40, 5), 2.6, 2.4, .12, False); on_wall(rm, F, 'WallFront', p_fish_basket(R, 1.), .55, out=.42); on_wall(rm, F, 'WallFront', p_sea_chest(R), 4.85, out=.08); on_wall(rm, F, 'WallRight', p_big_jar(R, .8, .29, '#C97A5A'), 2.4, out=.42)
    port_lights(rm, R, ((.05, -.25, h-.12, .20), (-1.8, .2, h-.12, .24)), 1.05); rm.light('omni', (-X+.95, Y-1.2, .62), '#FF8A3A', 2.3, 5., True); return rm
def tied_sack_(R, s=1.): mb = MB(); tied_sack(mb, R, 0, 0, s, ROPE) if False else (soft(mb, (0, 0, 0), (.50*s, .46*s, .62*s), '#D9CBAE', 3., .07, 22, 12), soft(mb, (0, 0, .58*s), (.20*s, .18*s, .16*s), '#CDBE9E', 2.2, .14, 14, 8), ring_rod(mb, (0, 0, .60*s), .085*s, .012, ROPE, 18), soft(mb, (.18*s, -.26*s, 0), (.30, .22, .035), '#F2EEE6', 2.2, .15, 14, 5)); return mb
def nr_salt_up(R):
    """Piano alto del salatore: camera verde acqua, letto a barca, angolo per scrivere le rotte; la galleria coperta torna alla casa rosa."""
    rm = Room('nr_salt_up'); X, Y, h, zr = 3.2, 2.75, 2.35, 3.95; H = (-1.35, .20, 1.72, 2.67)
    F = port_room(rm, R, X, Y, h, [('WallLeft', Y-.70, SEAG, '#7E6A54', 'nr_drum_up')], [('WallFront', 3.2, 1.0, .85, 1.0, CORAL), ('WallRight', 1.8, 1.0, .85, .95, CORAL)], {'*': ('intonaco', '#A9CBC2'), 'WallBack': ('intonaco', '#94BDB6')}, wood='#806A50', band=((.72, '#F0E6D0'),), n=4, dado=0, floor='y', fcol=('#B29A78', '#A08866', '#BEA684', '#96805E'), top='x', zr=zr, planks=('#A08A6C', '#8E785C', '#AC9676'), hole=H, ext='#A89C92')
    port_stair_head(rm, R, H, 'nr_salt_house', '#806A50')
    on_wall(rm, F, 'WallRight', p_boat_bed(R, 2.0, 1.15, (CORAL, '#EADFC6', '#D9A64A', SEAG, '#E2D2AE'), '#D8694A', '#8A6A4C'), 4.1, out=.70); on_wall(rm, F, 'WallRight', p_net_drape(R, 1.7, .60), 4.1, 1.95, .05, False)
    on_wall(rm, F, 'WallBack', p_wave_wardrobe(R), 5.55, out=.06); on_wall(rm, F, 'WallBack', p_sea_chest(R, .95), 4.35, out=.06); on_wall(rm, F, 'WallBack', p_framed_boat(R), 4.35, 1.40, .04, False); on_wall(rm, F, 'WallBack', p_big_jar(R, .75, .27, '#D8694A'), .75, out=.40)
    rm.put(p_wavy_rug(R, 1.35, 1.0), .35, -.35, 0, .004, solid=False); m = p_table(R, 1.15, .62, .76, '#9A7A58'); ship_lantern(m, R, -.40, .12, .76, 1.05); sheets(m, R, .10, -.05, .76, 3); quill(m, R, .35, .10, .76); conch(m, R, .42, -.14, .76, .5, 40); on_wall(rm, F, 'WallFront', m, 3.2, out=.50); rm.light('omni', (-.4, -Y+.7, 1.2), '#FFB45E', .9, 3.); rm.put(p_stool(R, .19, .45, '#8E6E4E'), .15, -1.55, 10)
    on_wall(rm, F, 'WallFront', p_coast_map(R), 5.05, 1.25, .05, False); on_wall(rm, F, 'WallFront', p_shelf(R, 1.0, 2, .26, .36, '#806A50', fill_linen), 1.15, 1.05, .05, False); on_wall(rm, F, 'WallFront', p_boot_rack(R), 1.15, out=.10); on_wall(rm, F, 'WallFront', p_sea_chest(R, .85, cloth=False), 5.05, out=.08)
    on_wall(rm, F, 'WallLeft', p_net_sack(R, .75, .13), 3.35, 1.95, .05, False); on_wall(rm, F, 'WallLeft', p_wave_drum(R, .28, .16, '#5E9A94'), 4.35, 1.5, .06, False); m = MB(); [oar(m, R, (x, -.12, 1.85), (x+.05, -.30, .04), tip=c) for x, c in ((-.12, CORAL), (.14, '#EADFC6'))]; on_wall(rm, F, 'WallLeft', m, .55, 0, .04)
    rm.put(p_shell_mobile(R), -1.2, -.9, 0, h+.10, 'Ceiling', False); port_lights(rm, R, ((.4, -.3, h+.05, .10), (-1.9, .7, h+.05, .10)), 1.0); return rm
def p_shell_counter(R, L=2.1, d=.66, h=.94):
    """Banco delle conchiglie: fronte a ventagli murati, vassoi con conchiglie e coralli, bilancia."""
    mb = MB(); box(mb, R, (0, -d/2, h-.035), (L+.12, d+.12, .07), '#8E6C4C', 0, bev=.020); box(mb, R, (0, -d/2+.02, h/2-.03), (L-.04, d-.08, h-.08), '#7E6048', 2, bev=.010); box(mb, R, (0, -d+.02, .06), (L, .06, .12), '#6E523C', 0, bev=.012)
    with tint(mb, '#D9C3B0'): quad(mb, [(-L/2+.04, -d+.045, .12), (L/2-.04, -d+.045, .12), (L/2-.04, -d+.045, h-.08), (-L/2+.04, -d+.045, h-.08)], PLASTER, .9)
    n = round(L/.17)
    for j in range(5):
        for i in range(n+(j % 2)): 
            with put(mb, lerp(-L/2+.10, L/2-.10, (i+(0 if j % 2 else .5))/n), -d+.030, .13+.148*j): scallop(mb, R, .115, R.choice(('#E3B0A2', '#F0DCC8', '#D9968A', '#EBC8B4', '#C98478')))
    for i, x in enumerate((-.72, -.18, .36)):
        box(mb, R, (x, -d/2-.02, h+.02), (.48, .40, .04), '#A8835A', 0, bev=.008); [box(mb, R, (x, -d/2-.02+s_*.20, h+.045), (.50, .03, .07), '#8E6C4C', 0, bev=.006) for s_ in (-1, 1)]
        if i == 0: [conch(mb, R, x-.12+.24*(k % 2), -d/2-.12+.20*(k//2), h+.04, .48, 70*k, ('#EBC0AE', '#F2DCCB', '#D99A86', '#E9CDB0')[k]) for k in range(4)]
        elif i == 1: [coral(mb, R, x-.13+.13*k, -d/2-.02, h+.04, .8, ('#EFC4B4', '#D8694A', '#F0E2CC')[k]) for k in range(3)]
        else:
            for k in range(12):
                with put(mb, x-.18+.12*(k % 4), -d/2-.10+.13*(k//4), h+.052, R.uniform(0, 360), R.uniform(-80, -66)): scallop(mb, R, .085, R.choice(('#E3B0A2', '#F0DCC8', '#D9968A')))
    pan_scale(mb, R, .83, -d/2, h); return mb
def p_shell_shelves(R, w=1.8, n=4, d=.28, gap=.40):
    mb = MB(); [box(mb, R, (s_*(w/2), -d/2, n*gap/2), (.06, d, n*gap+.1), '#8E6C4C', 2, bev=.012) for s_ in (-1, 1)]
    for j in range(n):
        z = j*gap+.03; box(mb, R, (0, -d/2, z), (w, d, .035), '#9A7856', 0, bev=.010); x = -w/2+.18; k = j
        while x < w/2-.12:
            k += 1; q = (k*3+j) % 5
            if q == 0: conch(mb, R, x, -d/2, z+.02, .62, R.uniform(-30, 30), R.choice(('#EBC0AE', '#E9CDB0', '#D99A86')))
            elif q == 1: coral(mb, R, x, -d/2, z+.02, .95, R.choice(('#EFC4B4', '#D8694A', '#F0E2CC')))
            elif q == 2: jar(mb, x, -d/2, z+.02, R.choice(('#5E9A94', '#C97A5A', '#E0D2B4')), .24, .09)
            elif q == 3: bottle(mb, x, -d/2, z+.02, R.choice(('#5E9AB0', '#6EA87A')), .24, .05); bottle(mb, x+.10, -d/2+.03, z+.02, '#C9A25A', .18, .04)
            else:
                for i in range(3):
                    with put(mb, x+.05*i-.05, -d/2+.06-.05*i, z+.02, R.uniform(-12, 12), -14): scallop(mb, R, .15, R.choice(('#E3B0A2', '#F0DCC8', '#D9968A')))
            x += .30
    return mb
def shell_wall(m, R, w, z, gaps=(), step=.21):
    """Fregio di ventagli murati nell'intonaco."""
    n = round((w-.3)/step)
    for i in range(n+1):
        x = lerp(.15, w-.15, i/n)
        if any(a < x < b for a, b in gaps): continue
        with put(m, x, -.045, z+(.03 if i % 2 else 0)): scallop(m, R, .115 if i % 2 else .14, ('#F2E2D2', '#E3A898', '#EBC8B4', '#D08C80')[i % 4])
def nr_shell_shop(R):
    """Casa delle conchiglie, piano terra: banco di ventagli, scaffali di conchiglie e coralli, pesce di giornata."""
    rm = Room('nr_shell_shop'); X, Y, h = 3.2, 2.9, 2.80; D = X+.75
    F = port_room(rm, R, X, Y, h, [('WallFront', D, SEAG, '#7E6A54', 'outside')], [('WallFront', 1.6, 1.05, 1.05, 1.05, SEAG), ('WallLeft', 3.0, 1.05, .95, .95, SEAG)], {'*': ('intonaco', '#D9968C'), 'WallBack': ('intonaco', '#E6B4A6')}, wood='#86705A', n=3, dado=.44, foot='#CDBFB6', floor='x', fcol=('#A88C6C', '#967A5C', '#B49878', '#8C7054'), ext='#B8ACA2', planks=('#B49A80', '#A08870', '#C2A88C'))
    for g, gaps in (('WallBack', ()), ('WallRight', ()), ('WallLeft', ((2.2, 3.8),))):
        x, y, rz, W = F[g]
        with put(rm.g[g], x, y, 0, rz): shell_wall(rm.g[g], R, W, 2.28, gaps)
    port_stairs(rm, R, F, X, Y, h, 4.65, 'nr_shell_up', '#86705A')
    on_wall(rm, F, 'WallBack', p_shell_shelves(R, 2.0, 4), 1.35, .45, .06); rm.put(p_shell_counter(R), -X+1.55, Y-1.45, 0)
    on_wall(rm, F, 'WallRight', p_dresser(R, 1.10, 1.95), 3.9, out=.06); on_wall(rm, F, 'WallRight', p_ice_barrel(R), 5.05, out=.46); on_wall(rm, F, 'WallRight', p_wave_drum(R, .26, .16, SEAG), 5.0, 1.65, .06, False); on_wall(rm, F, 'WallRight', p_big_jar(R, .85, .30, '#5E9A94'), 2.75, out=.42)
    m = MB(); fish_rail(m, R, (-.85, -.20, 0), (.85, -.20, .02), 6, SILVER, .38); on_wall(rm, F, 'WallLeft', m, 1.25, 2.15, .02, False); on_wall(rm, F, 'WallLeft', p_gut_table(R, 1.4), 1.25, out=.08); on_wall(rm, F, 'WallLeft', p_bench(R, 1.2, .36, .44, '#8A6A4C'), 3.0, out=.08)
    rm.put(p_rug_round(R, 1.05, ('#D9968C', '#F0E2CC', SEAG, '#E8CDB4')), .45, -.75, 0, .004, solid=False); m = p_round_table(R, .48, .70, '#8E6C4C'); conch(m, R, .0, .0, .70, 1.05, 30); [scallop_flat(m, R, x, y, .70, a) for x, y, a in ((-.28, -.18, 20), (.26, -.22, 80), (.22, .26, 200))]; stub(m, R, -.26, .20, .70); rm.put(m, .45, -.75, 0, solid=.8); rm.put(p_stool(R, .19, .45, '#8A6A4C'), 1.15, -.95, 0); rm.put(p_stool(R, .19, .45, '#8A6A4C'), .85, -1.42, 40)
    on_wall(rm, F, 'WallFront', p_fish_basket(R, .9), 2.75, out=.36); on_wall(rm, F, 'WallFront', p_sea_chest(R, .95, cloth=False), 1.55, out=.08); m = MB(); conch(m, R, -.2, -.25, .48, .7, 190); coral(m, R, .22, -.25, .48, 1.); on_wall(rm, F, 'WallFront', m, 1.55, 0, .08, False); on_wall(rm, F, 'WallFront', p_swag(R, 1.6, .16, .36, 5), 1.6, 2.42, .12, False); on_wall(rm, F, 'WallFront', p_net_sack(R, .8, .14, 'shell'), 5.45, 2.05, .05, False); on_wall(rm, F, 'WallFront', p_barrel(R, .29, .68), 5.75, out=.42)
    [rm.put(p_shell_mobile(R), x, y, a, h-.12, 'Ceiling', False) for x, y, a in ((-1.9, -.6, 0), (1.9, -.1, 70))]; port_lights(rm, R, ((-.35, -.35, h-.12, .22), (2.0, -1.4, h-.12, .22), (-1.9, .4, h-.12, .20)), 1.05); return rm
def scallop_flat(mb, R, x, y, z, a, s=.11):
    with put(mb, x, y, z+.012, a, -76): scallop(mb, R, s, R.choice(('#E3B0A2', '#F0DCC8', '#D9968A')))
def nr_shell_up(R):
    """Piano a sbalzo della casa delle conchiglie: camera di madreperla sotto il tetto ripido."""
    rm = Room('nr_shell_up'); X, Y, h, zr = 3.3, 2.9, 2.20, 4.45; H = (-.10, 1.45, 1.87, 2.82)
    F = port_room(rm, R, X, Y, h, [], [('WallFront', 1.65, .95, .80, .95, SEAG), ('WallFront', 4.95, .95, .80, .95, SEAG), ('WallLeft', 1.45, .95, .80, .95, SEAG), ('WallRight', 4.35, .95, .80, .95, SEAG)], {'*': ('intonaco', '#E9D3CC'), 'WallBack': ('intonaco', '#D9BCC0')}, wood='#86705A', n=4, dado=0, floor='y', fcol=('#BCA284', '#AA9072', '#C8AE90', '#9E8468'), top='y', zr=zr, planks=('#DDB4A8', '#CFA296', '#E6C2B2', '#C8968C'), hole=H, ext='#B8ACA2')
    port_stair_head(rm, R, H, 'nr_shell_shop', '#86705A', 180); rm.info['spawn'] = [H[0]-.75, .05, -1.9]
    for g, gaps in (('WallBack', ()), ('WallRight', ()), ('WallLeft', ())):
        x, y, rz, W = F[g]
        with put(rm.g[g], x, y, 0, rz): shell_wall(rm.g[g], R, W, 1.92, ((.9, 2.0),) if g == 'WallLeft' else ((3.8, 4.9),) if g == 'WallRight' else gaps)
    on_wall(rm, F, 'WallLeft', p_wave_bed(R), 3.55, out=.70); on_wall(rm, F, 'WallLeft', p_window_ledge(R, 1.6, .32, .62, 2), 1.45, out=.10); m = MB(); conch(m, R, -.4, -.16, .66, .8, 20); ship_lantern(m, R, .45, -.16, .66, 1.); on_wall(rm, F, 'WallLeft', m, 1.45, 0, .10, False); rm.light('omni', (-X+.5, -Y+1.2, 1.0), '#FFB45E', .9, 3.)
    on_wall(rm, F, 'WallBack', p_wave_wardrobe(R), 5.65, out=.06); on_wall(rm, F, 'WallBack', p_shell_mirror(R), 4.55, 1.35, .05, False); on_wall(rm, F, 'WallBack', p_washbench(R), 4.55, out=.08); on_wall(rm, F, 'WallBack', p_big_jar(R, .7, .25, '#D9968C'), .65, out=.40)
    on_wall(rm, F, 'WallRight', p_shell_shelves(R, 1.3, 3), 2.55, .55, .06); on_wall(rm, F, 'WallRight', p_sea_chest(R, 1.0), 4.35, out=.08)
    rm.put(p_rug_round(R, 1.2, ('#C98A94', '#F4E8DA', '#8FBFB8', '#E8CDB4')), .75, -.55, 0, .004, solid=False); rm.put(p_tea_table(R), .75, -.55, 0); rm.put(p_floor_cushion(R, .60, '#8FBFB8', '#F4E8DA'), 1.55, -.45, 20); rm.put(p_floor_cushion(R, .60, '#D9968C', '#F4E8DA'), .55, -1.38, 100); on_wall(rm, F, 'WallFront', p_bench(R, 1.5, .36, .42, '#8A6A4C'), 3.3, out=.08); m = MB(); [cushion(m, (x, -.16, .43), .40, c, -14, a, .13) for x, c, a in ((-.42, SEAG, 6), (.05, '#E3B0A2', -8), (.48, '#EADFC6', 4))]; on_wall(rm, F, 'WallFront', m, 3.3, 0, .08, False)
    on_wall(rm, F, 'WallFront', p_swag(R, 1.8, .16, .32, 5), 3.3, 2.05, .12, False); [rm.put(p_shell_mobile(R), x, y, a, h+.15, 'Ceiling', False) for x, y, a in ((.75, -.55, 0), (-1.7, -1.6, 50))]; port_lights(rm, R, ((1.9, .9, h+.05, .06), (-1.1, .2, h+.05, .06)), 1.05); return rm
def nr_hull_cabin(R):
    """Capanna sotto lo scafo (riquadro destro del concept): coste curve, oblo' sul mare, banco delle reti, letto nell'alcova."""
    rm = Room('nr_hull_cabin'); X, Y, H = 3.5, 2.55, 3.40; b = rm.g['Base']; marsh_deck(rm, R, X, Y, ('#8E6C4A', '#9A7856', '#806042', '#A6845E')); hull_in(rm, R, X, Y, H, ('#8A6544', '#7E5A3C', '#96704C', '#755438'), '#B0885A', '#7E5A3C'); rm.box((-X-.3, -Y-.3, -.2), (X+.3, Y+.3, 0)); rm.box((-X-.3, Y-.25, 0), (X+.3, Y+.3, H)); rm.box((-X-.3, -Y-.3, 0), (X+.3, -Y+.25, H)); [rm.box((min(s_*X, s_*(X+.3)), -Y, 0), (max(s_*X, s_*(X+.3)), Y, H)) for s_ in (-1, 1)]
    [rm.box((-X, min(s_*hull_y(z+.2, 0, Y, H, X), s_*Y), z), (X, max(s_*hull_y(z+.2, 0, Y, H, X), s_*Y), z+.4)) for z in (1.75, 2.15, 2.55, 2.95) for s_ in (-1, 1)]; hy = lambda z, x: hull_y(z, x, Y, H, X)
    xd = -.95; m = rm.g['WallFront']; yd = hy(2.05, xd)-.06
    with put(m, xd+.72, -yd, 0, 180): door_in(m, R, .72, .98, 1.96, SEAG, False, '#7E5C3E'); [box(m, R, (.72+s_*.67, .20, 1.0), (.10, .56, 2.14), '#7E5C3E', 2, bev=.016) for s_ in (-1, 1)]; box(m, R, (.72, .18, 2.14), (1.52, .54, .12), '#8A6444', 0, bev=.018)
    m = rm.g['WallBack']; xo, zo, ro = .55, 1.60, .46; yo = hy(zo+ro*.8, xo)-.10
    with put(m, xo, yo, 0): turn_y_at(m, (0, .24, zo), ro+.10, .30, '#8A6444'); sea_disc_at(m, zo, ro); [seg(m, R, ((ro+.07)*math.cos(a), -.10, zo+(ro+.07)*math.sin(a)), ((ro+.07)*math.cos(a+.41), -.10, zo+(ro+.07)*math.sin(a+.41)), (.16, .15), '#B0885A', .02) for a in (.3927*i for i in range(16))]; [soft(m, ((ro+.08)*math.cos(a), -.185, zo+(ro+.08)*math.sin(a)-.018), (.040, .026, .036), BRASS, 2, 0, 9, 6) for a in (.7854*i+.2 for i in range(8))]; rod(m, (-ro-.12, -.22, zo+ro+.10), (ro+.22, -.22, zo+ro+.10), .013, BRASS); curtain(m, ro+.02, zo+ro+.10, .34, 1.15, '#58A79E', 1, -.22)
    rm.put(p_harpoon_rack(R, 1.9), -2.25, hy(1.75, -2.25)-.02, 0); rm.put(p_net_table(R, 1.75), -.65, hy(1.2, -.7)-.10, 0); rm.light('omni', (-.05, hy(1.2, 0)-.50, 1.25), '#FFB45E', 1.2, 3.4); rm.put(p_stool(R, .19, .45, '#8A6A4C'), -.35, .82, 20)
    m = MB(); [hank(m, R, x, 0, L_, c) for x, L_, c in ((-.40, .50, ROPE), (-.14, .42, '#8E7A5A'), (.12, .52, '#6E9A92'))]; rm.put(m, -.75, hy(2.0, -.7)-.03, 0, 1.98, 'WallBack', False); rm.put(p_net_sack(R, .75, .14), -.25, hy(2.1, -.2)-.02, 0, 2.05, 'WallBack', False)
    # l'alcova: cassone, materasso, trapunta a scacchi, mensola coi libri, grande costa curva davanti
    yb = hy(.9, 2.6)-.06; L, W = 2.05, 1.02; m = MB(); box(m, R, (0, -W/2, .21), (L, W, .40), '#7E5A3E', 0, bev=.018); [(box(m, R, (x, -W-.012, .21), (.62, .03, .27), '#9A7048', 0, bev=.012), soft(m, (x, -W-.04, .20), (.05, .035, .035), BRASS, 2, 0, 9, 6)) for x in (-.68, 0, .68)]; soft(m, (0, -W/2, .38), (L-.06, W-.05, .20), '#EFE4CC', 5, .02, 28, 8)
    with put(m, .30, -W/2, .04, -90): quilt(m, W-.24, 1.30, .54, SEAQ, (6, 8), .28, .12)
    cushion(m, (-.72, -.52, .66), .50, '#F0E6D0', -58, -90, .16); cushion(m, (-.70, -.28, .68), .42, '#EADFC6', -56, -80, .14); cushion(m, (-.56, -.46, .68), .34, SEAG, -52, -84, .12); folded_stack(m, R, .74, -W/2, .60, 2, .36, .66, (SEAG, '#7FB4AC')); rm.put(m, 2.36, yb, 0)
    m = MB(); box(m, R, (0, -.14, 0), (1.5, .26, .04), '#9A7048', 0, bev=.012); [box(m, R, (x, -.10, -.09), (.05, .18, .16), '#7E5A3E', 2, bev=.010) for x in (-.6, .6)]; ship_lantern(m, R, -.35, -.14, .02, .95); [box(m, R, (.02+.0, -.14, .045+.05*i), (.30-.02*i, .20, .045), c, 0, Matrix.Rotation(.1*i, 4, 'Z'), .006) for i, c in enumerate(('#8E4A3A', '#4E7E78', '#C9A25A'))]; conch(m, R, -.62, -.14, .02, .55, 30); plant(m, R, .52, -.14, .02, .6); rm.put(m, 2.36, hy(1.55, 2.4)-.0, 0, 1.38, 'WallBack', False); rm.light('omni', (2.0, yb-.55, 1.55), '#FFB45E', 1.0, 3.)
    g_ = rm.g['WallBack']; ya = yb-W-.05; P = [Vector((1.26, ya, 0)), Vector((1.18, ya, .55)), Vector((1.20, ya, 1.15)), Vector((1.42, ya+.03, 1.75)), Vector((1.90, ya+.10, 2.20)), Vector((2.55, ya+.22, 2.42)), Vector((3.15, ya+.34, 2.40))]; [seg(g_, R, a_-(b_-a_)*.05, b_+(b_-a_)*.05, (.15, .17), '#A87E52', .025) for a_, b_ in zip(P, P[1:])]; [lash(g_, q, .105, (P[2]-P[1]) if i == 0 else (P[4]-P[3]), 4) for i, q in enumerate((P[1].lerp(P[2], .5), P[3].lerp(P[4], .5)))]
    rm.put(p_rug_round(R, 1.0, (SEAG, '#E9DCC0', '#7FB4AC', CORAL)), .55, -.35, 0, .016, solid=False)
    rm.put(p_sea_chest(R), 2.65, -.55, 200); rm.put(p_barrel(R, .36, .82), -2.95, -.30); rm.put(p_ice_barrel(R, .36, .80), -2.25, -1.25); rm.put(p_barrel(R, .33, .72), -2.95, -1.05); m = MB(); reed_basket(m, R, 'bowl', 0, 0, 0, 1.5); rm.put(m, -1.72, -1.62); rm.put(p_rope_coil(R, .27), -2.4, .35, 20); rm.put(p_rope_coil(R, .24, 6, '#8E7A5A'), 1.35, .60, 120)
    m = p_crate(R, .50, .30, None); [knife(m, R, x, y, .035, a) for x, y, a in ((-.05, 0, 70), (.08, .05, 100))]; rm.put(m, 1.0, -hy(.5, 1.0)+.45, 8); m = MB(); [oar(m, R, (x, .10*i, 1.62-.05*i), (x-.10, .30, .04), tip=c) for i, (x, c) in enumerate(((-.10, CORAL), (.12, '#EADFC6')))]; rm.put(p_stick_barrel(R), 1.95, -hy(.6, 1.95)+.50); rm.put(p_boot_rack(R), 2.75, -hy(.6, 2.75)+.30, 180)
    for x, y, d in ((-1.75, .05, .62), (.45, -.10, .50), (2.1, -.20, .62)): rm.put(p_ship_lantern(R, d), x, y, 0, H-.12, 'Ceiling', False); rm.light('omni', (x, y, H-d-.55), '#FFB45E', 1.7, 4.8)
    rm.put(p_swag(R, 1.6, .20, .45, 5), -1.7, -.55, 20, H-.55, 'Ceiling', False)
    for s_, g in ((-1, 'WallLeft'), (1, 'WallRight')):                                                    # tavolato scuro dietro le paratie: nessuno spiraglio sul vuoto
        for z0, z1 in ((0, 1.2), (1.2, 2.2), (2.2, H)): box(rm.g[g], R, (s_*(X+.10), 0, (z0+z1)/2), (.04, 2*max(abs(hy(z0+.02, X)), abs(hy(z1-.05, X)))+.10, z1-z0), '#4E3828', 1, bev=0)
    rm.exits += [dict(to='outside', at=[xd, 0, yd-.12])]; rm.info = dict(size=[2*X, 2*Y, H], spawn=[xd, .05, yd-.62], cam='corner', sky=2.2); rm.ampia = True; return rm
def sea_disc_at(m, z, r):
    with put(m, 0, 0, z): sea_disc(m, r, -.07)
ROOMS.update({f.__name__: f for f in (nr_loft_room, nr_net_store, nr_drum_house, nr_drum_up, nr_salt_house, nr_salt_up, nr_shell_shop, nr_shell_up, nr_hull_cabin)})
THEME_OF.update(nr_loft_room='inn', nr_net_store='store', nr_drum_house='store', nr_drum_up='bed', nr_salt_house='inn', nr_salt_up='bed', nr_shell_shop='store', nr_shell_up='bed', nr_hull_cabin='bed')
