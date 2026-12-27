# ---------- Scrivenhold, finestre e retri dei palazzi a schiera (tavola 07): prima di avenue.py, che li usa in palazzo, bovindo e testata
# Ogni finestra decide da sola che cosa si vede dietro i vetri (own: stesso posto nel pezzo, stessa stanza). TOWN_SALT cambia le stanze di una variante senza toccare le altre.
TOWN_SALT, TOWN_WOOD, TOWN_TRIM = [0], ['#6B4E38'], [None]                                      # TOWN_TRIM: colore della cornice; None = pietra dei palazzi
TOWN_CLOTH = ('#8E3B34', '#3F5A6B', '#A98A52', '#6A5470', '#4E6650')
TOWN_BOOKS = ('#8A3A30', '#5C4630', '#A07A42', '#3C4E70', '#B08E58', '#4C6C50', '#D8C79E')
TOWN_WARM = [.7]                                                                                 # tinta del lume della stanza che si sta costruendo: 0 = brace, 1 = candela
TOWN_DEEP = [.82]                                                                                 # dove sta la parete di fondo: meno nei bovindi, che hanno il muro alle spalle
def town_uv(b):
    """Punto della cella delle stanze nella mappa di luce (light.py): b da 0 a 1 va dal buio alla luce piena, cosi' una parete sfuma dal lume all'ombra."""
    b = min(1., max(0., b)); return ((1500+8+56*TOWN_WARM[0])/4096, 1-(1572-5-62*b)/4096)
def town_glow(mb, pts, g, smooth=False):
    """Faccia illuminata dalla lampada di casa: g per vertice, 0 = buio, 1 = fiamma."""
    o = getattr(mb, 't', None); mb.t = None
    mb.add(pts, [tuple(range(len(pts)))], [town_uv(k) for k in g], [tuple(lerp(p, q, min(1, max(0, k))) for p, q in zip((.20, .10, .06), (1.15, .72, .30))) for k in g], smooth=smooth); mb.t = o
def town_warm(mb, f0, b, sides=(1., 1.3, 1.2, .4, .4, 0.)):
    """La lampada batte sulle cose della stanza: le facce da f0 in poi prendono un po' di luce della cella, di piu' davanti e in testa che di fianco."""
    for i in range(f0, len(mb.f)): mb.uv[i] = [town_uv(b*sides[(i-f0) % len(sides)])]*len(mb.f[i])
def town_room(mb, W, w, h, lamp, what):
    """Stanza dietro la finestra, profonda 70 cm: pareti, soffitto e pavimento presi dalla luce, e una cosa che dice chi ci sta: scaffale, scrittoio o pianta."""
    X, y0, y1, m = w/2+.15, .12, TOWN_DEEP[0], L3(6, 4, 2); gx, gz = W.uniform(-.5, .5)*w, h*W.uniform(.42, .72)
    g = lambda x, z, y: lamp*(.12+.88*math.exp(-(((x-gx)/.50)**2+((z-gz)/.80)**2)*.9))*(1-.45*(y1-y)/(y1-y0)); f = lambda *P: town_glow(mb, list(P), [g(*(p[0], p[2], p[1])) for p in P])
    for i in range(m):
        for j in range(m):
            a, b = lerp(-X, X, i/m), lerp(-X, X, (i+1)/m); c, d = lerp(-.02, h+.02, j/m), lerp(-.02, h+.02, (j+1)/m); f((a, y1, c), (b, y1, c), (b, y1, d), (a, y1, d))
    for j in range(2):
        c, d = lerp(-.02, h+.02, j/2), lerp(-.02, h+.02, (j+1)/2); f((-X, y0, c), (-X, y1, c), (-X, y1, d), (-X, y0, d)); f((X, y1, c), (X, y0, c), (X, y0, d), (X, y1, d))
    f((-X, y0, -.02), (X, y0, -.02), (X, y1, -.02), (-X, y1, -.02)); f((-X, y1, h+.02), (X, y1, h+.02), (X, y0, h+.02), (-X, y0, h+.02))
    if C.lod == 2: return
    if what == 'books':                                                                          # scaffale contro la parete di fondo: ripiani, fianchi, volumi con dorso, taglio e testa
        n = max(2, round(h/.40)); s_ = W.choice((-1, 1)); a, b = sorted((s_*X, -s_*X*W.uniform(.15, .75)))
        f0 = len(mb.f)
        with tint(mb, '#5A3B26'):
            for i in range(n): cut_box(mb, a, b, .56, y1, i*h/n+.03, .035, 1., .005)
            for x in (a, b): cut_box(mb, x-.02, x+.02, .55, y1, h, h, 1., .005)
        town_warm(mb, f0, lamp*.30)
        for i in range(n):
            x, z = a+.03, i*h/n+.03
            while x < b-.06:
                t = W.uniform(.035, .075); q = min(h/n-.07, W.uniform(.19, .31))
                if W.random() < .13: x += W.uniform(.06, .16); continue
                if x+t > b-.03: break
                f0 = len(mb.f)
                with tint(mb, W.choice(TOWN_BOOKS)): cut_box(mb, x, x+t-.004, .575+W.uniform(0, .03), y1-.02, z+q, q, W.uniform(1.0, 1.35), .008)
                town_warm(mb, f0, lamp*W.uniform(.22, .40))
                x += t
    elif what == 'desk':                                                                         # scrittoio sotto la finestra: piano, carte, candeliere acceso
        with tint(mb, '#5A3B26'): cut_box(mb, -X+.02, X-.02, .20, .74, .10, .05, 1., .006)
        with tint(mb, '#E4D6B4'): [cut_box(mb, x, x+.16, .26, .46, .10+k, k, 1.1, .004) for x, k in ((-w*.36, W.uniform(.03, .16)), (w*.12, W.uniform(.02, .07)))]
        cx = gx*.6; o = getattr(mb, 't', None)
        with tint(mb, '#C9A050'): lathe(mb, [(.05, 0, .8), (.05, .02, 1.1), (.014, .03, 1), (.014, .13, 1.1), (.03, .14, 1.1), (0, .15, 1)], PLASTER, (cx, .5, .10), n=6)
        with tint(mb, '#F2E8CC'): cut_box(mb, cx-.013, cx+.013, .487, .513, .36, .12, 1.2, .003)
        for r_ in (0, 1): d = .026; P = [(cx-d*(1-r_), .5-d*r_, .39), (cx+d*(1-r_), .5+d*r_, .39), (cx, .5, .47)]; town_glow(mb, P, (.9, .9, 1.)); town_glow(mb, P[::-1], (1., .9, .9))
    elif what == 'picture':                                                                      # quadro alla parete e, sotto, la spalliera di una sedia
        px, pz, a, b = -gx*.7, h*.62, W.uniform(.13, .20), W.uniform(.15, .24); f0 = len(mb.f)
        with tint(mb, '#8E6A34'): cut_box(mb, px-a, px+a, y1-.05, y1, pz+b, 2*b, 1., .02)
        with tint(mb, W.choice(TOWN_CLOTH)): cut_box(mb, px-a+.035, px+a-.035, y1-.055, y1-.03, pz+b-.035, 2*b-.07, 1.1, .004)
        sx = W.choice((-1, 1))*w*.2
        with tint(mb, '#5A3B26'): [cut_box(mb, sx+q-.018, sx+q+.018, .50, .54, min(h*.45, .62), min(h*.45, .62), 1., .006) for q in (-.17, .17)]; [cut_box(mb, sx-.17, sx+.17, .505, .53, z, .06, 1.1, .006) for z in (min(h*.45, .62)-.03, min(h*.45, .62)-.17)]
        town_warm(mb, f0, lamp*.30)
    elif what == 'plant':
        x = W.choice((-1, 1))*w*.22
        with tint(mb, '#A4623E'): lathe(mb, [(.055, 0, .8), (.085, .13, 1), (.095, .15, 1.1), (.08, .15, .5), (0, .14, .5)], PLASTER, (x, .24, 0), n=8)
        with tint(mb, '#5E7A44'):
            for k in range(12): a = k*2.4; r_ = W.uniform(.08, .17); p = Vector((x, .24, .14)); q = p+Vector((math.cos(a)*r_, math.sin(a)*r_*.5, W.uniform(.10, .30))); s_ = Vector((-math.sin(a), .3, .1))*.035; m_ = p.lerp(q, .6)+Vector((0, 0, .03)); mb.add([p, m_+s_, q, m_-s_], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [.7, 1.1, 1.2, .9], smooth=False)
def town_drape(mb, W, x0, x1, h, y, lamp, tie, col):
    """Tenda a pieghe da x0 (parete) a x1. tie = quanto si raccoglie a mezza altezza; con la luce dietro la stoffa si accende."""
    m, n = L3(max(6, 2*round(abs(x1-x0)/.075)), 4, 2), L3(5, 3, 1); P = []
    for i in range(m+1):
        for j in range(n+1): v = j/n; q = 1-tie*math.sin(math.pi*min(1, (1-v)*1.35))*.8; P.append((x0+(x1-x0)*i/m*q, y+.022*(1 if i % 2 else -1), h*(v*.985+.008)))
    F = [(i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1) for i in range(m) for j in range(n)]; F = F if x1 > x0 else [f[::-1] for f in F]; o = getattr(mb, 't', None); c = hx(col); mb.t = None
    if lamp > 0:                                                                                 # una piega si' e una no lascia passare la luce
        for k, f in enumerate(F):
            e = .55+.5*lamp; b = [lamp*(.72 if (q//(n+1)) % 2 else .30)*math.exp(-((P[q][2]/h-.55)/.55)**2) for q in f]; mb.add([P[q] for q in f], [(0, 1, 2, 3)], [town_uv(k) for k in b], [tuple(q*e*(.7+k) for q in c) for k in b], smooth=False)
    else: mb.add(P, F, [uv(PLASTER, .1+.05*i, .2+.1*j) for i in range(m+1) for j in range(n+1)], [tuple(q*(.62 if i % 2 else .34) for q in c) for i in range(m+1) for j in range(n+1)], smooth=False)
    mb.t = o
def town_ring(mb, P, d, y0, y1, k=1.):
    """Telaio lungo un contorno convesso antiorario P: larghezza d verso l'interno, faccia a y0, fianco interno fino a y1."""
    n = len(P); mx, mz = sum(p[0] for p in P)/n, sum(p[1] for p in P)/n; I = []
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; u, v = Vector((b[0]-a[0], b[1]-a[1])), Vector((c[0]-b[0], c[1]-b[1]))
        if u.length < 1e-5: u = v
        u.normalize(); v = v.normalized() if v.length > 1e-5 else u; q = Vector((-u.y-v.y, u.x+v.x)); I.append((b[0]+q.x*d/(1+u.dot(v)), b[1]+q.y*d/(1+u.dot(v))))
    for i in range(n):
        j = (i+1) % n; up = (P[j][0]-P[i][0])/max(.01, math.dist(P[i], P[j])); mb.add([(P[i][0], y0, P[i][1]), (P[j][0], y0, P[j][1]), (I[j][0], y0, I[j][1]), (I[i][0], y0, I[i][1])], [(0, 1, 2, 3)], [uv(PLASTER, .2+.1*q, .3+.07*i) for q in range(4)], [k*.92, k*.92, k*1.12, k*1.12], smooth=False)
        mb.add([(I[i][0], y0, I[i][1]), (I[j][0], y0, I[j][1]), (I[j][0], y1, I[j][1]), (I[i][0], y1, I[i][1])], [(0, 1, 2, 3)], [uv(PLASTER, .2+.1*q, .5) for q in range(4)], [k*(.85+.3*up)]*4, smooth=False)
    return I
def town_leaf(mb, W, a, b, z0, z1, col, slats=True):
    """Anta di persiana fra a e b, faccia a y = 0: montanti, tre traverse, stecche inclinate che scolano l'acqua verso fuori."""
    a, b = min(a, b), max(a, b); s_, t = .062, .035; zm = lerp(z0, z1, .46)
    with tint(mb, col):
        for x in (a, b-s_): cut_box(mb, x, x+s_, 0, t, z1, z1-z0, W.uniform(.95, 1.05), .006)
        for z in ((z0+.085, zm+.035, z1) if C.lod < 2 else ()): cut_box(mb, a+s_, b-s_, .004, t, z, .085 if z != zm+.035 else .07, 1., .006)
        for lo, hi in ((z0+.085, zm-.035), (zm+.035, z1-.085)):
            quad(mb, [(a+s_, t-.004, lo), (b-s_, t-.004, lo), (b-s_, t-.004, hi), (a+s_, t-.004, hi)], PLASTER, .34); n = L3(max(3, round((hi-lo)/(.082 if slats else .19))), 4, 1)
            for i in range(n):
                p, q = lerp(lo, hi, i/n), lerp(lo, hi, (i+1)/n); e = W.uniform(.92, 1.06)*(.80 if W.random() < .05 else 1)
                mb.add([(a+s_, .004, p+.006), (b-s_, .004, p+.006), (b-s_, .026, q+.004), (a+s_, .026, q+.004)], [(0, 1, 2, 3)], [uv(PLASTER, u, .13*i+v) for u, v in ((.1, 0), (.7, 0), (.7, .1), (.1, .1))], [1.12*e, 1.12*e, .78*e, .78*e], smooth=False)
def town_head(mb, w, z, style, d=.12):
    """Cappello della finestra sopra l'architrave (z = suo filo alto): mensole e cornice, timpano, timpano curvo, o solo la chiave."""
    a = w/2+.30
    if style in ('tri', 'seg', 'hood'):
        cut_box(mb, -a, a, -.24, 0, z+.075, .075); cut_box(mb, -a+.05, a-.05, -.18, 0, z, .05, .9, .01)
        for sg in ((-1, 1) if C.lod < 2 else ()): cut_box(mb, sg*(a-.13)-.055, sg*(a-.13)+.055, -.17, 0, z-.05, .16, .92, .014); cut_box(mb, sg*(a-.13)-.045, sg*(a-.13)+.045, -.138, 0, z-.21, .09, .86, .012)
    if style == 'tri':
        z += .075; H = .30; sv_prism(mb, [(-a+.04, z), (a-.04, z), (0, z+H-.02)], -.10, 0, .80)
        for sg in (-1, 1): P = [(sg*a, z), (0, z+H), (0, z+H-.095), (sg*(a-.26), z)]; sv_prism(mb, P if sg < 0 else P[::-1], -.24, 0, 1.0, .012)
        if C.lod == 0: sv_prism(mb, [(.085*math.cos(k*math.pi/4), z+.105+.085*math.sin(k*math.pi/4)) for k in range(8)], -.14, 0, 1.1, .012)
    elif style == 'seg':
        z += .075; H, n = .28, L3(8, 5, 3); r = (a*a+H*H)/(2*H); t = math.asin(a/r); A = lambda k, q: (q*math.sin(lerp(-t, t, k/n)), z+H-r+q*math.cos(lerp(-t, t, k/n)))
        sv_prism(mb, [(-a+.04, z), (a-.04, z)]+[A(k, r-.02) for k in range(n-1, 0, -1)], -.10, 0, .80)
        for k in range(n): p, q, u, v = A(k, r), A(k+1, r), A(k+1, r-.08), A(k, r-.08); sv_prism(mb, [(v[0], max(z, v[1])), (u[0], max(z, u[1])), (q[0], max(z, q[1])+.004), (p[0], max(z, p[1])+.004)], -.24, 0, 1.0+.05*(k % 2))
    elif style == 'key':
        sv_prism(mb, [(-.075, z-.20), (.075, z-.20), (.115, z+.07), (-.115, z+.07)], -.19, 0, 1.08, .016)
def town_win(mb, R, x, z, w=.84, h=1.5, lit=True, shut=None, head='hood', sill=True, arch=False, plain=False, mood=None, grate=False, wall=.05, box=None, bare=False, bars=True):
    """Finestra di palazzo: vano, telaio a due ante col sopraluce, stanza vera dietro i vetri accesi, tende, persiane a stecche, cornice di pietra.
    bare = senza cornice: la mette chi chiama, con le sue pietre. bars = listelli; una funzione se i vetri hanno piombature proprie: la chiama qui, prima che il vano si chiuda. lit = in casa c'e' qualcuno; il resto (lume alto o basso, tenda tirata, persiana accostata, fiori) lo decide il posto della finestra."""
    with put(mb, x, 0, z):
        W = own(mb, w, h, TOWN_SALT[0]); opening(mb, w+.3, h+.2); q = W.random(); wood = TOWN_WOOD[0]; fren = not sill and h > 1.9
        mood = mood or (('bright' if q < .46 else 'low' if q < .72 else 'drawn' if q < .90 else 'half') if lit else ('dark' if q < .55 or not shut else 'closed'))
        if mood == 'half' and not shut: mood = 'low'
        r = w/2; hs = h-r if arch else h; n = 10; poly = [(-r, 0), (r, 0)]+([(r*math.cos(math.pi*i/n), hs+r*math.sin(math.pi*i/n)) for i in range(n+1)] if arch else [(r, h), (-r, h)]); f0 = len(mb.f)
        with tint(mb, TOWN_TRIM[0] or ACUT[2]): tube(mb, poly, (-wall, .085), (.80, .52))
        TOWN_WARM[0] = W.uniform(.35, 1.) if mood == 'bright' else W.uniform(.1, .7); lamp = {'bright': W.uniform(.95, 1.12), 'low': W.uniform(.5, .75), 'drawn': W.uniform(.9, 1.2), 'half': W.uniform(.8, 1.1)}.get(mood, 0); cloth = W.choice(TOWN_CLOTH); what = W.choice(('books', 'books', 'desk', 'plant', 'picture', 'picture'))
        if lamp: town_room(mb, W, w, h, lamp, '' if mood == 'drawn' else what)
        elif mood == 'dark':                                                                      # spenta: ogni vetro riflette il cielo con la sua inclinazione
            nx, nz = 2, max(2, round(h/.40)); c = hx('#7F98A2')
            for i in range(nx):
                for j in range(nz):
                    e = W.uniform(.75, 1.15); t = [W.gauss(0, .006) for _ in range(2)]; mb.t = None; P = [(lerp(-r, r, (i+a)/nx), lerp(0, h, (j+b)/nz)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                    if arch: P = [(p, min(v, hs+math.sqrt(max(0, r*r-p*p)))) for p, v in P]
                    mb.add([(p, .098+t[0]*(k in (1, 2))+t[1]*(k > 1), v) for k, (p, v) in enumerate(P)], [(0, 1, 2, 3)], [uv(PLASTER, .4+.02*k, .4) for k in range(4)], [tuple(a*e*lerp(.36, 1.05, min(1, v/h*.9+.2*W.random())) for a in c) for _, v in P], smooth=False)
        if mood == 'drawn': town_drape(mb, W, -r-.05, .0, h, .20, lamp, W.uniform(0, .12), cloth); town_drape(mb, W, r+.05, .0, h, .20, lamp, W.uniform(0, .12), cloth)
        elif lamp and W.random() < .8: k = W.uniform(.42, .8); [town_drape(mb, W, sg*(r+.05), sg*r*(1-k), h, .20, lamp*.8, .75, cloth) for sg in (-1, 1)]
        with tint(mb, wood):                                                                      # telaio, montante di battuta, sopraluce, listelli
            I = town_ring(mb, poly, .055, .055, .105); top = lambda p: (hs+math.sqrt(max(0, (r-.05)**2-p*p)) if arch else h-.05); tr = hs if arch else h*.74 if h > 1.3 else None
            cut_box(mb, -.034, .034, .040, .10, top(0), top(0)-.05, 1.05, .008)
            if tr: cut_box(mb, -r+.05, r-.05, .034, .10, tr+.03, .06, 1.08, .010)
            lo = .42 if fren else .05
            if fren: [cut_box(mb, a, b, .062, .10, .42, .37, .92, .012) for a, b in ((-r+.05, -.034), (.034, r-.05))]; [cut_box(mb, a, b, .050, .07, .36, .25, 1.02, .02) for a, b in ((-r+.11, -.09), (.09, r-.11))]
            hi = (tr-.03 if tr else h-.05); m = max(2, round((hi-lo)/.36)) if C.lod < 2 and bars is True else 1
            for i in range(1, m): cut_box(mb, -r+.05, r-.05, .066, .10, lerp(lo, hi, i/m)+.011, .022, 1., .004)
            if arch: [sv_bar(mb, (0, hs), ((r-.05)*math.cos(a), hs+(r-.05)*math.sin(a)), .03, .022, .083) for a in (math.pi*.25, math.pi*.75)]
        if callable(bars): bars()
        if grate:                                                                                # inferriata del piano terra
            for i in range(4): p = lerp(-r+.10, r-.10, i/3); rod(mb, R, (p, -wall-.03, -.01), (p, -wall-.03, h+.01), .013)
            for v in (h*.28, h*.72): rod(mb, R, (-r-.05, -wall-.03, v), (r+.05, -wall-.03, v), .015)
        with tint(mb, TOWN_TRIM[0] or ACUT[2]):
            if bare: pass
            elif arch:
                with put(mb, 0, 0, 0): cut_arch(mb, 0, r+.02, hs, 9, .17, .13)
                for sg in (-1, 1): cut_box(mb, *sorted((sg*(r+.02), sg*(r+.19))), -.12, 0, hs-.12, hs-.12, .96); cut_box(mb, *sorted((sg*(r+.0), sg*(r+.23))), -.16, 0, hs, .12, 1.06)
            elif plain: cut_box(mb, -r-.16, r+.16, -.09, 0, h+.17, .17, 1., .014); [cut_box(mb, *sorted((sg*r, sg*(r+.12))), -.07, 0, h, h, .94, .012) for sg in (-1, 1)]
            else:
                for sg in (-1, 1): cut_box(mb, *sorted((sg*r, sg*(r+.15))), -.10, 0, h, h, .96); (cut_box(mb, *sorted((sg*(r+.10), sg*(r+.155))), -.125, 0, h, h, 1.04, .010) if C.lod < 2 else None)
                cut_box(mb, -r-.155, r+.155, -.11, 0, h+.15, .15, 1.02); (cut_box(mb, -r-.175, r+.175, -.14, 0, h+.15, .045, 1.06, .010) if C.lod < 2 else None); town_head(mb, w, h+.20 if head in ('tri', 'seg', 'hood') else h+.15, head)
            if sill and not bare: cut_box(mb, -r-.22, r+.22, -.20, .06, 0, .10, 1.06); [cut_box(mb, sg*(r+.06)-.06, sg*(r+.06)+.06, -.14, 0, -.10, .14, .88) for sg in ((-1, 1) if not plain and C.lod < 2 else ())]
        if shut:
            lw = r-.005; y = -.155
            for sg in (-1, 1):
                shutd = mood == 'closed' or (mood == 'half' and sg == (1 if q < .95 else -1)); ang = 0 if shutd else W.choice((0, 0, 0, W.uniform(3, 14)))
                with put(mb, sg*(r+.012), y+.0, 0, -sg*ang): town_leaf(mb, W, 0, -sg*lw if shutd else sg*lw, .02, h-.01, shut)
                if C.lod == 0:
                    with tint(mb, '#3A3A40'): [cut_box(mb, *sorted((sg*(r-.03), sg*(r+.10))), y-.012, y+.05, v, .04, 1., .006) for v in (h*.16, h*.86)]
        if sill and (W.random() < (.0 if plain or grate else .16) if box is None else box) and mood != 'closed':   # cassetta appoggiata al davanzale, fermata da due staffe
            with tint(mb, W.choice(('#7A5238', '#9A5B3C', '#4F5E58'))): cut_box(mb, -r+.04, r-.04, -.33, -.13, .15, .15, 1., .010)
            [rod(mb, R, (p, -.335, .10), (p, -.10, -.10), .010) for p in (-r*.6, r*.6)]
            with put(mb, 0, .01, .13): posy(mb, W, w-.12); [blade(mb, W, (W.uniform(-r+.08, r-.08), -.24+W.uniform(-.07, .07), 0), W.uniform(.10, .22), .045, W.uniform(.3, .9), W.uniform(0, 6.28), W.choice((0, 2)), .6) for _ in range(L3(22, 8, 3))]
        hole(mb, poly, .1, f0, ())                                                                # alla fine: il vano buca il muro, non le persiane chiuse e i fiori di questa finestra
def town_small(mb, R, w=.6, h=.9, lit=True, box=None, shut=None, frame=None, trim=None, head=None, arch=False, bare=False):
    """Finestra delle case comuni (mercato, mura, case di carta e delle lampade): la stessa dei palazzi, in piccolo e con una cornice semplice.
    Il posto decide che cosa si vede dentro; trim = colore della cornice (legno nelle case a graticcio)."""
    W = own(mb, w, h, 77); q = W.random(); old = TOWN_WOOD[0], TOWN_TRIM[0]
    TOWN_WOOD[0], TOWN_TRIM[0] = frame or old[0], trim
    try: town_win(mb, R, 0, 0, w, h, lit, shut or None, head or ('key' if not trim and q < .5 else 'flat'), arch=arch, plain=True, box=bool(box), wall=.05, bare=bare)
    finally: TOWN_WOOD[0], TOWN_TRIM[0] = old
def town_front(kind, fl):
    """Finestre di un piano: altezza, cappello. Il piano nobile e' il piu' alto e ornato, l'ultimo il piu' semplice; ogni palazzo ha la sua coppia."""
    H = {'a': ((1.55, 'seg'), (1.5, 'hood'), (1.2, 'key')), 'b': ((1.55, 'hood'), (1.5, 'tri'), (1.15, 'flat')), 'c': ((1.6, 'arch'), (1.5, 'flat'), (1.15, 'key')), 'd': ((1.6, 'hood'), (1.5, 'seg'), (1.2, 'key')), 'e': ((1.45, 'hood'), (1.4, 'key'), (1.1, 'flat')), 'f': ((1.75, 'tri'), (1.7, 'tri'), (1.4, 'key'))}[kind]
    return H[min(fl, 2)]
def town_pipe(mb, R, x, z0, z1, d=.13):
    """Pluviale: bacinella sotto la gronda, canna con le fasce, piede piegato che butta l'acqua lontano dal muro."""
    with tint(mb, '#5F7078'):
        cut_box(mb, x-.15, x+.15, -d-.13, -.02, z1, .26, 1., .012); cut_box(mb, x-.10, x+.10, -d-.09, -.03, z1-.26, .10, .9, .010)
        P = lambda q: [(x+q*math.cos(k*math.pi/4), -d+q*math.sin(k*math.pi/4)) for k in range(8)]
        for q, a, b, e in [(.055, z0+.28, z1-.3, 1.)]+[(.070, z+.0, z+.07, 1.15) for z in (z0+1.7, *[z0+1.7+3.1*k for k in range(1, int((z1-z0-2)/3.1)+1)])]:
            C_ = P(q); mb.add([(*c, a) for c in C_]+[(*c, b) for c in C_], [(k, (k+1) % 8, 8+(k+1) % 8, 8+k) for k in range(8)]+[tuple(range(8, 16))], [uv(PLASTER, tri_wave(k/8), v) for v in (.2, .8) for k in range(8)], [e*(.7+.35*math.sin(k*math.pi/4+3.6)) for _ in (0, 1) for k in range(8)], smooth=False)
        with put(mb, x, -d, z0+.30, 90): sv_bar(mb, (0.02, .02), (-.24, -.16), .11, .10, 0)
def town_door(mb, R, x, w=1.0, h=2.1, steps=2, col='#4E5A52', hood=True, glow=True):
    """Porta di servizio: gradini, battente a riquadri dentro il vano, sopraluce, stipiti di pietra, tettoia di lastra su mensole e lume."""
    z = .16*steps; r = w/2
    with put(mb, x, 0, z):
        opening(mb, w+.4, h+.6); f0 = len(mb.f); poly = [(-r, 0), (r, 0), (r, h+.42), (-r, h+.42)]
        with tint(mb, ACUT[2]): tube(mb, poly, (-.08, .20), (.8, .5))
        with tint(mb, col):
            cut_box(mb, -r, r, .15, .22, h, h, .92, .006)
            for a, b in ((-r+.09, -.05), (.05, r-.09)): [cut_box(mb, a, b, .125, .16, v, k, 1.08, .028) for v, k in ((h*.40, h*.30), (h*.93, h*.45))]
            cut_box(mb, -r, r, .10, .20, h+.05, .06, 1.05, .01)
        town_glow(mb, [(-r, .17, h+.05), (r, .17, h+.05), (r, .17, h+.42), (-r, .17, h+.42)], (.5, .6, .35, .3) if glow else (.05,)*4)
        with tint(mb, col): [cut_box(mb, p-.014, p+.014, .13, .17, h+.42, .37, 1., .004) for p in (-r*.5, 0, r*.5)]
        with tint(mb, '#C9A050'): cut_box(mb, r-.12, r-.07, .07, .13, h*.47, .05, 1.2, .01)
        hole(mb, poly, .1, f0, ())
        with tint(mb, HS3):
            for sg in (-1, 1): [cut_box(mb, *sorted((sg*r, sg*(r+(.30 if k % 2 else .20)))), -.13, 0, lerp(0, h+.42, (k+1)/6)-.004, (h+.42)/6-.008, .94+.08*(k % 2)) for k in range(6)]
            cut_box(mb, -r-.30, r+.30, -.15, 0, h+.66, .24, 1.05)
            if hood: cut_box(mb, -r-.38, r+.38, -.62, 0, h+.80, .11, 1.08); [(cut_box(mb, sg*(r+.14)-.07, sg*(r+.14)+.07, -.44, 0, h+.69, .13, .95), cut_box(mb, sg*(r+.14)-.06, sg*(r+.14)+.06, -.24, 0, h+.56, .16, .88)) for sg in (-1, 1)]
            for k in range(steps): cut_box(mb, -r-.16-.14*(steps-1-k)*0-.14*k, r+.16+.14*k, -.34-.30*k, .1, -.16*k, .20, 1.02)
def town_flue(mb, R, x, z0, z1, w=1.15, d=.34):
    """Canna fumaria in facciata: parte da mensole o da terra, si stringe a ogni piano con una lastra inclinata che scola, sale fin sotto la gronda."""
    with put(mb, x-w/2, 0, 0):
        if z0 > .5:
            with tint(mb, HS3): [cut_box(mb, .06+.07*k, w-.06-.07*k, -d*(1-.26*k), 0, z0-.18*k, .18, .96-.05*k) for k in range(4)]
        cuts = [z0, lerp(z0, z1, .52), z1]
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            q = .14*k; dd = d-.10*k
            with put(mb, q, -dd, 0): cut_wall(mb, R, lambda p, v: [(0, w-2*q)], a, b, .025, .30, (.35, .6), .014)
            for px, py, rz in ((q, 0, -90), (w-q, -dd, 90)):
                with put(mb, px, py, 0, rz): cut_wall(mb, R, lambda p, v: [(0, dd)], a, b, .02, .30, (.3, .5), .014)
            with tint(mb, HS3): cut_box(mb, q-.05, w-q+.05, -dd-.07, 0, b+.05, .10, 1.05)
def town_anchor(mb, x, z, kind=0):
    """Capochiave dei tiranti che legano i solai al muro."""
    with tint(mb, '#3A3A40'):
        for a in ((45, 135) if kind == 0 else (90,)): c, s_ = math.cos(math.radians(a))*.27, math.sin(math.radians(a))*.27; sv_bar(mb, (x-c, z-s_), (x+c, z+s_), .035, .055, -.035)
        cut_box(mb, x-.05, x+.05, -.075, 0, z+.05, .10, 1.2, .012)
def town_hoist(mb, R, x, F, top, col='#6E4B34'):
    """Botole di carico una sopra l'altra e trave con la carrucola in cima: di qui salgono le balle di carta. La fune scende davanti alle botole fino a un gancio."""
    for i, z in enumerate(F[:-1]):
        with put(mb, x, 0, z+.12):
            w, h = .62, 1.75; opening(mb, 2*w+.2, h); f0 = len(mb.f); poly = [(-w, 0), (w, 0), (w, h), (-w, h)]; half = i == 1
            with tint(mb, ACUT[2]): tube(mb, poly, (-.05, .14), (.8, .5))
            if half: town_room(mb, own(mb, 3), 2*w, h, .55, 'books')
            else:
                with tint(mb, col): [cut_box(mb, -w+k*w/3+.004, -w+(k+1)*w/3-.004, .10, .15, h, h, (.92, 1.02, .97)[k % 3], .006) for k in range(6)]
                with tint(mb, '#3A3A40'): [cut_box(mb, *sorted((sg*w, sg*.10)), .075, .11, v, .06, 1., .008) for sg in (-1, 1) for v in (.42, h-.30)]
            hole(mb, poly, .1, f0, ())
            if half:                                                                              # ante aperte contro il muro e stanga di sicurezza
                with tint(mb, col): [cut_box(mb, *sorted((sg*(w+.02+k*w/3), sg*(w+.012+(k+1)*w/3))), -.07, -.02, h, h, (.92, 1.02, .97)[k], .006) for sg in (-1, 1) for k in range(3)]
                with tint(mb, '#3A3A40'): [cut_box(mb, *sorted((sg*(w-.02), sg*(w+.5))), -.095, -.06, v, .06, 1., .008) for sg in (-1, 1) for v in (.42, h-.30)]
                rod(mb, R, (-w-.04, -.03, .95), (w+.04, -.03, .95), .022)
            with tint(mb, HWD): beam(mb, R, (-w-.18, h+.11), (w+.18, h+.11), .20, .18)
            with tint(mb, HS3): cut_box(mb, -w-.16, w+.16, -.26, 0, 0, .13)
    z = top-.62; log(mb, R, (x, .1, z), (x, -1.25, z+.02), .10, .085, wob=.05, seg=2); log(mb, R, (x, -.02, z-.62), (x, -.72, z-.05), .06, .055, wob=.05, seg=2)
    with tint(mb, '#4A4038'), put(mb, x-.05, -1.02, z-.34, 0, 0, 90): lathe(mb, [(0, 0, .8), (.13, 0, 1), (.10, .05, .7), (.13, .10, 1), (0, .10, .8)], PLASTER, n=12)
    rod(mb, R, (x, -1.02, z-.05), (x, -1.02, z-.24), .02); e = F[1]+1.3; [log(mb, R, (x+s_, -1.02-s_*.2, z-.34), (x+s_*.6, -1.02-s_*.1, e), .014, .014, wob=.02, seg=2) for s_ in (-.125, .125)]
    rod(mb, R, (x-.09, -1.02, e+.01), (x+.09, -1.02, e+.01), .022); rod(mb, R, (x, -1.02, e), (x, -1.02, e-.18), .018); rod(mb, R, (x, -1.02, e-.18), (x, -1.12, e-.12), .018)
def town_ballatoio(mb, R, x, z, w=2.6):
    """Ballatoio di legno del cortile: due travi incastrate, saettoni, assito, parapetto a bacchette, vasi, porta-finestra per arrivarci."""
    d = 1.0
    with tint(mb, '#8A6A4C'):
        for q in (-1, 0, 1): p = x+q*(w/2-.18); plank(mb, R, (p, -d/2+.08, z-.12), (.12, d+.16, .15), long=1); log(mb, R, (p, -.02, z-.95), (p, -d+.18, z-.18), .05, .05, wob=.04, seg=1)
        for i in range(round(w/.19)): plank(mb, R, (x-w/2+.095+i*.19, -d/2, z-.025), (.18, d, .04), long=1, bev=.006)
        for q in (-1, 0, 1): plank(mb, R, (x+q*(w/2-.06), -d+.06, z+.50), (.09, .09, 1.02), long=2)
        plank(mb, R, (x, -d+.06, z+1.02), (w+.06, .13, .06)); plank(mb, R, (x, -d+.06, z+.14), (w-.1, .06, .06))
        for sg in (-1, 1): plank(mb, R, (x+sg*(w/2-.06), -d/2+.03, z+1.02), (.09, d-.1, .06), long=1); [plank(mb, R, (x+sg*(w/2-.06), -d+.06+k*.15, z+.56), (.035, .035, .88), long=2, bev=.004) for k in range(1, 6)]
        for i in range(1, round(w/.15)): plank(mb, R, (x-w/2+i*.15, -d+.06, z+.56), (.035, .035, .84), long=2, bev=.004)
def town_rear(mb, R, kind, w, F, top, base=True):
    """Retro del palazzo, in coordinate del muro (fuori = -y): zoccolo di conci, cantonali, servizio al piano terra, e quello che ai piani alti serve a chi ci vive.
    a = ballatoio e scala interna, b = canna fumaria della cucina e scala, c = botole per le balle di carta, e = come b al contrario, f = due canne e pluviali doppi."""
    n = len(F)-1; X = lambda q: w-q if (kind == 'e') != bool(TOWN_SALT[0]) else q; W = own(mb, 11, TOWN_SALT[0])
    if base:
        with tint(mb, HPL): plaster_wall(mb, R, w, top, 0)
        cut_wall(mb, R, lambda p, q: [(0, w)], -.3, 1.05, .07, .45, (.7, 1.2), .026); cornice(mb, 0, w, 1.02, ((.09, .13),))
    with tint(mb, HS3): [cut_box(mb, k*(w-(.50 if i % 2 else .34)), k*(w-(.50 if i % 2 else .34))+(.50 if i % 2 else .34), -.085, 0, 1.12+(i+1)*.42-.006, .408, .95+.05*(i % 3)) for k in (0, 1) for i in range(int((top-.75-1.12)/.42))]
    for z in F[:-1]: cornice(mb, 0, w, z-.22, ((.07, .09), (.08, .14)))
    cornice(mb, 0, w, top-.40, ((.12, .12), (.12, .22), (.14, .34)))
    win_ = lambda x, z, ww=.74, h=1.3, **k: town_win(mb, R, X(x), z, ww, h, R.random() < .55, k.pop('shut', None), k.pop('head', 'key'), plain=True, wall=.03, **k)
    low = lambda x: town_win(mb, R, X(x), 1.32, .80, .95, W.random() < .5, None, plain=True, wall=.03, grate=True)
    stair = lambda x: [town_win(mb, R, X(x), z, .52, .95, True, None, plain=True, wall=.03, mood='low') for z in [lerp(a, b, .40) for a, b in zip(F[:-1], F[1:])]]
    if kind == 'a':
        town_door(mb, R, X(1.5), col='#3E5560'); low(3.9); low(6.4); stair(1.5)
        for fl in range(n): [win_(x, F[fl]+.80, h=1.35 if fl < n-1 else 1.1, shut='#6F7F5C' if fl == 0 else None) for x in ((3.6, 6.4) if fl != 1 else (6.6,))]
        town_ballatoio(mb, R, X(4.0), F[1]+.10, 2.9); town_win(mb, R, X(4.0), F[1]+.12, .86, 2.05, True, None, plain=True, wall=.03, sill=False, mood='bright'); town_pipe(mb, R, X(7.35), 0, top-.42); [town_anchor(mb, X(5.2), F[k]-.55) for k in range(n)]
    elif kind in 'be':
        town_flue(mb, R, X(4.35), 0, top-.42, 1.25, .36); town_door(mb, R, X(6.4), col='#5E4632'); low(2.2 if kind == 'b' else 1.7); stair(6.4)
        for fl in range(n): [win_(x, F[fl]+.80, h=1.3 if fl < n-1 else 1.05, shut='#7A5546' if fl == 1 else None) for x in ((1.3, 2.9) if fl % 2 == 0 else (2.1,))]
        town_pipe(mb, R, X(.72), 0, top-.42); [town_anchor(mb, X(5.35), F[k]-.55, 1) for k in range(n)]
    elif kind == 'c':
        town_door(mb, R, X(4.0), 1.7, 2.3, 1, '#5E4030', hood=False); low(1.5); low(6.6); town_hoist(mb, R, X(4.0), F, top)
        for fl in range(n): [win_(x, F[fl]+.80, h=1.3 if fl < n-1 else 1.05) for x in ((1.5, 6.5) if fl % 2 == 0 else (1.5, 5.75, 7.0))]
        town_pipe(mb, R, X(2.65), 0, top-.42)
    elif kind == 'f':
        for x in (2.55, 5.45): town_flue(mb, R, x, F[0]+.35, top-.42, 1.05, .32)
        town_door(mb, R, 1.35, col='#3C5A5E'); low(4.0); low(6.6)
        for fl in range(n): win_(4.0, F[fl]+.85, .92, 1.6 if fl < n-1 else 1.2); [win_(x, F[fl]+.95, .62, 1.25 if fl < n-1 else 1.0) for x in (1.1, 6.9)]
        [town_pipe(mb, R, x, 0, top-.42) for x in (.45, w-.45)]
    else:                                                                                        # d: l'androne occupa il piano terra
        for fl in range(n): [win_(x, F[fl]+.80, h=1.35 if fl < n-1 else 1.1, shut='#6F7F5C' if fl == 1 else None) for x in ((1.5, 4., 6.5) if fl != 1 else (2.2, 5.8))]
        [town_pipe(mb, R, x, 0, top-.42) for x in (.55,)]; [town_anchor(mb, x, F[k]-.55) for k in range(n) for x in (2.75, 5.25)]
def town_side(mb, w, top):
    """Fianco cieco contro il vicino: si vede solo dove le gronde non sono pari o la fila finisce. Cantonali, marcapiano e capochiavi, dentro il giunto."""
    with tint(mb, HS3): [cut_box(mb, k*(w-(.50 if i % 2 else .34)), k*(w-(.50 if i % 2 else .34))+(.50 if i % 2 else .34), -.05, 0, i*.42+.414, .408, .95+.05*(i % 3)) for k in (0, 1) for i in range(int((top-.4)/.42))]
