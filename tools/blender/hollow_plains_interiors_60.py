# La bottega degli intagliatori di Cedar Deep (casa della loggia, forest_gallery_house): qui nascono i colmi a corna dei tetti e le figure che si portano al bosco.
# Legno chiaro appena tagliato, trucioli dorati, pareti blu fiordaliso scolorito. Le figure sono volumi fusi e poi incisi: legno vero, non palline incollate.
import numpy as np60
C60_BLUE = ('#527EC8', '#4974BA', '#5E8AD0', '#446BAA')                                              # assi fiordaliso, scolorite
C60_FLOOR = ('#946840', '#A0744A', '#885C38', '#A87C50', '#8E623C')
C60_PALE, C60_CREAM, C60_HONEY, C60_RED = '#C0925A', '#CBA26C', '#A8743E', '#A8563A'                   # tiglio, betulla, larice, cedro
C60_WOOD, C60_DARK, C60_IRON = '#8A5C38', '#6A442C', '#545054'
C60_EYE, C60_CHALK = '#3E261C', '#A8402C'                                                            # noce scuro, sanguigna


# ---------- volumi fusi
def c60_e(c, r, k=.02):
    """Ellissoide: centro, raggi, morbidezza dell'unione (negativa = scava)."""
    return lambda P: ((lambda q, g: (q-1)*q/np60.maximum(g, 1e-9))(np60.linalg.norm((P-np60.array(c))/np60.array(r), axis=1), np60.linalg.norm((P-np60.array(c))/np60.array(r)**2, axis=1)), k)


def c60_c(a, b, ra, rb, k=.015):
    """Capsula conica fra due punti."""
    a, b = np60.array(a, float), np60.array(b, float)
    d = b-a

    def f(P):
        t = np60.clip(((P-a) @ d)/(d @ d), 0, 1)
        return np60.linalg.norm(P-a-t[:, None]*d, axis=1)-(ra+(rb-ra)*t), k
    return f


def c60_b(c, h, r, k=.02):
    """Scatola dagli spigoli tondi: centro, mezze misure, raggio."""
    def f(P):
        q = np60.abs(P-np60.array(c))-np60.array(h)+r
        return np60.linalg.norm(np60.maximum(q, 0), axis=1)+np60.minimum(q.max(axis=1), 0)-r, k
    return f


def c60_field(parts):
    def F(P):
        d = parts[0](P)[0]
        for p in parts[1:]:
            e, k = p(P)
            s = 1. if k > 0 else -1.
            k = abs(k)
            h = np60.maximum(k-np60.abs(s*d-e), 0)/k
            d = s*(np60.minimum(s*d, e)-h*h*k*.25)
        return d
    return F


def c60_blob(mb, F, lo, hi, step, col, bend=None):
    """Pelle del volume F (negativo dentro) su una griglia di passo step; col(P, N) = tinte; bend(P) storce i punti finiti."""
    lo, hi = np60.array(lo, float), np60.array(hi, float)
    n = np60.ceil((hi-lo)/step).astype(int)+1
    ax = [lo[i]+step*np60.arange(n[i]) for i in range(3)]
    G = np60.stack(np60.meshgrid(*ax, indexing='ij'), -1)
    V = F(G.reshape(-1, 3)).reshape(n)
    S = V < 0
    m = n-1
    acc, cnt = np60.zeros((*m, 3)), np60.zeros(m)
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda A, c: A[c[0]:m[0]+c[0], c[1]:m[1]+c[1], c[2]:m[2]+c[2]]
    for a in corner:
        for x in range(3):
            if a[x]:
                continue
            b = tuple(q+(i == x) for i, q in enumerate(a))
            va, vb = cut(V, a), cut(V, b)
            cr = (va < 0) != (vb < 0)
            t = np60.where(cr, va/np60.where(cr, va-vb, 1.), 0)
            p = np60.array(a, float)+np60.eye(3)[x]*t[..., None]
            acc += p*cr[..., None]
            cnt += cr
    act = cnt > 0
    idx = -np60.ones(m, int)
    idx[act] = np60.arange(act.sum())
    P = lo+step*(np60.argwhere(act)+acc[act]/cnt[act][:, None])
    fs = []
    for x in range(3):
        y, z = (x+1) % 3, (x+2) % 3
        a = [slice(1, -1)]*3
        b = [slice(1, -1)]*3
        a[x], b[x] = slice(0, -1), slice(1, None)
        A, B = S[tuple(a)], S[tuple(b)]
        for q, s in ((A & ~B, 1), (~A & B, -1)):
            I = np60.argwhere(q)
            I[:, y] += 1
            I[:, z] += 1
            g = []
            for dy, dz in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                J = I.copy()
                J[:, y] += dy
                J[:, z] += dz
                g.append(idx[J[:, 0], J[:, 1], J[:, 2]])
            Q = np60.stack(g if s > 0 else g[::-1], 1)
            fs.append(Q)
    fs = np60.concatenate(fs)
    e = step*.3
    grad = lambda P: np60.stack([F(P+e*np60.eye(3)[i])-F(P-e*np60.eye(3)[i]) for i in range(3)], 1)/(2*e)
    for _ in range(2):
        g = grad(P)
        P = P-np60.clip(F(P), -step*.5, step*.5)[:, None]*g/np60.maximum((g*g).sum(1), .25)[:, None]
    g = grad(P)
    N = g/np60.maximum(np60.linalg.norm(g, axis=1), 1e-9)[:, None]
    C_ = np60.clip(col(P, N), 0, 1)
    if bend:
        P = bend(P)
    sz = (hi-lo).max()
    mb.add([tuple(p) for p in P], [tuple(int(i) for i in f) for f in fs], [uv(PLASTER, .2+.55*(p[0]-lo[0])/sz, .2+.55*(p[2]-lo[2]+.3*(p[1]-lo[1]))/sz) for p in P], [tuple(float(q) for q in c) for c in C_])


def c60_grain(base, dark, f=60., s=0.):
    """Tinta di legno intagliato: fiamme lungo il pezzo, incavi piu' scuri e colpi di sgorbia."""
    a, b = np60.array(hx(base))*.80, np60.array(hx(dark))*.76

    def col(P, N):
        w = np60.sin(f*(P[:, 0]+.35*np60.sin(9*P[:, 2]+s)+.6*P[:, 1])+3*np60.sin(14*P[:, 2]+s))
        t = np60.clip(.22+.20*w+.22*(1-N[:, 2])*.5, 0, 1)
        cuts = 1+.05*np60.sin(150*P[:, 2]+40*P[:, 0]+s)*np60.sin(120*P[:, 0]-60*P[:, 1])
        return (a+(b-a)*t[:, None])*(cuts*(.86+.16*(N[:, 2]*.5+.5)))[:, None]
    return col


def c60_zone(col, *zones):
    """Aggiunge zone dipinte: (tinta, maschera(P) da 0 a 1)."""
    def f(P, N):
        c = col(P, N)
        for h, m in zones:
            q = np60.clip(m(P), 0, 1)[:, None]*.88
            c = c*(1-q)+np60.array(hx(h))*q*(.88+.12*N[:, 2:3])
        return c
    return f


def c60_near(c, r, soft_=.004):
    return lambda P: (r-np60.linalg.norm(P-np60.array(c), axis=1))/soft_+.5


def c60_base(mb, r, col, rim, x=0, y=0, z=0):
    """Zoccolo tornito con l'orlo dipinto."""
    turn(mb, [(0, 0, .6), (r*.96, 0, .7), (r, .005, .95), (r, .013, 1), (r*.95, .019, 1), (r*.90, .021, .9), (0, .022, 1)], col, (x, y, z), PLASTER, 30)
    turn(mb, [(r*1.004, .006, .9), (r*1.012, .009, 1), (r*1.004, .012, .9)], rim, (x, y, z), PLASTER, 30)


def c60_eyes(mb, P, r, col=C60_EYE):
    for p in P:
        soft(mb, (p[0], p[1], p[2]-r), (2*r, 2*r, 2*r), col, 2, 0, 9, 7, dark=.8)


# ---------- le figure del bosco (guardano verso -Y, zoccolo compreso)
def c60_bear(mb, kind='maestro'):
    """L'orso seduto. 'maestro' = finito e lucido; 'apprendista' = piu' piccolo, storto, un orecchio grosso, gli occhi non in fila."""
    app = kind != 'maestro'
    e2 = .024 if app else .018
    F = c60_field([c60_e((0, .010, .120), (.082, .074, .098)), c60_e((0, -.020, .232), (.060, .056, .053), .035), c60_e((0, -.070, .220), (.029, .032, .023), .016),
                   c60_e((-.043, -.004, .276), (.019, .012, .019), .010), c60_e((.044, -.004, .272+.006*app), (e2, .013, e2), .010),
                   c60_c((-.060, -.030, .165), (-.034, -.088, .092), .026, .021), c60_c((.060, -.030, .165), (.034, -.088, .092), .026, .021),
                   c60_e((-.060, -.076, .044), (.031, .046, .026), .016), c60_e((.060, -.076, .044), (.031, .046, .026), .016), c60_e((0, .083, .062), (.02, .02, .02), .012)])
    col = c60_grain('#D8AE72' if app else '#B87A44', '#B07C48' if app else '#7E4A2A', 48, 1.)
    if not app:
        col = c60_zone(col, ('#E2BC84', c60_near((0, -.070, .215), .030)), ('#E2BC84', c60_near((-.043, -.018, .276), .010)), ('#E2BC84', c60_near((.044, -.018, .272), .010)))
    k = .68 if app else 1.
    bend = (lambda P: P*k+np60.stack([.10*(P[:, 2]*k)+.35*(P[:, 2]*k)**2, 0*P[:, 0], 0*P[:, 0]], 1)) if app else None
    c60_base(mb, .108*k, '#C89A60' if app else '#8A5634', '#7189AE' if app else '#A8402C')
    c60_blob(mb, F, (-.12, -.15, .018), (.12, .12, .31), .0125 if app else .0122, col, bend)
    if app:
        c60_eyes(mb, ((.0105, -.0475, .165), (.0405, -.0460, .175)), .0042)
        soft(mb, (.0235, -.0700, .150), (.013, .010, .010), C60_EYE, 2, 0, 9, 6)
        return
    c60_eyes(mb, ((-.022, -.0690, .247), (.022, -.0690, .247)), .0050)
    soft(mb, (0, -.1030, .222), (.018, .012, .013), C60_EYE, 2, 0, 10, 7)
    for i in range(5):                                                                               # favo fra le zampe
        a = 1.2566*i
        soft(mb, (.013*math.cos(a), -.112, .088+.013*math.sin(a)), (.013, .012, .013), '#D89A34', 2.4, 0, 8, 6)


def c60_lynx(mb):
    """La lince seduta, collare di pelo e pennelli sulle orecchie."""
    F = c60_field([c60_e((0, .030, .085), (.062, .070, .072)), c60_c((0, .015, .10), (0, -.018, .215), .052, .040, .03), c60_e((0, -.030, .262), (.046, .044, .040), .02), c60_e((0, -.070, .250), (.021, .018, .016), .012),
                   c60_c((-.034, -.014, .232), (-.058, -.024, .205), .020, .007, .012), c60_c((.034, -.014, .232), (.058, -.024, .205), .020, .007, .012),
                   c60_c((-.028, -.016, .290), (-.044, -.012, .334), .015, .004, .010), c60_c((.028, -.016, .290), (.044, -.012, .334), .015, .004, .010),
                   c60_c((-.028, -.030, .16), (-.030, -.060, .034), .021, .017), c60_c((.028, -.030, .16), (.030, -.060, .034), .021, .017), c60_e((-.030, -.070, .030), (.019, .027, .014), .01), c60_e((.030, -.070, .030), (.019, .027, .014), .01),
                   c60_e((-.056, .020, .056), (.026, .046, .036)), c60_e((.056, .020, .056), (.026, .046, .036)), c60_c((.02, .095, .05), (.060, .100, .075), .016, .013, .012)])
    sp = lambda P: (np60.sin(P[:, 0]*150+3*np60.sin(P[:, 2]*70))*np60.sin(P[:, 2]*130+2*np60.sin(P[:, 1]*90))-.62)*6*(P[:, 1] > -.045)*(P[:, 2] < .25)
    col = c60_zone(c60_grain('#D9B27A', '#B4824C', 55, 2.), ('#8E5632', sp), ('#EBD3A6', c60_near((0, -.070, .238), .026)), ('#5E3824', lambda P: (P[:, 2]-.316)/.004), ('#5E3824', lambda P: (P[:, 0]-.050)/.004*(P[:, 1] > .08)))
    c60_base(mb, .098, '#A06A3E', '#46603A')
    c60_blob(mb, F, (-.10, -.11, .018), (.10, .13, .35), .0120, col)
    c60_eyes(mb, ((-.019, -.0690, .272), (.019, -.0690, .272)), .0045, '#6E5A1E')
    soft(mb, (0, -.0895, .252), (.013, .009, .009), '#8E4A3A', 2, 0, 9, 6)


def c60_owl(mb, rough=False):
    """Il gufo tondo. rough = appena sbozzato: senza occhi, coi tagli larghi."""
    F = c60_field([c60_e((0, 0, .125), (.076, .066, .108)), c60_e((0, -.012, .215), (.066, .054, .050), .03), c60_c((-.040, -.020, .245), (-.056, -.024, .284), .014, .004, .012), c60_c((.040, -.020, .245), (.056, -.024, .284), .014, .004, .012),
                   c60_e((-.026, -.066, .216), (.024, .012, .024), -.006), c60_e((.026, -.066, .216), (.024, .012, .024), -.006), c60_c((0, -.056, .214), (0, -.074, .194), .010, .004, .008),
                   c60_e((-.070, .012, .125), (.018, .050, .078), .012), c60_e((.070, .012, .125), (.018, .050, .078), .012), c60_e((-.024, -.050, .026), (.016, .022, .012), .006), c60_e((.024, -.050, .026), (.016, .022, .012), .006)])
    if rough:
        G0 = F
        F = lambda P: G0(P)+.0035*np60.sin(95*P[:, 2]+30*P[:, 0])*np60.sin(80*P[:, 0]+40*P[:, 1])
        c60_blob(mb, F, (-.10, -.09, .012), (.10, .085, .30), .0120, c60_grain('#D8AE72', '#B98A54', 50, 4.))
        box(mb, random.Random(3), (0, 0, .008), (.15, .13, .030), '#C99C60', 0, bev=.006)
        return
    scale = lambda P: (np60.sin(P[:, 2]*210+1.4*np60.abs(np60.sin(P[:, 0]*110)))-.15)*3*(P[:, 1] < .0)*(P[:, 2] < .175)*(np60.abs(P[:, 0]) < .055)
    col = c60_zone(c60_grain('#C48E54', '#8E5C34', 40, 3.), ('#7A4A2C', lambda P: (np60.abs(P[:, 0])-.060)/.005*(P[:, 2] < .20)), ('#EAD2A4', scale), ('#EAD2A4', c60_near((-.026, -.058, .216), .024)), ('#EAD2A4', c60_near((.026, -.058, .216), .024)), ('#D89A34', c60_near((0, -.074, .200), .013)))
    c60_base(mb, .088, '#7E5232', '#C9923E')
    c60_blob(mb, F, (-.10, -.09, .018), (.10, .08, .30), .0112, col)
    for s in (-1, 1):
        soft(mb, (s*.026, -.0580, .203), (.027, .010, .027), '#D89A34', 2, 0, 14, 8)
        soft(mb, (s*.026, -.0630, .208), (.016, .010, .016), C60_EYE, 2, 0, 12, 7)


def c60_stag(mb):
    """Il cervo in piedi, testa voltata: palchi di rametti veri incastrati nel legno."""
    legs = [c60_c((x, y, .135), (x+dx, y, .030), .017, .0095, .02) for x, y, dx in ((-.070, -.022, -.006), (-.066, .024, .012), (.066, -.022, -.010), (.072, .024, .006))]
    F = c60_field([c60_c((-.060, 0, .158), (.062, 0, .164), .046, .041, .02), c60_c((-.070, 0, .175), (-.112, -.006, .262), .034, .021, .03), c60_c((-.110, -.008, .272), (-.128, -.062, .258), .024, .012, .014),
                   c60_c((-.098, .010, .285), (-.076, .036, .300), .009, .004, .006), c60_c((-.130, -.002, .285), (-.158, .006, .302), .009, .004, .006), c60_e((.105, 0, .184), (.014, .011, .018), .012)]+legs)
    col = c60_zone(c60_grain('#B2683E', '#7E4028', 45, 5.), ('#E6C592', lambda P: (.128-P[:, 2])/.006*(np60.abs(P[:, 0]) < .05)), ('#E6C592', c60_near((.110, 0, .178), .016)), ('#5E3824', lambda P: (.040-P[:, 2])/.003))
    c60_base(mb, .118, '#C09058', '#A8402C')
    c60_blob(mb, F, (-.18, -.09, .018), (.14, .06, .32), .0108, col)
    c60_eyes(mb, ((-.139, -.0290, .278), (-.099, -.0340, .278)), .0044)
    soft(mb, (-.129, -.0750, .252), (.013, .009, .010), C60_EYE, 2, 0, 9, 6)
    for s in (-1, 1):
        p = Vector((-.113+s*.010, .000, .290))
        tube(mb, [p, p+Vector((s*.030, .012, .040)), p+Vector((s*.052, .008, .085)), p+Vector((s*.044, -.004, .128))], .0068, .0030, '#D8B482', 8, W_PAINT[1], 4)
        for q, t in (((s*.026, .012, .034), (s*.030, -.030, .066)), ((s*.046, .010, .070), (s*.082, .002, .098)), ((s*.051, .006, .096), (s*.022, .004, .130))):
            tube(mb, [p+Vector(q), p+(Vector(q)+Vector(t))/2+Vector((s*.006, 0, 0)), p+Vector(t)], .0050, .0024, '#D8B482', 7, W_PAINT[1], 3)


def c60_fox(mb):
    """La volpe che dorme in tondo, la coda sul muso."""
    arc = lambda a, r=.066: (r*math.cos(math.radians(a)), r*.86*math.sin(math.radians(a)))
    P = [(*arc(a), .062) for a in (200, 240, 290, 335, 20, 60, 100)]
    R_ = (.024, .036, .045, .050, .050, .042, .030)
    F = c60_field([c60_c(p, q, a, b, .03) for p, q, a, b in zip(P, P[1:], R_, R_[1:])][::-1]+[c60_c((*arc(200), .060), (-.040, -.030, .050), .026, .022, .02), c60_c((-.040, -.030, .050), (.010, -.052, .046), .022, .006, .012),
                   c60_e((-.030, .058, .082), (.036, .030, .028), .02), c60_c((-.040, .036, .078), (-.052, -.006, .062), .019, .008, .012), c60_c((-.052, .066, .098), (-.066, .074, .128), .014, .004, .010), c60_c((-.014, .066, .100), (-.006, .078, .130), .014, .004, .010)])
    col = c60_zone(c60_grain('#C8713C', '#94472A', 42, 6.), ('#EBD3A6', c60_near((.012, -.052, .046), .030)), ('#EBD3A6', c60_near((-.050, .004, .052), .018)), ('#5E3824', lambda P: (P[:, 2]-.119)/.003))
    c60_base(mb, .125, '#B4834C', '#46603A')
    c60_blob(mb, F, (-.13, -.12, .018), (.13, .13, .14), .0120, col)
    soft(mb, (-.0535, -.0130, .058), (.012, .010, .010), C60_EYE, 2, 0, 9, 6)
    for x in (-.056, -.028):                                                                         # palpebre chiuse
        tube(mb, [(x-.008, .034, .0915), (x, .0285, .0885), (x+.008, .034, .0915)], .0016, col=C60_EYE, n=5, reg=PLASTER, k=3)


def c60_hare(mb):
    """La lepre in ascolto, un orecchio piegato."""
    F = c60_field([c60_e((0, .015, .080), (.052, .058, .064)), c60_e((0, -.008, .140), (.036, .036, .052), .03), c60_e((0, -.026, .205), (.030, .036, .030), .016), c60_e((0, -.054, .196), (.016, .014, .013), .010),
                   c60_c((-.014, -.010, .225), (-.026, .006, .312), .012, .009, .008), c60_c((.014, -.010, .225), (.030, .004, .276), .012, .010, .008), c60_c((.030, .004, .276), (.060, -.010, .262), .010, .007, .006),
                   c60_c((-.024, -.030, .150), (-.014, -.062, .118), .013, .010, .01), c60_c((.024, -.030, .150), (.014, -.062, .118), .013, .010, .01), c60_e((-.040, -.040, .032), (.018, .044, .014), .012), c60_e((.040, -.040, .032), (.018, .044, .014), .012), c60_e((0, .074, .056), (.017, .015, .017), .008)])
    col = c60_zone(c60_grain('#D8B27C', '#A87C4C', 52, 7.), ('#EFDDB6', c60_near((0, .080, .056), .020)), ('#EFDDB6', c60_near((0, -.045, .120), .024)), ('#C98A6A', lambda P: (1-np60.abs(P[:, 0]+.021)/.005)*(P[:, 1] < -.004)*(P[:, 2] > .245)))
    c60_base(mb, .078, '#8A5634', '#7189AE')
    c60_blob(mb, F, (-.075, -.10, .018), (.08, .10, .33), .0092, col)
    c60_eyes(mb, ((-.022, -.0480, .214), (.022, -.0480, .214)), .0044)
    soft(mb, (0, -.0685, .196), (.010, .007, .007), '#8E4A3A', 2, 0, 9, 6)


# ---------- attrezzi
def c60_gouge(mb, s=1., w=.020, sweep=1.):
    """Sgorbia col manico in alto e il ferro in giu', appesa per la spalla (origine alla ghiera)."""
    turn(mb, [(.0095*s, 0, .8), (.0130*s, .006*s, 1), (.0165*s, .040*s, 1), (.0185*s, .080*s, 1.02), (.0165*s, .112*s, 1), (.0110*s, .126*s, .9), (0, .128*s, .8)], C60_HONEY, reg=W_PAINT[1], n=10, sm=1)
    turn(mb, [(.0108*s, -.012*s, .8), (.0118*s, -.008*s, 1.1), (.0118*s, .004*s, 1), (.0104*s, .008*s, .8)], BRASS, n=14, reg=PLASTER)
    rod(mb, (0, 0, -.008*s), (0, 0, -.052*s), .0048*s, '#7E8890', .0058*s)
    f = lambda u, v: Vector((w*s*(u-.5)*min(1, .35+3.2*v)*2*.5, -.30*sweep*w*s*(1-(2*u-1)**2)*min(1, 3*v), -(.050+.115*v+.010*v*(1-(2*u-1)**2))*s))
    for fl in (False, True):
        sheet(mb, lambda u, v: f(u, v)+Vector((0, .0016*(1 if fl else -1), 0)), 8, 6, PLASTER, lambda u, v: tuple(q*(.72+.30*u+(.28 if v > .85 else 0)) for q in hx('#A4B0B6')), None, flip=not fl)


def c60_mallet(mb, s=1., col='#A8743E'):
    """Mazzuolo tornito in un pezzo solo, appeso per il collo (testa in basso)."""
    turn(mb, [(0, -.275*s, .8), (.040*s, -.272*s, .9), (.047*s, -.255*s, 1), (.050*s, -.170*s, 1), (.046*s, -.135*s, 1), (.020*s, -.118*s, .8), (.0130*s, -.100*s, .95), (.0150*s, -.040*s, 1), (.0140*s, .010*s, 1), (.0180*s, .024*s, 1), (0, .032*s, 1)], col, reg=W_PAINT[1], n=13, sm=1)


def c60_curls(mb, R, x, y, z, rx, ry, k):
    """Trucioli lunghi di sgorbia, chiari, sparsi a macchia."""
    for _ in range(k):
        a, q = R.uniform(0, 6.283), abs(R.gauss(0, .55))
        r, w, t = R.uniform(.014, .034), R.uniform(.012, .026), R.uniform(4, 10)
        px, py = x+rx*q*math.cos(a), y+ry*q*math.sin(a)
        with put(mb, px, py, z+r, R.uniform(0, 360)), tint(mb, R.choice(('#E0B470', '#EAC27E', '#D6A662', '#F0CE92'))):
            for fl in (False, True):
                f = lambda u, v, e=(.0012 if fl else -.0012): Vector((w*(v-.5)+.045*u, (r*(1-.4*u)+e)*math.cos(t*u), (r*(1-.4*u)+e)*math.sin(t*u)))
                sheet(mb, f, 8, 1, PLASTER, lambda u, v: .80+.20*u, lambda u, v: (.1+.2*u, .1+.6*v), flip=fl)


def c60_heap(mb, x, y, rx, ry, h, seed=0.):
    """Mucchio di trucioli e segatura, dorato."""
    f = lambda u, v: (lambda a, q: Vector((x+rx*q*math.cos(a), y+ry*q*math.sin(a), .004+h*(1-v)**1.4*(1+.8*n3((q*math.cos(a)*5, q*math.sin(a)*5, seed), 1.)))))(6.2832*u, v*(1+.20*math.sin(3*6.2832*u+seed)+.09*math.sin(8*6.2832*u)))
    sheet(mb, f, 44, 10, PLASTER, lambda u, v: tuple(c*(.88+.34*n3((u*55, v*20, seed), 1.)+.10*(1-v)) for c in hx('#D0A264')), lambda u, v: (.2+.6*abs(2*u-1), .8*v), flip=True)


# ---------- il grande corno di colmo
C60_HORN = [(-1.42, 0), (-.95, 0), (-.45, .005), (.02, .03), (.46, .11), (.82, .28), (1.03, .56), (1.00, .84), (.80, .97), (.61, .88), (.60, .71), (.73, .66)]


def c60_curve(P, k=12):
    """Curva morbida nel piano: punti e tangenti."""
    Q = [Vector((x, 0, z)) for x, z in P]
    Q = [Q[0]*2-Q[1]]+Q+[Q[-1]*2-Q[-2]]
    C_ = [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in (j/k for j in range(k))]+[Q[-2]]
    n = len(C_)
    return [(p, (C_[min(i+1, n-1)]-C_[max(i-1, 0)]).normalized()) for i, p in enumerate(C_)]


def p_c60_ridge_horn(R):
    """Il corno di colmo a meta' lavoro. A sinistra e' ancora trave squadrata, col disegno a sanguigna; in mezzo la sgorbia ha tolto a scalini; a destra il ricciolo e' finito, con le sue gole e le foglie."""
    mb = MB()
    H = .93
    C_ = c60_curve(C60_HORN, 11)
    m = len(C_)-1
    n = 48
    st = lambda t, a, b: (lambda q: q*q*(3-2*q))(min(1, max(0, (t-a)/(b-a))))
    ha = lambda t: lerp(.178, .150, st(t, 0, .40))*(1-st(t, .34, 1.)*.80)
    hb = lambda t: lerp(.150, .120, st(t, .2, .5))*(1-st(t, .45, 1.)*.66)
    vs, us, cs = [], [], []
    for i, (p, T) in enumerate(C_):
        t = i/m
        N = Vector((-T.z, 0, T.x))
        B = T.cross(N)
        done, cut = st(t, .43, .50), st(t, .26, .30)*(1-st(t, .43, .50))
        e = lerp(9., 2.5, st(t, .28, .52))
        for j in range(n+1):
            a = 2*math.pi*(j % n)/n
            c, s = math.cos(a), math.sin(a)
            k = (abs(c)**e+abs(s)**e)**(-1/e)
            step = cut*.045*math.sin(t*150+1.7*math.sin(3*a))
            fl = abs(s)                                                                              # gole lungo i fianchi, spigolo vivo sul dorso
            g = done*st(t, .55, .60)*(-.26*math.exp(-((c-.42)/.17)**2)-.26*math.exp(-((c+.42)/.17)**2)+.10*math.exp(-(c/.16)**2)*(1+.9*math.sin(t*150)))*min(1, fl*1.2)
            g += done*(1-st(t, .55, .60))*.07*math.sin(t*170)
            q = k*(1+step+g)
            vs.append(Vector((0, 0, H))+p+N*(c*q*ha(t))+B*(s*q*hb(t)))
            us.append(uv(PLASTER, .2+.5*tri_wave(t*3), .2+.5*abs(2*j/n-1)))
            base = d42_mix(hx('#BA8C52'), hx('#A8683A'), done)
            sh = .95+(.05*math.sin(j*1.9)+.05*math.sin(j*3.1+t*9))+.06*math.sin(t*95+3*math.sin(6*a))*(1-done)+2.1*min(0, g)+1.2*max(0, g)+1.3*step
            sh *= .84+.18*max(0, (N*c+B*s).z)
            cs.append(tuple(x*sh for x in base))
    w = n+1
    fs = [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(m) for j in range(n)]
    mb.add(vs, fs, us, cs)
    ring = vs[:n]
    c0 = sum(ring, Vector())/n
    cap = [v for v in ring]+[c0+(v-c0)*.5 for v in ring]+[c0]
    mb.add(cap, [(j, n+j, n+(j+1) % n, (j+1) % n) for j in range(n)]+[(n+j, 2*n, n+(j+1) % n) for j in range(n)], [uv(PLASTER, .4, .4)]*len(cap), [tuple(q*.86 for q in hx('#C08A50'))]*n+[hx('#C99A5E')]*n+[hx('#A8703C')])
    for q in (.045, .085, .125):                                                                    # anelli sulla testa segata
        tube(mb, [(-1.4215, q*.75*math.cos(a), H+q*math.sin(a)) for a in (2*math.pi*i/16 for i in range(17))], .0018, col='#8E5A32', n=4, reg=PLASTER, k=1)
    p, T = C_[-1]
    soft(mb, (p.x+.004, 0, H+p.z-.030), (.066, .092, .060), '#A8683A', 2.2, 0, 18, 12, W_PAINT[1])       # la gemma in cima al ricciolo
    y = -.1535                                                                                       # disegno a sanguigna sulla faccia: il profilo che verra'
    for P in ([(-1.36, -.035), (-1.05, -.075), (-.72, -.020), (-.55, .075)], [(-1.36, .110), (-1.10, .070), (-.82, .095), (-.62, .150)], [(-1.28, .030), (-1.14, .060), (-1.03, .020), (-1.10, -.018), (-1.16, .012)]):
        tube(mb, [(x, y+.004*(x > -.75), H+z) for x, z in P], .0030, col=C60_CHALK, n=5, reg=PLASTER, k=8)
    tube(mb, [(x, -.012*math.sin(3*x), H+.1795-.012*(x > -.8)) for x in (-1.40, -1.2, -1.0, -.85)], .0028, col=C60_CHALK, n=5, reg=PLASTER, k=4)
    for x in (-1.0, .20):                                                                            # due cavalletti con la sella e il cuneo
        zt = H-.185-.004 if x < 0 else H-.112
        for sx in (-1, 1):
            for sy in (-1, 1):
                seg(mb, R, (x+sx*.20, sy*.36, -.01), (x+sx*.035, sy*.17, zt-.10), (.075, .065), C60_WOOD, .012)
            seg(mb, R, (x+sx*.155, -.29, .24), (x+sx*.155, .29, .24), (.05, .06), C60_DARK, .010)
        box(mb, R, (x, 0, zt-.07), (.17, .62, .13), C60_WOOD, 1, bev=.020)
        for sy in (-1, 1):
            box(mb, R, (x, sy*(.22 if x < 0 else .19), zt+.030), (.13, .070, .11), C60_HONEY, 1, Matrix.Rotation(sy*-.30, 4, 'X'), .012)
        for sy in (-1, 1):                                                                           # grappe di ferro
            tube(mb, [(x+.055, sy*.166, zt+.10), (x+.055, sy*.196, zt+.10), (x+.055, sy*.215, zt-.05), (x+.055, sy*.200, zt-.07)], .0075, col=C60_IRON, n=7, reg=PLASTER, k=3)
    with put(mb, -.60, -.10, H+.165, 28):
        prop(mb, 'chisel', 'c60_sgorbia', lambda o, Q: _c60_lay(o, lambda k: c60_gouge(k, 1.35, .030)), 0, 0, .016)
    c60_heap(mb, -.30, -.10, .72, .42, .075, 1.)
    c60_curls(mb, R, -.30, -.16, .035, .80, .50, 55)
    for _ in range(26):                                                                              # schegge grosse sotto gli scalini
        a = R.uniform(0, 6.28)
        box(mb, R, (-.38+R.gauss(0, .30), -.10+R.gauss(0, .20), .070*R.random()+.02), (R.uniform(.05, .11), R.uniform(.02, .04), .010), R.choice(('#C99A5E', '#BC8A4E', '#D2A468')), 0, Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(-.4, .4), 4, 'Y'), .003)
    return mb


def _c60_lay(o, build):
    """Sdraia lungo X un attrezzo costruito in verticale."""
    k = MB()
    build(k)
    M = Matrix.Rotation(math.radians(90), 4, 'Y')
    k.v = [M @ v for v in k.v]
    merge(o, k)


# ---------- parete delle figure con l'alcova
def c60_mask(mb, R):
    """La maschera del bosco: corteccia, muschio e felci, occhi chiusi e un mezzo sorriso. Si porta in testa al corteo dell'offerta."""
    F0 = c60_field([c60_e((0, .01, .0), (.150, .070, .195)), c60_e((-.062, -.050, -.020), (.044, .030, .036), .03), c60_e((.062, -.050, -.020), (.044, .030, .036), .03), c60_c((0, -.060, .050), (0, -.092, -.030), .014, .025, .03),
                    c60_c((-.112, -.034, .062), (-.024, -.066, .078), .013, .016, .02), c60_c((.112, -.034, .062), (.024, -.066, .078), .013, .016, .02), c60_e((-.060, -.070, .034), (.036, .017, .020), -.012), c60_e((.060, -.070, .034), (.036, .017, .020), -.012),
                    c60_e((-.060, -.050, .030), (.028, .014, .017), .006), c60_e((.060, -.050, .030), (.028, .014, .017), .006), c60_c((-.042, -.076, -.078), (0, -.086, -.094), .006, .0075, -.010), c60_c((0, -.086, -.094), (.042, -.076, -.078), .0075, .006, -.010), c60_e((0, -.062, -.130), (.034, .022, .022), .03)])
    smooth_ = lambda P: np60.exp(-((P[:, 0]/.080)**2+((P[:, 2]+.03)/.085)**2)**2)
    fur = lambda P: np60.sin(P[:, 0]*105+2.4*np60.sin(P[:, 2]*17)+1.6*np60.sin(P[:, 2]*41+P[:, 0]*20))
    F = lambda P: F0(P)-.0060*(1-.85*smooth_(P))*fur(P)
    a, b, c = (np60.array(hx(q)) for q in ('#8E5E3E', '#5E3C2A', '#C08A58'))

    def col(P, N):
        t = np60.clip(.5-.5*fur(P), 0, 1)[:, None]*(1-.7*smooth_(P))[:, None]
        k = (a+(b-a)*t)*(1-.55*smooth_(P))[:, None]+c*(.55*smooth_(P))[:, None]
        return k*(.90+.16*N[:, 2:3])
    c60_blob(mb, F, (-.19, -.14, -.23), (.19, .02, .23), .0132, col)
    for s in (-1, 1):
        tube(mb, [(s*(.060-.028), -.0600, .026), (s*.060, -.0670, .017), (s*(.060+.028), -.0570, .026)], .0030, col=C60_EYE, n=6, reg=PLASTER, k=5)
        for i in range(3):                                                                            # tre goccioline di resina sulla guancia: come rugiada
            soft(mb, (s*(.066+.014*(i-1)), -.0815+.003*abs(i-1), -.024-.012*(i % 2)), (.010, .007, .012), '#D8902E', 2, 0, 9, 7)
    for i in range(54):                                                                               # barba e tempie di muschio
        a_ = math.radians(R.uniform(196, 344))
        q = R.uniform(.84, 1.10)
        soft(mb, (.140*q*math.cos(a_), -.030-.030*R.random(), .190*q*math.sin(a_)-.016), (R.uniform(.028, .050), .034, R.uniform(.026, .048)), R.choice(('#6E8440', '#7E944A', '#5E7438', '#8EA254')), 2, .22, 7, 5)
    for i in range(17):                                                                               # corona di felci e rametti
        a_ = math.radians(lerp(18, 162, i/16))
        p = Vector((.128*math.cos(a_), -.020, .172*math.sin(a_)))
        L = R.uniform(.10, .15)
        d = Vector((math.cos(a_)*.9, -.10, math.sin(a_))).normalized()
        q = p+d*L+Vector((.03*math.cos(a_), -.015, -.012))
        tube(mb, [p, p+d*L*.55, q], .0030, .0012, '#5E6E34', 5, PLASTER, 3)
        for k in range(2, 9):
            c_ = p.lerp(q, k/9)
            for s in (-1, 1):
                leaf_to(mb, R, c_, c_+d*.012+Vector((-d.z*s, -.004, d.x*s))*(.034*(1-k/11)), ('#6E8A44', '#7E9A4E', '#5E7A3C'))
    for x, z, k in ((-.105, .170, 1.), (0, .210, 1.15), (.105, .170, 1.)):                             # tre bacche rosse e pigne piccole
        for j in range(3):
            soft(mb, (x+.016*math.cos(2.1*j), -.062, z+.016*math.sin(2.1*j)-.012), (.022*k, .022*k, .022*k), '#B2402E', 2, 0, 10, 7)


def c60_sprig(mb, R, x, y, z, a=0., L=.13):
    """Rametto di cedro posato."""
    with put(mb, x, y, z, a):
        tube(mb, [(-L/2, 0, .006), (0, .008, .010), (L/2, 0, .007)], .0030, .0014, '#7A5236', 5, PLASTER, 3)
        for i in range(9):
            q = Vector((lerp(-L*.42, L*.5, i/8), .004, .009))
            for s in (-1, 1):
                leaf_to(mb, R, q, q+Vector((.022, s*.026*(1-i/14), .003)), ('#5E7A44', '#6E8A4E', '#4E6A3C'))


def p_c60_spirits(R, w=2.76):
    """La parete delle figure pronte per il bosco: due ripiani e in mezzo l'alcova della maschera. A sinistra dell'alcova, sullo stesso panno e con lo stesso rametto, l'orso del maestro e quello piccolo e storto dell'apprendista."""
    mb = MB()
    d, aw = .30, .72
    z0, z1, z2 = 1.02, 1.56, 2.10
    bk = '#7E4E34'
    for i in range(15):                                                                              # fondo di assi di tiglio
        box(mb, R, (lerp(-w/2+.09, w/2-.09, i/14), -.012, (z0+z2)/2), (w/15-.008, .024, z2-z0+.06), tuple_hex(bk, R.uniform(.84, 1.0)), 2, bev=.004)
    for s in (-1, 1):
        for z, c in ((z0, C60_WOOD), (z1, C60_WOOD), (z2, C60_WOOD)):
            box(mb, R, (s*(aw/2+(w-aw)/4), -d/2, z), ((w-aw)/2, d, .040), c, 0, bev=.012)
            for i in range(7):                                                                       # dentelli intagliati sul bordo
                soft(mb, (s*(aw/2+(w-aw)/2*(i+.5)/7), -d-.004, z-.034), (.085, .020, .034), C60_HONEY, 2.4, 0, 9, 5, W_PAINT[1])
        box(mb, R, (s*(w/2-.02), -d/2, (z0+z2)/2), (.045, d-.02, z2-z0), C60_WOOD, 2, bev=.012)
        for z in (z0-.02,):
            for x in (s*(w/2-.10), s*(aw/2+.12)):
                curve_seg(mb, R, (x, -.02, z-.32), (x, -.05, z-.10), (x, -.23, z-.01), (.05, .05), C60_DARK)
    nz = lambda q: math.sin(math.pi*q)                                                                # alcova: colonnine tornite, arco, conchiglia di raggi
    zb, zc = z0-.10, z1+.10
    box(mb, R, (0, -.19, zb), (aw+.10, .38, .055), C60_WOOD, 0, bev=.016)
    for s in (-1, 1):
        curve_seg(mb, R, (s*.24, -.02, zb-.36), (s*.24, -.05, zb-.12), (s*.24, -.29, zb-.02), (.055, .055), C60_DARK)
        turn(mb, [(.046, 0, .8), (.046, .035, 1), (.030, .050, .9), (.036, .10, 1), (.028, .30, 1), (.036, zc-zb-.15, 1), (.030, zc-zb-.10, .9), (.046, zc-zb-.08, 1), (.046, zc-zb-.03, 1)], C60_CREAM, (s*(aw/2-.01), -.315, zb+.028), W_PAINT[1], 22, sm=1)
    ar = aw/2-.01
    with tint(mb, '#3E62A0'):                                                                         # interno blu profondo: la corteccia ci stacca
        sheet(mb, lambda u, v: Vector((lerp(-ar, ar, u), -.040, lerp(zb+.02, zc+(ar*nz(u)**.8 if 0 < u < 1 else 0), v))), 20, 10, PLASTER, lambda u, v: .78+.22*v, None)
    for i in range(9):                                                                               # raggi dorati dietro la maschera
        a = math.radians(lerp(10, 170, i/8))
        seg(mb, R, (.17*math.cos(a), -.050, zc-.05+.17*math.sin(a)), ((ar-.02)*math.cos(a), -.050, zc+(ar-.02)*math.sin(a)), (.020, .016), '#F0B850', .003)
    for dy, rr, th, c in ((-.315, ar, .070, C60_WOOD), (-.350, ar-.002, .030, C60_CREAM)):
        P = [(rr*math.cos(math.pi*i/14), dy, zc+rr*math.sin(math.pi*i/14)) for i in range(15)]
        for p, q in zip(P, P[1:]):
            seg(mb, R, p, q, (th, .075 if c == C60_WOOD else .030), c, .008)
    for i in range(14):                                                                              # volta dell'alcova
        a0, a1 = math.pi*i/14, math.pi*(i+1)/14
        V = [(ar*math.cos(a), y, zc+ar*math.sin(a)) for y, a in ((-.02, a0), (-.30, a0), (-.30, a1), (-.02, a1))]
        for flip in (1, -1):
            with tint(mb, C60_WOOD):
                quad(mb, V[::flip], W_PAINT[1], .8)
    for s in (-1, 1):
        box(mb, R, (s*ar, -.16, (zb+zc)/2), (.030, .28, zc-zb), C60_WOOD, 2, bev=.006)
    with put(mb, 0, -.075, zc-.215), stretch(mb, 1.30, 1.05, 1.30):
        c60_mask(mb, R)
    for s in (-1, 1):                                                                                # muschio e due lumini ai piedi
        turn(mb, [(0, 0, .6), (.036, 0, .7), (.044, .016, 1), (.040, .030, 1), (.034, .030, .7), (.030, .020, .6), (0, .020, .6)], '#B0744A', (s*.21, -.235, zb+.028), PLASTER, 20)
        stub(mb, R, s*.21, -.235, zb+.048, .04)
    for i in range(16):
        soft(mb, (R.uniform(-.13, .13), -.20+R.uniform(-.06, .06), zb+.020), (R.uniform(.05, .09), R.uniform(.05, .07), .035), R.choice(('#6E8440', '#7E944A', '#5E7438')), 2.2, .2, 9, 6)
    sh = .020
    cloth = lambda x, W, c, hem, z: [sheet(mb, lambda u, v: (lambda q: Vector((x+(u-.5)*W, -q if q < d+.026 else -(d+.026)-.005*math.sin(u*14), z+.0235 if q < d+.026 else z+.0235-(q-d-.026))))(.07+v*(d+.09)), 24, 16, PLASTER, lambda u, v: tuple(k*(.92+.08*math.sin(u*14)*(v > .8)) for k in hx(hem if v > .93 or v < .0 or min(u, 1-u) < .04 else c)), lambda u, v: (.3+.2*u, .3+.2*v), flip=fl) for fl in (False, True)]
    cloth(-.80, .74, '#A8432F', '#D8B070', z0)
    with put(mb, -.955, -.165, z0+sh+.004, 8):
        c60_bear(mb)
    with put(mb, -.655, -.170, z0+sh+.004, -10):
        c60_bear(mb, 'apprendista')
    for x in (-.955, -.655):
        c60_sprig(mb, R, x, -.292, z0+sh+.005, 4)
    for fn, x, z, a in ((c60_stag, -.98, z1, 6), (c60_fox, -.58, z1, 168), (c60_lynx, 1.10, z1, -12)):
        with put(mb, x, -.155, z+sh, a):
            fn(mb)
    prop(mb, 'keepsake', 'c60_gufo', lambda o, Q: c60_owl(o), .66, -.16, z1+sh, 8)
    prop(mb, 'keepsake', 'c60_lepre', lambda o, Q: c60_hare(o), .62, -.16, z0+sh, 14)
    for x, a in ((.88, 10), (1.12, -24)):                                                            # due sbozzi in attesa e un posto vuoto: la figura gia' partita per il bosco
        with put(mb, x, -.15, z0+sh, a):
            if x < 1:
                c60_sprig(mb, R, 0, -.02, .001, 20)
                turn(mb, [(.074, 0, .9), (.078, .0012, 1), (.074, .0016, .9)], '#8E6A44', (0, -.01, 0), PLASTER, 28)
            else:
                c60_owl(mb, True)
    for s in (-1, 1):                                                                                # sopra: scatole di colori naturali e ciotole
        for i in range(4):
            jar(mb, s*(.55+.19*i), -.15, z2+.02, ('#8A5A3A', '#7189AE', '#C9A878', '#6E7E4E')[(i+(s > 0)) % 4], .15+.03*(i % 2), .062, .6)
    return mb


# ---------- la parete delle sgorbie e il banco d'affilatura
def p_c60_gouge_wall(R, w=2.24):
    """Sgorbie in ordine di misura, mazzuoli dal piu' grande al piu' piccolo; di ogni pezzo fuori posto resta la sagoma dipinta. Sotto si affila: truogolo, tre pietre, coramella."""
    mb = MB()
    z0, z1 = 1.10, 2.12
    for i in range(6):
        box(mb, R, (0, -.018, lerp(z0+.085, z1-.085, i/5)), (w, .036, .166), tuple_hex('#D0A468', R.uniform(.86, 1.)), 0, bev=.006)
    for s in (-1, 1):
        box(mb, R, (s*(w/2), -.028, (z0+z1)/2), (.065, .060, z1-z0+.06), C60_WOOD, 2, bev=.012)
    for z in (z0, z1):
        box(mb, R, (0, -.030, z), (w+.12, .066, .065), C60_WOOD, 0, bev=.014)
    n = 15
    miss = (4, 11)
    box(mb, R, (0, -.075, 1.905), (w-.10, .080, .034), C60_WOOD, 0, bev=.008)
    for i in range(n):
        x, s = lerp(-w/2+.13, w/2-.13, (i/(n-1))**.92), lerp(1.50, .82, i/(n-1))
        if i in miss:
            P = [(x-.013*s, 1.905+.02), (x+.013*s, 1.905+.02), (x+.016*s, 1.905+.09*s), (x+.009*s, 1.905+.126*s), (x-.009*s, 1.905+.126*s), (x-.016*s, 1.905+.09*s)]
            c53_plate(mb, P, -.036, .0016, '#6E86AC')
            c53_plate(mb, [(x-.010*s, 1.888-.165*s), (x+.010*s, 1.888-.165*s), (x+.010*s, 1.888-.08*s), (x+.005*s, 1.885), (x-.005*s, 1.885), (x-.010*s, 1.888-.08*s)], -.036, .0016, '#6E86AC')
            continue
        with put(mb, x, -.100, 1.930, 0, 0, R.uniform(-2, 2)):
            c60_gouge(mb, s, lerp(.034, .010, i/(n-1)), (1., .4, 1.6)[i % 3])
    box(mb, R, (0, -.070, 1.565), (w-.10, .070, .034), C60_WOOD, 0, bev=.008)
    for i in range(6):                                                                               # mazzuoli
        x, s = lerp(-w/2+.20, -.06, i/5), lerp(1.12, .62, i/5)
        if i == 2:
            c53_plate(mb, [(x-.047*s, 1.545-.27*s), (x+.047*s, 1.545-.27*s), (x+.048*s, 1.545-.14*s), (x+.014*s, 1.545-.115*s), (x+.014*s, 1.545), (x-.014*s, 1.545), (x-.014*s, 1.545-.115*s), (x-.048*s, 1.545-.14*s)], -.036, .0016, '#6E86AC')
            continue
        with put(mb, x, -.108, 1.572):
            c60_mallet(mb, s, ('#A8743E', '#8E5A34', '#B8844A')[i % 3])
    for i in range(4):                                                                               # coltelli da intaglio e compasso di legno
        x = lerp(.16, .56, i/3)
        with put(mb, x, -.095, 1.555):
            rod(mb, (0, 0, .0), (0, 0, -.115), .0125, (C60_HONEY, C60_RED)[i % 2], .010, 10, W_PAINT[1])
            c53_plate(mb, [(-.008, -.112), (-.010+.004*i, -.205), (.010, -.150), (.008, -.112)], .003, .004, '#A4B0B6')
    for s in (-1, 1):
        seg(mb, R, (.86, -.075, 1.52), (.86+s*.085, -.075, 1.21), (.020, .016), C60_HONEY, .004)
    tube(mb, [(.822, -.085, 1.385), (.86, -.088, 1.400), (.898, -.085, 1.385)], .006, col=BRASS, n=7, reg=PLASTER)
    soft(mb, (.86, -.085, 1.500), (.034, .024, .034), BRASS, 2, 0, 12, 8)
    # banco d'affilatura
    d, h = .56, .84
    box(mb, R, (0, -d/2, h-.035), (w-.10, d, .070), '#A8784A', 0, bev=.018)
    for x in (-w/2+.20, w/2-.20):
        for y in (-.10, -d+.10):
            box(mb, R, (x, y, (h-.07)/2), (.085, .085, h-.07), C60_WOOD, 2, bev=.014)
        box(mb, R, (x, -d/2, .17), (.055, d-.18, .085), C60_WOOD, 1, bev=.010)
    box(mb, R, (0, -d/2, .225), (w-.42, d-.16, .034), '#96683E', 0, bev=.010)
    x = -.62                                                                                         # truogolo di pietra con l'acqua e la mola a mano
    c60_blob(mb, c60_field([c60_b((x, -.29, h+.055), (.235, .145, .055), .03), c60_b((x, -.29, h+.085), (.195, .105, .062), .03, -.02)]), (x-.26, -.46, h-.01), (x+.26, -.12, h+.13), .017, lambda P, N: np60.array(hx('#9A98A0'))*(.80+.22*N[:, 2:3]))
    with tint(mb, '#5E8296'):
        quad(mb, [(x-.19, -.39, h+.076), (x+.19, -.39, h+.076), (x+.19, -.19, h+.076), (x-.19, -.19, h+.076)], PLASTER, 1.)
    for i, (c, q) in enumerate((('#A8745A', .22), ('#8E96A4', .20), ('#C9BC98', .18))):              # tre grane
        with put(mb, -.18+.17*i, -.27, h, 90+R.uniform(-6, 6)):
            box(mb, R, (0, 0, .014), (q+.05, .085, .028), C60_WOOD, 0, bev=.005)
            box(mb, R, (0, 0, .040), (q, .058, .030), c, 0, bev=.005)
    box(mb, R, (.52, -.30, h+.012), (.36, .075, .024), C60_WOOD, 0, bev=.005)                        # coramella
    box(mb, R, (.50, -.30, h+.028), (.29, .062, .010), '#8E4E34', 0, bev=.003)
    prop(mb, 'chisel', 'c60_larga', lambda o, Q: _c60_lay(o, lambda k: c60_gouge(k, 1.15, .040, .4)), .56, -.45, h+.022, 12)
    clay_mug(mb, R, .86, -.22, h, '#5E7499', 30)
    with put(mb, -.45, -d/2, .243):
        for i in range(3):
            box(mb, R, (.02*i, 0, .04+.075*i), (.50-.06*i, .16, .070), (C60_PALE, C60_RED, C60_CREAM)[i], 0, bev=.012)
    merge(mb, basket(R, .17, .22), .42, -d/2, .243)
    for i in range(12):
        a = 2.4*i
        with put(mb, .42+.09*math.cos(a), -d/2+.09*math.sin(a), .43, math.degrees(a), 0, R.uniform(-25, 25)):
            box(mb, R, (0, 0, 0), (.030, .030, .16), R.choice((C60_PALE, C60_RED, C60_HONEY)), 2, bev=.006)
    return mb


# ---------- banco con morsa a cuneo
def p_c60_wedge_bench(R, w=1.66, d=.66, h=.86):
    """Il banco del maestro sotto la finestra: la ganascia scorre su due bracci e la stringe un cuneo battuto. Dentro, un gufo appena sbozzato."""
    mb = MB()
    for i in range(3):
        box(mb, R, (0, -d*(i+.5)/3, h-.055), (w+R.uniform(-.02, .02), d/3-.006, .110), ('#A87848', '#B08050', '#A07040')[i], 0, bev=.020)
    for x in (-w/2+.16, w/2-.16):
        for y, q in ((-.11, 0), (-d+.11, 0)):
            box(mb, R, (x, y, (h-.11)/2), (.13, .12, h-.11), C60_WOOD, 2, bev=.020)
        box(mb, R, (x, -d/2, .20), (.08, d-.24, .11), C60_WOOD, 1, bev=.014)
    box(mb, R, (0, -d/2, .27), (w-.34, d-.20, .038), '#96683E', 0, bev=.012)
    vx, y0 = -.36, -d
    box(mb, R, (vx, y0-.040, h-.19), (.52, .070, .30), C60_HONEY, 0, bev=.018)                       # ganascia fissa
    gap = .150
    box(mb, R, (vx, y0-.075-gap-.045, h-.15), (.56, .085, .34), '#B07A44', 0, bev=.024)              # ganascia mobile
    for s in (-1, 1):
        box(mb, R, (vx+s*.19, y0-.24, h-.24), (.060, .46, .060), C60_DARK, 1, bev=.008)              # bracci passanti col cuneo rosso
        with put(mb, vx+s*.19, y0-.075-gap-.108, h-.20, 0, 0, s*4):
            c53_plate(mb, [(-.018, -.13), (.018, -.13), (.034, .13), (-.034, .13)], .018, .036, C60_RED, .94)
            box(mb, R, (0, .0, .0), (.030, .034, .25), C60_RED, 2, bev=.004)
    with put(mb, vx, y0-.075-gap/2, h-.13, 14):
        c60_owl(mb, True)
    box(mb, R, (vx, y0-.075-gap/2, h-.17), (.13, gap, .075), '#C99C60', 0, bev=.004)
    c60_curls(mb, R, -.10, -.36, h+.004, .40, .16, 24)
    prop(mb, 'mallet', 'c60_mazzuolo', lambda o, Q: _c60_lay(o, lambda k: c60_mallet(k, 1.)), .12, -.30, h+.050, 200)
    box(mb, R, (.58, -.16, h+.035), (.32, .10, .070), C60_WOOD, 0, bev=.012)
    for i in range(5):
        with put(mb, .47+.055*i, -.16, h+.115, 0, 0, R.uniform(-5, 5)):
            c60_gouge(mb, 1.05, .016+.004*i, 1.)
    with put(mb, .44, -.44, h, 0):                                                                   # il disegno del gufo: assicella con la sagoma a sanguigna
        box(mb, R, (0, 0, .008), (.26, .20, .016), C60_CREAM, 0, bev=.004)
        tube(mb, [(.075*math.cos(a)*(1-.12*math.sin(a)), .078*math.sin(a), .0175) for a in (2*math.pi*i/14 for i in range(15))], .0016, col=C60_CHALK, n=4, reg=PLASTER, k=2)
        for s in (-1, 1):
            tube(mb, [(s*.026+.016*math.cos(a), .034+.016*math.sin(a), .0175) for a in (2*math.pi*i/9 for i in range(10))], .0014, col=C60_CHALK, n=4, reg=PLASTER, k=1)
            tube(mb, [(s*.050, .062, .0175), (s*.060, .088, .0175), (s*.030, .076, .0175)], .0015, col=C60_CHALK, n=4, reg=PLASTER, k=2)
    c60_heap(mb, vx, y0-.20, .34, .22, .050, 3.)
    c60_curls(mb, R, vx, y0-.20, .02, .38, .26, 34)
    for i in range(3):
        box(mb, R, (-.38+.33*i, -d/2, .345), (.26, .26, .11+.02*i), (C60_PALE, C60_RED, C60_CREAM)[i], 0, bev=.016)
    return mb


# ---------- tornio a pertica
def p_c60_pole_lathe(R, L=1.75, top=2.55):
    """Il tornio a pertica: si preme il pedale, la corda fa girare il pezzo, la pertica sotto il tetto lo richiama. Sulle punte c'e' una colonnina, uguale a quelle dell'alcova."""
    mb = MB()
    y, zb = -.56, .82
    for s in (-1, 1):
        box(mb, R, (s*(L/2-.10), y, .62), (.11, .24, 1.24), C60_WOOD, 2, bev=.020)
        box(mb, R, (s*(L/2-.10), y, .045), (.14, .74, .09), C60_DARK, 1, bev=.018)
        for q in (-1, 1):
            seg(mb, R, (s*(L/2-.10), y+q*.30, .08), (s*(L/2-.10), y+q*.09, .46), (.055, .055), C60_DARK, .010)
        soft(mb, (s*(L/2-.10), y, 1.225), (.135, .26, .050), C60_HONEY, 4, 0, 16, 7, W_PAINT[1])
    for q in (-1, 1):
        box(mb, R, (0, y+q*.075, zb), (L-.02, .070, .15), '#B08050', 0, bev=.014)
    for x in (-.36, .40):                                                                            # due teste con la punta di ferro e il cuneo sotto il banco
        box(mb, R, (x, y, zb+.17), (.13, .20, .22), C60_HONEY, 2, bev=.022)
        soft(mb, (x, y, zb+.255), (.13, .20, .075), C60_HONEY, 3.2, 0, 16, 8, W_PAINT[1])
        box(mb, R, (x, y, zb-.10), (.075, .070, .30), C60_DARK, 2, bev=.008)
        box(mb, R, (x, y, zb-.125), (.050, .30, .050), C60_RED, 1, Matrix.Rotation(.10, 4, 'X'), .008)
        s = 1 if x < 0 else -1
        rod(mb, (x+s*.055, y, zb+.20), (x+s*.125, y, zb+.20), .016, C60_IRON, .004, 12)
    zc = zb+.20
    k = MB()                                                                                         # la colonnina
    turn(k, [(0, 0, .8), (.040, 0, .8), (.044, .010, 1), (.044, .060, 1), (.026, .074, .85), (.034, .10, 1), (.040, .15, 1), (.026, .22, 1), (.023, .27, .95), (.023, .36, .95), (.036, .40, 1), (.026, .425, .85), (.044, .44, 1), (.044, .49, 1), (.040, .50, .9), (0, .50, .8)], C60_CREAM, (0, 0, 0), W_PAINT[1], 26, sm=1)
    k.v = [Matrix.Rotation(math.radians(90), 4, 'Y') @ v for v in k.v]
    merge(mb, k, -.23, y, zc)
    box(mb, R, (.02, y-.115, zc-.02), (.62, .045, .055), C60_WOOD, 0, bev=.010)                      # appoggio del ferro
    for x in (-.25, .29):
        box(mb, R, (x, y-.115, zb+.10), (.045, .045, .16), C60_WOOD, 2, bev=.006)
    cx = .085
    P = [(cx, y+.028, top)]+[(cx, y+.027, lerp(top, zc+.20, .5)), (cx, y+.026, zc+.05)]
    P += [(cx+.030*(i/18-.5), y+.0265*math.cos(-i*.698), zc+.0265*math.sin(-i*.698)) for i in range(19)]
    P += [(cx+.012, y-.010, zc-.10), (cx+.008, y-.02, .55), (cx, y-.03, .150)]
    tube(mb, P, .0065, col='#D8BC88', n=7, reg=PLASTER, k=3)
    for x0, x1 in ((-.46, cx), (.52, cx)):                                                           # pedale a forcella, incernierato dietro
        seg(mb, R, (x0, y+.34, .045), (x1, y-.03, .145), (.060, .034), C60_WOOD, .008)
    seg(mb, R, (cx, y+.02, .140), (cx, y-.42, .175), (.110, .034), C60_HONEY, .010)
    box(mb, R, (.03, y+.35, .040), (1.10, .060, .060), C60_DARK, 0, bev=.010)
    soft(mb, (cx, y-.03, .150), (.034, .034, .034), '#D8BC88', 2, 0, 10, 7)
    c60_heap(mb, .03, y-.06, .52, .30, .060, 7.)
    c60_curls(mb, R, .03, y-.14, .02, .60, .36, 28)
    prop(mb, 'chisel', 'c60_tornitore', lambda o, Q: _c60_lay(o, lambda k: c60_gouge(k, 1.7, .018, .6)), .05, y-.120, zc+.026, 82)
    merge(mb, basket(R, .19, .34), -L/2+.42, -.24, .0)                                               # colonnine finite nella cesta
    for i in range(5):
        a = 1.2566*i+.4
        with put(mb, -L/2+.42+.075*math.cos(a), -.24+.075*math.sin(a), .10, 0, 0, 0):
            turn(mb, [(0, 0, .8), (.024, .02, 1), (.034, .30, 1), (.022, .36, .9), (.036, .39, 1), (.036, .43, 1), (.018, .45, .8), (0, .45, 1)], R.choice((C60_CREAM, C60_PALE)), reg=W_PAINT[1], n=14, sm=1)
    return mb


def p_c60_pole(R, L=3.05):
    """La pertica di frassino: calcio legato sotto una trave, appoggiata sopra l'altra, la cima flette e tiene la corda. Origine alla cima."""
    mb = MB()
    c52_branch(mb, [(-L, 0, -.215), (-L*.72, .02, -.16), (-.60, 0, .050), (-.25, 0, .035), (.03, 0, -.045)], .046, .019, '#B4864E', 12, 6)
    c52_lash(mb, (-2.83, 0, -.110), (0, 1, 0), .135, 5)
    c52_lash(mb, (-.575, 0, .048), (1, 0, -.1), .040, 4)
    c52_lash(mb, (0, 0, -.035), (1, 0, -.35), .027, 5, '#D8BC88')
    return mb


# ---------- stufa a trucioli
def p_c60_shaving_stove(R, pipe):
    """La stufa di terra cruda che brucia solo trucioli: bocca davanti, sportellino di carico sopra, e la colla d'ossa che scalda a bagnomaria, mai sulla fiamma. Nella nicchia di lato asciugano due pezzi piccoli."""
    mb = MB()
    for x, y, a, b, i in ((-.32, -.36, .50, .78, 0), (.18, -.22, .50, .50, 1), (.20, -.76, .46, .52, 2), (-.30, -.96, .50, .40, 3), (.55, -.45, .26, .80, 1)):
        soft(mb, (x, y, 0), (a, b, .070), tuple_hex(C50_STONE[i], .72), 9, .02, 26, 7, dark=.7)
    F0 = c60_field([c60_b((0, -.42, .40), (.44, .36, .37), .14), c60_b((0, -.42, .10), (.47, .39, .06), .05, .05), c60_b((0, -.42, .755), (.46, .38, .035), .03, .03),
                    c60_c((0, -.95, .30), (0, -.50, .30), .150, .150, -.03), c60_b((0, -.72, .20), (.150, .24, .06), .02, -.03), c60_c((.60, -.42, .42), (.28, -.42, .42), .105, .105, -.03)])
    F = lambda P: F0(P)+.006*np60.sin(9*P[:, 0]+4*P[:, 2])*np60.sin(8*P[:, 2]-5*P[:, 1])
    clay, soot, band = (np60.array(hx(q)) for q in ('#9C6A46', '#4A332A', '#46669C'))

    def col(P, N):
        r = np60.hypot(P[:, 0], P[:, 2]-.30)
        c = clay*(.86+.16*N[:, 2:3]+.06*np60.sin(13*P[:, 0:1]+7*P[:, 2:3]))
        b = ((np60.abs(P[:, 2]-.625) < .014) & (N[:, 2] < .6) | (np60.abs(r-.205) < .014) & (N[:, 1] < -.7))[:, None]
        c = np60.where(b, band*(.95+.1*N[:, 2:3]), c)
        s = np60.clip((.215-r)/.05, 0, 1)*(P[:, 1] < -.45)*np60.clip((P[:, 2]-.10)/.3+.5, 0, 1)*.75
        s = np60.maximum(s, np60.clip((P[:, 1]+.74)/.05, 0, 1)*(r < .19)*(P[:, 1] < -.30))
        return c*(1-s[:, None])+soot*s[:, None]
    c60_blob(mb, F, (-.52, -.86, .03), (.52, .0, .82), .040, col)
    with put(mb, 0, -.60, .165):
        embers(mb, R, .24, .30, 15, .050, .85)
    with put(mb, 0, -.58, .185):
        flame(mb, R, .19, .10, 3)
    for y, z in ((-.40, .345), (-.44, .345)):                                                        # pezzi che asciugano nella nicchia
        soft(mb, (.40, y+.02, z-.005), (.10, .034, .060), C60_CREAM, 3, .03, 12, 8, W_PAINT[1])
    zt = .790
    box(mb, R, (-.02, -.46, zt+.006), (.74, .52, .020), C60_IRON, 0, bev=.005)                       # piastra e cerchi
    turn(mb, [(.150, zt+.016, .8), (.152, .0+zt+.021, 1.1), (.110, zt+.021, 1), (.108, zt+.016, .7)], '#6A666A', (.16, -.50, 0), PLASTER, 30)
    x, y, z = -.18, -.50, zt+.016                                                                    # bagnomaria di rame col pentolino della colla
    turn(mb, [(0, 0, .6), (.120, 0, .7), (.140, .020, .95), (.142, .120, 1), (.150, .128, 1.1), (.140, .132, 1), (.132, .124, .7), (.128, .085, .5), (0, .085, .5)], '#B26A40', (x, y, z), PLASTER, 34)
    turn(mb, [(0, .050, .6), (.074, .052, .7), (.084, .150, 1), (.092, .162, 1.1), (.082, .164, 1), (.076, .150, .6), (.074, .125, .5)], '#5E5A5E', (x, y, z), PLASTER, 28)
    turn(mb, [(.077, .134, .9), (.030, .136, 1), (0, .137, 1)], '#C07A2C', (x, y, z), PLASTER, 26)
    for s in (-1, 1):
        tube(mb, [(x+s*.138, y-.03, z+.10), (x+s*.185, y-.03, z+.115), (x+s*.185, y+.03, z+.115), (x+s*.138, y+.03, z+.10)], .0075, col='#8E5434', n=7, reg=PLASTER)
    rod(mb, (x+.02, y, z+.12), (x+.115, y+.045, z+.31), .008, C60_HONEY, .010, 9, W_PAINT[1])         # pennello
    box(mb, R, (.16, -.50, zt+.028), (.16, .16, .014), '#5E5A5E', 0, bev=.005)
    rod(mb, (.16, -.50, zt+.034), (.16, -.50, zt+.070), .008, C60_IRON)
    soft(mb, (.16, -.50, zt+.062), (.034, .034, .030), C60_HONEY, 2, 0, 12, 8, W_PAINT[1])
    yp = -.17
    turn(mb, [(.090, zt-.01, .7), (.092, zt+.010, 1), (.074, zt+.026, .9), (.066, zt+.05, .9)], '#6A666A', (0, yp, 0), PLASTER, 24)
    turn(mb, [(.058, zt+.01, .8), (.058, lerp(zt, pipe, .5), 1), (.058, pipe, 1)], C52_PIPE, (0, yp, 0), PLASTER, 24)
    for i in range(1, 5):
        z = lerp(zt+.12, pipe-.10, i/4.4)
        turn(mb, [(.058, z-.024, .7), (.066, z-.018, 1), (.066, z+.018, 1.05), (.058, z+.024, .8)], '#58524F', (0, yp, 0), PLASTER, 24)
    return mb


def p_c60_shaving_bin(R, w=.62, d=.46, h=.46):
    """La cassa dei trucioli per la stufa, colma, con la paletta di legno."""
    mb = MB()
    for i in range(3):
        z = .05+(h-.05)*(i+.5)/3
        for s in (-1, 1):
            box(mb, R, (0, -d/2+s*(d/2-.012), z), (w, .024, (h-.05)/3-.008), tuple_hex('#B4864E', R.uniform(.86, 1.)), 0, bev=.006)
            box(mb, R, (s*(w/2-.012), -d/2, z), (.024, d-.05, (h-.05)/3-.008), tuple_hex('#A87A46', R.uniform(.86, 1.)), 1, bev=.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(mb, R, (sx*(w/2-.035), -d/2+sy*(d/2-.035), h/2), (.045, .045, h), C60_WOOD, 2, bev=.008)
    with put(mb, 0, -d/2, h-.10):
        sheet(mb, lambda u, v: Vector(((u-.5)*(w-.05), (v-.5)*(d-.05), .05+.13*math.sin(math.pi*u)*math.sin(math.pi*v)+.03*n3((u*5, v*5, 2), 1.))), 16, 12, PLASTER, lambda u, v: tuple(q*(.80+.4*n3((u*30, v*30, 5), 1.)) for q in hx('#C2945A')), None)
        c60_curls(mb, R, 0, 0, .125, .22, .14, 70)
        with put(mb, .10, -.02, .19, 200, 0, 20):
            rod(mb, (.05, 0, 0), (.27, 0, .01), .012, C60_HONEY, .014, 10, W_PAINT[1])
            with tint(mb, C60_HONEY):
                both_sheet(mb, lambda u, v: Vector((.06-.16*u, (v-.5)*.13, .030*(2*v-1)**2-.015)), 5, 6, .004)
    return mb


# ---------- sagome dei colmi
def c60_template(mb, s, w, col, x, z, fl=1, hole=True):
    """Sagoma di assicella sottile per un corno di colmo: s = scala, w = larghezza."""
    C_ = c60_curve([(a, b) for a, b in C60_HORN[2:]], 8)
    m = len(C_)-1
    wd = lambda t: w*(1-.72*t)
    f = lambda y: (lambda u, v: (lambda p, T: Vector((x+fl*s*(p.x+T.z*wd(u)*(.5-v)/s*1.), y, z+s*p.z+T.x*wd(u)*(v-.5))))(*C_[round(u*m)]))
    sheet(mb, f(-.020), m, 4, W_PAINT[1], lambda u, v: tuple(q*(.92+.10*math.sin(20*v+9*u)) for q in hx(col)), lambda u, v: (.1+.8*u, .2+.6*v), flip=fl < 0)
    for v, a in ((0, 1), (1, 0)):
        with tint(mb, tuple_hex(col, .72)):
            g0, g1 = f(-.020), f(-.004)
            for i in range(m):
                q = [g0(i/m, v), g0((i+1)/m, v), g1((i+1)/m, v), g1(i/m, v)]
                quad(mb, q if (a == 0) == (fl > 0) else q[::-1], PLASTER, 1.)
    p, T = C_[3]
    q = Vector((x+fl*s*p.x, -.022, z+s*p.z+.0))
    rod(mb, (q.x, 0, q.z), (q.x, -.05, q.z+.004), .010, C60_IRON)


def p_c60_templates(R, w=1.7):
    """Le sagome dei colmi del villaggio, una per casa: due correnti, tre corni di misura diversa, il righello a nodi."""
    mb = MB()
    for z in (1.18, 1.80):
        box(mb, R, (0, -.014, z), (w, .030, .085), C60_WOOD, 0, bev=.010)
    c60_template(mb, .62, .165, '#C9A05E', -.42, 1.72)
    c60_template(mb, .50, .135, '#B2603E', .28, 1.60)
    c60_template(mb, .44, .115, '#7E94B4', -.36, 1.12)
    c60_template(mb, .34, .090, '#D8B884', .42, 1.10)
    return mb


# ---------- cavallo da scorteccio
def p_c60_shaving_horse(R):
    """Il cavallo da scorteccio dell'apprendista: ci si siede a cavalcioni, il piede spinge la sbarra e la testa di legno morde il pezzo. Sopra, un paletto a meta' con la corteccia ancora da un lato."""
    mb = MB()
    seat = lambda u, v: Vector((lerp(-.78, .80, u), (v-.5)*(.24+.10*math.exp(-((u-.14)/.13)**2)), .485-.020*math.exp(-((u-.14)/.10)**2)))
    sheet(mb, seat, 26, 8, W_PAINT[1], lambda u, v: tuple(q*(.92+.12*math.sin(26*v+3*u)) for q in hx('#B08050')), lambda u, v: (.1+.8*u, .2+.6*v))
    sheet(mb, lambda u, v: seat(u, v)-Vector((0, 0, .072)), 26, 4, W_PAINT[1], .6, None, flip=True)
    for v, fl in ((0, True), (1, False)):
        with tint(mb, '#96683E'):
            sheet(mb, lambda u, q: seat(u, v)-Vector((0, 0, .072*q)), 26, 2, W_PAINT[1], lambda u, q: .95-.2*q, None, flip=fl)
    for u, fl in ((0, False), (1, True)):
        with tint(mb, '#C99C60'):
            sheet(mb, lambda v, q: seat(u, v)-Vector((0, 0, .072*q)), 8, 1, PLASTER, .9, None, flip=fl)
    for x, y in ((-.62, 1), (-.62, -1), (.66, 1), (.66, -1)):
        tube(mb, [(x, y*.06, .43), (x+(.07 if x > 0 else -.07), y*.18, .0)], .032, .026, C60_WOOD, 10, W_PAINT[1])
    seg(mb, R, (-.04, 0, .52), (.74, 0, .70), (.17, .036), '#A87848', .010)                          # piano inclinato
    box(mb, R, (.62, 0, .575), (.09, .14, .18), C60_WOOD, 2, bev=.010)
    for s in (-1, 1):                                                                                # braccio oscillante
        seg(mb, R, (.40, s*.155, .16), (.34, s*.155, .84), (.045, .034), C60_HONEY, .008)
    soft(mb, (.335, 0, .800), (.115, .39, .120), C60_RED, 4, .02, 18, 10, W_PAINT[1])
    rod(mb, (.405, -.26, .15), (.405, .26, .15), .022, C60_WOOD, reg=W_PAINT[1])
    rod(mb, (.372, -.185, .47), (.372, .185, .47), .013, C60_IRON)
    M = Matrix.Rotation(math.radians(-13), 4, 'Y')                                                    # il paletto: mezzo pelato
    P = lambda t: Vector((lerp(-.30, .78, t), 0, .0))
    f = lambda u, v: Vector((-.02, 0, .600)) + (M @ (P(v)+Vector((0, .038*math.cos(6.2832*u), .038*math.sin(6.2832*u)))))
    sheet(mb, f, 16, 22, W_PAINT[1], lambda u, v: tuple(q*(.85+.25*n3((u*9, v*14, 1), 1.)) for q in hx('#8A4A34' if v > .55+.04*math.sin(6.28*u*2) else '#DDB882')), lambda u, v: (tri_wave(v*2), .2+.5*abs(2*u-1)), flip=False)
    for e, a in ((0, False), (1, True)):
        V = [f(i/16, e) for i in range(16)]
        with tint(mb, '#C0925A'):
            quad(mb, V if a else V[::-1], PLASTER, 1., [(.4, .4)]*16)
    soft(mb, (-.52, 0, .470), (.34, .27, .055), '#5E7499', 3, .06, 20, 8)                             # cuscino di chi ci sta seduto a lungo
    c60_heap(mb, .10, -.05, .50, .40, .055, 5.)
    c60_curls(mb, R, .10, -.05, .03, .52, .44, 40)
    for _ in range(16):
        box(mb, R, (R.gauss(.25, .22), R.gauss(-.08, .20), .045), (R.uniform(.08, .16), .022, .006), '#8A4A34', 0, Matrix.Rotation(R.uniform(0, 3), 4, 'Z'), .001)
    return mb


# ---------- la casetta dell'offerta
def p_c60_offering_litter(R):
    """La casetta che si porta nel bosco a spalla: due stanghe, un tetto coi corni come quelli del villaggio, il letto di muschio. La figura di quest'anno non c'e' ancora; pane e sale sono gia' pronti accanto."""
    mb = MB()
    L, d, h = 1.55, .54, .50
    y0 = -.40
    for x in (-.52, .52):                                                                            # due caprette basse
        for s in (-1, 1):
            seg(mb, R, (x-.10, y0+s*.27, 0), (x, y0+s*.19, h-.05), (.055, .050), C60_DARK, .010)
            seg(mb, R, (x+.10, y0+s*.27, 0), (x, y0+s*.19, h-.05), (.055, .050), C60_DARK, .010)
        box(mb, R, (x, y0, h-.045), (.09, .56, .070), C60_WOOD, 1, bev=.012)
    for s in (-1, 1):
        c52_branch(mb, [(-L/2, y0+s*.19, h+.020), (0, y0+s*.19, h+.026), (L/2, y0+s*.19, h+.020)], .027, .025, '#C08A50', 12, 5)
        for e in (-1, 1):
            c52_lash(mb, (e*(L/2-.13), y0+s*.19, h+.021), (1, 0, 0), .031, 8, '#B2402E', .006)
    zf = h+.060
    box(mb, R, (0, y0, zf), (.84, .52, .036), C60_PALE, 0, bev=.010)
    for i in range(9):
        soft(mb, (lerp(-.37, .37, i/8), y0-.262, zf-.012), (.080, .022, .034), '#7189AE', 2.4, 0, 12, 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            turn(mb, [(.026, 0, .8), (.026, .03, 1), (.017, .045, .9), (.022, .12, 1), (.017, .27, 1), (.026, .29, 1), (.026, .33, 1)], C60_CREAM, (sx*.36, y0+sy*.20, zf+.018), W_PAINT[1], 16, sm=1)
    zr0 = zf+.34
    ridge = lambda u: zr0+.30+.065*abs(2*u-1)**2.4
    for s in (-1, 1):                                                                                # tetto a falde curve di scandole
        for k in range(6):
            v0, v1 = k/6, (k+1.25)/6
            q = lambda u, v: Vector(((u-.5)*(1.00-.12*v)*1.02, y0+s*(.37*(1-v)**1.05+.004), lerp(zr0-.03+.035*abs(2*u-1)**2.4, ridge(u), v**1.35)+.014*(1-(v*6-k))))
            n = 14
            for i in range(n):
                c = R.choice(('#A85A3C', '#B2684A', '#984C34', '#BC7450'))
                V = [q((i+.03)/n, v0), q((i+.97)/n, v0), q((i+.97)/n, min(1, v1)), q((i+.03)/n, min(1, v1))]
                with tint(mb, c):
                    quad(mb, V if s < 0 else V[::-1], W_PAINT[1], R.uniform(.86, 1.))
                    B = [p-Vector((0, 0, .012)) for p in V]
                    quad(mb, [B[0], B[1], V[1], V[0]][::(1 if s < 0 else -1)], W_PAINT[1], .7)
                    quad(mb, B[::-1] if s < 0 else B, W_PAINT[1], .55)
    P = [(lerp(-.50, .50, i/10), y0, ridge(i/10)+.012) for i in range(11)]
    tube(mb, P, .024, col=C60_CREAM, n=10, reg=W_PAINT[1], k=2)
    for s in (-1, 1):                                                                                # i piccoli corni
        tube(mb, [(s*.48, y0, ridge(1)+.010), (s*.60, y0, ridge(1)+.045), (s*.665, y0, ridge(1)+.13), (s*.62, y0, ridge(1)+.195), (s*.565, y0, ridge(1)+.165), (s*.590, y0, ridge(1)+.135)], .025, .008, C60_CREAM, 12, W_PAINT[1], 5)
    for i in range(46):                                                                              # letto di muschio col posto vuoto al centro
        a, q = R.uniform(0, 6.283), R.uniform(.42, 1.)**.6
        soft(mb, (.31*q*math.cos(a), y0+.18*q*math.sin(a), zf+.010), (R.uniform(.06, .10), R.uniform(.05, .08), R.uniform(.030, .060)), R.choice(('#6E8440', '#7E944A', '#5E7438', '#8EA254')), 2.2, .22, 7, 5)
    turn(mb, [(.10, 0, .9), (.095, .004, 1), (0, .004, 1)], '#8E6A44', (0, y0, zf+.018), PLASTER, 24)
    for x, c in ((-.30, '#A8432F'), (.30, '#D8B070'), (0, '#5E7499')):                                # nastri al bordo
        c50_ribbon(mb, x, y0-.385, zr0-.035, c, .15)
    return mb


def c60_salt(m, Q):
    """Sacchetto del sale, legato di rosso."""
    soft(m, (0, 0, 0), (.115, .100, .110), '#D8C49C', 2.6, .06, 18, 12)
    turn(m, [(.030, .096, .8), (.022, .112, .8), (.036, .140, 1), (.030, .142, .7), (.018, .120, .6)], '#D8C49C', reg=PLASTER, n=16)
    ring_rod(m, (0, 0, .112), .024, .005, '#A8402C', 14, 'z', PLASTER)
    tube(m, [(.02, -.012, .112), (.040, -.045, .085), (.045, -.056, .045)], .0035, col='#A8402C', n=5, reg=PLASTER)


# ---------- cere e oli
def p_c60_finish_table(R, w=1.22, d=.56, h=.80):
    """Il tavolo delle cere e degli oli, vicino alla luce e lontano dalla stufa: olio di lino, cera d'api, pennelli. Gli stracci unti stanno in un secchio col coperchio, perche' da soli prendono fuoco."""
    mb = p_table(R, w, d, h, '#8E6240', low=False)
    for i, (x, hh, c) in enumerate(((-.48, .25, '#B8742A'), (-.35, .20, '#C98A34'), (-.24, .23, '#8E5A24'))):
        turn(mb, [(0, 0, .6), (.044, 0, .7), (.050, .012, .95), (.050, hh*.56, 1), (.030, hh*.72, 1.05), (.016, hh*.80, 1), (.018, hh, 1.1), (0, hh, .8)], c, (x, .13, h), PLASTER, 20, sm=1)
        turn(mb, [(.015, hh, .8), (.017, hh+.026, 1), (0, hh+.027, 1)], '#C9A878', (x, .13, h), PLASTER, 12)
    for i in range(3):                                                                               # pani di cera
        with put(mb, .20+.13*i, .14, h, R.uniform(-15, 15)):
            soft(mb, (0, 0, 0), (.115, .085, .045), '#CF9C3E', 5, .02, 16, 8)
    with put(mb, .33, .14, h+.044, 24):
        soft(mb, (0, 0, 0), (.110, .080, .042), '#DDAE50', 5, .02, 16, 8)
    turn(mb, [(0, 0, .6), (.066, 0, .7), (.088, .032, 1), (.092, .040, 1.1), (.084, .038, .8), (.060, .014, .7), (0, .012, .75)], '#7E4A34', (.42, -.08, h), PLASTER, 26)
    turn(mb, [(.074, .026, .95), (0, .027, 1)], '#C98E36', (.42, -.08, h), PLASTER, 24)
    prop(mb, 'spoon', 'c60_pennello', lambda o, Q: (rod(o, (-.09, 0, .012), (.05, 0, .012), .008, C60_HONEY, .010, 9, W_PAINT[1]), rod(o, (.048, 0, .012), (.070, 0, .012), .012, BRASS, .013, 10), soft(o, (.092, 0, .001), (.062, .028, .022), '#6E4A30', 3, .08, 12, 8)), .27, -.10, h+.002, 40)
    prop(mb, 'rag', 'c60_straccio', lambda o, Q: [soft(o, (.04*math.cos(q), .035*math.sin(q), 0), (.11, .085, .035+.01*(q > 3)), '#BFA06C', 2.4, .16, 14, 8) for q in (0, 2.1, 4.2)], -.36, -.12, h, 20)
    with put(mb, -.02, -.02, h, -14):                                                                # la lince, meta' cerata
        c60_lynx_head(mb)
    x, y = -.32, .02                                                                                 # secchio col coperchio
    turn(mb, [(0, .004, .6), (.125, 0, .7), (.130, .010, .9), (.142, .26, 1), (.148, .268, 1.1), (.140, .275, 1)], '#7C8084', (x, y, 0), PLASTER, 30)
    turn(mb, [(.152, .262, .8), (.154, .280, 1), (.120, .300, 1), (0, .310, 1)], '#8A8E92', (x, y, 0), PLASTER, 30)
    tube(mb, [(x-.04, y, .305), (x-.03, y, .335), (x+.03, y, .335), (x+.04, y, .305)], .007, col=C60_IRON, n=7, reg=PLASTER)
    jar(mb, .18, .06, 0, '#8A5A3A', .34, .13, .6)
    jar(mb, .43, .02, 0, '#5E7499', .26, .11, .6)
    return mb


def c60_lynx_head(mb):
    """Una testa di lince per un architrave: sopra uno zoccolo da banco, cerata per meta'."""
    F = c60_field([c60_e((0, .01, .115), (.082, .074, .078)), c60_e((0, -.066, .092), (.038, .032, .029), .02), c60_c((-.050, .010, .165), (-.082, .016, .235), .026, .006, .016), c60_c((.050, .010, .165), (.082, .016, .235), .026, .006, .016),
                   c60_c((-.058, -.010, .080), (-.105, -.020, .040), .034, .010, .02), c60_c((.058, -.010, .080), (.105, -.020, .040), .034, .010, .02), c60_c((0, -.040, .16), (0, -.080, .112), .010, .013, .02), c60_e((0, .02, .040), (.070, .060, .030), .03)])
    col = c60_zone(c60_grain('#D6AC70', '#B4844E', 44, 9.), ('#A8662E', lambda P: (P[:, 0]+.008*np60.sin(60*P[:, 2]))/.012+.5))
    box(mb, random.Random(5), (0, .01, .010), (.20, .16, .020), C60_WOOD, 0, bev=.005)
    c60_blob(mb, F, (-.13, -.11, .012), (.13, .10, .25), .0098, col)
    c60_eyes(mb, ((-.034, -.0560, .136), (.034, -.0560, .136)), .0075, '#5E3A20')
    soft(mb, (0, -.0960, .095), (.024, .014, .016), C60_EYE, 2, 0, 10, 7)


# ---------- legna, grembiuli, porta chiusa
def p_c60_bar(R, w=1.30):
    """La stanga alla porta di sinistra: due staffe di ferro e un travetto lisciato dalle mani."""
    mb = MB()
    for s in (-1, 1):
        for y in (-.02, -.125):
            box(mb, R, (s*.44, y, 0), (.050, .012, .17), C60_IRON, 2, bev=.003)
        box(mb, R, (s*.44, -.072, -.080), (.050, .115, .014), C60_IRON, 1, bev=.003)
    c52_branch(mb, [(-w/2, -.072, -.012), (0, -.070, .0), (w/2, -.072, -.010)], .056, .052, C60_HONEY, 14, 6)
    return mb


def p_c60_billets(R, w=1.24):
    """Gli spicchi di tiglio e cedro sbozzati, impilati a castello perche' l'aria passi: occupano la porta che nessuno apre piu'. Le teste sono sigillate di cera, rossa per il cedro e azzurra per il tiglio."""
    mb = MB()
    d = .50
    for y in (-.10, -d):
        box(mb, R, (0, y-.0, .045), (w, .10, .09), C60_DARK, 0, bev=.016)
    z = .09
    for k in range(4):
        th = .135
        if k % 2 == 0:
            m = 5-(k == 2)
            for i in range(m):
                x = lerp(-w/2+.13, w/2-.13, i/(m-1))+R.uniform(-.015, .015)
                red = (i+k) % 3 == 0
                with put(mb, x, -d/2-.05, z, R.uniform(-3, 3)):
                    V = [(-.105, 0), (.105, 0), (.085, th*.72), (.02, th), (-.07, th*.80)]
                    f0, f1 = [(a, -.31, b) for a, b in V], [(a, .31, b) for a, b in V]
                    with tint(mb, C60_RED if red else C60_PALE):
                        for q in range(5):
                            j = (q+1) % 5
                            quad(mb, [f1[q], f1[j], f0[j], f0[q]], W_PAINT[1], (.6, .85, 1., .96, .82)[q], [(.1, .1), (.1, .5), (.8, .5), (.8, .1)])
                    with tint(mb, '#A8402C' if red else '#4E7CC4'):
                        quad(mb, f0, PLASTER, 1., [(.4, .4)]*5)
                        quad(mb, f1[::-1], PLASTER, .8, [(.4, .4)]*5)
        else:
            for y in (-.12, -.30, -.48):
                box(mb, R, (R.uniform(-.02, .02), y, z+th*.42), (w-.12, .115, th*.80), R.choice((C60_PALE, C60_HONEY, C60_CREAM)), 0, bev=.022)
                for s in (-1, 1):
                    box(mb, R, (s*(w/2-.075), y, z+th*.42), (.040, .118, th*.82), '#7189AE', 0, bev=.020)
            th = .115
        z += th
    return mb


def c60_apron(mb, x, z, s, col, pocket, strap):
    """Grembiule di cuoio o di tela appeso per il laccio del collo."""
    wd = lambda v: lerp(.115, .315, min(1, max(0, (v-.22)/.16)))*s
    f = lambda u, v: Vector((x+(u-.5)*2*wd(v)*(1-.12*math.sin(math.pi*v)), -.060-.030*s*math.sin(u*9.5+2*v)*min(1, .3+v)-.03*v, z-.14*s-.86*s*v+.012*math.sin(u*9)))
    for fl in (False, True):
        sheet(mb, lambda u, v: f(u, v)+Vector((0, .004*(1 if fl else -1), 0)), 20, 14, PLASTER, lambda u, v: tuple(q*(.80+.18*math.sin(u*9.5+2*v+1.2)+.05*n3((u*7, v*9, 3), 1.)) for q in hx(strap if min(u, 1-u) < .035 or v > .972 else col)), lambda u, v: (.2+.5*u, .2+.5*v), flip=not fl)
    tube(mb, [(x-.10*s, -.075, z-.145*s), (x-.045*s, -.080, z-.03*s), (x, -.095, z+.012), (x+.045*s, -.080, z-.03*s), (x+.10*s, -.075, z-.145*s)], .0065, col=strap, n=6, reg=PLASTER)
    g = lambda u, v: f(.26+.48*u, .50+.24*v)+Vector((0, -.014-.010*math.sin(math.pi*u), 0))
    sheet(mb, g, 12, 6, PLASTER, lambda u, v: tuple(q*(.90 if min(u, 1-u, 1-v) > .08 else .68) for q in hx(pocket)), lambda u, v: (.2+.3*u, .2+.3*v), flip=True)


def p_c60_aprons(R, w=1.5):
    """Due grembiuli, uno grande e uno piccolo appeso piu' in basso: nella bottega si lavora in due. In mezzo la scopa di saggina."""
    mb = MB()
    box(mb, R, (0, -.022, 1.72), (w, .044, .115), C60_WOOD, 0, bev=.014)
    box(mb, R, (.38, -.022, 1.36), (.46, .040, .095), C60_WOOD, 0, bev=.012)
    for x, z in ((-.44, 1.72), (-.06, 1.72), (.38, 1.36), (.62, 1.72)):
        rod(mb, (x, -.03, z), (x, -.115, z+.030), .013, C60_HONEY, .015, 10, W_PAINT[1])
    c60_apron(mb, -.44, 1.745, 1.05, '#8E5A38', '#7A4A2E', '#5E3A26')
    c60_apron(mb, .38, 1.385, .74, '#7189AE', '#D8B070', '#C9923E')
    x = -.02                                                                                         # scopa
    rod(mb, (x, -.10, .34), (x-.03, -.085, 1.66), .014, C60_HONEY, .012, 10, W_PAINT[1])
    for i in range(54):
        a, q = 2.4*i, (i/54)**.5
        rod(mb, (x+.024*q*math.cos(a), -.10+.016*q*math.sin(a), .40), (x+.13*q*math.cos(a), -.10+.050*q*math.sin(a), .015+.02*R.random()), .0040, R.choice(('#C9A050', '#B88E42', '#D6B062')), .0026, 4, PLASTER)
    for z in (.37, .34):
        ring_rod(mb, (x, -.10, z), .034, .006, '#A8402C', 14, 'z', PLASTER)
    return mb


def p_c60_turned_shelf(R, w=1.5):
    """La mensola del tornio: ciotole impilate, candelieri, tre trottole per i bambini del campo e le colonnine piccole per le casette dell'offerta."""
    mb = MB()
    box(mb, R, (0, -.13, 0), (w, .26, .040), C60_WOOD, 0, bev=.012)
    box(mb, R, (0, -.02, -.10), (w-.08, .035, .10), C60_DARK, 0, bev=.010)
    for s in (-1, 1):
        curve_seg(mb, R, (s*(w/2-.16), -.02, -.30), (s*(w/2-.16), -.05, -.10), (s*(w/2-.16), -.21, -.02), (.05, .05), C60_DARK)
    for i, c in enumerate((C60_HONEY, C60_PALE, C60_RED)):                                           # ciotole una dentro l'altra
        q = 1-.13*i
        turn(mb, [(0, 0, .6), (.050*q, 0, .7), (.056*q, .010, .9), (.105*q, .060, 1), (.118*q, .092, 1.05), (.110*q, .094, 1), (.090*q, .055, .7), (0, .020, .6)], c, (-.55, -.14, .020+.040*i), W_PAINT[1], 20, sm=1)
    turn(mb, [(0, 0, .6), (.048, 0, .7), (.052, .012, .9), (.100, .058, 1), (.106, .078, 1.05), (.098, .078, 1), (.080, .045, .7), (0, .018, .6)], C60_CREAM, (-.29, -.13, .020), W_PAINT[1], 20, sm=1)
    for i, hh in enumerate((.20, .15)):
        turn(mb, [(0, 0, .6), (.050, 0, .7), (.052, .014, 1), (.020, .030, .9), (.026, hh*.4, 1), (.016, hh*.62, .9), (.034, hh*.86, 1), (.036, hh, 1), (.020, hh, .8), (.018, hh-.02, .5), (0, hh-.02, .5)], (C60_RED, C60_HONEY)[i], (-.08+.13*i, -.14, .020), W_PAINT[1], 14, sm=1)
    for i, c in enumerate(('#A8402C', '#6E94D0', '#C9923E')):                                        # trottole, coricate sul fianco
        with put(mb, .22+.12*i, -.15+.03*(i % 2), .058, 40*i, 0, 62):
            turn(mb, [(0, -.045, .8), (.010, -.036, .9), (.038, .0, 1), (.040, .010, 1.05), (.020, .022, .9), (.007, .030, .9), (.007, .062, 1), (0, .064, 1)], C60_PALE, n=13, sm=1, reg=W_PAINT[1])
            turn(mb, [(.0395, -.002, .9), (.0425, .004, 1), (.0410, .010, .9)], c, n=13, reg=PLASTER)
    for i in range(4):
        turn(mb, [(0, 0, .8), (.022, 0, .8), (.022, .025, 1), (.013, .040, .9), (.019, .10, 1), (.013, .20, 1), (.022, .22, 1), (.022, .25, 1), (0, .25, 1)], (C60_CREAM, C60_PALE)[i % 2], (.56+.055*(i % 2)+.05*(i//2), -.09-.075*(i//2), .020), W_PAINT[1], 9, sm=1)
    return mb


def p_c60_seasoning(R, L=3.3, w=1.15):
    """Le tavole che stagionano sulle catene del tetto: tre strati con i listelli in mezzo, teste cerate, un corno gia' sbozzato in cima."""
    mb = MB()
    z = 0.
    for k in range(2):
        for x in (-L*.33, 0, L*.33):
            box(mb, R, (x, 0, z+.014), (.05, w-.04, .028), C60_DARK, 1, bev=.005)
        z += .028
        for i in range(4):
            y, q = lerp(-w/2+.14, w/2-.14, i/3), R.uniform(-.10, .10)
            c, e = R.choice(((C60_PALE, '#7189AE'), (C60_RED, '#A8402C'), (C60_CREAM, '#7189AE'), (C60_HONEY, '#C9923E')))
            box(mb, R, (q, y, z+.026), (L-.24, .255, .050), c, 0, bev=.007)
            for s in (-1, 1):
                box(mb, R, (q+s*(L/2-.135), y, z+.026), (.045, .258, .053), e, 0, bev=.007)
        z += .055
    return mb


def cd_carvers(R):
    """La bottega degli intagliatori: un maestro e un'apprendista fanno i corni dei tetti e le figure da lasciare al bosco. Accanto all'orso del maestro ce n'e' uno piccolo e storto, messo sul panno con la stessa cura."""
    rm = Room('cd_carvers')
    X, Y, h, zr = 4.50, 3.10, 2.60, 4.25
    F = port_room(rm, R, X, Y, h, [('WallFront', X-1.35, '#3C96AA', C50_WOOD, 'outside'), ('WallFront', X+2.50, '#3C96AA', C50_WOOD, 'chiusa')],
                  [('WallFront', 1.45, 1.06, 1.05, 1.05, C50_WOOD), ('WallFront', 4.60, 1.10, 1.15, 1.05, C50_WOOD), ('WallFront', 8.38, 1.15, .50, .85, C50_WOOD)],
                  {'*': ('assi', C60_BLUE), 'WallRight': ('tronchi', C50_LOGS), 'WallLeft': ('tronchi', C50_LOGS)}, pane=wood_pane, paint={'tronchi': log_wall},
                  wood=C50_WOOD, dado=0, floor='x', fcol=C60_FLOOR, top='x', zr=zr, ext='#7E7C86', planks=('#96693F', '#A2754A', '#8A5E38'), n=3)
    rm.exits[:] = [e for e in rm.exits if e['to'] != 'chiusa']                                       # la porta di sinistra e' sbarrata: il gioco usa l'altra
    on_wall(rm, F, 'WallFront', p_c60_bar(R), X+2.50, 1.12, .07, False)
    on_wall(rm, F, 'WallFront', p_c60_billets(R), X+2.50, out=.14)
    # il centro: il corno
    rm.put(p_c60_ridge_horn(R), -.45, .38, 0, solid=False)
    rm.box((-1.92, .02, 0), (.72, .74, 1.3))
    # parete di fondo
    on_wall(rm, F, 'WallBack', p_c60_gouge_wall(R), 1.62, out=.07)
    on_wall(rm, F, 'WallBack', p_c60_spirits(R), X, out=.05, solid=False)
    on_wall(rm, F, 'WallBack', p_c60_offering_litter(R), X+2.75, out=.10)
    sx, sy = 1.66, Y-.44                                                                             # pane e sale dell'offerta, sullo sgabello accanto alla casetta
    rm.put(p_stool(R, .22, .50, C60_WOOD), sx, sy, 0)
    m = MB()
    prop(m, 'loaf', 'c60_pane', lambda o, Q: loaf(o, Q, 0, 0, 0, .22, 0, True), sx-.075, sy+.03, .505, 20)
    prop(m, 'keepsake', 'c60_sale', c60_salt, sx+.115, sy-.06, .505, 20)
    rm.put(m, 0, 0, solid=False)
    rm.box((-X+4.5-.45, Y-.42, .8), (-X+4.5+.45, Y, 2.0))
    # parete destra: grembiuli e tornio
    on_wall(rm, F, 'WallRight', p_c60_aprons(R), 1.72, out=.08, solid=False)
    ly = -1.02
    on_wall(rm, F, 'WallRight', p_c60_pole_lathe(R, top=h+.17), Y-ly, out=.02)
    on_wall(rm, F, 'WallRight', p_c60_turned_shelf(R), Y-ly+.05, 1.62, .06, False)
    rm.put(p_c60_pole(R), X-.02-.53, ly-.085, 0, h+.185, 'Ceiling', False)
    # parete sinistra: stufa, sagome
    sy = 1.12
    on_wall(rm, F, 'WallLeft', p_c60_shaving_stove(R, h+(zr-h)*(1-sy/Y)+.25), Y+sy, out=.05, solid=False)
    rm.box((-X, sy-.52, 0), (-X+.92, sy+.52, 1.2))
    on_wall(rm, F, 'WallLeft', p_c60_shaving_bin(R), Y+.18, out=.09)
    on_wall(rm, F, 'WallLeft', p_c60_templates(R, 1.6), 1.06, 0, .09, False)
    rm.put(p_c60_shaving_horse(R), -3.45, -1.10, 62)
    # fronte
    on_wall(rm, F, 'WallFront', p_c60_wedge_bench(R), X+.42, out=.08)
    rm.put(p_stool(R, .18, .52, C60_HONEY), -.74, -1.80, 20)
    m = p_c60_finish_table(R)
    on_wall(rm, F, 'WallFront', m, 1.40, out=.40)
    # tetto
    rm.put(p_c60_seasoning(R), 2.62, 1.80, 0, h+.155, 'Ceiling', False)
    for x, y, d, k in ((-.45, -.70, .16, 1.0), (2.35, .55, .10, .9), (-2.75, 1.45, .06, .9), (-2.55, -1.25, .10, .8)):
        c57_lantern(rm, R, x, y, h-.02, d, k)
    rm.light('omni', (0, Y-1.0, 1.80), '#FFBE6E', .8, 3.4)                                          # i lumini dell'alcova
    rm.light('omni', (-X+1.75, sy, .62), '#FF8A3A', 1.15, 5.0, True)
    rm.light('omni', (X-.90, ly+.1, 1.85), '#FFB45E', .7, 3.2)
    m = MB()
    c60_heap(m, 2.62, -.62, .26, .18, .035, 9.)
    c60_curls(m, R, 2.62, -.62, .02, .30, .22, 16)
    rm.put(m, 0, 0, solid=False)
    rm.info['spawn'] = [1.35, .05, Y-.66]
    rm.ampia = True
    return rm


ROOMS.update(cd_carvers=cd_carvers)
THEME_OF.update(cd_carvers='d42_wood')
FEW.update(cd_carvers=12)
