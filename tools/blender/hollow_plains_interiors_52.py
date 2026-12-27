# Stanza del registro di Cedar Deep (cd_great_loft): i pezzi del vecchio capomastro, che dorme sotto il tetto e tiene d'occhio il cortile.
# Tutto e' legato con corda e cavicchi: rami curvi scortecciati al posto delle travi squadrate.
C52_BARK, C52_HONEY, C52_ROPE = '#8A5A36', '#C08A50', '#CDB07C'
C52_CAST, C52_PIPE = '#4C4A4E', '#625E60'
C52_LOFT = ('#A8703C', '#B47C44', '#9A6636', '#BC884E')                                              # assi della cornice
C52_BLUE = ('#5E7E7A', '#567470', '#688884', '#50706C')                                              # fondo dell'alcova, verde petrolio scolorito


# ---------- aiuti
def c52_path(pts, k=5):
    """Curva morbida per i punti dati: elenco di (punto, normale, binormale)."""
    P = [Vector(p) for p in pts]
    P = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    C_ = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for j in range(k):
            t = j/k
            C_.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C_.append(P[-2])
    m = len(C_)
    N = (C_[1]-C_[0]).normalized().orthogonal().normalized()
    out = []
    for i, p in enumerate(C_):
        T = (C_[min(i+1, m-1)]-C_[max(i-1, 0)]).normalized()
        N = (N-T*N.dot(T)).normalized()
        out.append((p, N, T.cross(N)))
    return out


def c52_sweep(mb, F, rad, col, n=10, reg=None, shade=None, flip=False):
    """Pelle attorno alla curva F; rad(t, a) raggio, shade(t, a) ombra."""
    m = len(F)
    vs, us, cs = [], [], []
    for i, (p, N, B) in enumerate(F):
        t = i/(m-1)
        for j in range(n+1):
            a = 2*math.pi*(j % n)/n
            r = rad(t, a)
            vs.append(p+N*(r*math.cos(a))+B*(r*math.sin(a)))
            us.append(uv(reg or W_PAINT[1], .1+.8*tri_wave(t*m*.05), abs(2*j/n-1)))
            cs.append(shade(t, a) if shade else .82+.18*math.sin(a+.6))
    w = n+1
    fs = [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m-1) for j in range(n)]
    with tint(mb, col):
        mb.add(vs, [f[::-1] for f in fs] if flip else fs, us, cs)


def c52_branch(mb, pts, r0, r1=None, col=C52_BARK, n=12, k=5, ends=(1, 1), seed=0.):
    """Ramo curvo scortecciato a mano: solchi lunghi, qualche nodo, teste segate chiare."""
    r1 = r1 or r0
    F = c52_path(pts, k)
    rad = lambda t, a: lerp(r0, r1, t)*(1+.10*n3((math.cos(a)*1.6, math.sin(a)*1.6, t*6+seed), 1., 3))
    sh = lambda t, a: .86+.16*math.sin(a+.6)+.30*n3((math.cos(a)*5, math.sin(a)*5, t*5+seed), 1., 7)
    c52_sweep(mb, F, rad, col, n, None, sh)
    for e, i, t in ((0, 0, 0.), (1, -1, 1.)):
        if not ends[e]:
            continue
        p, N, B = F[i]
        rings = [(1., .55), (.90, 1.), (.62, 1.02), (.56, .80), (.50, 1.02), (.22, .92)]
        vs = [p+(N*math.cos(a)+B*math.sin(a))*rad(t, a)*q for q, _ in rings for a in (2*math.pi*j/n for j in range(n))]+[p]
        fs = [(q*n+j, q*n+(j+1) % n, (q+1)*n+(j+1) % n, (q+1)*n+j) for q in range(len(rings)-1) for j in range(n)]
        q = (len(rings)-1)*n
        fs += [(q+j, q+(j+1) % n, len(vs)-1) for j in range(n)]
        with tint(mb, '#DDA66A'):
            mb.add(vs, fs if e else [f[::-1] for f in fs], [uv(PLASTER, .4, .4)]*len(vs), [s for _, s in rings for _ in range(n)]+[.9])


def c52_lash(mb, c, d, r, turns=4, col=C52_ROPE, t=.0065):
    """Legatura di corda attorno a un ramo: c centro, d direzione del ramo."""
    d = Vector(d).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    m = turns*9
    P = []
    for i in range(m+1):
        g = 2*math.pi*i/9
        P.append(Vector(c)+d*((i/m-.5)*turns*t*1.9)+(a*math.cos(g)+b*math.sin(g))*r)
    tube(mb, P, t, col=col, n=5, reg=PLASTER, k=1)
    p = P[-1]
    tube(mb, [p, p+a*.008+Vector((0, 0, -.025)), p+a*.004+Vector((0, 0, -.055))], t*.9, t*.6, col, 5, PLASTER, 2)


def c52_plate(mb, pts, z, th, col):
    """Sagoma piatta con spessore nel piano XY (antiorario), per gli intagli."""
    n = len(pts)
    top = [(x, y, z+th) for x, y in pts]
    low = [(x, y, z) for x, y in pts]
    with tint(mb, col):
        mb.add(top, [tuple(range(n))], [uv(PLASTER, .4, .4)]*n, [1.]*n, smooth=False)
        for i in range(n):
            j = (i+1) % n
            mb.add([low[i], low[j], top[j], top[i]], [(0, 1, 2, 3)], [uv(PLASTER, .4, .4)]*4, [.7]*4, smooth=False)


def c52_lamp(mb, x, y, z):
    """Lumino a olio da mensola: piede di ottone, tubo di vetro acceso, manico."""
    turn(mb, [(0, 0, .6), (.046, 0, .7), (.048, .008, 1), (.024, .016, .9), (.020, .030, .9), (.040, .044, 1), (.042, .060, 1), (.024, .074, 1), (0, .074, .8)], BRASS, (x, y, z), PLASTER, 18, sm=1)
    with glow(mb, '#FFC766'):
        lathe(mb, [(.020, .074, .8), (.031, .098, 1), (.030, .125, 1.1), (.017, .160, 1), (.014, .185, .8), (0, .186, .8)], PLASTER, (x, y, z), n=14)
    turn(mb, [(.026, .070, .7), (.029, .078, 1), (.025, .086, .8)], C52_CAST, (x, y, z), PLASTER, 14)
    ring_rod(mb, (x+.058, y, z+.050), .018, .0035, BRASS, 10, 'y')


# ---------- oggetti da toccare
def c52_horse(m, Q):
    """Cavallino intagliato per un nipote: la criniera e' appena sgrossata, una zampa ancora grezza."""
    c = '#D2A066'
    with put(m, 0, 0, 0):
        c52_branch(m, [(-.052, 0, .066), (-.02, 0, .062), (.02, 0, .062), (.050, 0, .070)], .024, .024, c, 12, 4)
        soft(m, (-.050, 0, .042), (.046, .046, .050), c, 2.4, .02, 12, 8)
        soft(m, (.046, 0, .044), (.048, .048, .054), c, 2.4, .02, 12, 8)
        c52_branch(m, [(.046, 0, .076), (.066, 0, .100), (.078, 0, .126)], .022, .014, c, 10, 3)
        c52_branch(m, [(.066, 0, .128), (.088, 0, .122), (.112, 0, .108)], .016, .010, c, 10, 3)
        for s in (-1, 1):
            c52_branch(m, [(.066, s*.008, .134), (.064, s*.011, .152)], .005, .002, c, 6, 2)
        for x, y, r in ((-.055, -.013, .010), (-.050, .013, .010), (.046, -.013, .010), (.052, .013, .014)):
            c52_branch(m, [(x, y, .050), (x-.004, y, .028), (x, y, .001)], r, r*.80, c, 8, 3)
        tube(m, [(.074, 0, .143), (.056, 0, .128), (.040, 0, .100), (.030, 0, .088)], .007, .005, '#A8432F', 6, PLASTER, 3)
        tube(m, [(-.068, 0, .078), (-.088, 0, .066), (-.090, 0, .034)], .008, .003, '#A8432F', 6, PLASTER, 3)


def c52_pipe(m, Q):
    """La pipa di radica del capomastro: spenta, l'ha posata per guardare meglio."""
    turn(m, [(0, .002, .6), (.014, .003, .8), (.020, .014, 1), (.021, .030, 1), (.018, .046, 1), (.015, .046, .7), (.013, .034, .3), (0, .032, .25)], '#7A3E26', (0, 0, 0), PLASTER, 16, sm=1)
    tube(m, [(.014, 0, .012), (.045, 0, .012), (.080, 0, .013), (.118, 0, .010)], .0070, .0045, '#5E3426', 8, PLASTER, 4)
    ring_rod(m, (.058, 0, .0125), .0075, .0022, BRASS, 10, 'x')


def c52_whistle(m, Q):
    """Fischietto di sambuco: per chi e' nel cortile e non arriva alle corde."""
    c52_branch(m, [(-.050, 0, .013), (0, 0, .013), (.050, 0, .013)], .012, .012, '#D8AE74', 12, 3)
    box(m, Q, (-.022, 0, .0245), (.016, .012, .003), '#4E2E22', 0, bev=.0008)
    box(m, Q, (-.010, 0, .0250), (.010, .010, .003), '#E8C890', 0, bev=.0008)
    for x in (.014, .030):
        turn(m, [(0, .0246, .5), (.0032, .0246, .5)][::-1], '#4E2E22', (x, 0, 0), PLASTER, 8)
    c52_lash(m, (.044, 0, .013), (1, 0, 0), .0128, 3, '#A8432F', .0018)
    tube(m, [(.044, .012, .008), (.060, .030, .003), (.030, .046, .003), (-.010, .040, .003), (-.030, .028, .003)], .0022, col='#A8432F', n=5, reg=PLASTER)


# ---------- letto ad alcova
def c52_curtain(mb, x0, side, w, zt, zb, y, col, folds=7):
    """Tenda di lana raccolta verso il fianco: larga in alto, stretta al laccio, di nuovo aperta sul letto."""
    zk = lerp(zb, zt, .36)
    g = lambda z: math.exp(-((z-zk)/.20)**2)
    W = lambda z: w*(lerp(.62, 1., max(0, (z-zk)/(zt-zk))) if z > zk else .62)*(1-.62*g(z))
    P = lambda u, v: (lambda z: Vector((x0-side*(u*W(z)+.02), y+.030*(1-.30*g(z))*math.sin(u*folds*6.283+.8*math.sin(3*v))+.012*math.sin(u*folds*12.6+2*v), z+.010*math.sin(u*folds*6.283)*(1-v))))(lerp(zb, zt, v))
    sh = lambda u, v: .84+.17*math.sin(u*folds*6.283+.8*math.sin(3*v)+math.pi)
    with tint(mb, col):
        for q in (0, 1):                                                                            # rovescio un filo dietro
            sheet(mb, lambda u, v: P(u, v)+Vector((0, .006*q, 0)), folds*8, 16, PLASTER, sh, lambda u, v: (.1+.6*u, .1+.8*v), flip=(q == 1) != (side > 0))
    c = x0-side*(W(zk)*.5+.02)
    n = 20
    ring = [(c+(W(zk)*.5+.012)*math.cos(6.2832*i/n), y+.044*math.sin(6.2832*i/n), zk+.012*math.cos(6.2832*i/n)*side) for i in range(n+1)]
    tube(mb, ring, .012, col=C50_CLOTH['ochre'], n=7, reg=PLASTER, k=1)
    tube(mb, [(c+side*(W(zk)*.5), y, zk+.010), (x0+side*.01, y+.01, zk+.035)], .008, col=C50_CLOTH['ochre'], n=6, reg=PLASTER)
    rod(mb, (x0+side*.045, y+.01, zk+.030), (x0-side*.035, y+.01, zk+.045), .010, C52_HONEY, reg=W_PAINT[1])
    for s in (-.012, .012):
        tube(mb, [(c+s, y-.050, zk-.004), (c+s*2, y-.056, zk-.06), (c+s*1.6, y-.054, zk-.11)], .006, .010, C50_CLOTH['ochre'], 6, PLASTER, 3)


def p_c52_alcove_bed(R):
    """Il letto del capomastro, chiuso come una tana: due cedri giovani piegati ad arco reggono la fronte, la tenda si tira quando il vento entra dal tetto. Sulla mensola il lume e il cavallino mai finito."""
    mb = MB()
    H, D = 1.92, 1.02
    # fianchi, fondo, tetto
    for s in (-1, 1):
        for i in range(5):
            box(mb, R, (s*1.025, -D/2-.005, .192+.384*i), (.045, D-.02, .384), C52_LOFT[(i+(s > 0)) % 4], 1, bev=.010)
        box(mb, R, (s*1.030, -1.030, H/2+.01), (.074, .034, H-.04), C50_WOOD, 2, bev=.008)              # spigolo davanti
        for y in (-.16, -.84):                                                                      # traverse esterne dei fianchi
            box(mb, R, (s*1.058, y, H/2), (.030, .085, H-.10), C50_WOOD, 2, bev=.010)
    box(mb, R, (0, -.009, 1.22), (1.98, .012, 1.40), '#3E4A46', 0, bev=.002)
    for i in range(12):
        box(mb, R, (lerp(-.92, .92, i/11), -.025, 1.22), (.160, .028, 1.40), C52_BLUE[(i*3) % 4], 2, bev=.006)
    for i in range(4):
        box(mb, R, (0, -.135-.272*i, 1.945), (2.22, .264, .045), C52_LOFT[(i*3+1) % 4], 0, bev=.010)
    # cassa del letto, due cassetti con maniglia di corda
    box(mb, R, (0, -.985, .285), (2.00, .050, .55), C50_WOOD, 0, bev=.012)
    box(mb, R, (0, -.52, .44), (2.00, .94, .040), C50_DARK, 0, bev=.006)
    for s in (-1, 1):
        x = s*.455
        box(mb, R, (x, -1.018, .225), (.86, .030, .31), C52_LOFT[1 if s > 0 else 3], 0, bev=.012)
        tube(mb, [(x-.10, -1.030, .255), (x-.085, -1.066, .225), (x, -1.076, .195), (x+.085, -1.066, .225), (x+.10, -1.030, .255)], .0095, col=C52_ROPE, n=7, reg=PLASTER)
        for q in (-1, 1):
            soft(mb, (x+q*.10, -1.036, .238), (.034, .026, .034), C52_ROPE, 2, .05, 10, 6)
    # i due tronchetti curvi: salgono dal pavimento e si incrociano in cima
    A = [(1.0, 0), (1.012, .45), (.985, .95), (.88, 1.32), (.66, 1.58), (.34, 1.735), (-.10, 1.80)]
    for s in (-1, 1):
        c52_branch(mb, [(s*x, -1.055-(.022 if s > 0 and x < .3 else 0)+(.030 if s < 0 and x < .3 else 0), z) for x, z in A], .060, .040, ('#9A6438', '#A87040')[s > 0], 14, 6, seed=3*s)
    arch = sorted((abs(p.x), p.z) for p, _, _ in c52_path([(x, 0, z) for x, z in A], 6) if p.x > 0 and p.z > .9)

    def under(x):
        x = abs(x)
        for (a, za), (b, zb) in zip(arch, arch[1:]):
            if a <= x <= b:
                return lerp(za, zb, (x-a)/max(1e-6, b-a))
        return arch[0][1] if x < arch[0][0] else arch[-1][1]
    n = 13
    for i in range(n):                                                                              # la fronte di assi sopra l'arco
        a, b = lerp(-1.0, 1.0, i/n)+.003, lerp(-1.0, 1.0, (i+1)/n)-.003
        y = -1.018-.005*(i % 2)
        with tint(mb, C52_LOFT[(i*3) % 4]):
            f = lambda u, v, y=y: (lambda x: Vector((x, y, lerp(under(x), H, v))))(lerp(a, b, u))
            sheet(mb, f, 4, 4, W_PAINT[1], lambda u, v: .80 if u in (0, 1) else 1., lambda u, v, i=i: (.1+.35*v+.04*i, .1+.6*u))
            sheet(mb, lambda u, v: f(u, v)+Vector((0, .032, 0)), 4, 4, W_PAINT[1], .7, lambda u, v: (.1+.35*v, .1+.6*u), flip=True)
    c52_branch(mb, [(-1.13, -1.035, H-.01), (0, -1.040, H+.002), (1.13, -1.035, H-.01)], .045, .042, '#8E5A34', 14, 8)
    c52_lash(mb, (0, -1.055, 1.775), (1, 0, 0), .078, 5)
    for s in (-1, 1):
        c52_lash(mb, (s*1.012, -1.050, .50), (0, 0, 1), .063, 4)
        c52_lash(mb, (s*.955, -1.050, 1.08), (-s*.3, 0, 1), .060, 4)
        for z in (.10, 1.90):
            rod(mb, (s*.90, -1.0, z), (s*.90, -1.054, z), .012, C52_HONEY, reg=W_PAINT[1])
    # materasso, cuscini, trapunta
    soft(mb, (0, -.51, .455), (1.96, .93, .185), '#DCCBA4', 8, .015, 30, 9)
    sh_e_pillow(mb, (-.66, -.50, .650), .70, .40, .20, C50_CLOTH['cream'], -60, 90, 2)
    sh_e_pillow(mb, (-.55, -.46, .672), .46, .32, .15, C50_CLOTH['brick'], -52, 97, 5)
    cols = [C50_CLOTH[k] for k in ('green', 'cream', 'brick', 'ochre', 'teal')]

    def cover(u, v):
        s = v*1.20
        x = lerp(-.40, .92, u)
        puff = .020*abs(math.sin(u*8*math.pi))*abs(math.sin(v*7*math.pi))
        lump = .050*math.exp(-((s-.46)/.20)**2)*(1-.55*u)*(1+.3*math.sin(9*u))
        q = s-.93
        if q <= 0:
            return Vector((x, -.05-s, .640+puff+lump))
        a = min(math.pi/2, q/.060)
        w = min(1, q/.12)*.010*math.sin(17*u+1)
        return Vector((x, -.98-.060*math.sin(a)-puff-w*.7-.022*min(1, q/.08), .640-.060*(1-math.cos(a))-max(0, q-.094)+w*.8))
    for i in range(8):
        for j in range(7):
            c = '#E8DAB6' if i == 0 else cols[(i*2+j*3+(i*j) % 3) % 5]
            with tint(mb, c):
                sheet(mb, lambda u, v: cover((i+u)/8, (j+v)/7), 4, 4, PLASTER, lambda u, v: .56 if u in (0, 1) or v in (0, 1) else 1., lambda u, v: (.2+.2*u, .2+.3*v), flip=True)
    for e in ([cover(0, v/14) for v in range(15)], [cover(u/16, 1) for u in range(17)]):
        tube(mb, e, .011, col=C50_CLOTH['brick'], n=6, reg=PLASTER, k=2)
    # tenda e bastone
    rod(mb, (-1.0, -.945, 1.865), (1.0, -.945, 1.865), .014, C52_HONEY, reg=W_PAINT[1])
    c52_curtain(mb, 1.0, 1, .60, 1.87, .70, -.930, C50_CLOTH['green'], 8)
    c52_curtain(mb, -1.0, -1, .30, 1.87, .70, -.930, C50_CLOTH['green'], 5)
    # mensolina: lume, libri, il cavallino
    box(mb, R, (-.30, -.125, 1.235), (.86, .170, .030), C52_HONEY, 0, bev=.008)
    for x in (-.62, .02):
        c52_branch(mb, [(x, -.036, 1.085), (x, -.058, 1.155), (x, -.110, 1.198), (x, -.185, 1.212)], .015, .011, C50_WOOD, 9, 4)
    c52_lamp(mb, -.62, -.125, 1.250)
    z = 1.250
    for c, w, a in (('#7E3E2E', .17, 4), ('#4E6A5E', .15, -7), ('#A87E3E', .14, 9)):
        with put(mb, -.38, -.125, z, a):
            box(mb, R, (0, 0, .004), (w, .115, .005), c, 0, bev=.001)
            box(mb, R, (.002, .002, .017), (w-.012, .105, .021), '#E6D6AE', 0, bev=.002)
            box(mb, R, (0, 0, .030), (w, .115, .005), c, 0, bev=.001)
            box(mb, R, (0, .058, .017), (w, .006, .031), c, 0, bev=.002)
        z += .034
    prop(mb, 'toy', 'c52_cavallino', c52_horse, -.08, -.130, 1.251, 12)
    for x, y, a in ((.045, -.10, 20), (.065, -.15, -30), (.015, -.175, 65)):                         # trucioli
        with put(mb, x, y, 1.251, a):
            tube(mb, [(-.014, 0, .004), (0, .006, .010), (.012, 0, .004), (.004, -.007, .004)], .0028, .0015, '#E6BE84', 5, PLASTER, 3)
    return mb


# ---------- vedetta
def c52_horn(mb, pts, r0, r1, bands=(.30, .72)):
    """Corno di bue con la bocca aperta, fasce di ottone e bocchino."""
    F = c52_path(pts, 6)
    r = lambda t: lerp(r0, r1, t**1.35)
    sh = lambda t, a: lerp(.42, 1.05, min(1, t*1.7))+.08*n3((math.cos(a)*3, math.sin(a)*3, t*3), 1.)
    c52_sweep(mb, F, lambda t, a: r(t), '#D9BC8A', 20, PLASTER, sh)
    k = max(3, len(F)//4)
    c52_sweep(mb, F[-k:], lambda t, a: lerp(.2, .92, t)*r1, '#6A4632', 20, PLASTER, lambda t, a: lerp(.35, .85, t), True)
    p, N, B = F[-1]
    n = 20
    tube(mb, [p+(N*math.cos(6.2832*i/n)+B*math.sin(6.2832*i/n))*r1*.965 for i in range(n+1)], r1*.075, col=BRASS, n=7, reg=PLASTER, k=1)
    for t in bands:
        i = round(t*(len(F)-1))
        c52_sweep(mb, F[i-1:i+2], lambda q, a, t=t: r(t)*1.02+.0035*math.sin(math.pi*q)+.003, BRASS, 20, PLASTER)
    p, N, B = F[0]
    d = (F[0][0]-F[1][0]).normalized()
    tube(mb, [p-d*.004, p+d*.010, p+d*.026], r0*.8, r0*1.5, BRASS, 10, PLASTER, 2)


def p_c52_lookout(R, w=1.62, scope=1.16):
    """Il posto da vedetta: da qui il capomastro conta chi rientra. Undici tacche rosse sullo schienale, il cannocchiale gia' puntato, il corno a portata di mano. scope = altezza della forcella."""
    mb = MB()
    d, x1 = .66, w/2
    # cassa con sportelli dipinti, seduta che si alza
    box(mb, R, (0, -d/2+.01, .030), (w-.10, d-.10, .060), C50_DARK, 0, bev=.010)
    box(mb, R, (0, -d+.085, .205), (w-.06, .030, .30), C50_WOOD, 0, bev=.006)
    for i in range(3):
        x = lerp(-w/3, w/3, i/2)*.96
        box(mb, R, (x, -d+.062, .205), (w/3-.085, .022, .235), C50_PAINT[i], 0, bev=.010)
        soft(mb, (x, -d+.044, .262), (.030, .030, .030), C52_HONEY, 2, .03, 10, 7)
    box(mb, R, (0, -d/2-.008, .365), (w-.02, d-.02, .038), C52_HONEY, 0, bev=.012)
    # fianchi: assi e un ramo piegato che fa da bracciolo
    for s in (-1, 1):
        for i in range(3):
            box(mb, R, (s*(x1-.012), -.11-.185*i, .325), (.036, .178, .60), C52_LOFT[(i+s) % 4], 2, bev=.008)
        c52_branch(mb, [(s*x1, -d+.015, 0), (s*x1, -d-.005, .28), (s*x1, -d+.010, .52), (s*x1, -d+.115, .655), (s*x1, -.32, .675), (s*x1, -.030, .680)], .036, .032, '#9A6438', 12, 5, seed=s)
        box(mb, R, (s*x1, -.040, .465), (.075, .070, .93), C50_WOOD, 2, bev=.014)
        c52_lash(mb, (s*x1, -d+.004, .385), (0, 0, 1), .038, 4)
        c52_lash(mb, (s*x1, -.100, .678), (0, 1, 0), .036, 3)
    # schienale e tacche
    for i in range(9):
        box(mb, R, (lerp(-x1+.115, x1-.115, i/8), -.036, .63), ((w-.09)/9-.008, .026, .50), C50_PAINT[(i*3) % 4], 2, bev=.007)
    box(mb, R, (0, -.050, .895), (w-.06, .070, .060), C52_HONEY, 0, bev=.014)
    for i in range(11):
        x = -.33+.052*i+(.018 if i > 4 else 0)+(.018 if i > 9 else 0)
        seg(mb, R, (x-.006, -.0850, .876), (x+.006, -.0850, .914), (.014, .006), '#A8342A', .001)
    # seduta imbottita, a tre spicchi trapuntati
    for i in range(3):
        soft(mb, (lerp(-1, 1, i/2)*(w-.10)/3, -.350, .378), ((w-.10)/3+.006, .555, .092), C50_CLOTH['brick'], 6, .02, 22, 8)
        for q in (-.13, .13):
            soft(mb, (lerp(-1, 1, i/2)*(w-.10)/3+q, -.350, .460), (.026, .026, .012), C50_CLOTH['ochre'], 2, 0, 9, 5)
    sh_e_pillow(mb, (-.12, -.165, .462), .40, .36, .15, C50_CLOTH['green'], -17, 4, 1)
    sh_e_pillow(mb, (.27, -.190, .462), .36, .32, .14, C50_CLOTH['cream'], -21, -9, 4)
    with put(mb, -.54, -.345, .462, 5):                                                             # coperta piegata
        z = 0
        for i, (c, h) in enumerate(((C50_CLOTH['teal'], .038), (C50_CLOTH['teal'], .034), (C50_CLOTH['teal'], .032))):
            soft(mb, (.004*i, .003*i, z), (.36-.01*i, .32-.012*i, h), c, 7, .02, 24, 7)
            for x in (-.10, .10):
                soft(mb, (x, .003*i, z-.0008), (.034, .324-.012*i, h+.0016), C50_CLOTH['cream'], 7, .0, 12, 7)
            z += h*.93
    # corno grande, appeso al montante di sinistra per la tracolla
    x = -x1-.135
    rod(mb, (-x1-.02, -.050, .860), (x-.035, -.050, .885), .012, C52_HONEY, reg=W_PAINT[1])
    c52_horn(mb, [(x, -.030, .660), (x, -.055, .500), (x, -.160, .355), (x, -.330, .310), (x, -.470, .400)], .013, .088)
    tube(mb, [(x, -.034, .640), (x-.010, -.030, .760), (x-.008, -.050, .897), (x+.004, -.110, .760), (x+.002, -.250, .560), (x, -.345, .392)], .0065, col='#6E4430', n=6, reg=PLASTER)
    # cannocchiale sulla forcella: fodero fisso al fianco, asta che scorre, cavicchio nei fori
    px, py = x1+.075, -.400
    box(mb, R, (px, py, .42), (.062, .062, .74), C50_WOOD, 2, bev=.010)
    for z in (.16, .56):
        box(mb, R, (px-.022, py, z), (.125, .080, .032), IRONC, 0, bev=.004)
        soft(mb, (px+.040, py, z-.012), (.020, .024, .024), '#6A6462', 2, 0, 8, 6)
    rod(mb, (px, py, .45), (px, py, scope-.115), .017, C52_HONEY, n=12, reg=W_PAINT[1])
    for i in range(4):
        z = lerp(.85, scope-.17, i/3)
        soft(mb, (px, py-.0165, z-.006), (.011, .006, .012), '#4E2E22', 2, 0, 8, 5)
    rod(mb, (px, py-.060, .812), (px, py+.045, .812), .009, C50_DARK, reg=W_PAINT[1])
    soft(mb, (px, py-.070, .797), (.030, .024, .030), C52_HONEY, 2.4, .02, 10, 7)
    turn(mb, [(.017, 0, .7), (.026, .008, 1), (.026, .024, 1), (.012, .034, .9), (0, .034, .9)], IRONC, (px, py, scope-.130), PLASTER, 14)
    v = Vector((-.36, .92, -.15)).normalized()
    e = Vector((v.y, -v.x, 0)).normalized()
    c = Vector((px, py, scope))
    for s in (-1, 1):
        tube(mb, [c+Vector((0, 0, -.105)), c+e*(s*.040)+Vector((0, 0, -.080)), c+e*(s*.052)+Vector((0, 0, -.030)), c+e*(s*.050)+Vector((0, 0, .012))], .009, .007, IRONC, 8, PLASTER)
        rod(mb, c+e*(s*.028), c+e*(s*.066), .008, BRASS)
    o = mb.M.copy()
    mb.M = o @ Matrix.Translation(c-v*.30) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    prof = [(0, .004, .4), (.016, .000, .7), (.025, .004, 1), (.026, .018, 1), (.019, .026, .8), (.019, .150, 1), (.025, .153, .8), (.026, .166, 1.05), (.024, .170, .9)]
    prof += [(.024, .330, 1), (.031, .334, .8), (.032, .350, 1.05), (.030, .354, .9), (.031, .540, 1), (.039, .550, 1), (.041, .575, 1.05), (.036, .580, .7), (.032, .560, .4), (0, .560, .35)]
    turn(mb, prof, BRASS, (0, 0, 0), PLASTER, 20)
    turn(mb, [(.024, .180, .8), (.0265, .184, 1), (.0265, .322, 1), (.024, .326, .8)], '#7E3E2E', (0, 0, 0), PLASTER, 20)
    mb.M = o
    # poggiagomito e pipa
    box(mb, R, (x1, -.290, .716), (.105, .30, .022), C52_HONEY, 1, bev=.008)
    prop(mb, 'keepsake', 'c52_pipa', c52_pipe, x1-.005, -.335, .728, 78)
    return mb


# ---------- stufa
def p_c52_stove(R, pipe=2.6):
    """La stufa panciuta del registro: sportello aperto sulle braci, il bollitore sempre caldo per chi rientra tardi, la cenere tenuta da parte per il bucato. pipe = quota a cui finisce la canna."""
    mb = MB()
    # lastre di pietra
    box(mb, R, (.075, 0, .020), (.98, .84, .040), '#5E5A62', 0, bev=.010)
    for x, y, a, b, i in ((-.17, -.20, .52, .48, 0), (-.20, .24, .46, .39, 1), (.25, .23, .43, .41, 2), (.33, -.21, .47, .47, 3)):
        soft(mb, (x, y, 0), (a, b, .072), C50_STONE[i], 9, .02, 28, 7, dark=.7)
    z0 = .072
    rr = lambda z: .165+.088*max(0, math.sin(math.pi*min(1, max(0, (z-.185)/.62))))**1.1
    # zampe curve, fondo
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube(mb, [(c*r, s*r, z) for r, z in ((.140, .235), (.205, .205), (.200, .140), (.215, z0+.022), (.250, z0+.012))], .024, .015, C52_CAST, 9, PLASTER)
        soft(mb, (c*.240, s*.240, z0-.003), (.058, .058, .030), C52_CAST, 2.4, 0, 10, 6)
    turn(mb, [(0, .188, .5), (.160, .188, .6), (.192, .200, .9), (.194, .222, 1), (.172, .232, .9)], C52_CAST, (0, 0, 0), PLASTER, 40)
    # pancia con la bocca aperta: 60 gradi davanti
    n, zs = 48, [.200+.020*i for i in range(30)]
    hole = lambda j, i: 32 <= j < 40 and 8 <= i < 18
    rib = lambda a, z: 1+.012*math.cos(12*a)*min(1, max(0, (z-.59)/.05))*min(1, max(0, (.74-z)/.03))
    for inn in (False, True):
        V = [((rr(z)*rib(a, z)-.020*inn)*math.cos(a), (rr(z)*rib(a, z)-.020*inn)*math.sin(a), z) for z in zs for a in (6.283185*j/n for j in range(n))]
        fs = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(29) for j in range(n) if not hole(j, i)]
        sh = [(.55 if inn else .90+.12*math.cos(12*a)*(z > .60)) for z in zs for a in (6.283185*j/n for j in range(n))]
        with tint(mb, '#5A3226' if inn else C52_CAST):
            mb.add(V, [f[::-1] for f in fs] if inn else fs, [uv(PLASTER, .3+.2*p[0], .3+.2*p[2]) for p in V], sh)
    ang = lambda d: math.radians(d)
    edge = lambda d, z: ((rr(z)-.006)*math.cos(ang(d)), (rr(z)-.006)*math.sin(ang(d)), z)
    for z in (.360, .560):
        tube(mb, [edge(238+64*i/8, z) for i in range(9)], .015, col='#6A6462', n=8, reg=PLASTER, k=2)
    for q in (239, 301):
        tube(mb, [edge(q, .350+.055*i) for i in range(5)], .015, col='#6A6462', n=8, reg=PLASTER, k=2)
    for z in (.300, .620):
        turn(mb, [(rr(z), z-.010, .7), (rr(z)+.010, z, 1.1), (rr(z), z+.010, .8)], '#6A6462', (0, 0, 0), PLASTER, 40)
    # braci
    turn(mb, [(.215, .352, .5), (0, .352, .5)], '#4A3A34', (0, 0, 0), PLASTER, 28)
    with put(mb, 0, -.035, .368):
        embers(mb, R, .34, .30, 13, .058, .85)
    with put(mb, 0, -.030, .385):
        flame(mb, R, .20, .15, 3)
    # sportello aperto verso sinistra
    hx_, hy_ = edge(237, .46)[:2]
    for z in (.400, .520):
        rod(mb, (hx_-.012, hy_-.016, z-.022), (hx_-.012, hy_-.016, z+.022), .011, '#6A6462')
    with put(mb, hx_-.012, hy_-.018, .460, -122):
        box(mb, R, (.128, 0, 0), (.232, .016, .205), C52_CAST, 0, bev=.004)
        for z in (-.090, .090):
            box(mb, R, (.128, 0, z), (.236, .024, .020), '#6A6462', 0, bev=.004)
        for x in (.022, .234):
            box(mb, R, (x, 0, 0), (.020, .024, .20), '#6A6462', 2, bev=.004)
        for s in (-1, 1):                                                                           # un cedro in rilievo sulle due facce
            for i in range(3):
                for q in (-1, 1):
                    seg(mb, R, (.128, s*.010, .058-.036*i), (.128+q*(.026+.015*i), s*.010, .030-.036*i), (.010, .010), '#7A726E', .002)
            seg(mb, R, (.128, s*.010, .066), (.128, s*.010, -.070), (.010, .010), '#7A726E', .002)
        rod(mb, (.214, -.004, .02), (.214, -.040, .02), .006, IRONC)
        soft(mb, (.214, -.052, .002), (.032, .032, .036), C52_HONEY, 2.2, .02, 12, 8, W_PAINT[1])
    # cassetto della cenere
    box(mb, R, (0, -.170, .268), (.165, .090, .055), '#6A6462', 0, bev=.006)
    rod(mb, (0, -.21, .268), (0, -.236, .268), .005, IRONC)
    soft(mb, (0, -.240, .257), (.024, .020, .024), BRASS, 2, 0, 10, 7)
    # piano, canna con giunti e valvola
    turn(mb, [(.160, .765, .7), (.180, .785, .8), (.232, .795, .9), (.238, .806, 1.1), (.232, .820, 1), (.150, .822, .95), (.144, .819, .7), (.138, .822, .95), (0, .822, .95)], C52_CAST, (0, 0, 0), PLASTER, 40)
    y = .125
    turn(mb, [(.086, .820, .7), (.088, .836, 1), (.070, .850, .9), (.064, .880, .9)], '#6A6462', (0, y, 0), PLASTER, 24)
    turn(mb, [(.056, .840, .8), (.056, lerp(.84, pipe, .5), 1), (.056, pipe, 1), (0, pipe, .6)], C52_PIPE, (0, y, 0), PLASTER, 24)
    m = max(2, round((pipe-.9)/.62))
    for i in range(1, m+1):
        z = lerp(.88, pipe-.05, i/m)
        turn(mb, [(.056, z-.024, .7), (.063, z-.018, 1), (.063, z+.018, 1.05), (.056, z+.024, .8)], '#58524F', (0, y, 0), PLASTER, 24)
    z = 1.14
    rod(mb, (0, y-.050, z), (0, y-.098, z), .006, IRONC)
    tube(mb, [(0, y-.098, z), (.022, y-.104, z+.018), (.042, y-.106, z+.020), (.060, y-.104, z+.006)], .0065, .0045, BRASS, 7, PLASTER)
    iron_kettle(mb, R, -.015, -.092, .822, .86, '#7E5A46', -28)
    # secchio della cenere e paletta
    b = (.395, -.215, z0)
    turn(mb, [(0, .004, .6), (.092, .000, .7), (.096, .008, .9), (.118, .215, 1), (.125, .222, 1.1), (.118, .228, 1), (.110, .222, .7), (.104, .160, .5)], '#7C8084', b, PLASTER, 28)
    turn(mb, [(.1055, .165, .8), (.080, .178, .95), (.040, .190, 1), (0, .194, 1)], '#B4ACA6', b, PLASTER, 22, wob=.05)
    turn(mb, [(.108, .105, .8), (.112, .112, 1), (.110, .122, .8)], '#5E6266', b, PLASTER, 28)
    tube(mb, [(b[0]-.120, b[1], b[2]+.205), (b[0]-.112, b[1]-.070, b[2]+.200), (b[0], b[1]-.136, b[2]+.190), (b[0]+.112, b[1]-.070, b[2]+.200), (b[0]+.120, b[1], b[2]+.205)], .005, col=IRONC, n=6, reg=PLASTER)
    with put(mb, b[0]+.010, b[1]+.010, b[2]+.150, 30, -17):                                          # paletta infilata nella cenere
        rod(mb, (0, 0, .11), (0, 0, .34), .008, IRONC)
        rod(mb, (0, 0, .33), (0, 0, .43), .013, C52_HONEY, reg=W_PAINT[1])
        ring_rod(mb, (0, 0, .445), .014, .004, IRONC, 10, 'y')
        with tint(mb, '#6E7276'):
            both_sheet(mb, lambda u, v: Vector(((u-.5)*.115, .050*(2*u-1)**2-.012, .140*v)), 8, 5, .003)
    return mb


# ---------- tavola dei segnali
def c52_sign(mb, R, k):
    """I sei luoghi della gola, intagliati e scuriti col ferro rovente (piano XY, r .05)."""
    c, z = '#6A2E20', .0125
    if k == 'ruota':
        tube(mb, [(.038*math.cos(6.2832*i/20), .038*math.sin(6.2832*i/20), z+.001) for i in range(21)], .0045, col=c, n=6, reg=PLASTER, k=1)
        for i in range(8):
            a = math.pi*i/4
            rod(mb, (0, 0, z), (.044*math.cos(a), .044*math.sin(a), z), .0032, c, n=6)
            box(mb, R, (.046*math.cos(a), .046*math.sin(a), z+.001), (.007, .012, .005), c, 0, Matrix.Rotation(a, 4, 'Z'), .001)
        soft(mb, (0, 0, z-.004), (.018, .018, .012), c, 2, 0, 10, 6)
    elif k == 'ponte':
        up = [(lerp(-.050, .050, i/10), .004+.018*math.sin(math.pi*i/10)) for i in range(11)]
        lo = [(x*.80, y-.026) for x, y in up]
        c52_plate(mb, lo+[(.050, -.026), (.050, .004)][:1]+up[::-1]+[(-.050, -.026)], z-.003, .006, c)
        for i in range(1, 6):
            x = lerp(-.050, .050, i/6)
            rod(mb, (x, .010, z), (x, .036, z), .0024, c, n=6)
        tube(mb, [(-.044, .030, z), (0, .040, z), (.044, .030, z)], .0028, col=c, n=6, reg=PLASTER)
        tube(mb, [(-.036, -.040, z), (-.018, -.034, z), (0, -.040, z), (.018, -.034, z), (.036, -.040, z)], .0028, col=c, n=6, reg=PLASTER, k=3)
    elif k == 'casa':
        c52_plate(mb, [(-.030, -.038), (-.009, -.038), (-.009, -.010), (.009, -.010), (.009, -.038), (.030, -.038), (.030, .006), (-.030, .006)], z-.003, .006, c)
        c52_plate(mb, [(-.046, .010), (.046, .010), (0, .046)], z-.003, .008, c)
        box(mb, R, (.022, .034, z), (.010, .022, .008), c, 1, bev=.001)
    elif k == 'ascia':
        seg(mb, R, (-.026, -.042, z), (.020, .036, z), (.008, .007), c, .002)
        with put(mb, .012, .024, 0, -30):
            c52_plate(mb, [(-.012, -.010), (.012, -.010), (.034, -.022), (.040, 0), (.034, .022), (.012, .010), (-.012, .010)], z-.002, .009, c)
    elif k == 'cedro':
        L = [(.004, -.044), (.004, -.030), (.036, -.030), (.018, -.012), (.028, -.012), (.013, .008), (.021, .008), (0, .046)]
        c52_plate(mb, L+[(-x, y) for x, y in L[:-1]][::-1], z-.003, .007, c)
    else:
        c52_plate(mb, [(-.012, -.028), (.012, -.028), (.030, -.012), (.032, .010), (.020, .002), (.014, .026), (-.002, .046), (-.006, .022), (-.018, .010), (-.030, .018), (-.032, -.010)], z-.003, .006, c)
        c52_plate(mb, [(-.008, -.022), (.008, -.022), (.013, -.008), (.002, .014), (-.012, -.008)], z+.0032, .002, '#D98A3E')
        for s in (-1, 1):
            seg(mb, R, (-.034, -.036+.003*s, z), (.034, -.036-.003*s, z), (.007, .006), c, .001)


def c52_small_bell(mb, r, col):
    """Campanella con l'interno e il battaglio; origine all'attacco, bocca in basso."""
    h = r*1.55
    turn(mb, [(r*.96, -h, .8), (r, -h+.003, 1.05), (r*.93, -h*.90, .95), (r*.70, -h*.62, 1), (r*.60, -h*.30, 1), (r*.46, -h*.10, 1.05), (r*.16, -h*.02, 1), (0, -h*.02, 1)], col, (0, 0, 0), PLASTER, 22, sm=1)
    turn(mb, [(0, -h*.25, .3), (r*.50, -h*.30, .35), (r*.62, -h*.62, .45), (r*.96, -h, .75)], '#7A5630', (0, 0, 0), PLASTER, 22)
    turn(mb, [(r*.80, -h*.76, .8), (r*.84, -h*.73, 1.1), (r*.77, -h*.70, .8)], col, (0, 0, 0), PLASTER, 22)
    rod(mb, (0, 0, -h*.3), (0, 0, -h*.95), .0030, IRONC, n=6)
    soft(mb, (0, 0, -h*1.10), (r*.34, r*.34, r*.36), IRONC, 2, 0, 9, 6)


def p_c52_bell_board(R):
    """Sei campanelle, sei corde che vanno ai sei posti della gola: la ruota, il ponte, le case, il taglio, i grandi cedri, i fuochi. La corda dei cedri si e' spezzata a primavera; lui l'ha riannodata, ma non suona piu'."""
    mb = MB()
    for i in range(4):
        box(mb, R, (0, -.022, .165+.192*i), (1.03, .036, .188), C50_PAINT[(i*3) % 4], 0, bev=.007)
    for s in (-1, 1):
        c52_branch(mb, [(s*.525, -.034, .010), (s*.532, -.036, .30), (s*.520, -.034, .62), (s*.526, -.034, .880)], .032, .028, '#9A6438', 12, 5, seed=s)
        c52_lash(mb, (s*.529, -.035, .150), (0, 0, 1), .034, 3)
        c52_lash(mb, (s*.522, -.035, .720), (0, 0, 1), .033, 3)
    box(mb, R, (0, -.060, .880), (1.16, .115, .030), C52_HONEY, 0, bev=.010)
    box(mb, R, (0, -.062, .048), (1.03, .120, .024), C52_HONEY, 0, bev=.008)
    for x in (-.30, .30):
        c52_branch(mb, [(x, -.012, -.040), (x, -.040, -.012), (x, -.095, .030)], .012, .010, C50_WOOD, 9, 4)
    data = (('ruota', .066, BRASS, 'teal'), ('ponte', .058, '#B07A44', 'ochre'), ('casa', .050, BRASS, 'brick'), ('ascia', .043, '#8A8E90', 'cream'), ('cedro', .062, '#7E9A7A', 'green'), ('fuoco', .036, '#C2703E', 'orange'))
    for i, (k, r, col, cord) in enumerate(data):
        x = -.420+.168*i
        y = -.062-r
        cc = '#D9742E' if cord == 'orange' else C50_CLOTH[cord] if cord != 'green' else '#5E8448'
        # molla di ferro sulla sua piastra
        box(mb, R, (x, -.045, .375), (.034, .010, .085), IRONC, 2, bev=.003)
        for z in (.350, .400):
            soft(mb, (x, -.052, z-.005), (.012, .008, .012), '#7A726E', 2, 0, 8, 5)
        tube(mb, [(x, -.052, .372), (x, -.052, .480), (x, -.051, .575), (x, lerp(-.052, y, .45), .618), (x, y, .604), (x, y, .586)], .0058, .0045, IRONC, 7, PLASTER, 4)
        with put(mb, x, y, .588, R.uniform(-8, 8), 0, (0, 0, 3, 0, -9, 0)[i]):
            c52_small_bell(mb, r, col)
        # corda e boccola nel legno: di la' corre dentro il muro
        with put(mb, x, -.038, .790, 0, 90):
            turn(mb, [(.022, 0, .7), (.024, .008, 1), (.020, .016, 1), (.010, .017, .8), (.008, .010, .3), (0, .008, .25)], C52_HONEY, (0, 0, 0), PLASTER, 16)
        a, b = Vector((x, lerp(-.052, y, .45), .616)), Vector((x, -.046, .790))
        c52_lash(mb, a+Vector((0, 0, .002)), (0, 1, 0), .0085, 3, cc, .0034)
        if k != 'cedro':
            tube(mb, [a, a.lerp(b, .5)+Vector((0, -.006, 0)), b+Vector((0, -.016, -.006)), b], .0045, col=cc, n=7, reg=PLASTER)
        else:
            q = Vector((x+.022, -.080, .672))                                                       # il nodo: due capi sfilacciati, corda lenta
            tube(mb, [a, a+Vector((.022, -.010, .012)), q+Vector((.004, 0, -.012)), q], .0045, col=cc, n=7, reg=PLASTER)
            tube(mb, [q, q+Vector((-.014, .004, .036)), q+Vector((-.026, .014, .086)), b+Vector((0, -.016, -.006)), b], .0045, col='#8A7A4E', n=7, reg=PLASTER)
            soft(mb, q+Vector((0, 0, -.012)), (.024, .022, .024), cc, 2.2, .14, 12, 8)
            c52_lash(mb, q, (1, 0, .5), .0115, 2, '#8A7A4E', .0036)
            for s, c in ((-1, cc), (1, '#8A7A4E')):
                e = q+Vector((s*.026, -.008, -.026))
                tube(mb, [q, q+Vector((s*.018, -.008, -.004)), e], .0042, col=c, n=6, reg=PLASTER, k=3)
                for j in range(4):
                    tube(mb, [e, e+Vector((s*.003+.0035*(j-1.5), -.002*(j % 2), -.020-.004*(j % 3)))], .0018, .0008, c, 4, PLASTER, 1)
        # medaglione
        with put(mb, x, -.040, .222, 0, 90):
            turn(mb, [(.070, 0, .7), (.072, .005, 1), (.067, .012, 1), (.060, .0125, .72), (.056, .0095, .9), (0, .0095, 1)], ('#D2A062', '#DCAE74')[i % 2], (0, 0, 0), PLASTER, 30)
            c52_sign(mb, R, k)
    prop(mb, 'instrument', 'c52_fischietto', c52_whistle, .335, -.085, .0605, 6)
    return mb


# ---------- sedia a dondolo
def p_c52_rocker(R):
    """La sedia a dondolo del capomastro, un solo ramo piegato a vapore per lo schienale: la pelle di pecora copre dove il legno si e' lucidato."""
    mb = MB()
    c0, c1 = '#9A6438', '#AE7844'
    for s in (-1, 1):
        x = s*.265
        c52_branch(mb, [(x, -.500, .135), (x, -.330, .060), (x, -.100, .024), (x, .130, .026), (x, .360, .072), (x, .560, .165)], .024, .021, c0, 10, 5, seed=s)
        c52_branch(mb, [(x, -.255, .045), (s*.285, -.285, .250), (s*.300, -.285, .500), (s*.300, -.205, .628), (s*.292, -.020, .640), (s*.262, .235, .600)], .021, .017, c1, 10, 6, (0, 1), seed=2+s)
        c52_branch(mb, [(s*.278, -.310, .366), (s*.262, -.040, .358), (s*.250, .225, .356)], .018, .018, c0, 9, 4)
        c52_lash(mb, (s*.290, -.285, .372), (0, 0, 1), .024, 4)
        c52_lash(mb, (s*.262, .205, .605), (.1*s, 1, -.1), .021, 4)
        c52_lash(mb, (x, -.262, .052), (0, 1, -.3), .027, 3)
        c52_lash(mb, (x, .185, .036), (0, 1, .2), .027, 3)
    half = [(.262, .180, .035), (.258, .180, .260), (.256, .215, .520), (.250, .290, .800), (.180, .365, 1.030), (0, .395, 1.115)]
    c52_branch(mb, [(-x, y, z) for x, y, z in half]+[(x, y, z) for x, y, z in half[-2::-1]], .021, .021, c1, 11, 6, (0, 0), seed=5)
    for y, z, w in ((-.292, .352, .300), (.200, .366, .275), (-.262, .165, .285), (.182, .190, .272)):
        c52_branch(mb, [(-w, y, z), (0, y-.008, z+.004), (w, y, z)], .015, .015, c0, 8, 4)
    for i in range(9):                                                                              # seduta di rami sottili
        y = lerp(-.245, .165, i/8)
        c52_branch(mb, [(-.268, y, .378), (0, y+.004*(i % 3-1), .372), (.268, y, .378)], .013, .012, (c0, c1, C52_HONEY)[i % 3], 7, 3, seed=i)
    for i in range(5):                                                                              # stecche dello schienale, incurvate
        q = i-2
        top = {0: (.395, 1.108), 1: (.386, 1.088), 2: (.366, 1.034)}[abs(q)]
        c52_branch(mb, [(q*.076, .198, .370), (q*.080, .262, .600), (q*.084, .325, .840), (q*.088, *top)], .012, .010, (C52_HONEY, c1)[i % 2], 7, 4, (0, 0), seed=i)
    soft(mb, (0, -.050, .383), (.470, .440, .078), C50_CLOTH['teal'], 5, .03, 26, 9)
    for x, y in ((-.11, -.05), (.11, -.05), (0, -.16), (0, .06)):
        soft(mb, (x, y, .452), (.024, .024, .012), C50_CLOTH['ochre'], 2, 0, 9, 5)
    # pelle di pecora a cavallo dello schienale
    F = c52_path([(0, .170, .610), (0, .225, .780), (0, .300, .970), (0, .355, 1.110), (0, .398, 1.160), (0, .440, 1.110), (0, .420, .960), (0, .395, .820)], 6)
    m = len(F)-1

    def skin(u, v):
        j = min(m-1, int(v*m))
        p = F[j][0].lerp(F[j+1][0], v*m-j)
        q = 2*u-1
        w = .185+.040*math.exp(-((v-.12)/.10)**2)+.030*math.exp(-((v-.92)/.10)**2)+.010*math.sin(17*v)-.055*math.exp(-((v-.0)/.05)**2)
        w -= .045*math.exp(-((v-.56)/.10)**2)
        return p+Vector((q*w, .028*q*q*(1 if v < .5 else -1), -.030*math.cos(6*q)*(1 if v < .5 else .6)*max(0, 1-7*v)-.045*q*q*math.exp(-((v-.55)/.16)**2)))
    def wool(u, v):                                                                                 # riccioli fitti: creste storte sulla pelle
        e = min(u, 1-u, v, 1-v)
        x, y = u*15+1.0*n3((u*5, v*9, 1), 1.), v*31+1.1*n3((u*6, v*8, 4), 1.)
        k = abs(math.sin(x*math.pi/2+.9*math.sin(y*.9)))*abs(math.sin(y*math.pi/2+.9*math.sin(x*1.3)))
        return (.35+.65*k)*min(1, .25+e*9)

    def fleece_(u, v):
        d = .01
        a, b = min(max(u, d), 1-d), min(max(v, d), 1-d)
        N = (skin(a+d, b)-skin(a-d, b)).cross(skin(a, b+d)-skin(a, b-d)).normalized()
        p = skin(u, v)+N*(.034*wool(u, v))
        rim = .014*math.sin(v*61+3*math.sin(v*17))*(2*u-1 if abs(2*u-1) > .93 else 0)
        return p+Vector((rim, 0, .012*math.sin(u*37) if min(v, 1-v) < .02 else 0))
    with tint(mb, '#EADFC2'):
        sheet(mb, fleece_, 56, 104, PLASTER, lambda u, v: .62+.42*wool(u, v), lambda u, v: (.2+.4*u, .2+.5*v))
    with tint(mb, '#C49A6C'):
        sheet(mb, lambda u, v: fleece_(u, v) if u in (0, 1) or v in (0, 1) else skin(u, v), 12, 25, PLASTER, .8, lambda u, v: (.2+.4*u, .2+.5*v), flip=True)
    return mb
