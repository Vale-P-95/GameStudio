# Bottega dei cartai di Scrivenhold, pezzi del gruppo B (eseguito da hollow_plains_interiors.py).
# Macchina ad acqua che batte la polpa: ogni parte mobile e' un pezzo a se', col perno nell'origine e l'asse di rotazione lungo X.
sh_B_ASSE = 1.05                       # altezza dell'asse della ruota grande e dell'albero a camme
sh_B_MUTE = .185                       # inclinazione dei fianchi dei denti
sh_B_WOOD, sh_B_DARKW, sh_B_RUST = ('#7E5638', '#6E4A30', '#74492F'), '#5E3E28', (1.14, .97, .84)
sh_B_LAP = ('#A89C94', '#948A88', '#A39890', '#9C9290', '#B0A49A')
def sh_B_ext(mb, pts, x0, x1, col, bev=.006, reg=None, uvf=None, sh=1., shf=None):
    """Sagoma chiusa nel piano YZ (in senso antiorario vista da +X) estrusa lungo X, con smusso sui due bordi."""
    n = len(pts); reg = reg or PLASTER; ins = []
    for i in range(n):
        a, b, c = pts[i-1], pts[i], pts[(i+1) % n]; e, f = Vector((b[0]-a[0], b[1]-a[1])), Vector((c[0]-b[0], c[1]-b[1])); e.normalize(); f.normalize(); m = Vector((-(e.y+f.y), e.x+f.x)); m = m.normalized() if m.length > 1e-6 else Vector((-e.y, e.x)); k = bev/max(.45, m.dot(Vector((-e.y, e.x)))); ins.append((b[0]+m.x*k, b[1]+m.y*k))
    ring = [(x0, ins), (x0+bev, pts), (x1-bev, pts), (x1, ins)]; vs = [(x, *p) for x, P in ring for p in P]; uvf = uvf or (lambda p: (.2+p[0]+p[1]*.8, .2+.5*abs(p[2])+.3*p[0]))
    fs = [(q*n+i, q*n+(i+1) % n, q*n+n+(i+1) % n, q*n+n+i) for q in range(3) for i in range(n)]+[tuple(range(n))[::-1], tuple(3*n+i for i in range(n))]
    shf = shf or (lambda p: sh); cs = [shf(v) for v in vs]
    with tint(mb, col): mb.add(vs, fs, [uv(reg, *uvf(v)) for v in vs], cs, smooth=False)
def sh_B_arc(mb, r0, r1, x0, x1, a0, a1, n, col, bev=.008, reg=None, sh=1.):
    """Settore di corona attorno a X: quarti di cerchione, fasce di ferro."""
    S = [(r1, x0+bev), (r1, x1-bev), (r1-bev, x1), (r0+bev, x1), (r0, x1-bev), (r0, x0+bev), (r0+bev, x0), (r1-bev, x0)]; reg = reg or W_PAINT[1]; full = abs(a1-a0) > 6.28; vs, us, cs = [], [], []
    for i in range(n+1):
        a = lerp(a0, a1, i/n); t = tri_wave(a*(r0+r1)*.24)
        for k, (r, x) in enumerate(S): vs.append((x, r*math.cos(a), r*math.sin(a))); us.append(uv(reg, t, .08+.84*abs(2*k/8-1))); cs.append(sh*(.70 if k in (4, 5) else 1.))
    fs = [(i*8+k, i*8+8+k, i*8+8+(k+1) % 8, i*8+(k+1) % 8) for i in range(n) for k in range(8)]+([] if full else [tuple(range(8)), tuple(n*8+k for k in range(8))[::-1]])
    with tint(mb, col): mb.add(vs, fs, us, cs, smooth=False)
def sh_B_turnx(mb, prof, col, c=(0, 0, 0), reg=None, n=16):
    """Tornito con l'asse lungo X; prof = (raggio, x, ombra)."""
    with put(mb, *c, ry=90): turn(mb, prof, col, reg=reg or PLASTER, n=n)
def sh_B_ring(mb, c, r, t, col, ax='z', n=14, m=5):
    """Anello tondo chiuso: volantini, maniglie, collari."""
    f = {'z': lambda a: (r*math.cos(a), r*math.sin(a), 0), 'y': lambda a: (r*math.cos(a), 0, r*math.sin(a)), 'x': lambda a: (0, r*math.cos(a), r*math.sin(a))}[ax]
    tube(mb, [Vector(c)+Vector(f(6.2832*i/n)) for i in range(n+1)], t, col=col, n=m, reg=PLASTER, k=1, caps=False)
def sh_B_nail(mb, x, y, z, s=1, r=.011, col=IRONC, n=6):
    """Testa di chiodo bombata che sporge verso X (s = verso)."""
    vs = [(x, y+r*math.cos(6.2832*i/n), z+r*math.sin(6.2832*i/n)) for i in range(n)]+[(x+s*r*.55, y+r*.62*math.cos(6.2832*i/n), z+r*.62*math.sin(6.2832*i/n)) for i in range(n)]; fs = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(n+i for i in range(n))]
    with tint(mb, col): mb.add(vs, fs if s > 0 else [f[::-1] for f in fs], [uv(PLASTER, .3, .3)]*(2*n), [.75]*n+[1.1]*n)
def sh_B_tooth(rp, n, a, add=.034, ded=.040, cl=.0045):
    """Dente a trapezio: raggio primitivo rp, n denti, angolo a. La stessa formula per le due ruote, cosi' ingranano."""
    w = math.pi*rp/n/2-cl; P = [(-ded-.012, w+(ded+.012)*sh_B_MUTE), (0, w), (add-.008, w-(add-.008)*sh_B_MUTE-.0015), (add, w-add*sh_B_MUTE-.009)]; c, s = math.cos(a), math.sin(a)
    return [((rp+r)*c-t*s, (rp+r)*s+t*c) for r, t in [(r, -t) for r, t in P]+P[::-1]]
def sh_B_block(mb, R, c, s, col=None, bev=.016, ax=0, rot=None):
    """Concio di pietra dagli spigoli consumati, un po' irregolare."""
    j = lambda q: q*R.uniform(.4, 1.6); a, b = {0: (s[1], s[2]), 1: (s[0], s[2]), 2: (s[1], s[0])}[ax]; L = s[ax]; a, b = a/2, b/2; k = [j(bev) for _ in range(8)]
    P = [(a-k[0], -b), (a, -b+k[1]), (a, b-k[2]), (a-k[3], b), (-a+k[4], b), (-a, b-k[5]), (-a, -b+k[6]), (-a+k[7], -b)]; reg = R.choice(S_PAINT); u0, v0, q = R.uniform(0, .3), R.uniform(0, .3), R.uniform(.88, 1.05)
    o = mb.M.copy(); mb.M = o @ Matrix.Translation(c) @ (rot or Matrix()) @ {0: Matrix(), 1: Matrix.Rotation(math.pi/2, 4, 'Z'), 2: Matrix.Rotation(-math.pi/2, 4, 'Y')}[ax]
    sh_B_ext(mb, P, -L/2, L/2, col or R.choice(sh_B_LAP), bev, reg, lambda p: (u0+.5*abs(p[0]/L+.5)+.25*(p[1]/a+1)*.5, v0+.6*(p[2]/b+1)*.5+.1*(p[1]/a+1)*.5), shf=lambda p: q*(1. if abs(p[0]) < L/2-bev*.5 else .92)*R.uniform(.92, 1.04)); mb.M = o
def sh_B_on(mb, o, x, y, z, giro=0):
    """Monta un pezzo rotante nella macchina: l'asse X locale guarda chi entra (-Y), girato di `giro` gradi sul proprio perno."""
    k = mb.M.copy(); mb.M = k @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Rotation(math.radians(giro), 4, 'X'); merge(mb, o); mb.M = k
def sh_B_wind(mb, c, r, k, t=.014, col='#C9A46A', ax='z', n=10):
    """Giri di corda stretti attorno a un palo, ognuno un po' storto."""
    for i in range(k):
        q = (i-(k-1)/2)*t*1.75; d = .006*math.sin(i*2.3+c[0]*9); p = [(r+t*.4)*Vector((math.cos(6.2832*j/n), math.sin(6.2832*j/n), 0))+Vector((0, 0, q+d*math.sin(6.2832*j/n+i))) for j in range(n)]
        if ax == 'x': p = [Vector((v.z, v.x, v.y)) for v in p]
        tube(mb, [Vector(c)+v for v in p+[p[0]]], t, col=col if i % 2 else tuple_hex(col, .90), n=5, reg=PLASTER, k=1, caps=False)
def sh_B_mount(mb, R, x, y, r=.08):
    """Cuscinetto d'ottone a cappello: due gusci, flangia, bulloni e tazza dell'olio."""
    with put(mb, x, y, sh_B_ASSE, -90):
        arc = lambda q, a, b, m: [(q*math.cos(lerp(a, b, i/m)), q*math.sin(lerp(a, b, i/m))) for i in range(m+1)]
        sh_B_ext(mb, [(-r-.075, -.070), (r+.075, -.070), (r+.075, -.030), (r+.038, -.006)]+arc(r+.034, 0, math.pi, 8)+[(-r-.038, -.006), (-r-.075, -.030)], -.058, .058, BRASS, .008)
        sh_B_turnx(mb, [(r+.002, -.012, .6), (r+.022, -.010, .9), (r+.024, .006, 1), (r+.004, .010, .7)], COPPER, (.062, 0, 0), n=13)
        for s in (-1, 1): turn(mb, [(.017, 0, .7), (.017, .012, 1), (.009, .024, 1), (0, .026, 1)], IRONC, (0, s*(r+.056), -.030), PLASTER, 6)
        turn(mb, [(.012, 0, .7), (.012, .018, .9), (.022, .026, 1), (.022, .046, 1), (.008, .058, 1), (0, .060, 1)], BRASS, (0, 0, r+.030), PLASTER, 8)
# ---------- parti mobili
def p_sh_cog_big(R, r=.60, n=36):
    """Ruota dentata grande di rovere, asse X, origine nel mozzo: r = raggio primitivo .60, esterno .634, 36 denti; un dente sta esatto su +Y.
    +X e' il davanti (mozzo lungo); quarti di cerchione sovrapposti, sei razze, chiodi e fasce di ferro."""
    mb = MB(); T = 2*math.pi; W = .056; cols = ('#7E5638', '#74492F', '#865C3C', '#6E4A30')
    for i in range(12): a = T*(i-.5)/12; sh_B_arc(mb, .452, .562, -W, W, a+.004, a+T/12-.004, 3, cols[i % 3], .008, W_PAINT[i % 4])
    for i in range(12):
        a = T*i/12
        for s in (-1, 1): sh_B_arc(mb, .474, .544, min(s*W, s*(W+.014)), max(s*W, s*(W+.014)), a+.004, a+T/12-.004, 3, cols[(i+1) % 4], .005, W_PAINT[(i+1) % 4]); [sh_B_nail(mb, s*(W+.013), .509*math.cos(a+q), .509*math.sin(a+q), s) for q in ((.05, T/24, T/12-.05) if s > 0 else (T/24,))]
    for i in range(n):
        a = T*i/n; q = R.uniform(.86, 1.06); sh_B_ext(mb, sh_B_tooth(r, n, a), -W-.004, W+.004, R.choice(('#865C3C', '#7E5638', '#8E6240')), .006, W_PAINT[i % 4], lambda p, i=i: (.1+.07*(i % 9)+p[0]*.6, .3+p[1]*.4+p[2]*.3), shf=lambda p, q=q: q*(.74 if math.hypot(p[1], p[2]) < r-.02 else 1.03))
    for i in range(6):
        a = 60*i+30
        with put(mb, rx=a): sh_B_ext(mb, [(.09, -.074), (.30, -.056), (.468, -.066), (.468, .066), (.30, .056), (.09, .074)], -.038, .038, cols[i % 3], .010, W_PAINT[i % 4], lambda p: (p[1]*.9, .5+p[2]*3.2), shf=lambda p: .80+.24*min(1, p[1]/.3)); [sh_B_nail(mb, s*.037, .19, t, s, .012) for s in (-1, 1) for t in (-.034, .034)]; [sh_B_nail(mb, s*.037, .43, 0, s, .013) for s in (-1, 1)]
    sh_B_turnx(mb, [(0, -.062, .6), (.135, -.062, .7), (.146, -.050, 1), (.146, .050, 1), (.132, .066, .95), (.104, .072, .7), (.100, .150, 1), (.092, .165, .95), (.070, .167, .8), (.066, .150, .5), (0, .148, .5)], sh_B_DARKW, reg=W_PAINT[2], n=20)
    sh_B_turnx(mb, [(0, .147, .8), (.058, .147, .8), (.058, .176, 1), (.046, .186, 1), (0, .188, 1)], '#7E5638', reg=ENDS[0], n=14); sh_B_turnx(mb, [(.012, .186, .8), (.012, .200, 1), (0, .202, 1)], IRONC, n=8)
    for x, q in ((.104, .102), (.140, .101), (.034, .147), (-.034, .147)): sh_B_arc(mb, q-.004, q+.010, x-.013, x+.013, 0, T, 20, '#54525A', .003, PLASTER)
    for i in range(6): sh_B_nail(mb, .068, .118*math.cos(T*i/6), .118*math.sin(T*i/6), 1, .013)
    return mb
def p_sh_cog_small(R, r=.20, n=12):
    """Ingranaggio piccolo di ferro, asse X: r = raggio primitivo .20, esterno .234, 12 denti; a riposo ha un VANO esatto su -Y,
    cosi' ingrana col dente su +Y della ruota grande senza correzioni. +X e' il davanti."""
    mb = MB(); T = 2*math.pi; W = .062; rust = lambda k: tuple(q*k for q in sh_B_RUST)
    for i in range(n): q = R.uniform(.92, 1.08); sh_B_ext(mb, sh_B_tooth(r, n, T*(i+.5)/n), -W, W, '#55514E', .006, shf=lambda p, q=q: rust(q*(.70 if math.hypot(p[1], p[2]) < r-.02 else 1.12)))
    sh_B_turnx(mb, [(0, -.040, .6), (.118, -.040, .6), (.124, -W, .85), (.158, -W, .9), (.164, -W+.008, .8), (.164, W-.008, .8), (.158, W, 1.1), (.124, W, 1.1), (.118, .036, .62), (.074, .034, .78), (.070, .080, 1.05), (.060, .092, 1.1), (0, .093, .9)], '#4A4442', n=36)
    sh_B_arc(mb, .066, .080, .060, .078, 0, T, 18, '#77757C', .003, PLASTER); sh_B_turnx(mb, [(.034, .092, .7), (.034, .108, 1), (.026, .114, 1.1), (0, .115, 1)], '#77757C', n=6)
    for i in range(6): sh_B_nail(mb, .035, .098*math.cos(T*i/6), .098*math.sin(T*i/6), 1, .014, '#77757C')
    for i in range(12): sh_B_nail(mb, W-.001, .141*math.cos(T*i/12), .141*math.sin(T*i/12), 1, .008, '#54525A', 5)
    return mb
def p_sh_beater_shaft(R, L=1.14, r=.075, camme=((.085, 90.), (-.275, 0.)), fasce=(-.44, -.13, .27, .46)):
    """Albero di rovere cerchiato di ferro, asse X, centrato nell'origine. camme = (x, gradi) di ogni camma doppia: due becchi opposti,
    punta a .29 dall'asse, 90 = becchi in verticale. camme=() e' l'albero liscio della ruota grande."""
    mb = MB(); h = L/2; T = 2*math.pi
    sh_B_turnx(mb, [(0, -h, .6), (r*.86, -h, .7), (r, -h+.012, .95), (r, 0, 1), (r, h-.012, .95), (r*.86, h, .7), (0, h, .6)], sh_B_DARKW, reg=W_PAINT[2], n=16)
    for x in fasce: sh_B_arc(mb, r-.004, r+.007, x-.020, x+.020, 0, T, 18, '#54525A', .003, PLASTER); [rod(mb, ((x, (r+.004)*math.cos(a), (r+.004)*math.sin(a))), (x, (r+.014)*math.cos(a), (r+.014)*math.sin(a)), .009, IRONC, .005, 6) for a in (.4, .4+T/3, .4+2*T/3)]
    for x, g in camme:
        sh_B_arc(mb, r-.004, r+.012, x-.060, x+.060, 0, T, 20, IRONC, .004, PLASTER)
        for q in (0, 180):
            with put(mb, rx=g+q):
                tip = [(.25+.04*math.cos(a), .04*math.sin(a)) for a in (math.radians(d) for d in range(-75, 76, 25))]
                sh_B_ext(mb, [(.055, -.066), (.13, -.052)]+tip+[(.13, .052), (.055, .066)], x-.044, x+.044, '#54525A', .007, shf=lambda p: tuple(k*(.72+1.25*min(.30, max(0, p[1]-.05))) for k in sh_B_RUST))
                [sh_B_nail(mb, x+s*.043, .118, t, s, .012, '#77757C') for s in (-1, 1) for t in (-.026, .026)]
    return mb
def p_sh_beater_hammer(R, L=.90):
    """Maglio, asse del perno lungo X nell'origine, manico verso +Y. A 0 gradi e' giu' nella polpa (piede a z -.74); gradi positivi = alza."""
    mb = MB(); T = 2*math.pi
    with put(mb, rx=-90):                                                                           # manico: asse Z locale = +Y
        turn(mb, [(0, -.16, .6), (.050, -.16, .7), (.060, -.145, 1), (.061, .30, 1), (.055, L-.08, .95), (.048, L+.12, .9), (.040, L+.135, .8), (0, L+.137, .7)], sh_B_DARKW, reg=W_PAINT[2], n=14)
        for z, q in ((-.12, .061), (.115, .062), (.235, .062), (L-.135, .056), (L+.112, .050)): turn(mb, [(q-.004, z-.020, .6), (q+.009, z-.017, .9), (q+.009, z+.017, 1), (q-.004, z+.020, .7)], '#54525A', reg=PLASTER, n=16)
    sh_B_turnx(mb, [(0, -.075, .6), (.066, -.075, .7), (.080, -.062, .95), (.080, .062, 1), (.066, .075, 1.), (.030, .076, .5), (0, .070, .4)], IRONC, n=16); [sh_B_nail(mb, s*.074, .052*math.cos(a), .052*math.sin(a), s, .009, '#77757C') for s in (-1, 1) for a in (.8, 2.37, 3.94, 5.5)]
    sh_B_ext(mb, [(.26, -.070), (.72, -.070), (.72, -.052), (.69, -.030), (.29, -.030), (.26, -.052)], -.046, .046, '#77757C', .005, shf=lambda p: .8 if p[2] > -.06 else 1.)       # piastra d'usura dove batte la camma
    for y in (.31, .67): seg(mb, R, (-.052, y, -.050), (-.052, y, .058), (.030, .010), IRONC, .003); seg(mb, R, (.052, y, -.050), (.052, y, .058), (.030, .010), IRONC, .003); seg(mb, R, (-.057, y, .062), (.057, y, .062), (.030, .010), IRONC, .003)
    k = lambda p: tuple(q*(.86+.9*max(0, p[2]+.02)) for q in (1.06, .98, .92))                       # testa: masso di ferro smussato con cappello allargato
    sh_B_ext(mb, [(L-.052, -.170), (L+.052, -.170), (L+.082, -.135), (L+.082, .085), (L-.082, .085), (L-.082, -.135)], -.092, .092, '#54525A', .022, shf=k)
    sh_B_ext(mb, [(L-.084, .080), (L+.084, .080), (L+.100, .100), (L+.100, .142), (L+.066, .176), (L-.066, .176), (L-.100, .142), (L-.100, .100)], -.108, .108, IRONC, .020, shf=k)
    for s in (-1, 1): sh_B_turnx(mb, [(.034, .0, .7), (.034, .012, 1), (.022, .020, 1.1), (0, .021, 1.)] if s > 0 else [(0, -.021, 1.), (.022, -.020, 1.1), (.034, -.012, 1), (.034, 0, .7)], '#77757C', (s*.091, L, -.02), n=10); [sh_B_nail(mb, s*.091, L+y, z, s, .011, '#77757C') for y in (-.052, .052) for z in (-.105, .055)]
    turn(mb, [(.036, -.60, .7), (.042, -.52, .85), (.056, -.22, 1), (.060, -.165, .7)], '#865C3C', (0, L, 0), W_PAINT[1], 14)
    [turn(mb, [(q-.004, z-.014, .6), (q+.009, z-.011, .9), (q+.009, z+.011, 1), (q-.004, z+.014, .7)], IRONC, (0, L, 0), PLASTER, 16) for z, q in ((-.205, .057), (-.40, .048))]
    turn(mb, [(0, -.740, .5), (.078, -.740, .5), (.096, -.725, .75), (.099, -.665, .95), (.106, -.655, 1), (.106, -.630, 1.1), (.096, -.620, 1), (.070, -.600, .85), (.056, -.560, .9), (.060, -.545, 1.05), (.060, -.520, 1.1), (.040, -.512, .6)], IRONC, (0, L, 0), PLASTER, 22)
    return mb
# ---------- la parte ferma
def sh_B_pulp(mb, R, x0, x1, y0, y1, z, nx=28, ny=20):
    """Polpa densa: grumi, pieghe e gli anelli lasciati dal piede dei magli."""
    def f(u, v):
        x, y = lerp(x0, x1, u), lerp(y0, y1, v); d = min(math.hypot(x-.70, y-b) for b in (-.68, -.32)); h = .030*n3((x, y, 0), 6, 3)+.024*abs(n3((x, y, 4), 9, 5))-.010+.010*math.cos(d*70)*math.exp(-d*9)
        return Vector((x, y, z+h+.012*max(0, 1-min(u, 1-u, v, 1-v)*9)))
    s = lambda u, v: .86+9*(f(u, v).z-z)
    with tint(mb, '#EADFC4'): sheet(mb, f, nx, ny, PLASTER, lambda u, v: tuple(max(.62, min(1.12, s(u, v)))*k for k in (1., .985, .95)), lambda u, v: (.1+.7*u, .1+.7*v))
def p_sh_beater_base(R):
    """Parte ferma: zoccolo e vasca di pietra con la polpa, telaio di rovere, cuscinetti d'ottone, tubo dell'acqua, corde e paratoia.
    Schiena sul muro (y = 0), davanti a -Y. Vuota: ruote, alberi e magli si aggiungono con p_sh_beater o come pezzi mobili."""
    mb = MB(); X0, X1, cx0, cx1, cy0, cy1, H = -1.12, 1.07, .19, .97, -.84, -.12, .64
    # nucleo scuro dietro i giunti, poi i conci
    [box(mb, R, c, s, '#5E5450', 0, bev=.004) for c, s in (((-.48, -.475, .29), (1.25, .90, .57)), ((.58, -.895, .29), (.90, .06, .57)), ((1.02, -.475, .29), (.06, .90, .57)), ((.58, -.06, .29), (.90, .08, .57)))]
    def run(a, b, w):
        k = max(1, round((b-a)/w)); q = [a]+[lerp(a, b, i/k)+R.uniform(-.16, .16)*(b-a)/k for i in range(1, k)]+[b]; return zip(q, q[1:])
    for z0, z1, w in ((0, .20, .40), (.20, .385, .33), (.385, .545, .42)):
        for a, b in run(X0, X1, w): sh_B_block(mb, R, ((a+b)/2, -.905+R.uniform(-.008, .008), (z0+z1)/2), (b-a-.008, .11, z1-z0-.007))
        for x in (X0+.05, X1-.05):
            for a, b in run(-.855, -.005, w): sh_B_block(mb, R, (x+R.uniform(-.006, .006), (a+b)/2, (z0+z1)/2), (.11, b-a-.008, z1-z0-.007), ax=1)
    for a, b in run(-1.14, 1.09, .52): sh_B_block(mb, R, ((a+b)/2, -.905, .592), (b-a-.007, .17, .096), '#B0A49A', .020)                                            # orlo di lastre consumate
    for a, b in run(cx0-.10, 1.09, .5): sh_B_block(mb, R, ((a+b)/2, -.06, .592), (b-a-.007, .12, .096), '#A89C94', .018)
    for a, b in run(-.818, -.122, .36): sh_B_block(mb, R, (1.03, (a+b)/2, .592), (.12, b-a-.007, .096), '#B0A49A', .020, 1); sh_B_block(mb, R, (.135, (a+b)/2, .592), (.12, b-a-.007, .096), '#A39890', .018, 1)
    for a, b in run(-1.14, .070, .42):
        for c, d in run(-.818, -.005, .42): sh_B_block(mb, R, ((a+b)/2, (c+d)/2, .592), (b-a-.007, d-c-.007, .090), None, .014)
    with tint(mb, '#948A88'):
        for p in (((cx0, cy1), (cx1, cy1)), ((cx1, cy0), (cx0, cy0)), ((cx0, cy0), (cx0, cy1)), ((cx1, cy1), (cx1, cy0))): (x, y), (u, v) = p; quad(mb, [(x+(.004 if x < .5 else -.004), y+(.004 if y < -.5 else -.004), .42), (u+(.004 if u < .5 else -.004), v+(.004 if v < -.5 else -.004), .42), (u+(.004 if u < .5 else -.004), v+(.004 if v < -.5 else -.004), .575), (x+(.004 if x < .5 else -.004), y+(.004 if y < -.5 else -.004), .575)], S_PAINT[2], .72)
    sh_B_pulp(mb, R, cx0-.02, cx1+.02, cy0-.02, cy1+.02, .520)
    for x, L in ((.40, .20), (.47, .10), (.86, .26), (.80, .13)):                                    # colature di polpa sull'orlo
        soft(mb, (x, -.93, .630), (.11, .13, .022), '#E2D4B4', 2.2, .22, 8, 5); tube(mb, [(x, -.975, .638), (x+.004, -.997, .620), (x+.002, -.998, .56), (x-.004, -.974, .53), (x, -.970, .53-L)], .014, .007, '#E2D4B4', 6, PLASTER, 2)
    # telaio
    A = sh_B_ASSE; zb = A-.13
    for y in (-.87, -.13):
        box(mb, R, (-.13, y, zb), (1.34, .13, .12), sh_B_WOOD[0], 0, bev=.014)
        for x in (-.70, -.20, .44):
            box(mb, R, (x, y, (.635+zb-.06)/2), (.12, .115, zb-.06-.635), sh_B_WOOD[1 if x > 0 else 2], 2, bev=.012); box(mb, R, (x, y, .652), (.145, .140, .030), '#54525A', 0, bev=.004)
        for a, b in ((-.64, -.44), (-.26, -.42), (-.14, .02), (.38, .22)): seg(mb, R, (a, y, .70), (b, y, zb-.055), (.075, .055), sh_B_DARKW, .010)
        for x in (-.785, .525): seg(mb, R, (x-.006, y, zb), (x+.006, y, zb), (.140, .130), '#54525A', .004); 
        [rod(mb, (x, y-.062, zb), (x, y-.078, zb), .016, '#77757C', .011, 6) for x in (-.70, -.20, .44)]
        for x in (-.5, .3): sh_B_mount(mb, R, x, y, .08 if x < 0 else .075)
    box(mb, R, (-.20, -.50, zb), (.11, .62, .11), sh_B_DARKW, 1, bev=.012)
    for y in (-.87, -.50, -.13):                                                                     # forcelle del perno dei magli
        box(mb, R, (-.20, y, 1.135), (.115, .085, .31), sh_B_WOOD[(y > -.6)+0], 2, bev=.014); box(mb, R, (-.20, y, 1.297), (.135, .105, .022), '#54525A', 0, bev=.005)
        for s in ((-1, 1) if y > -.8 else (-1,)): box(mb, R, (-.20, y+s*.046, 1.20), (.095, .009, .150), IRONC, 2, bev=.003); [rod(mb, (-.20+q, y+s*.049, 1.15), (-.20+q, y+s*.057, 1.15), .008, '#77757C', .005, 5) for q in (-.03, .03)]
    rod(mb, (-.20, -.955, 1.21), (-.20, -.055, 1.21), .024, '#77757C', n=12); [rod(mb, (-.20, y, 1.21), (-.20, y+.022, 1.21), .038, IRONC, n=6) for y in (-.947, -.080)]
    # legni a terra davanti alle ruote e spigolo di rovere sul lato libero
    box(mb, R, (-.58, -1.09, .075), (1.08, .20, .15), sh_B_WOOD[2], 0, bev=.018); [box(mb, R, (x, -1.09, .078), (.045, .212, .160), '#54525A', 1, bev=.004) for x in (-1.02, -.16)]
    box(mb, R, (.17, -1.095, .165), (.38, .25, .33), sh_B_WOOD[0], 0, bev=.016); box(mb, R, (.17, -1.095, .345), (.42, .28, .045), sh_B_WOOD[1], 0, bev=.012)
    for x in (-.005, .345):
        box(mb, R, (x, -1.222, .165), (.060, .012, .325), '#54525A', 2, bev=.003); box(mb, R, (x+(-.022 if x < .1 else .022), -1.19, .165), (.012, .070, .325), '#54525A', 2, bev=.003); [rod(mb, (x, -1.226, z), (x, -1.240, z), .012, '#77757C', .008, 6) for z in (.05, .165, .28)]
    rod(mb, (.17, -1.215, .17), (.17, -1.236, .17), .050, '#77757C', .044, 12); rod(mb, (.17, -1.234, .17), (.17, -1.250, .17), .022, IRONC, .016, 6)
    box(mb, R, (1.10, -.945, .37), (.10, .115, .74), sh_B_WOOD[0], 2, bev=.016); box(mb, R, (1.10, -.945, .752), (.125, .140, .028), '#54525A', 0, bev=.005); box(mb, R, (1.112, -.45, .47), (.070, .88, .13), sh_B_WOOD[2], 1, bev=.014); box(mb, R, (1.112, -.45, .10), (.070, .88, .15), sh_B_DARKW, 1, bev=.014); [rod(mb, (1.145, y, z), (1.158, y, z), .014, '#77757C', .009, 6) for y in (-.80, -.45, -.10) for z in (.10, .47)]
    # pali dietro la ruota, traversa, corde
    cz = 1.70; py = -.075; rp = '#C9A46A'
    for x in (-.93, .06): box(mb, R, (x, py, 1.24), (.095, .095, 1.21), sh_B_WOOD[x > 0], 2, bev=.016); sh_B_wind(mb, (x, py, cz-.10), .062, 3, .015, rp); box(mb, R, (x, py, 1.858), (.115, .115, .030), sh_B_DARKW, 0, bev=.010)
    ty = py-.082; tube(mb, [(-1.08, ty, cz-.006), (-.4, ty, cz+.008), (.76, ty, cz)], .036, .032, '#8A5F3C', 10, W_PAINT[1], 2)
    for x in (-.93, .06):
        for s in (-1, 1): tube(mb, [(x-s*.060, ty+.02, cz-.075), (x-s*.035, ty-.045, cz-.022), (x+s*.035, ty-.045, cz+.022), (x+s*.060, ty+.02, cz+.075), (x+s*.058, py+.058, cz+.060), (x-s*.058, py+.058, cz-.060), (x-s*.060, ty+.02, cz-.075)], .013, col=rp if s > 0 else '#B8925A', n=5, reg=PLASTER, k=2, caps=False)
    gx = .64; sh_B_wind(mb, (gx, ty, cz), .034, 3, .010, rp, 'x', 10)                                 # carrucola che alza la paratoia
    pz = cz-.150; [tube(mb, [(gx, ty+s*.010, cz-.030), (gx, ty+s*.024, cz-.080), (gx, ty+s*.026, pz)], .008, col=IRONC, n=6, reg=PLASTER, k=2) for s in (-1, 1)]
    with put(mb, gx, ty, pz, -90): sh_B_turnx(mb, [(0, -.018, .7), (.052, -.018, .8), (.054, -.014, .9), (.043, -.004, .7), (.043, .004, .7), (.054, .014, 1), (.052, .018, 1.05), (0, .018, 1)], '#8A5F3C', reg=W_PAINT[1], n=18); sh_B_turnx(mb, [(0, -.034, .8), (.012, -.034, .9), (.012, .034, 1), (0, .034, 1)], '#77757C', n=8)
    rope(mb, (gx+.047, ty, pz), (gx+.047, ty+.075, .845), rp, .011, 11); tube(mb, [(gx+.047, ty, pz-.004), (gx+.036, ty, pz+.032), (gx, ty, pz+.050), (gx-.036, ty, pz+.032), (gx-.047, ty, pz-.004)], .0125, col=rp, n=6, reg=PLASTER, k=2); rope(mb, (gx-.047, ty, pz), (.125, py-.035, 1.235), rp, .011, 11)
    rod(mb, (.105, py-.02, 1.235), (.140, py-.055, 1.235), .010, IRONC, n=8); [rod(mb, (.128, py-.043, 1.232), (.128+.004*s, py-.046, 1.232+s*.058), .010, IRONC, .006, 8) for s in (-1, 1)]
    [tube(mb, [(.128+.030*math.sin(a)*(1 if q else -1), py-.052-.006*q, 1.235+.050*math.cos(a)) for a in (6.2832*i/10 for i in range(11))], .009, col=rp, n=6, reg=PLASTER, k=1, caps=False) for q in (0, 1)]
    tube(mb, [(.118, py-.055, 1.205), (.112, py-.056, 1.05), (.120, py-.060, 1.00)], .010, col=rp, n=6, reg=PLASTER, k=2)
    # paratoia: tavoletta fra due guide sul bordo di fondo
    [box(mb, R, (gx+.047+s*.105, -.075, .765), (.040, .060, .260), sh_B_DARKW, 2, bev=.008) for s in (-1, 1)]; box(mb, R, (gx+.047, -.080, .735), (.172, .028, .19), '#8A5F3C', 2, bev=.006); box(mb, R, (gx+.047, -.097, .795), (.150, .010, .026), IRONC, 0, bev=.003); sh_B_ring(mb, (gx+.047, -.083, .846), .022, .006, '#77757C', 'y', 10)
    # tubo dell'acqua: ottone e rame dal muro, col suo volantino
    wx = .87; tube(mb, [(wx, .0, 1.06), (wx, -.09, 1.06), (wx, -.125, 1.045), (wx, -.140, 1.00), (wx, -.140, .84)], .030, col=COPPER, n=11, reg=PLASTER, k=3, caps=False); turn(mb, [(.030, .785, .5), (.043, .785, .7), (.045, .800, 1), (.045, .825, 1), (.034, .845, .9)], BRASS, (wx, -.140, 0), PLASTER, 16)
    with put(mb, wx, 0, 1.06, -90): [sh_B_turnx(mb, [(.030, x-w, .6), (q, x-w, .8), (q, x+w, 1), (.030, x+w, .9)], c, n=16) for x, w, q, c in ((.012, .011, .066, BRASS), (.070, .010, .040, BRASS))]; [sh_B_nail(mb, .022, .050*math.cos(a), .050*math.sin(a), 1, .009, IRONC) for a in (.8, 2.37, 3.94, 5.5)]
    turn(mb, [(.034, .925, .7), (.044, .930, 1), (.044, .975, 1), (.034, .980, .8)], BRASS, (wx, -.140, 0), PLASTER, 14); rod(mb, (wx+.035, -.140, .953), (wx+.105, -.140, .953), .010, BRASS, n=8); sh_B_ring(mb, (wx+.102, -.140, .953), .048, .008, '#A8432F', 'x', 14); [rod(mb, (wx+.102, -.140-.046*math.cos(a), .953-.046*math.sin(a)), (wx+.102, -.140+.046*math.cos(a), .953+.046*math.sin(a)), .006, IRONC, n=5) for a in (.3, 1.87)]; tube(mb, [(wx, -.140, .79), (wx+.002, -.144, .66), (wx, -.150, .53)], .017, .024, '#BFD0CC', 8, PLASTER, 2)
    tube(mb, [(.60, -.94, .30), (.60, -1.00, .30), (.60, -1.035, .285), (.60, -1.045, .24)], .026, col=COPPER, n=10, reg=PLASTER, k=3); sh_B_ring(mb, (.60, -.966, .30), .034, .010, BRASS, 'y', 12); sh_B_ring(mb, (.60, -1.045, .245), .028, .007, BRASS, 'z', 12)       # scolo davanti
    # panno ad asciugare sulla traversa
    with put(mb, -.36, ty-.034, cz+.030): drape(mb, .30, .46, '#EADFC4', .075, 0, 1.4, .018, 2)
    return mb
# ---------- tutto montato
def p_sh_beater(R):
    """Macchina completa, ferma in posa coerente: un maglio nella polpa, l'altro alzato dalla sua camma. Schiena al muro y = 0, davanti -Y.
    PERNI (coordinate del pezzo; ogni parte mobile e' girata di -90 gradi attorno a Z, quindi il suo +X guarda -Y e il suo +Y guarda +X):
      ruota grande  p_sh_cog_big      (-.50, -1.06, 1.05)   raggio primitivo .60, esterno .634, 36 denti
      suo albero    p_sh_beater_shaft(R, 1.12, .08, (), ...)   (-.50, -.56, 1.05)   gira con la ruota grande, esce dal muro
      ruota piccola p_sh_cog_small    ( .30, -1.06, 1.05)   raggio primitivo .20, esterno .234, 12 denti
      albero camme  p_sh_beater_shaft ( .30, -.595, 1.05)   gira con la ruota piccola
      magli         p_sh_beater_hammer (-.20, -.68, 1.21) alzato di sh_B_LIFT (22.7) gradi e (-.20, -.32, 1.21) a 0 gradi
    RAPPORTO 36:12: la piccola fa 3 giri per ogni giro della grande, in verso opposto (interasse .80). Angoli a riposo tutti 0.
    Per muoverla: grande = g, piccola e albero a camme = -3g, maglio = sh_B_lift(a) con a = angolo del becco (90 = in alto),
    per il primo maglio a = 90-3g, per il secondo a = -3g; ogni maglio batte due volte per giro dell'albero, alternato all'altro."""
    mb = p_sh_beater_base(R); z = sh_B_ASSE
    sh_B_on(mb, p_sh_beater_shaft(R, 1.12, .08, (), (-.50, -.20, .10)), -.50, -.56, z); sh_B_on(mb, p_sh_cog_big(R), -.50, -1.06, z)
    sh_B_on(mb, p_sh_beater_shaft(R), .30, -.595, z); sh_B_on(mb, p_sh_cog_small(R), .30, -1.06, z)
    sh_B_on(mb, p_sh_beater_hammer(R), -.20, -.68, 1.21, sh_B_lift(90.)); sh_B_on(mb, p_sh_beater_hammer(R), -.20, -.32, 1.21, sh_B_lift(0.)); return mb
def sh_B_lift(a):
    """Gradi di alzata del maglio quando un becco della camma sta all'angolo a (gradi, 0 = verso la vasca, 90 = in alto): il manico resta
    appoggiato alla punta tonda del becco e non scende mai sotto lo zero."""
    m = 0.
    for q in (0, 180):
        t = math.radians(a+q); y, w = .50+.25*math.cos(t), sh_B_ASSE-1.21+.25*math.sin(t); d = math.hypot(y, w); m = max(m, math.degrees(math.atan2(w, y)+math.asin(min(1, .110/d))))
    return m
sh_B_LIFT = sh_B_lift(90.)
def p_sh_water_wheel(R, r=1.7, w=.72, n=20):
    """Ruota idraulica, asse X, origine nel mozzo: due corone chiodate, otto razze doppie, pale a sbalzo, albero cerchiato. L'usura e'
    uguale tutt'intorno perche' gira."""
    mb = MB(); T = 2*math.pi; h = w/2; q = r/1.7; cols = ('#6E4A30', '#5E3E28', '#74492F'); xr = h-.09
    for s in (-1, 1):
        for i in range(n//2):
            a = T*(i+.25)/(n//2); sh_B_arc(mb, 1.20*q, 1.45*q, s*xr-.055, s*xr+.055, a+.0006, a+T/(n//2)-.0006, 3, cols[i % 3], .012, W_PAINT[i % 4]); sh_B_arc(mb, 1.23*q, 1.31*q, s*(xr+.060)-.007, s*(xr+.060)+.007, a+T/n+.003, a+T*1.5/(n//2)-.003, 2, '#54525A', .003, PLASTER)
            [sh_B_nail(mb, s*(xr+.066), 1.27*q*math.cos(a+k), 1.27*q*math.sin(a+k), s, .022) for k in (.10, .31, .52)]
    for i in range(n):
        a = T*i/n
        with put(mb, rx=math.degrees(a)): box(mb, R, (0, 1.545*q, 0), (w, .31*q, .088), R.choice(('#7E5638', '#6E4A30', '#74492F', '#5E3E28')), 0, bev=.014); box(mb, R, (0, 1.32*q, .055), (w-.27, .23*q, .040), cols[i % 3], 0, Matrix.Rotation(.45, 4, 'X'), .008)
    for i in range(8):
        a = 360*i/8
        for s in (-1, 1):
            with put(mb, rx=a+4): box(mb, R, (s*(xr-.075), .72*q, 0), (.062, 1.10*q, .125), cols[(i+(s > 0)) % 3], 1, bev=.012); sh_B_nail(mb, s*(xr-.043), .30*q, 0, s, .020)
    for i in range(8):                                                                               # traverse che legano le razze delle due corone
        with put(mb, rx=45*i+4): box(mb, R, (0, .80*q, 0), (2*xr-.18, .075, .075), '#5E3E28', 0, bev=.010)
    sh_B_turnx(mb, [(0, -h-.02, .6), (.17, -h-.02, .7), (.19, -h, 1), (.225, -h+.06, 1), (.225, h-.06, 1), (.19, h, 1), (.17, h+.02, .8), (0, h+.02, .7)], '#6E4A30', reg=W_PAINT[2], n=18); sh_B_turnx(mb, [(0, -h-.26, .6), (.085, -h-.26, .7), (.092, -h-.24, 1), (.092, h+.24, 1), (.085, h+.26, .8), (0, h+.26, .7)], sh_B_DARKW, reg=W_PAINT[1], n=14)
    for x in (-h+.09, h-.09): sh_B_arc(mb, .218, .240, x-.024, x+.024, 0, T, 20, '#54525A', .004, PLASTER)
    for x in (-h-.21, -h-.08, h+.08, h+.21): sh_B_arc(mb, .086, .104, x-.018, x+.018, 0, T, 16, IRONC, .003, PLASTER)
    return mb
