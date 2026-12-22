# ---------- santuario di Stillmere (concept 03-stillmere-ontani): costola ad arco, altare, edicola, ponticello, gradini, ontani a trampolo, ceppi e ninfee
OSSO, SPIETRA, SMUSCHIO, ONTANO = '#EFE3C8', ('#8F8C84', '#7F7D7A', '#9C978A', '#87857E'), ('#6F7F3A', '#5E7034', '#808C46'), '#6A5C4C'
def limb(mb, R, P_, rad, col, n=10, seg=.22, groove=.10, twist=.6, sd=0., region=None, tip=True):
    """Ramo, radice o osso lungo una curva: sezione solcata che ruota piano, trama allineata ai vertici. rad(t) = raggio lungo la curva."""
    P_ = [Vector(p) for p in P_]; L = sum((b-a).length for a, b in zip(P_, P_[1:])); m = max(2, round(L/(seg*L3(1, 2.4, 6)))); Q = catmull(P_, m); m = len(Q)-1; n = max(3, round(n*L3(1, .6, .4))); vs, cs, us = [], [], []; s_ = None; rg = region or CLEAN; H_ = max(1, round(m*1.6/max(L, .1)))
    for j, p in enumerate(Q):
        t = j/m; d = (Q[min(j+1, m)]-Q[max(j-1, 0)]).normalized(); s_ = (s_-d*s_.dot(d)) if s_ else d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))); s_.normalize(); u = d.cross(s_); r = rad(t)
        for i in range(n+1):
            a = 2*math.pi*(i % n)/n; g = n3((math.cos(a+twist*t*3)*1.7, math.sin(a+twist*t*3)*1.7, L*t*.55+sd), 1.); h = n3((math.cos(a)*3.4, math.sin(a)*3.4, L*t*1.6+sd), 1.); q = r*(1+groove*(1.6*g+.8*h)); vs.append(p+(s_*math.cos(a)+u*math.sin(a))*q); cs.append(max(.35, .88+.75*g+.30*h)); us.append(uv(rg, tri_wave(j/H_), tri_wave(2*i/n)))
    F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    if tip: vs.append(Q[-1]+(Q[-1]-Q[-2]).normalized()*rad(1)*.8); cs.append(.8); us.append(uv(rg, .5, .5)); F += [(m*(n+1)+i, m*(n+1)+i+1, len(vs)-1) for i in range(n)]
    with tint(mb, col): mb.add(vs, F, us, cs)
    return Q
def worn(mb, R, c, size, rz=0, tilt=(0, 0), rough=.045, col=None, bev=None):
    """Pietra lavorata a mano e consumata: pianta squadrata irregolare, spigoli smussati e chiari, piano ondulato. c = centro del piano superiore, size = larghezza, profondita', altezza."""
    w, d, h = size; b = bev or min(.05, h*.22, w*.12); e = L3(3, 2, 1); K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; O = []
    for (ax, ay), (bx, by) in zip(K, K[1:]+K[:1]):
        for i in range(e):
            t = i/e; j = rough*(.5 if i == 0 else 1.); O.append(((lerp(ax, bx, t)*(.93 if i == 0 and e > 1 else 1.))*w/2+R.gauss(0, j)*min(w, .8), (lerp(ay, by, t)*(.93 if i == 0 and e > 1 else 1.))*d/2+R.gauss(0, j)*min(d, .8)))
    n = len(O); k = R.uniform(.88, 1.1); u0, v0 = R.random(), R.random(); U = lambda p: uv(PLASTER, tri_wave(p.x*.55+u0+p.z*.3), tri_wave(p.y*.55+p.z*.8+v0)); vs, us, cs, F = [], [], [], []
    ins = lambda x, y, q: (x-math.copysign(min(abs(x), q), x), y-math.copysign(min(abs(y), q), y))
    rings = [[Vector((x*.97, y*.97, -h)) for x, y in O]]+([[Vector((x*1.015, y*1.015, -h*.5)) for x, y in O]] if C.lod == 0 and h > .16 else [])+[[Vector((x, y, -b)) for x, y in O], [Vector((*ins(x, y, b), R.uniform(-.008, .004))) for x, y in O]]; sh = [.55]+[.80]*(len(rings)-3)+[.95, 1.24]
    def face(P_, S_): m = len(vs); vs.extend(P_); us.extend(U(p) for p in P_); cs.extend(q*k for q in S_); F.append(tuple(range(m, m+len(P_))))
    for a, bb, s0, s1 in zip(rings, rings[1:], sh, sh[1:]):
        for i in range(n): j = (i+1) % n; q = R.uniform(.93, 1.07); face([a[i], a[j], bb[j], bb[i]], [s0*q, s0*q, s1*q, s1*q])
    t = rings[-1]; m = len(vs); vs += t+[Vector((0, 0, R.uniform(-.004, .010)))]; us += [U(p) for p in t]+[U(vs[-1])]; cs += [k*R.uniform(1.0, 1.14) for _ in t]+[k*R.uniform(.88, 1.0)]; F += [(m+i, m+(i+1) % n, m+n) for i in range(n)]
    with put(mb, c[0], c[1], c[2], rz, tilt[0], tilt[1]), tint(mb, col or R.choice(PIETRE)): mb.add(vs, F, us, cs, smooth=False)
PIETRE = ('#9C978A', '#8F8C84', '#A8A294', '#878580', '#A09A88')
def moss(mb, R, p, s, col=None, flat=.42, hang=0., fuzz=1.):
    """Muschio vero: zolla lobata nella superficie delle foglie (niente contorno), bordo sfumato e ciuffetti; hang la fa colare oltre lo spigolo."""
    if s > .17 and C.lod < 2:                                                                     # le zolle grandi sono grappoli di cuscinetti
        for i in range(L3(6, 3, 1)): a = 2.4*i+R.uniform(-.4, .4); q = s*(0 if i == 0 else R.uniform(.45, .72)); moss(mb, R, Vector(p)+Vector((math.cos(a)*q, math.sin(a)*q, -flat*s*.45*(q/s)**2)), min(.165, s*R.uniform(.42, .62)) if s < .4 else s*R.uniform(.34, .41), col, min(.8, flat*1.35), hang, fuzz*.45)
        return
    c = hx(col or R.choice(SMUSCHIO)); n, m = (L3(13, 8, 5), L3(4, 2, 1)) if fuzz >= 1 else (L3(9, 6, 5), L3(3, 1, 1)); sd = R.uniform(0, 90); p = Vector(p); vs, cs = [p+Vector((0, 0, s*flat))], [tuple(q*1.18 for q in c)]; o = getattr(mb, 't', None); mb.t = None; ax = R.uniform(.8, 1.25)
    for j in range(1, m+1):
        t = j/m
        for i in range(n):
            a = 6.2832*i/n; k = s*t*(1+.75*n3((math.cos(a)*1.3, math.sin(a)*1.3, sd), 1.)); q = Vector((math.cos(a)*k*ax, math.sin(a)*k/ax, 0)); g = n3((q.x*9, q.y*9, sd), 1.); vs.append(p+q+Vector((0, 0, s*flat*(1-t**2.3)*(1+.7*g)-(.05*s+hang*max(0, k/s-.8)) * (t == 1)))); b = lerp(1.15, .62, t**1.8)*(1+.8*g)*R.uniform(.84, 1.16); cs.append((c[0]*b*(1+.10*g), c[1]*b, c[2]*b))
    mb.add(vs, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    if C.lod == 0:
        for _ in range(round(min(26, 8+s*110)*fuzz)): v = R.choice(vs[1:]); d = v-p; lam(mb, v-Vector((0, 0, .006)), Vector((d.x/s+R.gauss(0, .5), d.y/s+R.gauss(0, .5), R.uniform(.5, 1.6))), R.uniform(.035, .075), .007, c, R.uniform(.75, 1.15))
    mb.t = o
def marsh_rib_arch(R):
    """Costola di gigante piantata nel colle: due zanne d'osso che si cercano senza toccarsi. Alta 7,5 m, luce 7 m a mezza altezza; si passa sotto."""
    mb = MB()
    for sg in (-1, 1):
        P_ = [(sg*2.75, .10, -.7), (sg*3.45, .02, 1.2), (sg*3.62, -.05, 3.0), (sg*3.10, -.08, 5.0), (sg*1.95, -.04, 6.55), (sg*.62, .06, 7.42)]
        Q = limb(mb, R, P_, lambda t: lerp(.44, .15, t**1.5)*(1+.12*math.sin(t*5)), OSSO, 16, .20, .075, .3, 11*sg, PLASTER, False); e, d = Q[-1], (Q[-1]-Q[-2]).normalized()
        with tint(mb, '#D9C8A4'):                                                                 # punta scheggiata
            for a, l, w in ((.4, .55, .075), (2.3, .34, .07), (4.2, .24, .08)): o = Vector((math.cos(a)*d.z, math.sin(a), -math.cos(a)*d.x))*.07; limb(mb, R, [e+o-d*.12, e+o+d*l*.5, e+o*1.3+d*l], lambda t, w=w: lerp(w, .012, t), '#D9C8A4', 6, .16, .05, .2, a, PLASTER)
        if C.lod < 2:
            for _ in range(L3(9, 4, 0)):                                                          # crepe lunghe, scure
                j = R.randrange(2, len(Q)-4); a = R.uniform(0, 6.28); c = Q[j]; ax = (Q[j+1]-Q[j-1]).normalized(); s_ = ax.cross(Vector((0, 1, 0))).normalized(); u = ax.cross(s_); o = s_*math.cos(a)+u*math.sin(a); r = lerp(.44, .15, (j/(len(Q)-1))**1.5)*1.13; w = ax.cross(o)*.012; l = R.uniform(.25, .7)
                mb.add([c+o*r-w, c+o*r+w, c+o*r+ax*l], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [(.42, .34, .25)]*3, smooth=False)
        for z_, k in ((.0, 9),):                                                         # muschio che sale dal piede
            for _ in range(L3(k, k//2, 1)): t = R.uniform(.05, .10); c = Q[round(t*(len(Q)-1))]; a = R.uniform(0, 6.28); moss(mb, R, c+Vector((math.cos(a)*.40, math.sin(a)*.40, -.05)), R.uniform(.10, .22), R.choice(SMUSCHIO))
        for a in [6.28*i/7+R.uniform(-.2, .2) for i in range(7)]:                                 # sassi rincalzati al piede
            s_ = R.uniform(.42, .85); c = Vector((sg*3.0+math.cos(a)*.72, math.sin(a)*.72, -.16))
            with tint(mb, R.choice(SPIETRA)): boulder(mb, R, tuple(c), (s_*1.25, s_, s_*.8), rough=.15)
            if R.random() < .6: moss(mb, R, c+Vector((0, 0, s_*.62)), s_*.40, R.choice(SMUSCHIO))
        with tint(mb, '#8C4A3A'): wrap(mb, sg*3.62, -.05, 2.62, .43, 4) if C.lod < 2 else None    # legatura votiva coi nastri
        for q, (x, l) in enumerate(((.10, 1.1), (-.12, .8), (.26, .65))): ribbon(mb, R, [(sg*3.62+x, -.50, 2.62), (sg*3.62+x+.03, -.54, 2.62-l*.5), (sg*3.62+x-.02, -.49, 2.62-l)], .10, NASTRI[(q+(sg > 0)*2) % 5])
        [fern(mb, R, sg*3.0+x, y, 0, R.uniform(.5, .8)) for x, y in ((-.9, -.5), (.95, -.4), (.2, 1.0))]
        for _ in range(L3(50, 16, 3)): a = R.uniform(0, 6.28); r = R.uniform(.5, 1.3); blade(mb, R, (sg*3.0+math.cos(a)*r, math.sin(a)*r, -.05), R.uniform(.18, .5), L3(.03, .06, .13), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .65)
    return mb, [((sg*3.35-.42 if sg > 0 else -3.77, -.45, -.5), (sg*3.35+.42 if sg > 0 else -2.93, .45, 3.6)) for sg in (-1, 1)]
NASTRI = ('#C98A3E', '#6F93A3', '#B85F3C', '#DDBE7C', '#7C8E5C')
def ribbon(mb, R, P_, w, col, side=None):
    """Striscia di stoffa lungo una curva: doppia faccia nel materiale delle foglie, colore piu' cupo nelle pieghe, orlo sfrangiato."""
    m = L3(14, 7, 3); Q = catmull([Vector(p) for p in P_], m); m = len(Q)-1; sx = Vector(side or (1, 0, 0)); c = hx(col); k0 = R.uniform(0, 6); vs, cs = [], []
    for j, p in enumerate(Q):
        for q in (-1, -.33, .33, 1): b = .22*math.sin(j*1.1+k0+q*1.6); vs.append(p+sx*w*q*(.5+.05*math.sin(j*.9+k0))+Vector((0, -.018*b*4*(q*q < .5), 0))); cs.append(tuple(z*(.92+b) for z in c))
    F = [(j*4+i, j*4+i+1, j*4+i+5, j*4+i+4) for j in range(m) for i in range(3)]; o = getattr(mb, 't', None); mb.t = None; mb.add(vs, F, [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    if C.lod == 0:
        d = (Q[-1]-Q[-2]).normalized()
        for i in range(6): p = Q[-1]+sx*w*(i/5-.5); mb.add([p-sx*w*.06, p+sx*w*.06, p+d*R.uniform(.04, .08)], [(0, 1, 2)], [uv(PLASTER, .5, .5)]*3, [tuple(z*.8 for z in c)]*3, mat=2, smooth=False)
    mb.t = o
def iron_lantern(mb, R, x, y, z, s=1.):
    """Lanterna di ferro da posare: base, quattro montanti, vetro acceso, cappello a gradini e anello."""
    with put(mb, x, y, z, R.uniform(-12, 12), 0, 0, s):
        lathe(mb, [(0, 0, .7), (.15, 0, .8), (.15, .03, 1), (.11, .05, 1)], IRON, n=L3(8, 6, 4)); lathe(mb, [(.14, .33, .8), (.15, .35, 1), (.10, .41, 1), (.07, .42, .9), (.06, .47, 1), (.015, .50, 1)], IRON, n=L3(8, 6, 4))
        with tint(mb, '#FFB04A'): lathe(mb, [(.085, .05, 1), (.095, .19, 1.1), (.085, .33, 1)], FIRE, n=L3(8, 6, 4))
        [log_iron(mb, R, (math.cos(a)*.115, math.sin(a)*.115, .04), (math.cos(a)*.115, math.sin(a)*.115, .35)) for a in (math.pi*(k+.5)/2 for k in range(4))]
        if C.lod == 0: cord(mb, [Vector((math.cos(a)*.05, 0, .54+math.sin(a)*.05)) for a in (2*math.pi*k/10 for k in range(11))], .008, '#4A4540')
def marsh_shrine_altar(R):
    """Altare: lastra di pietra scheggiata su due ceppi, nastri votivi che scendono fino a terra, lanterna e ciotole. Piano a 1,12 m."""
    mb = MB(); T_ = 1.12
    for x in (-.78, .76):
        for q in range(3): w = R.uniform(.62, .78); worn(mb, R, (x+R.uniform(-.03, .03), R.uniform(-.03, .03), .325*(q+1)-.01), (w, R.uniform(.74, .88), .34), R.uniform(-3, 3))
    worn(mb, R, (0, 0, T_), (2.40, 1.14, .17), rough=.022, col='#ACA598', bev=.04)
    for _ in range(L3(8, 4, 0)):                                                                  # tacche incise e consumate
        x, y = R.uniform(-1.05, 1.05), R.uniform(-.45, .45); a = R.uniform(-.5, .5); d = Vector((math.cos(a), math.sin(a), 0))*R.uniform(.08, .2); w = Vector((-d.y, d.x, 0)).normalized()*.008; p = Vector((x, y, T_+.004)); mb.add([p-d-w, p+d-w, p+d+w, p-d+w], [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [(.36, .35, .32)]*4, smooth=False)
    for q, (x, w, back, drop, run) in enumerate(((-.86, .20, .30, 1.0, .35), (-.52, .14, .10, .80, .0), (-.20, .24, .42, 1.09, .75), (.16, .13, .05, .62, .0), (.40, .20, .30, 1.09, .50), (.02, .11, .25, 1.09, 1.0))):
        c = NASTRI[q % 5]; P_ = [(x-.05, back, T_+.018+q*.002), (x+.02, -.30, T_+.022+q*.002), (x+.03, -.60, T_+.014), (x+.04, -.645, T_-.12), (x+.02+R.uniform(-.04, .04), -.66, T_-drop*.55), (x+R.uniform(-.06, .06), -.70, max(.03, T_-drop))]
        if run: P_ += [(x+.06, -.76-run*.4, .03), (x+R.uniform(-.2, .2), -.76-run, .025)]
        ribbon(mb, R, P_, w, c)
    iron_lantern(mb, R, .86, .10, T_, 1.05)
    for x, y, s_, c in ((.58, .32, .9, '#A8623E'), (-1.0, .28, .8, '#7C6A56'), (-.02, .36, .7, '#B58A5A')):                 # ciotole d'offerta
        with put(mb, x, y, T_, 0, 0, 0, s_), tint(mb, c): lathe(mb, [(0, 0, .7), (.06, 0, .8), (.10, .04, 1), (.115, .08, 1.05), (.10, .08, .9), (.07, .04, .6), (0, .035, .5)], TERRA, n=L3(12, 8, 5))
    if C.lod == 0:
        for x, y in ((-1.0, .28), (.58, .32)): [chunk(mb, R, (x+R.gauss(0, .035), y+R.gauss(0, .035), T_+.075), (.05, .05, .05), True, False) for _ in range(5)]
    for x, y, s_ in ((-1.12, -.40, .15), (1.10, -.45, .12), (-1.05, .50, .18), (1.02, .48, .13), (.30, .54, .12)): moss(mb, R, Vector((x, y, T_-.02)), s_, R.choice(SMUSCHIO))
    for x, y, s_ in ((-1.25, -.35, .42), (1.22, .30, .5), (-1.15, .55, .36), (1.1, -.5, .28), (.0, .6, .3)):
        with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.1), (s_*1.25, s_, s_*.7), rough=.15)
        moss(mb, R, Vector((x, y, s_*.42)), s_*.38, R.choice(SMUSCHIO))
    [fern(mb, R, x, y, 0, R.uniform(.35, .55)) for x, y in ((-1.4, .1), (1.45, -.1), (.35, .8))]
    for _ in range(L3(60, 20, 3)): blade(mb, R, (R.choice((-1, 1))*R.uniform(.6, 1.4), R.uniform(-.5, .7), -.04), R.uniform(.12, .34), L3(.028, .055, .12), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    return mb, [((-1.2, -.57, 0), (1.2, .57, T_), 'rot', 0)]
def marsh_shrine_aedicule(R):
    """Edicola di pietra a capanna: spalle di conci, fondo murato, architrave di tronco, falde di lastre muschiate; dentro una nicchia con candele e una figurina."""
    mb = MB(); X, Y, H = .80, .62, 1.62
    for sg in (-1, 1):
        for q in range(6):
            z = H*(q+.5)/6; k = 2 if q % 2 else 1
            for i in range(k):
                d = 2*Y/k; y = -Y+d*(i+.5)
                worn(mb, R, (sg*(X-.20)+R.uniform(-.02, .02), y+R.uniform(-.015, .015), z+H/12), (.42+R.uniform(-.03, .06), d+.01, H/6+.01), R.uniform(-2, 2))
    for q in range(5):
        for i in range(3):
            worn(mb, R, (-.40+.40*i+(.08 if q % 2 else -.06), Y-.16+R.uniform(-.012, .012), H*(q+1)/5), (.42, .28, H/5+.01))
    for q, w in enumerate((1.76, 1.25, .76, .30)):                                                # timpano sul fondo
        k = (4, 3, 2, 1)[q]; [worn(mb, R, ((i-(k-1)/2)*w/k, Y-.16, H+.19*(q+1)), (w/k+.01, .27, .20)) for i in range(k)]
    with tint(mb, '#6E5540'): log(mb, R, (-X-.22, -Y+.10, H+.05), (X+.22, -Y+.10, H+.05), .10, .09, wob=.12); log(mb, R, (0, -Y-.22, H+.80), (0, Y+.16, H+.80), .085, wob=.1); [log(mb, R, (sg*(X+.16), -Y+.02, H+.06), (0, -Y+.02, H+.76), .075, .065, wob=.12) for sg in (-1, 1)]
    a = math.degrees(math.atan2(.74, X+.22))
    with tint(mb, '#5C4838'):                                                                     # tavolato sotto le lastre
        for sg in (-1, 1):
            with put(mb, sg*(X+.24)/2, 0, H+.455, 0, 0, sg*a): [cut_box(mb, -.68, .68, lerp(-Y-.16, Y+.06, i/5)+.004, lerp(-Y-.16, Y+.06, (i+1)/5)-.004, 0, .035, R.uniform(.8, 1.1), .006) for i in range(5)]; quad(mb, [(-.68, Y+.06, -.036), (.68, Y+.06, -.036), (.68, -Y-.16, -.036), (-.68, -Y-.16, -.036)], PLASTER, .7)
    for sg in (-1, 1):                                                                            # falde: tre corsi di lastre a spacco
        for q in range(3):
            y = -Y-.20
            while y < Y+.10:
                w = R.uniform(.30, .52); w = Y+.18-y if Y+.18-y < .5 else w; t = (q+.5)/3; x = sg*lerp(X+.24, .06, t); z = lerp(H+.06, H+.84, t)+.05
                worn(mb, R, (x, y+w/2, z+R.uniform(.03, .05)), (.50, w-.008, .075), R.uniform(-2, 2), (0, sg*a), col=R.choice(('#8A877E', '#96928A', '#7C7A75')))
                if R.random() < .55: moss(mb, R, Vector((x, y+w/2, z+.05)), R.uniform(.10, .19), R.choice(SMUSCHIO))
                y += w
    with tint(mb, '#A39D90'): worn(mb, R, (0, .07, .72), (.84, .56, .13), rough=.02, col='#ACA598'); [worn(mb, R, (x, .10, .60), (.20, .36, .62)) for x in (-.27, .27)]
    if C.lod < 2:
        for x, h in ((-.27, .20), (-.17, .12), (.26, .16)):                                       # candele
            with put(mb, x, .02+R.uniform(-.05, .05), .72):
                with tint(mb, '#EBDDB8'): lathe(mb, [(.032, 0, .8), (.030, h*.9, 1), (.018, h, 1.05), (0, h-.01, .9)], PLASTER, n=8)
                with tint(mb, '#FFC04E'): lathe(mb, [(0, h+.005, 1), (.012, h+.025, 1.1), (0, h+.065, 1.1)], FIRE, n=5)
        with tint(mb, '#CFC4AC'): lathe(mb, [(0, 0, .7), (.09, 0, .8), (.085, .12, 1), (.05, .22, 1), (.042, .25, .8), (.062, .30, 1.05), (.05, .36, 1), (0, .385, 1)], PLASTER, (0, .10, .72), n=L3(12, 8, 5))
    for q, (x, l) in enumerate(((-.62, .75), (-.50, .5), (.60, .62))): ribbon(mb, R, [(x, -Y-.02, H-.02), (x+.02, -Y-.05, H-l*.5), (x-.02, -Y-.02, H-l)], .09, NASTRI[q+1])
    for x, y, s_ in ((-1.05, -.35, .5), (1.08, -.1, .42), (.9, .6, .55), (-.95, .55, .45), (1.0, -.62, .26)):
        with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.12), (s_*1.25, s_, s_*.75), rough=.15)
        moss(mb, R, Vector((x, y, s_*.44)), s_*.4, R.choice(SMUSCHIO))
    [fern(mb, R, x, y, 0, R.uniform(.35, .6)) for x, y in ((-1.15, .1), (1.2, .3), (-.8, -.85))]
    for _ in range(L3(50, 16, 3)): blade(mb, R, (R.choice((-1, 1))*R.uniform(.8, 1.3), R.uniform(-.8, .8), -.04), R.uniform(.14, .4), L3(.028, .055, .12), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    return mb, [((-X-.05, -Y-.05, -.1), (X+.05, Y+.05, H+.1), 'rot', 0), ((-X-.2, -Y-.2, H+.1), (X+.2, Y+.15, H+.8), 'rot', 0)]
def marsh_stone_bridge_6(R):
    """Ponticello di pietra ad arco: campata 6 m lungo X, piano largo 2,4 m, capi a quota 0, freccia 0,9; spalle fino a -1,4. Parapetti bassi di pietre muschiate."""
    mb = MB(); L, W, f_ = 3., 1.2, .9; z = lambda x: f_*(1-(x/L)**2); A, zs, za = 2.05, -.95, .46; arch = lambda x: zs+(za-zs)*math.sqrt(max(0, 1-(x/A)**2)) if abs(x) < A else -9; n = L3(13, 13, 7)
    for i in range(n):                                                                            # piano: lastre su due o tre file, giunti sfalsati
        x0, x1 = lerp(-L, L, i/n), lerp(-L, L, (i+1)/n); xm = (x0+x1)/2; sl = math.degrees(math.atan(2*f_*xm/L/L)); k = 3 if i % 2 else 2; C_ = [-W-.05]+sorted(lerp(-W, W, (q+1)/k)+R.uniform(-.16, .16) for q in range(k-1))+[W+.05]; l = (x1-x0)/math.cos(math.radians(sl))
        for a, b in zip(C_, C_[1:]):
            worn(mb, R, (xm, (a+b)/2, z(xm)+R.uniform(-.012, .008)), (l-.012, b-a-.012, .20), 0, (0, sl), rough=.02, bev=.03)
            if R.random() < .5 and C.lod < 2: moss(mb, R, Vector((x0, b, z(x0)-.03)), R.uniform(.05, .13), R.choice(SMUSCHIO))
    m = L3(20, 12, 6)                                                                             # intradosso e fronti
    P_ = [(A*math.cos(math.pi*(1-i/m)), zs+(za-zs)*math.sin(math.pi*i/m)) for i in range(m+1)]; E = W+.26; Ei = E-.10
    with tint(mb, '#77756F'):
        for (xa, z0), (xb, z1) in zip(P_, P_[1:]):
            for q in range(L3(6, 3, 1)): ya, yb = lerp(-Ei, Ei, q/L3(6, 3, 1)), lerp(-Ei, Ei, (q+1)/L3(6, 3, 1)); mb.add([(xa, ya, z0), (xa, yb, z0), (xb, yb, z1), (xb, ya, z1)], [(3, 2, 1, 0)], [uv(PLASTER, *t) for t in ((.1, .1), (.1, .6), (.4, .6), (.4, .1))], [R.uniform(.78, 1.12)]*4, smooth=False)
        for x in (-A, A): mb.add([(x, -Ei, -1.5), (x, Ei, -1.5), (x, Ei, zs), (x, -Ei, zs)], [(0, 1, 2, 3) if x < 0 else (3, 2, 1, 0)], [uv(PLASTER, *t) for t in ((.1, .1), (.6, .1), (.6, .3), (.1, .3))], [.8]*4, smooth=False)
    for s_ in (0, 180):
        with put(mb, 0, 0, 0, s_):
            nx = L3(28, 16, 8); X_ = [lerp(-L-.25, L+.25, i/nx) for i in range(nx+1)]
            with tint(mb, '#86827A'):                                                             # malta dietro ai conci
                for a, b in zip(X_, X_[1:]): lo = lambda x: max(-1.5, arch(x)) if abs(x) < A else -1.5; hi = lambda x: (z(x) if abs(x) < L else 0)-.02; mb.add([(a, -E+.01, lo(a)), (b, -E+.01, lo(b)), (b, -E+.01, hi(b)), (a, -E+.01, hi(a))], [(0, 1, 2, 3)], [uv(PLASTER, .1, .1), uv(PLASTER, .3, .1), uv(PLASTER, .3, .4), uv(PLASTER, .1, .4)], [R.uniform(.66, .8)]*4, smooth=False)
            v = L3(15, 11, 7)
            for i in range(v):                                                                    # conci a ventaglio
                a = math.pi*(i+.5)/v; x, zz = -A*math.cos(a), zs+(za-zs)*math.sin(a); d = Vector((-math.cos(a)*(za-zs), 0, math.sin(a)*A)).normalized(); w = math.pi*(A+za-zs)/2/v
                worn(mb, R, (x+d.x*.33, -E, zz+d.z*.33), (w*1.0, .28, .36), 0, (0, math.degrees(math.atan2(d.x, d.z))), rough=.02, col=R.choice(('#A8A294', '#B0A998', '#9C978A')))
            zz = -1.32
            while zz < .75:                                                                       # filari
                x = -L-.22+R.uniform(0, .2)
                while x < L+.2:
                    w = R.uniform(.30, .58)*L3(1, 1.25, 2.); xm = x+w/2; t = (z(xm) if abs(xm) < L else 0)
                    if zz+.10 < t-.02 and (abs(xm)-w*.5 > A+(.24 if zz > zs-.1 else .0) or zz-.12 > arch(min(abs(xm), A-.01))+.20):
                        worn(mb, R, (xm, -E+.03, zz+.13), (w-.005, .24+R.uniform(0, .06), .262))
                    x += w
                zz += .255
            x = -L-.15; i = 0
            while x < L+.1:                                                                       # parapetto basso, pietre di taglio
                w = R.uniform(.40, .70); xm = x+w/2; zz = z(xm) if abs(xm) < L else 0; sl = math.degrees(math.atan(2*f_*max(-L, min(L, xm))/L/L)); h = R.uniform(.34, .46)
                worn(mb, R, (xm, -W-.15, zz+h-.05), (w+.01, .33, h), 0, (0, sl))
                if R.random() < .75: moss(mb, R, Vector((xm, -W-.16, zz+h-.06)), R.uniform(.12, .22), R.choice(SMUSCHIO))
                x += w
            for x in [R.uniform(-L, L) for _ in range(L3(9, 5, 0))]:                              # erba e tralci che pendono
                for _ in range(L3(12, 5, 0)): p = Vector((x+R.gauss(0, .12), -E-.10, (z(x) if abs(x) < L else 0)-.05)); lam(mb, p, Vector((R.gauss(0, .3), -.35, -1)), R.uniform(.18, .42), .022, hx(R.choice(('#7C8E3E', '#93A04C', '#5E7034'))), R.uniform(.7, 1.1))
    for sx in (-1, 1):
        for y in (-1.75, -1.5, 1.55, 1.8):
            s_ = R.uniform(.45, .8); x = sx*(L+R.uniform(-.1, .35))
            with tint(mb, R.choice(SPIETRA)): boulder(mb, R, (x, y, -.35), (s_*1.3, s_, s_*.9), rough=.15)
            moss(mb, R, Vector((x, y, s_*.40-.05)), s_*.42, R.choice(SMUSCHIO)); fern(mb, R, x+R.uniform(-.3, .3), y*1.12, -.05, R.uniform(.4, .7))
    for _ in range(L3(80, 26, 4)): sx, sy = R.choice((-1, 1)), R.choice((-1, 1)); blade(mb, R, (sx*(L+R.uniform(-.4, .5)), sy*R.uniform(1.45, 1.95), -.25), R.uniform(.35, .75), L3(.03, .06, .13), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    N = 8; Z = [z(lerp(-L, L, i/N)) for i in range(N+1)]; B = lambda i: lerp(-L, L, i/N)
    return mb, [((B(i), -W-.3, -.6), (B(i+1), W+.3, 0), Z[i], Z[i+1], 'x') for i in range(N)]+[((B(i), sy*(W+.15)-.13, -.6), (B(i+1), sy*(W+.15)+.13, 0), Z[i]+.40, Z[i+1]+.40, 'x') for i in range(N) for sy in (-1, 1)]+[((sx*2.6-.45, -1.45, -1.4), (sx*2.6+.45, 1.45, -.1), 'rot', 0) for sx in (-1, 1)]
def marsh_moss_steps(R):
    """Gradini del colle: dieci pedate di pietre diseguali affondate nel muschio, salgono 2,0 m in 3,8 m verso +Y, larghi 2,6. In fila si allungano; fra una rampa e l'altra sta bene mountain_path_landing."""
    mb = MB(); n, H, L, hw = 10, 2., 3.8, 1.3; wx = lambda t: .10*math.sin(t*5.2)
    with tint(mb, '#4C5630'): mb.add([(-hw-.35, -.05, -.25), (hw+.35, -.05, -.25), (hw+.35, L+.05, H-.12), (-hw-.35, L+.05, H-.12)], [(0, 1, 2, 3)], [uv(S_PAINT[3], .1+.8*(k in (1, 2)), .1+.8*(k > 1)) for k in range(4)], [.7]*4, smooth=False)
    for i in range(n):
        y0, z_ = L*i/n, H*(i+1)/n; x = -hw+wx(i/n)+R.uniform(-.22, .16); e = hw+wx(i/n)+R.uniform(-.16, .22)
        while x < e-.05:
            w = R.uniform(.55, 1.5); w = e-x if e-x-w < .42 else w; f = R.uniform(-.09, .05); D = L/n+.16
            worn(mb, R, (x+w/2, y0+D/2-.05+f, z_+R.uniform(-.022, .012)), (w-.01, D, .30), R.uniform(-5, 5), (R.uniform(-1.6, 1.6), R.uniform(-1.6, 1.6)), rough=.065, bev=.05)
            for _ in range(L3(3, 2, 0)):
                if R.random() < .75: moss(mb, R, (x+R.uniform(0, w), y0+L/n-R.uniform(.0, .06), z_-.01), R.uniform(.08, .20), flat=.30)
            if R.random() < .45: moss(mb, R, (x+R.choice((0, w)), y0-.02, z_-.02), R.uniform(.07, .13), flat=.35, hang=.06)
            x += w
    for sg in (-1, 1):
        for t in [(i+.5)/7 for i in range(7)]:
            s_ = R.uniform(.42, .85); p = Vector((sg*(hw+R.uniform(.36, .54))+wx(t), L*t, H*t-.22))
            with tint(mb, R.choice(SPIETRA)): boulder(mb, R, tuple(p), (s_, s_*1.1, s_*.85), rough=.16)
            moss(mb, R, p+Vector((0, 0, s_*.66)), s_*.46, R.choice(SMUSCHIO))
        for _ in range(L3(18, 9, 3)): t = R.random(); moss(mb, R, (sg*(hw+R.uniform(.05, .8))+wx(t), L*t, H*t+.02), R.uniform(.20, .46))
        for _ in range(L3(7, 4, 0)): t = R.random(); fern(mb, R, sg*(hw+R.uniform(.45, .8)), L*t, H*t-.02, R.uniform(.4, .75))
        for _ in range(L3(80, 26, 4)): t = R.random(); blade(mb, R, (sg*(hw+R.uniform(.0, .85)), L*t, H*t-.06), R.uniform(.15, .42), L3(.03, .06, .13), R.uniform(.3, 1.), R.uniform(0, 6.28), R.choice((0, 1, 2)), .7)
    return mb, [((-hw-.3, 0, -.4), (hw+.3, L, 0), 0., H)]
def alder(kind):
    def go(R):
        """Ontano della palude: tronco sinuoso retto da radici a trampolo, rami storti e chioma rada. a = 10,5 m, piega a destra; b = 9 m, doppia curva."""
        mb = MB(); b_ = kind == 'b'; z0 = 1.9 if b_ else 2.3; r0 = .25 if b_ else .29
        T_ = [(0, 0, z0-.5), (.16, 0, z0+.6), (.80, .14, z0+1.9), (.50, .05, z0+3.4), (-.42, -.10, z0+4.8), (-.15, 0, z0+6.1)] if b_ else [(0, 0, z0-.5), (-.24, .05, z0+.8), (-.80, .10, z0+2.4), (-.20, -.05, z0+4.2), (1.0, .05, z0+5.8), (1.25, .15, z0+7.4)]
        Q = limb(mb, R, T_, lambda t: r0*(1.18-.12*min(1, t*6))*(1-t)**.55*.95+.07, ONTANO, 16, .16, .22, 1.3, 3+5*b_); k = 7 if b_ else 8
        for i in range(k):                                                                        # radici: arco, ginocchio, punta nel fango; una su due si biforca
            a = 6.28*i/k+R.uniform(-.22, .22); d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0)); l = R.uniform(1.6, 3.0)*(.85 if b_ else 1.); w = R.uniform(-.55, .55); kn = z0*R.uniform(.42, .72)
            zt = z0+R.uniform(.35, 1.1); c0 = min(Q, key=lambda p: abs(p.z-zt)); P_ = [c0+d*.05, Vector((c0.x*.4, c0.y*.4, 0))+d*r0*1.0+Vector((0, 0, z0+R.uniform(-.1, .15))), d*l*.40+s_*w*.7+Vector((0, 0, kn)), d*l*.62+s_*w*-.1+Vector((0, 0, kn*.62)), d*l*.86+s_*w*.8+Vector((0, 0, kn*.22)), d*l+s_*w*.4+Vector((0, 0, -.15)), d*l*1.08+s_*w*.5+Vector((0, 0, -.9))]
            limb(mb, R, P_, lambda t: lerp(r0*.74, .055, t**.55)*(1+.16*math.sin(t*17+i)), ONTANO, 9, .16, .24, 1.2, i*2.3)
            if i % 2 == 0 or C.lod == 0:
                f = P_[2].lerp(P_[3], .3); sg = R.choice((-1, 1)); limb(mb, R, [f+Vector((0, 0, .05)), f+d*l*.14+s_*sg*.30+Vector((0, 0, -kn*.30)), f+d*l*.22+s_*sg*.55+Vector((0, 0, -kn*.95)), f+d*l*.24+s_*sg*.62+Vector((0, 0, -kn-.8))], lambda t: lerp(.085, .035, t), ONTANO, 6, .24, .14, .6, i*3.1)
            if C.lod < 2 and R.random() < .8: moss(mb, R, P_[2]+Vector((0, 0, .06)), R.uniform(.10, .18), R.choice(SMUSCHIO))
        with tint(mb, ONTANO): chunk(mb, R, (0, 0, z0+.02), (r0*2.2, r0*2.2, .8), True, False)
        tips = []
        for q in range(8 if b_ else 9):                                                           # rami: partono dal terzo alto, si torcono e si dividono
            t = lerp(.50, .98, (q+.5)/9); p = Q[round(t*(len(Q)-1))]; a = q*2.4+R.uniform(-.4, .4); d = Vector((math.cos(a), math.sin(a), R.uniform(.05, .55))).normalized(); l = R.uniform(2.2, 3.7)*(1.2-.50*t); s_ = Vector((-d.y, d.x, 0))*R.choice((-1, 1))*R.uniform(.35, .9)
            P_ = [p, p+d*l*.3+Vector((0, 0, .10)), p+d*l*.52+s_*.6+Vector((0, 0, R.uniform(.0, .45))), p+d*l*.76-s_*.1+Vector((0, 0, R.uniform(-.25, .2))), p+d*l+s_*.4+Vector((0, 0, R.uniform(-.45, .35)))]; r1 = lerp(.19, .09, t); B_ = limb(mb, R, P_, lambda u, r1=r1: lerp(r1, .022, u**.8), ONTANO, 7, .20, .13, 1., q*1.7); tips.append((B_[-1], d, 1.))
            for w in range(L3(6, 4, 2)):
                u = R.uniform(.35, .95); p2 = B_[round(u*(len(B_)-1))]; a2 = a+R.choice((-1, 1))*R.uniform(.5, 1.3); d2 = Vector((math.cos(a2), math.sin(a2), R.uniform(-.25, .6))).normalized(); l2 = R.uniform(.6, 1.4); D_ = [p2, p2+d2*l2*.5+Vector((0, 0, R.uniform(-.08, .12))), p2+d2*l2]; limb(mb, R, D_, lambda u: lerp(.035, .010, u), ONTANO, 5, .22, .08, .5, w); tips.append((D_[-1], d2, .8))
        cg = [hx(c) for c in ('#5F7440', '#4F6538', '#74864A', '#8A9150')]
        for p, d, s_ in tips+[(Q[-1], Vector((0, 0, 1)), 1.2)]:                                   # ciuffi di foglie tonde, radi
            g = R.choice(cg)
            for _ in range(round(L3(40, 13, 4)*s_)):
                o = Vector((R.gauss(0, .34), R.gauss(0, .34), R.gauss(.02, .20)))*s_; q = p-d*.15+o; k = max(.55, min(1.25, .85+.7*o.z))*R.uniform(.85, 1.15); v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(-.9, .3))).normalized(); lam(mb, q, v, R.uniform(.15, .23)*L3(1, 1.6, 2.7), R.uniform(.055, .08)*L3(1, 1.6, 2.7), g, k)
        if C.lod < 2:
            for _ in range(L3(16, 6, 0)):                                                         # barbe di lichene
                p, d, s_ = R.choice(tips); p = p-d*R.uniform(.2, .7); l = R.uniform(.35, .9); [lam(mb, p+Vector((R.gauss(0, .04), R.gauss(0, .04), 0)), Vector((R.gauss(0, .1), R.gauss(0, .1), -1)), l*R.uniform(.6, 1), .016, hx('#8E9A78'), R.uniform(.6, .95)) for _ in range(L3(5, 3, 0))]
            for t in (.08, .16, .25, .36, .47): p = Q[round(t*(len(Q)-1))]; a = R.uniform(0, 6.28); moss(mb, R, p+Vector((math.cos(a)*r0*.7, math.sin(a)*r0*.7, 0)), R.uniform(.07, .12), R.choice(SMUSCHIO))
        return mb, [((-r0*1.3, -r0*1.3, z0-.6), (r0*1.3, r0*1.3, z0+2.4), 'rot', 0), ((-1.0, -1.0, -1.), (1.0, 1.0, z0-.4), 'rot', 0)]
    return go
def marsh_stump_step(R):
    """Ceppo da guado: sporge 0,32 m dall'acqua (quota 0 = pelo), piano segato con anelli e muschio sul bordo. Si salta da uno all'altro."""
    mb = MB(); bark_log(mb, R, (0, 0, -1.0), (0, 0, .32), .47, .42, caps=(0, 1), col='#5E5246', seg=L3(6, 3, 1))
    for i in range(7): a = 6.28*i/7+R.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); limb(mb, R, [d*.34+Vector((0, 0, .10)), d*.52+Vector((0, 0, -.08)), d*.74+Vector((0, 0, -.45))], lambda t: lerp(.12, .05, t), '#5E5246', 7, .14, .14, .5, i)
    for _ in range(L3(13, 7, 3)): a = R.uniform(0, 6.28); q = R.uniform(.33, .44); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, .30), R.uniform(.08, .17), flat=.34, hang=.05)
    for _ in range(L3(5, 3, 1)): a, q = R.uniform(0, 6.28), R.uniform(.05, .32); moss(mb, R, (math.cos(a)*q, math.sin(a)*q, .315), R.uniform(.07, .15), flat=.20)
    for _ in range(L3(26, 9, 2)): a = R.uniform(0, 6.28); blade(mb, R, (math.cos(a)*.42, math.sin(a)*.42, .22), R.uniform(.08, .22), L3(.022, .04, .09), R.uniform(.5, 1.1), a, R.choice((0, 1, 2)), .7)
    return mb, [((-.40, -.40, -1.), (.40, .40, .32), 'rot', 0)]
def marsh_lily_pads(R):
    """Tappeto di ninfee, 3,4 x 2,6 m, a pelo d'acqua (quota 0): foglie tonde con lo spacco e l'orlo rialzato, tre fiori bianchi."""
    mb = MB(); pads = []
    for _ in range(600):
        r = R.uniform(.13, .34); a, q = R.uniform(0, 6.28), math.sqrt(R.random()); x, y = math.cos(a)*q*1.55, math.sin(a)*q*1.15
        if all((x-u)**2+(y-v)**2 > ((r+s_)*.88)**2 for u, v, s_ in pads): pads.append((x, y, r))
        if len(pads) >= 34: break
    n = L3(20, 10, 6); o = getattr(mb, 't', None); mb.t = None
    for i, (x, y, r) in enumerate(pads):
        a0 = R.uniform(0, 6.28); c = hx(R.choice(('#5E8048', '#6F8E4C', '#4E7244', '#8A9A52', '#7A7A48'))); z = .022+.005*(i % 3); vs, cs = [Vector((x, y, z))], [tuple(q*1.15 for q in c)]
        for ring, (k, h, sh) in enumerate(((.62, .0, .95), (1., .022*(r/.3), 1.12))):
            for j in range(n+1): a = a0+lerp(.16, 6.12, j/n); w = 1+.035*math.sin(a*5+i); vs.append(Vector((x+math.cos(a)*r*k*w, y+math.sin(a)*r*k*w, z+h*(1+.8*math.sin(a*3+i))))); cs.append(tuple(q*sh*(.90 if j % 2 else 1.05) for q in c))
        mb.add(vs, [(0, 1+j, 2+j) for j in range(n)]+[(1+j, n+2+j, n+3+j, 2+j) for j in range(n)], [uv(PLASTER, .5, .5)]*len(vs), cs, mat=2)
    for x, y, r in sorted(pads, key=lambda p: -p[2])[1:8:3]:
        p = Vector((x+r*.7, y-r*.5, .05))
        for q, (m, l, e) in enumerate(((9, .19, .25), (8, .16, .7), (6, .12, 1.4), (4, .08, 2.6))):
            for j in range(m): a = 6.28*(j+.5*(q % 2))/m; lam(mb, p, Vector((math.cos(a), math.sin(a), e)), l, l*.26, (1.0, .97, .93), .95)
        [lam(mb, p+Vector((0, 0, .02)), Vector((math.cos(a), math.sin(a), 2.2)), .05, .008, hx('#E8B63C'), 1.1) for a in (j*.9 for j in range(L3(7, 3, 0)))]
    mb.t = o; return mb, []
def boardwalk(ang):
    def go(R):
        """Passerella di assi del canneto, larga 1,8 m, piano a 0,40 m sul pelo dell'acqua, lunga 4 m. Dritta: da x = -2 a x = 2. Curva: parte da (-2, 0) verso +X e gira di 30 gradi (_l verso il fondo, _r verso il fronte)."""
        mb = MB(); L, W, zt = 4., .90, .40; th = math.radians(ang)
        def f(s, o=0., z=0.):                                                                     # s lungo il percorso, o di traverso (positivo a sinistra)
            if not ang: return Vector((s-2, o, z)), 0.
            r = L/abs(th); q = 1 if ang > 0 else -1; a = s/r; return Vector((-2+math.sin(a)*(r-q*o), q*(r-math.cos(a)*(r-q*o)), z)), q*a
        n = L3(15, 11, 6); w_ = [R.uniform(.7, 1.3) for _ in range(n)]; k = L/sum(w_); s = 0.
        for i, w in enumerate(q*k for q in w_):
            e0, e1 = R.uniform(-.13, .10), R.uniform(-.10, .13); p, a = f(s+w/2, (e0+e1)/2, zt-.035+R.uniform(-.008, .008)); c = R.choice(('#8C8271', '#7E7363', '#99907E', '#857A68', '#746A5B', '#8A8468'))
            with put(mb, p.x, p.y, p.z, math.degrees(a)+90+R.gauss(0, 1.6), R.gauss(0, .5), R.gauss(0, .4)), tint(mb, c): plank(mb, R, (0, 0, 0), (2*W+e1-e0, w-.022, .07))
            if R.random() < .42 and C.lod < 2: q = R.choice((-1, 1)); p, _ = f(s, q*R.uniform(.45, .92), zt+.004); moss(mb, R, p, R.uniform(.06, .15), flat=.26)
            s += w
        for o in (-.62, .62): limb(mb, R, [f(L*i/4, o+R.uniform(-.03, .03), zt-.15)[0] for i in range(5)], lambda t: .075, '#6A5C4C', 7, .4, .10, .4, o*9)
        for i, s in enumerate((.35, 1.35, 2.45, 3.5)):                                            # pali legati, uno per lato a scalare
            for q in (-1, 1):
                p, a = f(s+q*.18, q*(W+.10)); h = zt+R.uniform(.10, .52); d = Vector((R.gauss(0, .035), R.gauss(0, .035), 0))
                with tint(mb, R.choice(('#7A6A56', '#6E604F', '#857560'))): log(mb, R, tuple(p+Vector((0, 0, -1.3))+d), (p.x, p.y, h), .095, .085, wob=.16, seg=L3(4, 2, 1))
                wrap(mb, p.x, p.y, zt+.02, .108, 3); limb(mb, R, [p+Vector((0, 0, zt-.16)), f(s, 0, zt-.17)[0]], lambda t: .055, '#6A5C4C', 6, .5, .1, .3, i)
                if R.random() < .5: moss(mb, R, (p.x, p.y, h-.01), .085, flat=.4, hang=.05)
                for _ in range(L3(9, 3, 0)): g = R.uniform(0, 6.28); blade(mb, R, (p.x+math.cos(g)*.2, p.y+math.sin(g)*.2, -.1), R.uniform(.3, .75), L3(.028, .055, .1), R.uniform(.3, 1.), g, R.choice((0, 1, 2)), .7)
        m = 6 if ang else 1; B = []
        for i in range(m): p, a = f(L*(i+.5)/m); c, z_ = math.cos(a), math.sin(a); u, v = p.x*c+p.y*z_, p.y*c-p.x*z_; h = L/m/2+.05*(m > 1); B.append(((u-h, v-W, zt-.4), (u+h, v+W, zt), 'rot', math.degrees(a)))   # il motore gira la scatola attorno all'origine
        return mb, B
    return go
SHRINE = {"marsh_rib_arch": marsh_rib_arch, "marsh_shrine_altar": marsh_shrine_altar, "marsh_shrine_aedicule": marsh_shrine_aedicule, "marsh_stone_bridge_6": marsh_stone_bridge_6, "marsh_moss_steps": marsh_moss_steps, "marsh_alder_a": alder('a'), "marsh_alder_b": alder('b'), "marsh_stump_step": marsh_stump_step, "marsh_lily_pads": marsh_lily_pads, "marsh_boardwalk_4": boardwalk(0), "marsh_boardwalk_curve_l": boardwalk(30), "marsh_boardwalk_curve_r": boardwalk(-30)}
SHRINE = {n_: no_skirt(f_) for n_, f_ in SHRINE.items()}
