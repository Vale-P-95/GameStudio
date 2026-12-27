# ---------- botteghe (tavola 1). Ogni funzione ritorna (MB, scatole di collisione). Fronte verso -Y, origine al centro a terra.
SLATE, STRAW = '#6B7078', '#D8B35A'
def bakery(R):
    mb = MB(); r, H = 2.55, 2.45; hatch = 238
    with tint(mb, '#EAD9B5'): drum(mb, R, r, -.4, H+.3)
    drum_stones(mb, R, r, -.5, .42, .10, skip=[(262, 298, -1, 2.3)]); drum_stones(mb, R, r, .42, H, .06, keep=.58, row=(.24, .3), wd=(.35, .6), skip=[(258, 302, -1, 9), (218, 258, .6, 9), (-30, 35, -1, 9)], inset=.01)
    with on_drum(mb, r+.05, 280): door(mb, R, 1.1, 2.0)
    with on_drum(mb, r-.12, hatch, .95):
        with put(mb, 0, -.10, 0): niche(mb, R, 1.5, 1.0, .42, '#A8774A', arch=False)
        if C.lod == 0:                                                                            # pani in fila sul ripiano dentro
            plank(mb, R, (0, .20, .52), (1.44, .22, .03)); [_disc(mb, R, -.56+.28*i, .19, z, .10, .11, c) for z in (.03, .54) for i, c in enumerate(('#C98A48', '#B87438', '#D9A560', '#C08040', '#B87438'))]
        plank(mb, R, (0, -.52, -.04), (1.9, .62, .09))
        for sg in (-1, 1): log(mb, R, (sg*.80, -.14, -.1), (sg*.80, -.14, 1.15), .07, wob=.1); log(mb, R, (sg*.7, -.15, -.62), (sg*.7, -.70, -.08), .045, wob=.1)
        log(mb, R, (-1.0, -.16, 1.08), (1.0, -.16, 1.08), .08, wob=.1); heap(mb, R, -.45, -.52, .03, .6, .3, '#C98A45', 7, .15); heap(mb, R, .35, -.52, .03, .5, .3, '#B8722F', 6, .13)
        roof_face(mb, R, lambda u, v: Vector((lerp(-1.1, 1.1, u), lerp(-1.05, -.05, v), 1.12+.42*v)), 'shingle', '#A9834F', su=.3, sv=.36, T=.05)
    with on_drum(mb, r+.45, 335):                                                                # forno a cupola
        with tint(mb, '#C9825A'): lathe(mb, rounded([(1.18, -.3, .6), (1.20, .55, .85), (1.12, 1.05, 1.), (.88, 1.52, 1.), (.50, 1.85, 1.), (0, 1.98, 1.)]), PLASTER, n=L3(40, 13, 8), wob=.05, seed=4)
        stone_field_ring = L3(16, 11, 8)
        for i in range(stone_field_ring):
            with put(mb, 0, 0, -.25, 360*i/stone_field_ring), put(mb, 0, -1.14, 0): stone(mb, R, -.24, 0, .48, R.uniform(.62, .74), .13)
        with put(mb, .0, -1.04, .78):
            n = L3(7, 5, 4); niche(mb, R, .70, .56, .6, '#C9825A', fire=True); embers(mb, R, 0, .24, .02, .5, .4, 16, .26)
            for i in range(n):
                a = 180*(i+.5)/n
                with put(mb,   .40*math.cos(math.radians(a)), -.02, .08+.46*math.sin(math.radians(a)), 0, 0, 90-a), tint(mb, '#B5683A'): stone(mb, R, -.14, 0, .28, .20, .18)
            with put(mb, 0, -.02, -.03, 0, -90): stone(mb, R, -.55, -.1, 1.1, .5, .11)
    
    with tint(mb, '#D9BE86', False): roof_face(mb, R, cone_f(r+.80, .10, H-.05, 2.55, lambda v: (1-v)**.92), 'thatch', curved=3, T=.22)
    log(mb, R, (0, 0, H+2.2), (.06, .03, H+2.95), .10, .07, wob=.2)
    with on_drum(mb, 2.62, 268, H+.62):                                                           # occhio della soffitta: abbaino di paglia
        with tint(mb, '#EAD9B5'): mb.add([(.50*math.cos(math.pi*i/8), 0, .50*math.sin(math.pi*i/8)) for i in range(9)]+[(-.50, 0, -.35), (.50, 0, -.35)], [(10, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)], [uv(PLASTER, .3+.05*i, .5) for i in range(11)], [.95]*11, smooth=False)
        with put(mb, 0, -.02, .06): round_win(mb, R, .25)
        with tint(mb, '#D9BE86', False), put(mb, 0, 0, 0, 90): roof_face(mb, R, lambda u, v: Vector((lerp(-.32, 1.35, v), .72*math.cos(math.pi*u), -.12+.80*math.sin(math.pi*u)+.18*v)), 'thatch', T=.10, su=.3)
    with on_drum(mb, r+.05, 203, .10): grate(mb, R)
    with put(mb, 1.25, .75, H+.4): round_chimney(mb, R, .52, 2.75, .40)
    with put(mb, -.10, -r-.95, 0): merge(mb, basket(R, .30, .34)); heap(mb, R, 0, 0, .26, .3, .3, '#C98A45', 6, .13)
    merge(mb, pot(R, 1.2, True), -2.75, -1.35); merge(mb, pot(R, .95), -2.35, -1.85); tufts(mb, R, [(2.2*math.cos(a)*1.3, 2.2*math.sin(a)*1.3) for a in (.8, 1.9, 3.0, 3.6)])
    return mb, [((-1.9, -1.9, -.5), (1.9, 1.9, 4.2)), ((-2.55, -.95, -.5), (2.55, .95, 2.6)), ((-.95, -2.55, -.5), (.95, 2.55, 2.6)), ((1.75, -2.4, -.5), (3.75, -.3, 1.8)), ((-2.6, -2.95, .8), (-.9, -2.0, 1.05))]
def sooty(mb, n0, c, r0, r1, k=.24):
    """Fuliggine: scurisce i vertici da n0 in poi verso il punto c (coordinate dell'edificio), piena entro r0 e nulla oltre r1; sale piu' che scendere."""
    for i in range(n0, len(mb.v)):
        d = Vector(mb.v[i])-c; d.z *= .55 if d.z > 0 else 1.2; t = min(1, max(0, (d.length+.35*n3((mb.v[i][0]*1.5, mb.v[i][1]*1.5, mb.v[i][2]*1.5), 1.)-r0)/(r1-r0))); q = lerp(k, 1, t*t*(3-2*t))
        mb.c[i] = tuple(a*q for a in mb.c[i]) if isinstance(mb.c[i], (tuple, list)) else mb.c[i]*q
def voussoirs_front(mb, R, r, z, y, n, h=.24):
    """Arco di conci visto solo dal fronte, faccia a y."""
    for i in range(n):
        an = 180*(i+.5)/n; W = math.pi*(r+h*.4)/n
        with put(mb, r*math.cos(math.radians(an)), y, z+r*math.sin(math.radians(an)), 0, 0, 90-an): stone(mb, R, -W/2, 0, W, h*R.uniform(.92, 1.12), .20)
def coal_bed(mb, R, x, y, z, a, b, h):
    """Mucchio di carboni: cupola incandescente al centro e scura al bordo, coperta di pezzi accesi e spenti."""
    n, m = L3(24, 14, 8), L3(6, 4, 2); P_, F, U, K = [], [], [], []
    for j in range(m+1):
        for i in range(n):
            t = j/m; q = 2*math.pi*i/n; P_.append((x+a*t*math.cos(q), y+b*t*math.sin(q), z+h*(1-t*t)*(1+.25*n3((math.cos(q)*t*3, math.sin(q)*t*3, 5), 1.4)))); U.append(uv(LITC, .25+.6*t, .5)); K.append((1.25, lerp(.72, .10, t**.8), lerp(.22, .02, t)))
    F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(m) for i in range(n)]
    with fired(True): mb.add([(px, py, z+(pz-z)*.82) for px, py, pz in P_], F, U, K)
    N = L3(125, 46, 13)
    for i in range(N):                                                                            # pezzi grossi e irregolari, disposti a spirale perche' coprano tutto
        t = math.sqrt((i+.5)/N)*1.08; q = i*2.39996+R.uniform(-.3, .3); hot = R.random() < 1.10-t*.95; s_ = R.uniform(.055, .115)*(1.1-.35*t)*L3(1, 1.25, 1.9)*min(1, a/.4+.25)
        col = R.choice(('#FFA030', '#FF6A18', '#F0480E')) if hot and t < .75 else R.choice(('#D8380C', '#9E2A10')) if hot else R.choice(('#2B2422', '#40332E', '#1E1A1A'))
        with tint(mb, col), fired(hot): chunk(mb, R, (x+a*t*math.cos(q), y+b*t*math.sin(q), z+h*max(0, 1-t*t)+s_*.25), (s_*R.uniform(1.0, 1.7), s_*R.uniform(.9, 1.3), s_*R.uniform(.8, 1.15)), False, C.lod == 0)
def ember_glow(mb, n0, c, r, k=(1.9, .75, .15)):
    """Alone caldo: schiarisce d'arancio i vertici da n0 in poi vicino alla brace c."""
    for i in range(n0, len(mb.v)):
        d = (Vector(mb.v[i])-c).length
        if d < r: g = (1-d/r)**1.6; q = mb.c[i]; mb.c[i] = tuple(a+g*b for a, b in zip(q, k))
def ripple(mb, R, P_, z, deep='#2C6676', lit='#8FCFD6', cx=0, cy=0):
    """Specchio d'acqua a increspature: P_(u, v) -> (x, y) dentro la vasca; chiaro sulle creste e lungo il bordo."""
    a, b = hx(deep), hx(lit); nu, nv = L3(26, 13, 5), L3(16, 8, 3); vs, cs, us = [], [], []
    for i in range(nu+1):
        for j in range(nv+1):
            u, v = i/nu, j/nv; x, y = P_(u, v); w = math.sin(math.hypot(x-cx, y-cy)*15+n3((x*2, y*2, 0), 1.3, 3)*3); q = n3((x*3.2, y*5.5, 1), 1.2, 5); e = max(0, 1-min(u, 1-u, v, 1-v)*9) if C.lod < 2 else .3; k = min(1, max(0, .22+.55*q+.22*w*math.exp(-math.hypot(x-cx, y-cy)*1.6)+.45*e)); vs.append((x, y, z+.007*w+.006*q)); cs.append(tuple(lerp(c, d, k) for c, d in zip(a, b))); us.append(uv(PLASTER, .5, .5))
    ot, mb.t = getattr(mb, 't', None), None; mb.add(vs, [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)], us, cs, smooth=False); mb.t = ot
def smithy(R):
    mb = MB(); x0, x1, y0, y1, H = -2.6, 3.0, -2.0, 2.0, 2.6; dk = '#8E827A'
    with tint(mb, dk):
        with put(mb, x1, y1, 0, 180): stone_wall(mb, R, x1-x0, H)
        with put(mb, x0, y1, 0, -90): stone_wall(mb, R, y1-y0, H)
        for px, py, rz, w in ((x0, y1-.02, 0, x1-x0), (x0+.02, y0, 90, y1-y0)):                      # facce interne
            n0 = len(mb.v)
            with put(mb, px, py-.02 if rz == 0 else py, 0, rz): plaster_wall(mb, R, w, H, 0, foot=.55)
            sooty(mb, n0, Vector((-1.35, 1.2, 1.3)), .9, 3.0)
        with put(mb, x0, y0, 0): stone_wall(mb, R, .55, H)
        with put(mb, x0+.55, y0, 0, 90): stone_wall(mb, R, .6, H, back_=True)
    with put(mb, x0-.35, -.3, 0):                                                                # camino rastremato, piu' alto della casa
        with tint(mb, '#57504B'): drum(mb, R, 1.0, -.4, 6.4, .56, n=L3(16, 11, 7), foot=.7)
        with tint(mb, '#7F766E'): drum_stones(mb, R, 1.0, -.4, 6.3, .09, row=(.24, .38), wd=(.36, .62), r1=.56); drum_stones(mb, R, .70, 6.3, 6.56, .12, row=(.26, .26), wd=(.4, .5))
        with put(mb, 0, 0, 6.54): lathe(mb, [(.72, 0, .7), (0, .01, .7)], DARK, n=L3(12, 8, 6))
        for q in range(4):
            with put(mb, 0, 0, 6.58, q*90): stone(mb, R, -.54, 0, .26, .36, .12, y=-.42); stone(mb, R, .28, 0, .26, .36, .12, y=-.42)
        with tint(mb, '#77706A'): lathe(mb, [(.80, 6.92, .7), (.76, 7.10, 1), (.44, 7.38, 1), (0, 7.48, 1)], S_PAINT[2], n=L3(12, 8, 6))
    for x in (.55, x1-.05): log(mb, R, (x, y0, -.4), (x, y0, H+.05), .17, .15, wob=.12); 
    for x, s_ in ((.55, 1), (.55, -1), (x1-.05, -1)): log(mb, R, (x, y0, H-.65), (x+s_*.6, y0, H), .075, wob=.1, seg=2)
    log(mb, R, (x1-.05, 0, -.4), (x1-.05, 0, H), .14, wob=.12); log(mb, R, (x0-.2, y0, H+.08), (x1+.3, y0, H+.08), .15, wob=.1); log(mb, R, (x1-.05, y0-.2, H+.08), (x1-.05, y1+.2, H+.08), .13, wob=.1)
    gable_roof(mb, R, x0-.3, x1+.55, y1+.65, H, H+1.65, 'slate', '#565C68', sag=.10, su=.42, sv=.34)
    for x, fl in ((x0, 1), (x1, 0)):
        p = [(x, y0-.1, H), (x, y1+.1, H), (x, 0, H+1.45)]; quad(mb, p[::-1] if fl else p, W_NAT[1], .6, [(0, 0), (1, 0), (.5, 1)]); quad(mb, [Vector(q)+Vector((.03 if fl else -.03, 0, 0)) for q in (p if fl else p[::-1])], W_NAT[1], .42, [(0, 0), (1, 0), (.5, 1)])
    with put(mb, -1.35, .75, 0):                                                                # fucina accesa
        with tint(mb, dk): stone_field(mb, R, -.75, .75, 0, .85, .14, y=-.65, row=(.26, .34), wd=(.35, .6)); 
        with put(mb, .75, -.65, 0, 90), tint(mb, dk): stone_field(mb, R, 0, 1.3, 0, .85, .12, row=(.26, .34), wd=(.35, .6))
        
        with tint(mb, '#2E2522'): quad(mb, [(-.8, -.72, .84), (.8, -.72, .84), (.8, .8, .84), (-.8, .8, .84)], PLASTER, 1.); quad(mb, [(-.76, -.6, 0), (.76, -.6, 0), (.76, -.6, .84), (-.76, -.6, .84)], PLASTER, 1.)
        n0 = len(mb.v)
        with tint(mb, '#A89A8C'):                                                              # orlo del focolare e arco di conci sul fondo
            for k in range(L3(5, 4, 3)): w = 1.56/L3(5, 4, 3); stone(mb, R, -.78+k*w, .84, w, .15, .20, y=-.52)
            for sg in (-1, 1):
                for k in range(3):
                    with put(mb, sg*.70, -.36+k*.36, .84, 90*sg): stone(mb, R, -.18, 0, .36, .14, .16, y=.04)
            voussoirs_front(mb, R, .62, .98, .42, L3(9, 7, 5), .24)
            for sg in (-1, 1): stone(mb, R, sg*.74-.13, .84, .26, .22, .22, y=.42)
        sooty(mb, n0, Vector((-1.35, .95, 1.25)), .55, 1.5, .30)
        with tint(mb, '#1E1715'): mb.add([(0, .60, .98)]+[(math.cos(math.pi*k/12)*.70, .60, .98+math.sin(math.pi*k/12)*.70) for k in range(13)], [(0, k+1, k+2) for k in range(12)], [uv(PLASTER, .5, .5)]*14, [(1.6, .75, .4)]+[.8]*13, smooth=False)
        coal_bed(mb, R, 0, .10, .85, .58, .46, .26); ember_glow(mb, n0, Vector((-1.35, .85, 1.05)), .95)
        n0 = len(mb.v)
        with tint(mb, dk): lathe(mb, [(.95, 1.78, .5), (.99, 1.86, .7), (.90, 1.98, .9), (.45, 2.75, .8)], S_PAINT[1], n=L3(16, 10, 6))
        with tint(mb, '#3A3230'): lathe(mb, [(.40, 2.70, .3), (.86, 1.96, .3), (.93, 1.80, .4)], PLASTER, n=L3(16, 10, 6))
        lathe(mb, [(.985, 1.80, .8), (1.01, 1.82, 1), (1.01, 1.90, 1), (.985, 1.92, .8)], IRON, n=L3(16, 10, 6))
        sooty(mb, n0, Vector((-1.35, .95, 1.6)), .5, 1.5, .40)
    with put(mb, 1.35, -.75, 0):                                                                 # incudine su ceppo
        log(mb, R, (0, 0, -.05), (0, 0, .52), .30, .27, wob=.08); 
        for c, s_ in (((0, 0, .56), (.42, .24, .08)), ((0, 0, .68), (.20, .15, .18)), ((0, 0, .82), (.58, .20, .13))): 
            nw = WOODS; globals()['WOODS'] = [IRON]; plank(mb, R, c, s_, bev=.02); globals()['WOODS'] = nw
        with put(mb, .28, 0, .82, 0, 0, 90): lathe(mb, [(.08, 0, .9), (.05, .2, 1), (0, .34, 1)], IRON, n=8)
    with put(mb, 2.3, -.7, 0): barrel(mb, R, .34, .78, '#56707C')
    with put(mb, -.1, .95, .55):                                                                 # mantice
        with put(mb, 0, 0, 0, -78): plank(mb, R, (0, 0, .12), (.55, .9, .05), long=1); plank(mb, R, (0, 0, -.14), (.55, .9, .05), long=1); 
        with tint(mb, '#7A4A2E'): lathe(mb, [(.30, -.12, .7), (.36, -.03, 1), (.28, .10, .8)], PLASTER, n=L3(10, 7, 5))
        for y in (-.3, .3): log(mb, R, (0, y, -.65), (0, y, -.1), .05, wob=.1)
    merge(mb, woodpile(R, 1.1, 4), x0-1.35, y0+.4, 0, 0); heap(mb, R, 2.4, 1.2, 0, .9, .7, '#3A3636', 14, .2); tufts(mb, R, [(x1+.3, y0), (x0-.4, y0-.5), (x1+.2, 1.4), (-1, y1+.3)])
    return mb, [((x0-.15, y1-.1, -.4), (x1+.1, y1+.15, 2.4)), ((x0-.15, y0-.1, -.4), (x0+.1, y1, 2.4)), ((x0-1.25, -1.2, -.4), (x0+.6, .7, 7.0)), ((-2.15, .05, -.1), (-.55, 2, .9)), ((1.05, -1.05, -.1), (1.65, -.45, .9)), ((x1-.2, y0-.15, 0), (x1+.1, y0+.15, 2.4)), ((.4, y0-.15, 0), (.7, y0+.15, 2.6))]
def dyer(R):
    mb = MB(); a, b = 1.65, 1.95; H1, H2 = 2.5, 2.45; blue = '#6A7CAE'
    def planks(w, h, z0, col):
        with tint(mb, col):
            n = max(3, round(w/L3(.24, .36, .8)))
            for i in range(n): plank(mb, R, (w*(i+.5)/n, -.03, z0+h/2), (w/n-.012, .06, h), long=2, bev=.01)
    quoted = '#5C4638'
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz):
            with tint(mb, '#A79C8C'): stone_wall(mb, R, w, .35, z0=-.4)
            planks(w, H1-.3, .3, blue if q % 2 == 0 else '#5F70A2')
            with tint(mb, quoted):
                for x_ in (0, w): beam(mb, R, (x_, -.3), (x_, H1), .22, .2)
                if q in (1, 3): beam(mb, R, (.2, .5), (w-.2, H1-.25), .14, .12)
    with put(mb, -.85, -a, .05): door(mb, R, .95, 2.0, arch=False, col='#5C4638')
    with put(mb, .85, -a, 1.0): win(mb, R, .85, .85, shutters=None, frame=quoted)
    deck(mb, R, -b-.12, b+.12, -b-.12, b+.12, H1+.02)
    for i in range(5): y = lerp(-b+.1, b-.1, i/4); log(mb, R, (-b-.35, y, H1-.10), (b+.35, y, H1-.10), .085, wob=.1)
    for sx in (-1, 1): log(mb, R, (sx*a, -a, H1-.75), (sx*a, -b-.05, H1-.12), .08, wob=.1, seg=2); log(mb, R, (sx*a, a, H1-.75), (sx*a, b+.05, H1-.12), .08, wob=.1, seg=2)
    zu = H1+.05
    for q, (x, y, rz, w) in enumerate(face_sides(-b, b, -b, b)):
        with put(mb, x, y, 0, rz):
            planks(w, H2, zu, '#5E72B0' if q % 2 == 0 else blue)
            with tint(mb, quoted):
                for z in (zu+.08, zu+H2-.08): beam(mb, R, (-.1, z), (w+.1, z), .18, .2)
                for x_ in (0, w/3, 2*w/3, w): beam(mb, R, (x_, zu), (x_, zu+H2), .16, .18)
                beam(mb, R, (.1, zu+.2), (w/3-.1, zu+H2-.2), .11, .12); beam(mb, R, (w-.1, zu+.2), (2*w/3+.1, zu+H2-.2), .11, .12)
            with put(mb, w/2, -.04, zu+.85): win(mb, R, .85, 1.0, frame=quoted, box=q == 0, lit=True)
    zE = zu+H2; zR = zE+2.35
    with put(mb, 0, 0, 0, 90): gable_roof(mb, R, -b-.55, b+.55, b+.55, zE-.28, zR, 'slate', '#4E5A74', sag=.14, flare=.18, su=.38, sv=.32)
    for y, fl in ((-b, 0), (b, 1)):
        with put(mb, 0, y, 0, 180 if fl else 0):
            n = L3(12, 8, 4)
            with tint(mb, '#5E72B0'):
                for i in range(n): x = lerp(-b, b, (i+.5)/n); h = max(.05, (zR-zE-.35)*(1-abs(x)/b)); plank(mb, R, (x, -.03, zE+h/2), (2*b/n-.01, .06, h), long=2, bev=.01)
            with tint(mb, quoted): beam(mb, R, (0, zE), (0, zR-.35), .15, .18); beam(mb, R, (-b, zE-.05), (0, zR-.28), .15, .2); beam(mb, R, (b, zE-.05), (0, zR-.28), .15, .2); beam(mb, R, (-.85, zE+.8), (.85, zE+.8), .12, .16)
            for x in (-.42, .42):
                with put(mb, x, -.04, zE+.13): louvre(mb, R, .46, .54)
    with put(mb, .8, .9, zE+.7): round_chimney(mb, R, .38, 1.9, .30)
    # pertiche con i teli
    for (x, y, z, dx, dy, L, cs) in ((b, -.9, zu+1.85, 1, 0, 1.9, ('#B4475A', '#7E9A4E')), (-b, -1.1, zu+1.55, -1, 0, 1.8, ('#3F57A6', '#B4475A')), (1.35, -b, zu+2.1, 0, -1, 1.6, ('#D3A03C', '#4A5FB0')), (b, .7, zu+1.9, 1, 0, 1.6, ('#D3A03C', '#3F57A6'))):
        log(mb, R, (x-dx*.3, y-dy*.3, z), (x+dx*L, y+dy*L, z+.10), .05, .038, wob=.12)
        for i, c in enumerate(cs):
            t = L*(i+.62)/len(cs)
            with put(mb, x+dx*t, y+dy*t, z+.04, 0 if dx else 62): cloth(mb, R, .72, R.uniform(1.0, 1.35), c)
    for (x, y, r_, c, w_) in ((.55, -2.75, .46, '#3E63A8', '#8A6A4C'), (1.55, -2.55, .48, '#B03A58', '#8A5A4C'), (2.35, -1.95, .44, '#6E8E3E', '#8A6A4C')):
        with put(mb, x, y, 0): barrel(mb, R, r_, .82, c); log(mb, R, (.05, 0, .5), (.34, .12, 1.5), .03, wob=.1, seg=1)
    for x in (-2.95, -1.75): log(mb, R, (x, -2.1, -.3), (x, -2.1, 1.35), .055, wob=.15)
    log(mb, R, (-3.1, -2.1, 1.28), (-1.6, -2.1, 1.28), .04, wob=.1)
    for x, c in ((-2.62, '#7E9A4E'), (-2.08, '#B4475A')):
        with put(mb, x, -2.1, 1.30): cloth(mb, R, .46, .85, c, .06)
    tufts(mb, R, [(-1.9, -1.4), (2.0, .6), (-1.9, 1.5), (1.0, 1.95)])
    return mb, [((-a-.05, -a-.05, -.4), (a+.05, a+.05, H1)), ((-b-.1, -b-.1, H1-.1), (b+.1, b+.1, zE+.6)), ((.1, -3.2, 0), (2.8, -1.6, .8))]
def potter(R):
    mb = MB(); x0, x1, y0, y1, H = -3.3, 1.5, -1.6, 1.9, 2.35; clay = '#C9784E'
    def clay_box(x0, x1, y0, y1, H, col):
        """Volume d'argilla con spigoli tondi."""
        cx, cy, hx_, hy = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; n = L3(36, 24, 12); sd = R.uniform(0, 9)
        def f(u, v):
            t = 2*math.pi*u; c, s_ = math.cos(t), math.sin(t); k = (abs(c)**7+abs(s_)**7)**(-1/7); g = 1+.012*n3((c*2, s_*2, v*2+sd), 1.5)-.018*v; return Vector((cx+hx_*c*k*g, cy+hy*s_*k*g, lerp(-.4, H, v)))
        with tint(mb, col): sheet(mb, f, n, L3(5, 3, 1), PLASTER, lambda u, v: lerp(.62, 1, min(1, v*2.6)), lambda u, v: (tri_wave(u*5), v*.95))
    clay_box(x0, x1, y0, y1, H, clay)
    with put(mb, (x0+x1)/2, (y0+y1)/2, 0): 
        L = (x1-x0)/2; W = (y1-y0)/2; gable_roof(mb, R, -L-.25, L+.25, W+.42, H-.08, H+.95, 'coppo', '#C4683E', sag=.16, su=.27, sv=.42)
        for sg in (-1, 1):
            p = [(sg*(L-.04), -W, H-.1), (sg*(L-.04), W, H-.1), (sg*(L-.04), 0, H+.78)]
            with tint(mb, clay): quad(mb, p if sg > 0 else p[::-1], PLASTER, 1., [(0, 0), (1, 0), (.5, .5)])
    with put(mb, .55, y0+.02, 0), tint(mb, '#E0B08A'): door(mb, R, .95, 1.95, col='#8A5A3A')
    with put(mb, x0+.02, .1, .95, -90): win(mb, R, .6, .65, shutters='#5B8A86')
    with put(mb, -1.2, y1+.02+.8*.68, 0, 180): hatch(mb, R, .68, st='#D9A47E')
    with put(mb, -2.75, y0, 1.15): win(mb, R, .5, .55, frame='#7A5238')
    with put(mb, -2.35, .55, H+.3): round_chimney(mb, R, .52, 1.95, .42)
    with put(mb, -1.25, y0-.02, 0):                                                              # scaffali con i vasi
        for z in (.55, 1.15, 1.72):
            plank(mb, R, (0, -.25, z), (2.0, .42, .07))
            for i in range(6): x = -.82+.33*i+R.uniform(-.03, .03); merge(mb, pot(R, R.uniform(.62, 1.05)), x, -.25+R.uniform(-.04, .04), z+.035)
        for x in (-.95, .95): log(mb, R, (x, -.40, -.1), (x, -.40, 1.85), .05, wob=.12); log(mb, R, (x, -.08, -.1), (x, -.08, 1.85), .05, wob=.12)
    with put(mb, -1.55, y0-1.55, 0):                                                             # tavolo da lavoro, davanti agli scaffali: la porta resta libera
        plank(mb, R, (0, -.16, .74), (1.6, .3, .07)); plank(mb, R, (0, .15, .74), (1.6, .3, .07))
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*.66, sy*.22, -.05), (sx*.62, sy*.2, .72), .05, wob=.1, seg=2)
        for x in (-.5, 0, .45): merge(mb, pot(R, R.uniform(.7, 1.0)), x, 0, .775)
        with tint(mb, '#A9613E'): lathe(mb, [(.24, .0, .8), (.24, .05, 1), (.0, .05, 1)], PLASTER, (.1, -.9, .42), n=L3(14, 9, 6)); 
        log(mb, R, (.1, -.9, -.05), (.1, -.9, .42), .10, .07, wob=.05)
    with put(mb, 2.75, .1, 0):                                                                   # fornace a bottiglia, di mattoni
        prof = lambda z: 1.38-.10*z if z < 1.2 else max(.50, 1.26-.32*(z-1.2)) if z < 3.6 else .50
        with tint(mb, '#A8664A'): lathe(mb, [(1.43, -.4, .7), (1.41, 0, .9), (1.30, 1.2, 1), (.91, 2.4, 1), (.55, 3.6, 1), (.53, 4.0, 1)], PLASTER, n=L3(34, 13, 8), wob=.02, rep=4)
        with tint(mb, '#C5673F'):
            z = -.1; k = 0
            while z < 4.0:
                rr = prof(z); h = L3(.20, .30, .55); n = max(6, round(2*math.pi*rr/L3(.42, .62, .9))); lean = math.degrees(math.atan2(prof(z)-prof(z+h), h)); k += 1
                for i in range(n):
                    a = 360*(i+.5*(k % 2))/n
                    if 250 < a % 360 < 290 and z < 1.35: continue
                    if C.lod == 0 and R.random() < .12: continue
                    m = 2*math.pi*rr/n
                    with put(mb, rr*math.cos(math.radians(a)), rr*math.sin(math.radians(a)), z, a+90, -lean): plank(mb, R, (0, -.02, h/2), (m-.02, .07, h-.02), bev=.012) if C.lod == 0 else stone(mb, R, -m/2, 0, m, h, .05)
                z += h
        with tint(mb, '#C5673F'): lathe(mb, rounded([(.66, 3.98, .7), (.68, 4.16, 1), (.62, 4.42, 1), (.38, 4.72, 1), (0, 4.84, 1)]), PLASTER, n=L3(28, 10, 7)); 
        for q in range(4):
            with on_drum(mb, .60, q*90+45, 4.24): quad(mb, [(-.10, -.10, 0), (.10, -.10, 0), (.10, -.07, .24), (-.10, -.07, .24)], DARK, 1.)
        with put(mb, 0, -1.28, 0):
            
            with put(mb, 0, -.02, 0): niche(mb, R, .84, 1.14, .75, '#B5683A', fire=True)
            embers(mb, R, 0, .34, .04, .66, .5, 22, .42)
            with tint(mb, '#D08A5C'):
                for i in range(L3(9, 7, 5)):
                    n = L3(9, 7, 5); a = 180*(i+.5)/n
                    with put(mb, .44*math.cos(math.radians(a)), 0, .72+.44*math.sin(math.radians(a)), 0, 0, 90-a): stone(mb, R, -.13, 0, .26, .22, .20)
                for sg in (-1, 1): stone(mb, R, sg*.55-.13, 0, .26, .36, .2); stone(mb, R, sg*.55-.13, .36, .26, .36, .2)
    merge(mb, woodpile(R, 1.2, 3), 2.75, 2.35); 
    for x, y, s_ in ((-3.75, -1.5, 1.7), (-3.55, -2.1, 1.1), (1.75, -1.85, 1.2), (4.2, -.9, 1.1), (3.75, -1.45, .85)): merge(mb, pot(R, s_), x, y)
    tufts(mb, R, [(-3.6, .6), (-1.4, 2.15), (4.2, .6), (.9, -1.95), (-3.3, -1.95)])
    return mb, [((x0-.05, y0-.05, -.4), (x1+.05, y1+.05, 2.9)), ((-1.98, y1, -.3), (-.42, y1+1.1, .5)), ((1.6, -1.05, -.4), (3.9, 1.25, 3.4)), ((-2.25, y0-.5, 0), (-.25, y0, 1.9)), ((-2.4, -3.5, 0), (-.7, -2.8, .8))]
def herbalist(R):
    mb = MB(); r, H = 2.35, 2.25
    with tint(mb, '#DCCBA4'): drum(mb, R, r, -.4, H+.25, n=8)
    rr = r*math.cos(math.pi/8); W = 2*r*math.sin(math.pi/8)
    for i in range(8):
        a = math.degrees(2*math.pi*(i+.5)/8)
        with on_drum(mb, rr, a):
            hole = (.15, W-.15, -1, 2.2) if i == 6 else None
            with put(mb, -W/2, 0, 0): stone_field(mb, R, 0, W, -.4, .75 if i % 3 else 1.35, .09, row=(.24, .36), wd=(.32, .7), top_jag=.16, hole=hole)
            with tint(mb, '#7A5E44'): 
                with put(mb, W/2, 0, 0): beam(mb, R, (0, -.3), (0, H+.1), .16, .18)
                with put(mb, -W/2, 0, 0): beam(mb, R, (0, H), (W, H), .16, .18)
    fa = 292.5-0
    with on_drum(mb, rr+.03, 292.5): door(mb, R, 1.0, 1.95, col='#8A6238')
    with on_drum(mb, rr+.02, 247.5, 1.45): round_win(mb, R, .42)
    with on_drum(mb, rr+.05, 157.5, .10): grate(mb, R)
    with on_drum(mb, rr+.02, 202.5, 1.1): win(mb, R, .6, .7, shutters='#5B7A44')
    # tetto a campana
    prof = lambda v: .74*(1-v)**1.75+.26*math.sqrt(max(0, 1-v**2.6))
    roof_face(mb, R, cone_f(r+.75, .06, H-.12, 3.25, prof), 'shingle', '#80864A', su=.36, sv=.30, curved=3, T=.12)
    with put(mb, 0, 0, H+3.05): 
        with tint(mb, '#5E7A3A'): lathe(mb, [(.24, 0, .8), (.16, .16, 1), (.0, .34, 1)], PLASTER, n=8)
    with put(mb, -1.5, .75, H+.3): round_chimney(mb, R, .42, 2.9, .30)
    for a in (222, 236, 262, 276, 312, 324):                                                     # mazzi di erbe sotto la gronda
        with on_drum(mb, r+.48, a, 0): herbs(mb, R, 0, H-.22, 0)
    with on_drum(mb, rr, 337.5):                                                                 # serra a leggio
        w, d, h0, h1 = 1.7, 1.15, 1.25, 1.95
        with tint(mb, '#A79C8C'):
            with put(mb, -w/2, -d, 0): stone_wall(mb, R, w, .5, d=.09)
            with put(mb, w/2, -d, 0, 90): stone_wall(mb, R, d, .5, d=.09)
            with put(mb, -w/2, 0, 0, -90): stone_wall(mb, R, d, .5, d=.09)
        with put(mb, 0, -d, .55):
            for x in (-.42, .42): 
                with put(mb, x, 0, 0): win(mb, R, .72, .72, frame='#6E8A5A')
        for sg in (-1, 1): p = [(sg*w/2, -d, .5), (sg*w/2, 0, .5), (sg*w/2, 0, h1), (sg*w/2, -d, h0+.05)]; quad(mb, p if sg > 0 else p[::-1], GLASS, 1.); log(mb, R, (sg*w/2, -d, .4), (sg*w/2, -d, h0+.08), .06, wob=.08); log(mb, R, (sg*w/2, -d*.5, .4), (sg*w/2, -d*.5, 1.62), .04, wob=.08)
        roof_face(mb, R, lambda u, v: Vector((lerp(-w/2-.2, w/2+.2, u), lerp(-d-.28, .1, v), lerp(h0+.02, h1+.1, v))), 'shingle', '#7E8F5A', su=.3, sv=.3, T=.06)
        plank(mb, R, (0, -d-.25, .5), (1.6, .34, .07))
        for x in (-.55, 0, .5): merge(mb, pot(R, .7, True), x, -d-.25, .535)
    def fw(u, v): a = math.radians(lerp(150, 262, u)); q = rr+.12; return (math.cos(a)*q, math.sin(a)*q, -.1+2.35*v**1.3*(.55+.45*math.sin(u*17)**2)), (math.cos(a), math.sin(a), .1)
    def fw2(u, v): a = math.radians(lerp(262, 281, u)); q = rr+.12; return (math.cos(a)*q, math.sin(a)*q, 2.3*v), (math.cos(a), math.sin(a), .1)
    def fr(u, v): a = 2*math.pi*(.42+.36*u); p = cone_f(r+.80, .06, H-.05, 3.25, prof)(a/2/math.pi, v*v*.5); return p, (math.cos(a), math.sin(a), .8)
    ivy(mb, R, lambda u, v: fw(u if not .72 < u < .96 or v > .85 else u*.7, v), 900, .19); ivy(mb, R, fw2, 260, .18); ivy(mb, R, fr, 520, .19)
    for x, y in ((-2.2, -2.0), (-1.75, -2.35), (1.75, -2.6)): merge(mb, pot(R, R.uniform(.9, 1.3), True), x, y)
    flowers(mb, R, [(-2.6, -1.2), (-2.75, -.4), (.1, -2.75), (2.5, .9)], '#B47AC0'); tufts(mb, R, [(-2.7, .8), (0, 2.7), (2.2, 1.7)])
    return mb, [((-1.75, -1.75, -.4), (1.75, 1.75, 4.0)), ((-2.2, -.9, -.4), (2.2, .9, 2.4)), ((-.9, -2.2, -.4), (.9, 2.2, 2.4)), ((1.9, -2.0, -.4), (3.4, .1, 1.7))]
def cartwright(R):
    mb = MB(); x0, x1, y0, y1, H = -3.4, 3.4, -2.1, 2.1, 2.4
    for x in (x0, -1.15, 1.15, x1):
        for y in (y0, y1): 
            log(mb, R, (x, y, -.4), (x, y, H), .16, .14, wob=.12)
            if abs(x) < 2: [log(mb, R, (x, y, H-.7), (x+s_*.62, y, H-.02), .07, wob=.1, seg=2) for s_ in (-1, 1)]
            with put(mb, x, y, -.12): 
                with tint(mb, '#A79C8C'): boulder(mb, R, (0, 0, -.08), (.55, .5, .34), .1)
    for y in (y0, y1): log(mb, R, (x0-.4, y, H+.08), (x1+.4, y, H+.08), .14, wob=.1)
    for x in (x0, -1.15, 1.15, x1): log(mb, R, (x, y0-.05, H+.16), (x, y1+.05, H+.16), .11, wob=.1)
    with put(mb, x1, y1+.05, 0, 180), tint(mb, '#A8937A'):                                        # parete di fondo in assi, a giorno sopra
        n = L3(26, 18, 8); 
        for i in range(n): plank(mb, R, ((x1-x0)*(i+.5)/n, -.02, .85), ((x1-x0)/n-.03, .05, 1.75+R.uniform(-.08, .08)), long=2, bev=.01)
    gable_roof(mb, R, x0-.65, x1+.65, y1+.75, H-.05, H+1.85, 'shingle', '#A2A4A4', sag=.40, flare=.35, su=.40, sv=.34)
    for sg in (-1, 1):                                                                           # timpani di assi con la ruota
        with put(mb, sg*x1, 0, 0, 90*sg):
            n = L3(14, 9, 5); w = y1+.1
            for i in range(n): x = lerp(-w, w, (i+.5)/n); h = max(.05, 1.90*(1-(abs(x)+w/n)/(y1+.75))**1.35-.18); plank(mb, R, (x, -.05, H+.2+h/2), (2*w/n-.012, .05, h), long=2, bev=.01)
            with put(mb, 0, -.17, H+.72): wheel(mb, R, .50, .08)
            for s_ in (-1, 1): log(mb, R, (s_*(y1+.72), -.55, H+.0), (0, -.60, H+2.15), .09, .08, wob=.1)
    def pile(x, y, k, L, rz=0):
        with put(mb, x, y, 0, rz):
            for z in range(k):
                for q in range(4): plank(mb, R, (R.uniform(-.08, .08), -.42+.28*q, .16+.10*z), (L, .25, .08))
                
            for sx in (-1, 1): log(mb, R, (sx*L*.35, -.55, .06), (sx*L*.35, .55, .06), .06, wob=.1, seg=2)
    pile(-1.9, .75, 8, 2.5); pile(.55, 1.15, 5, 2.4)
    for i in range(5): plank(mb, R, (x0+.35+.16*i, y1-.45, 1.0), (.14, .05, 2.2), Matrix.Rotation(-.16, 4, 'X') @ Matrix.Rotation(R.uniform(-.05, .05), 4, 'Y'), long=2)
    with put(mb, 2.15, -.35, .0, 12):                                                            # carro in costruzione
        for sg in (-1, 1): 
            with put(mb, 0, sg*.62, .55): wheel(mb, R, .5)
        log(mb, R, (0, -.75, .55), (0, .75, .55), .06, wob=.05); deck(mb, R, -.95, .95, -.48, .48, .78)
        for sg in (-1, 1): plank(mb, R, (0, sg*.50, 1.02), (1.95, .05, .34)); log(mb, R, (-.9, sg*.3, .70), (-2.0, sg*.26, .42), .05, wob=.08)
        plank(mb, R, (.95, 0, 1.02), (.05, 1.0, .34), long=1)
    with put(mb, -1.85, y0-.18, .60, 0, 10): wheel(mb, R, .60)
    with put(mb, -2.35, y0-.75, 0, 6): log(mb, R, (-1.1, 0, .20), (1.1, .1, .20), .20, .18, wob=.12); log(mb, R, (-.9, .42, .17), (1.2, .5, .17), .17, .15, wob=.12)
    with put(mb, -.1, -.9, 0):                                                                   # banco
        plank(mb, R, (0, 0, .78), (1.7, .55, .10))
        for sx in (-1, 1):
            for sy in (-1, 1): log(mb, R, (sx*.7, sy*.24, -.05), (sx*.62, sy*.16, .74), .055, wob=.1, seg=2)
        log(mb, R, (-.5, 0, .88), (.35, .05, .88), .06, wob=.1)
    for i in range(L3(26, 9, 3)): x, y = R.gauss(0, 1.0), -1.2+R.gauss(0, .5); quad(mb, [(x, y, .02), (x+.12, y+.02, .03), (x+.12, y+.06, .05), (x, y+.05, .02)], ENDS[0], 1.)
    tufts(mb, R, [(x0-.3, y0-.2), (x1+.4, y0-.1), (x1+.2, y1+.3), (x0, y1+.35), (1.4, y0-.3)])
    P_ = [((x-.17, y-.17, 0), (x+.17, y+.17, 2.5)) for x in (x0, -1.15, 1.15, x1) for y in (y0, y1)]
    return mb, P_+[((x0, y1-.02, -.2), (x1, y1+.12, 1.8)), ((-3.2, .2, 0), (-.6, 1.3, .95)), ((-.7, .6, 0), (1.8, 1.7, .7)), ((1.1, -1.0, 0), (3.2, .35, 1.2)), ((-.95, -1.2, 0), (.75, -.6, .85))]
def inn(R):
    mb = MB(); X, Y = 3.3, 2.55; H1, H2 = 2.75, 2.45; ov = .30; rose, wd = '#AA7A8C', '#5E4636'
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with tint(mb, '#C9A982'): plaster_wall(mb, R, w, H1+.4, -.4, foot=.7)
            stone_field(mb, R, -.05, w+.05, -.45, 1.0, .11, row=(.30, .44), wd=(.45, .95), top_jag=.2, hole=(X-1.35, X+.05, -1, 2.4) if q == 0 else None)
            quoins(mb, R, w, -.3, H1)
            if C.lod < 2: patch_stones(mb, R, w, H1, 22, base=False)
    with put(mb, -.65, -Y-.03, 0): door(mb, R, 1.2, 2.15, col='#8A5A34')
    for x in (-2.25, 1.0): 
        with put(mb, x, -Y-.05, 1.0): win(mb, R, .95, .95, frame=wd, box=True, lit=True)
    with put(mb, X+.05, -.8, 1.0, 90): win(mb, R, .8, .9, frame=wd, shutters='#4F8A8B', lit=True)
    with put(mb, X+.05, 1.2, 1.0, 90): win(mb, R, .8, .9, frame=wd, shutters='#4F8A8B', lit=True)
    with put(mb, .9, Y+.05, 1.0, 180): win(mb, R, .8, .9, frame=wd, shutters='#4F8A8B', lit=True)
    x2, y2 = X+ov, Y+ov
    with tint(mb, wd): quad(mb, [(-x2, y2, H1+.06), (x2, y2, H1+.06), (x2, -y2, H1+.06), (-x2, -y2, H1+.06)], W_PAINT[1], .5)
    for i in range(7): x = lerp(-X, X, i/6); log(mb, R, (x, -Y-1.15, H1-.02), (x, Y+.42, H1-.02), .095, wob=.1)
    deck(mb, R, -x2-.02, x2+.02, -Y-1.2, -y2+.02, H1+.12); zu = H1+.10
    for q, (x, y, rz, w) in enumerate(face_sides(-x2, x2, -y2, y2)):
        with put(mb, x, y, 0, rz), thick(1.34):
            timber_wall(mb, R, w, H2, zu, rose, 5 if q % 2 == 0 else 4, brace=(0, 3) if q % 2 else (1, -4), wood=wd)
            for x_ in ((w*.3, w*.7) if q % 2 == 0 else (w*.375, w*.625)):
                with put(mb, x_, -.06, zu+.85): win(mb, R, .72, .95, frame=wd, box=q == 0, lit=True)
    with put(mb, .0, -y2-.02, zu): door(mb, R, .85, 1.95, arch=False, col='#7A5238', step=False)
    zE = zu+H2; zR = zE+2.0; red = '#8C5A48'
    gable_roof(mb, R, -x2-.45, x2+.45, y2+.50, zE-.22, zR, 'shingle', red, sag=.22, flare=.12, su=.42, sv=.36)
    def gab(half, zt, col):
        with tint(mb, col): mb.add([(-half, 0, 0), (half, 0, 0), (0, 0, zt)], [(0, 1, 2)], [uv(PLASTER, 0, 0), uv(PLASTER, 1, 0), uv(PLASTER, .5, 1)], [1.]*3, smooth=False)
        with tint(mb, wd): beam(mb, R, (-half, .02), (0, zt), .17, .18); beam(mb, R, (half, .02), (0, zt), .17, .18); beam(mb, R, (0, zt*.62), (0, zt-.1), .15, .15); beam(mb, R, (-half*.42, zt*.58), (half*.42, zt*.58), .14, .15); [(beam(mb, R, (s_*half*.40, .05), (s_*half*.40, zt*.56), .12, .13), beam(mb, R, (s_*half*.78, .06), (s_*half*.46, zt*.46), .10, .11), beam(mb, R, (s_*.03, zt*.62), (s_*half*.24, zt*.74), .09, .10)) for s_ in (-1, 1)]
    for sg in (-1, 1):
        with put(mb, sg*x2, 0, zE, 90*sg), thick(1.35): gab(y2, zR-zE-.2, rose)
    gx, gw = 1.75, 1.55                                                                          # abbaino grande sul fronte
    with put(mb, gx, -y2-.12, zE-.05):
        gab(gw, 1.75, rose)
        with put(mb, 0, -.05, .28): win(mb, R, .62, .72, frame=wd, lit=True)
    with put(mb, gx, 0, 0, 90): gable_roof(mb, R, -y2-.55, 0, gw+.35, zE-.25, zE+1.82, 'shingle', red, flare=.12, su=.42, sv=.36)
    # balcone, scala, camini, insegna
    yb = -Y-1.12; xl, yl = -x2-.92, -.62; deck(mb, R, xl-.06, -x2+.02, yb-.08, yl, H1+.12)         # il balcone gira sul fianco sinistro, fino al camino
    with thick(1.3): rail(mb, R, (xl, yb, zu+.05), (x2-1.05, yb, zu+.05), .95, 6); rail(mb, R, (xl, yl, zu+.05), (xl, yb, zu+.05), .95, 2); rail(mb, R, (-x2, yl, zu+.05), (xl, yl, zu+.05), .95, 1)
    for y in (yb+.12, -Y+.1, -1.65, yl-.12): log(mb, R, (xl-.12, y, H1-.02), (-X+.2, y, H1-.02), .10, wob=.1); (log(mb, R, (-X-.05, y, H1-.95), (xl+.12, y, H1-.10), .08, wob=.12, seg=2) if y > -Y else None)
    for x, y, s_ in ((xl+.25, -2.9, 1.), (xl+.22, -1.5, .8), (xl+.26, -.95, .9)):
        with put(mb, x, y, H1+.16): merge(mb, pot(R, s_, True))
    for x in (-X+.05, -1.0, 1.0): log(mb, R, (x, -Y-.1, H1-.85), (x, yb+.1, H1-.1), .075, wob=.1, seg=2)
    stair(mb, R, (x2+1.65, yb+.45, 0), (x2-.95, yb+.45, zu+.1), .85, rails=(-1, 1)); log(mb, R, (x2-.6, yb, -.3), (x2-.6, yb, H1), .11, wob=.1); log(mb, R, (x2-.6, yb+.9, -.3), (x2-.6, yb+.9, H1), .11, wob=.1)
    with put(mb, -x2-.10, .2, -.3): round_chimney(mb, R, .62, 9.6, .40)
    with put(mb, .3, 1.1, zR-1.0): round_chimney(mb, R, .40, 2.2, .32)
    with put(mb, -x2-.02, -y2+.14, zu+2.12, -90): sign_iron(mb, R, 1.75)
    with put(mb, x2+.12, yb+.42, 0): merge(mb, woodpile(R, .95, 5), 0, 0, 0)
    lantern(mb, R, -1.5, -Y-.32, 2.05); lantern(mb, R, .2, -Y-.32, 2.05)
    with put(mb, -2.2, -Y-.62, 0): plank(mb, R, (0, 0, .44), (1.4, .36, .08)); [log(mb, R, (s_*.5, 0, -.05), (s_*.5, 0, .4), .08, wob=.1, seg=2) for s_ in (-1, 1)]
    with put(mb, X+.12+.8, 1.15, 0, 90): hatch(mb, R)
    with put(mb, 1.0, -Y-.75, 0): barrel(mb, R, .32, .8)
    with put(mb, 1.62, -Y-.62, 0): barrel(mb, R, .28, .68)
    merge(mb, pot(R, 1.3), .35, -Y-.55); flowers(mb, R, [(-X-.2, -Y-.3), (-X-.25, .4), (X+.25, 1.8)], '#C9607A'); tufts(mb, R, [(X+.3, -.2), (-1.5, Y+.3), (1.5, Y+.3), (-X-.1, 1.8)])
    return mb, [((-X-.08, -Y-.08, -.4), (X+.08, Y+.08, H1)), ((X, .02, -.3), (X+1.72, 2.28, .5)), ((-x2, -y2, H1), (x2, y2, zE+.6)), ((-x2, yb-.05, H1), (x2, -y2, H1+.18)), ((xl-.05, yb-.05, H1), (-x2, yl, H1+.18)), ((xl-.06, yb-.06, H1+.18), (xl+.06, yl, H1+1.1)), ((xl, yl-.06, H1+.18), (-x2, yl+.06, H1+1.1)), ((x2-.4, yb+.1, 0), (x2+.62, yb+.8, .8)), ((xl, yb-.06, H1+.18), (x2-1.05, yb+.06, H1+1.1))]+[((x2+1.65-2.6*(k+1)/12, yb+.02, -.1), (x2+1.65-2.6*k/12, yb+.9, 2.95*(k+1)/12)) for k in range(12)]
def market_hall(R):
    mb = MB(); A = 3.0; H = 2.75
    for q, (x, y, rz, w) in enumerate(face_sides(-A-.55, A+.55, -A-.55, A+.55)):
        with put(mb, x, y, 0, rz): stone_field(mb, R, -.05, w+.05, -.4, .20, .14, row=(.28, .32), wd=(.6, 1.15))
    k = L3(8, 6, 3); T_ = 2*(A+.6)/k                                                              # pavimento di lastre
    for i in range(k):
        for j in range(k):
            with put(mb, -A-.6+T_*(i+.5), -A-.6+T_*(j+.5), .12, 0, -90): stone(mb, R, -T_/2, -T_/2, T_, T_, .09)
    PS = [(sx*A, sy*A) for sx in (-1, 1) for sy in (-1, 1)]+[(0, A), (0, -A), (A, 0), (-A, 0)]
    for x, y in PS:
        log(mb, R, (x, y, .1), (x, y, H), .17, .15, wob=.1)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (abs(x+dx*.1) <= A and abs(y) == A and dx) or (abs(y+dy*.1) <= A and abs(x) == A and dy): log(mb, R, (x, y, H-.75), (x+dx*.65, y+dy*.65, H), .07, wob=.1, seg=2)
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -A, A)):
        with put(mb, x, y, 0, rz): log(mb, R, (-.10, 0, H+.05), (w+.10, 0, H+.05), .15, wob=.08)
        with put(mb, 0, 0, 0, rz): 
            roof_face(mb, R, hip_f(A+.95, A+.95, H-.18, 2.85, top=.17, flare=.55), 'shingle', '#D8954A', su=.38, sv=.32, T=.12); E = A+.95
            pr = [(-E*lerp(1, .17, v), -E*lerp(1, .17, v), H-.10+2.85*v**1.55) for v in (0, .25, .5, .75, 1)]; [log(mb, R, a, b, .095, .09, wob=.06, seg=2, ends=(i == 0, 0)) for i, (a, b) in enumerate(zip(pr, pr[1:]))]
    zt = H+2.62; a = .55                                                                         # lanterna in cima
    for q, (x, y, rz, w) in enumerate(face_sides(-a, a, -a, a)):
        with put(mb, x, y, 0, rz): plank(mb, R, (w/2, 0, zt+.05), (w+.25, .16, .22)); plank(mb, R, (w/2, 0, zt+.92), (w+.2, .14, .12)); log(mb, R, (0, 0, zt), (0, 0, zt+.95), .075, wob=.05, seg=2)
        with put(mb, 0, 0, 0, rz): roof_face(mb, R, hip_f(a+.38, a+.38, zt+.92, 1.05, top=.04, flare=.35), 'shingle', '#D8954A', su=.26, sv=.26, T=.07)
    lantern(mb, R, 0, 0, zt+.62); log(mb, R, (0, 0, zt+1.8), (0, 0, zt+2.35), .06, .03, wob=.05)
    def stall(x, y, rz, c1, c2, goods):
        with put(mb, x, y, .2, rz):
            for z in (.28, .58): plank(mb, R, (0, -.45, z), (1.75, .05, .27)); plank(mb, R, (-.87, -.05, z), (.05, .8, .27), long=1); plank(mb, R, (.87, -.05, z), (.05, .8, .27), long=1)
            for q in range(3): plank(mb, R, (0, -.36+.30*q, .80), (1.95, .28, .06))
            for sx in (-1, 1): log(mb, R, (sx*.92, .38, 0), (sx*.92, .38, 2.15), .05, wob=.1); log(mb, R, (sx*.92, -.52, 0), (sx*.92, -.52, 1.75), .045, wob=.1)
            with put(mb, 0, .42, 2.15): awning(mb, R, 2.1, 1.25, .45, c1, c2)
            for i, c in enumerate(goods): heap(mb, R, -.6+.6*i, -.08, .83, .42, .42, c, 9, .12)
    stall(-1.45, -1.1, 0, '#4F8A8B', '#F0E4C8', ('#C9502F', '#D8A33A', '#7E9A4E')); stall(1.45, -1.1, 0, '#4F8A8B', '#F0E4C8', ('#8C5A9A', '#C98A45', '#A33B3B')); stall(0, 1.75, 0, '#B5683A', '#F0E4C8', ('#7E9A4E', '#D8B35A', '#C9784E'))
    for x, y in ((-2.6, -2.4), (.15, -2.35), (2.55, .9), (-2.45, 1.7)):
        with put(mb, x, y, .2, R.uniform(-25, 25)): crate(mb, R); heap(mb, R, 0, 0, .26, .3, .3, R.choice(('#C9502F', '#7E9A4E', '#D8A33A')), 7, .13)
    for x, y in ((2.3, -2.5), (-2.4, .5)): merge(mb, basket(R, .3, .34), x, y, .2); heap(mb, R, x, y, .38, .28, .28, '#C98A45', 6, .12)
    tufts(mb, R, [(-A-.8, -1.8), (A+.85, .6), (1.6, -A-.85), (-.9, A+.85), (A+.7, -A-.6)])
    return mb, [((-A-.65, -A-.65, -.4), (A+.65, A+.65, .2))]+[((x-.18, y-.18, .2), (x+.18, y+.18, H)) for x, y in PS]+[((-2.4, -1.65, .2), (-.5, -.7, 1.05)), ((.5, -1.65, .2), (2.4, -.7, 1.05)), ((-.95, 1.2, .2), (.95, 2.15, 1.05))]
SHOPS = {"shop_bakery": bakery, "shop_smithy": smithy, "shop_dyer": dyer, "shop_potter": potter, "shop_herbalist": herbalist, "shop_cartwright": cartwright, "inn": inn, "market_hall": market_hall}
