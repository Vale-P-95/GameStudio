# Cedar Deep, stanza del registro (cd_great_loft): dove il capomastro prepara i tagli e tiene le paghe. Zero crediti, nessuna texture nuova.
# Il filo del racconto: undici spilli rossi attorno ai quattro cedri giganti, undici borsellini mai ritirati, undici tacche sull'ultima fetta.
C51_WOOD, C51_DARK, C51_LIGHT = '#8A5A36', '#5A3A26', '#A8743E'
C51_TEAL, C51_GREEN, C51_BRICK, C51_OCHRE = '#3E6468', '#46603A', '#A8432F', '#C08A3C'
C51_RED = '#C42A1C'
C51_PAPER = ('#CDB888', '#D6C294', '#C2AA78')
C51_CANVAS = ('#B49A6C', '#A88E62', '#BCA47A', '#9E8458')
C51_CORD = '#A88654'
C51_PIN = '#D8C8A0'

# ---------- misure del rilievo: quota del torrente, spessore di uno strato, mezzi lati, luoghi
C51_Z0, C51_STEP = .735, .026
C51_HX, C51_HY = .885, .535
C51_GIANTS = (.56, .285)
C51_VILLAGE = (-.47, .075)


# ==================================================================== aiuti
def c51_paint(mb, vs, fs, cs):
    """Facce piatte con un colore pieno per vertice, senza ereditare la tinta attiva."""
    old = getattr(mb, 't', None)
    mb.t = None
    mb.add(vs, fs, [uv(PLASTER, .3+.2*(p[0] % 1), .3+.2*(p[1] % 1)) for p in vs], cs, smooth=False)
    mb.t = old


def c51_stroke(mb, pts, w, z, col):
    """Tratto di penna steso in piano: una striscia sottile rivolta in su."""
    c = hx(col)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = Vector((x1-x0, y1-y0))
        if d.length < 1e-6:
            continue
        nx, ny = -d.y/d.length*w/2, d.x/d.length*w/2
        V = [(x0-nx, y0-ny, z), (x1-nx, y1-ny, z), (x1+nx, y1+ny, z), (x0+nx, y0+ny, z)]
        c51_paint(mb, V, [(0, 1, 2, 3)], [c]*4)


def c51_paper(mb, w, d, col, curl=.0, z=.0, nu=14, nv=8):
    """Foglio in piano con le due estremita' che si rialzano; ha spessore visivo perche' chiuso anche sotto."""
    lift = lambda u: curl*max(0, (abs(2*u-1)-.72)/.28)**2
    f = lambda u, v: Vector((w*(u-.5), d*(v-.5), z+lift(u)+.0012*math.sin(9*u+5*v)))
    c = hx(col)
    shade = lambda u, v: tuple(q*(.80+.20*min(1, 9*min(u, 1-u, v, 1-v))) for q in c)
    old = getattr(mb, 't', None)
    mb.t = None
    sheet(mb, f, nu, nv, PLASTER, shade, lambda u, v: (.2+.4*u, .2+.4*v))
    sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .0016)), nu, 2, PLASTER, lambda u, v: tuple(q*.7 for q in c), None, flip=True)
    mb.t = old


def c51_roll(mb, R, c, L, r, col, tie=None, rz=0):
    """Rotolo di carta steso lungo X, con le spire incise nelle due teste e un nastro."""
    end = [(0, .022, .30), (r*.26, .020, .36), (r*.30, .003, .70), (r*.48, .001, .95), (r*.52, .006, .50), (r*.70, .001, .95), (r*.75, .006, .50), (r*.95, 0, 1)]
    prof = end+[(r, .004, 1), (r, L*.5, 1), (r, L-.004, 1)]+[(a, L-z, s) for a, z, s in reversed(end)]
    with put(mb, c[0], c[1], c[2], rz):
        with put(mb, -L/2, 0, 0, 0, 0, 90):
            turn(mb, prof, col, reg=PLASTER, n=16)
            if tie:
                turn(mb, [(r-.002, L*.46, .7), (r+.004, L*.465, 1), (r+.004, L*.535, 1), (r-.002, L*.54, .7)], tie, reg=PLASTER, n=16)
        if tie:
            soft(mb, (0, -.004, r-.002), (.034, .026, .016), tie, 2, .08, 9, 6)


def c51_brace(mb, p, c, q, axis, w, t, col, n=9):
    """Saetta curva di un pezzo solo, da p a q tirata verso c; axis = verso della larghezza w, t = spessore nel piano della curva."""
    p, c, q, A = Vector(p), Vector(c), Vector(q), Vector(axis)
    at = lambda u: p*(1-u)**2+c*2*u*(1-u)+q*u*u
    side = lambda u: ((c-p)*(1-u)+(q-c)*u).normalized().cross(A).normalized()
    K = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    pt = lambda u, k: at(u)+A*(K[k % 4][0]*w/2)+side(u)*(K[k % 4][1]*t/2)
    with tint(mb, col):
        for k in range(4):
            sheet(mb, lambda u, v, k=k: pt(u, k).lerp(pt(u, k+1), v), n, 1, W_PAINT[1], (.80, .92, 1., .92)[k], lambda u, v: (.1+.5*u, .2+.3*v), flip=True)
        for u in (0, 1):
            V = [pt(u, k) for k in range(4)]
            mb.add(V if u else V[::-1], [(0, 1, 2, 3)], [uv(W_PAINT[1], .4, .4)]*4, [.8]*4, smooth=False)


def c51_quill(mb, x, y, z):
    """Calamaio di peltro scuro con la penna d'oca."""
    turn(mb, [(0, 0, .6), (.034, 0, .7), (.036, .006, 1), (.026, .020, 1), (.029, .040, 1), (.016, .050, .9), (.018, .058, 1.05), (.011, .058, .6), (.010, .042, .3), (0, .042, .3)], '#5A6068', (x, y, z), PLASTER, 16)
    a, b, c = Vector((x, y, z+.044)), Vector((x+.022, y+.004, z+.130)), Vector((x+.072, y+.012, z+.245))
    at = lambda u: a*(1-u)**2+b*2*u*(1-u)+c*u*u
    tube(mb, [at(i/4) for i in range(5)], .0024, .0012, '#E8DCC0', 6, PLASTER, 3)
    wide = lambda u: .024*max(0, math.sin(math.pi*min(1, (u-.28)/.72)))**.6 if u > .28 else 0
    for s in (-1, 1):
        with tint(mb, '#E8DCC0'):
            sheet(mb, lambda u, v, s=s: at(.28+.72*u)+Vector((-.35, s*.0008, .15))*((2*v-1)*wide(.28+.72*u)*(1-.35*v))+Vector((0, s*.0010, 0)), 10, 4, PLASTER, lambda u, v: .80+.20*abs(2*v-1), lambda u, v: (.4, .4), flip=s > 0)


def c51_knob(mb, x, y, z, r=.017, col=C51_DARK):
    """Pomello tornito che sporge verso chi apre."""
    with put(mb, x, y, z, 0, 90):
        turn(mb, [(r*.55, 0, .7), (r*.45, r*.7, .8), (r, r*1.3, 1), (r*.8, r*1.9, 1), (0, r*2.1, 1)], col, n=12)


def c51_stack(mb, x, y, z, k, col, r=.014):
    """Pila di monete: un solo tornito con i bordi scanalati."""
    prof = [(0, 0, .7)]
    for i in range(k):
        prof += [(r*.93, .0045*i, .55), (r, .0045*i+.0012, 1), (r, .0045*i+.0036, 1)]
    prof += [(r*.92, .0045*k, 1), (0, .0045*k, .95)]
    turn(mb, prof, col, (x, y, z), PLASTER, 12)


# ==================================================================== tavolo col rilievo della gola
def c51_smooth(t):
    """Raccordo morbido tra 0 e 1."""
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def c51_stream(x):
    """Asse del torrente sul rilievo."""
    return -.06+.09*math.sin(3.4*x+.5)


def c51_level(x, y):
    """Altezza della gola in strati di legno: 0 il torrente, 7 la cima dietro."""
    yc = c51_stream(x)
    d = abs(y-yc)
    bank = .046+.010*math.sin(7*x+1)
    if d < bank:
        return .94*d/bank+.02
    top = 6.1 if y > yc else 2.9
    h = 1.05+top*c51_smooth((d-bank)/.52)+(.34*math.sin(6.1*x+3.7*y+.4)+.26*math.sin(9.3*x-7.9*y+2.)+.12*math.sin(17*x+13*y))*min(1, (d-bank)*9)
    for (cx, cy), lev, rad in ((C51_VILLAGE, 2.45, .19), (C51_GIANTS, 4.5, .33)):               # ripiani: il villaggio e la radura dei giganti
        q = math.hypot((x-cx)*.85, y-cy)
        h = lerp(h, lev, c51_smooth((rad-q)/(rad*.42))*c51_smooth((d-bank)/.07))
    h = max(1.04, min(7.9, h))
    return h+.012 if abs(h-round(h)) < .006 else h


def c51_ground(x, y):
    """Quota vera del piano intagliato in quel punto."""
    return C51_Z0+C51_STEP*math.floor(c51_level(x, y))


def c51_clip(P, k, up):
    """Ritaglia un poligono (x, y, livello) alla parte sopra (up) o sotto il livello k."""
    out = []
    for a, b in zip(P, P[1:]+P[:1]):
        ina = a[2] >= k if up else a[2] <= k
        inb = b[2] >= k if up else b[2] <= k
        if ina:
            out.append(a)
        if ina != inb:
            t = (k-a[2])/(b[2]-a[2])
            out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t), k))
    return out


def c51_relief(mb, nx=52, ny=46):
    """La gola scolpita: strati di cedro sovrapposti, tagliati lungo le curve di livello vere, dipinti di sopra e di legno vivo sul taglio."""
    tops = [hx(c) for c in ('#2F8C8E', '#7E8E4A', '#6C8444', '#5E7A40', '#6A8246', '#80894A', '#98904E', '#AC9A5C')]
    cuts = [hx(c) for c in ('#8E5630', '#B47C46', '#7E4A2A', '#A86E3C')]
    foam = hx('#8CC8BC')
    G = [[(lerp(-C51_HX, C51_HX, i/nx), lerp(-C51_HY, C51_HY, j/ny)) for j in range(ny+1)] for i in range(nx+1)]
    G = [[(x, y, c51_level(x, y)) for x, y in row] for row in G]
    zk = lambda k: C51_Z0+C51_STEP*k
    vs, fs, cs = [], [], []

    def face(V, col):
        b = len(vs)
        vs.extend(V)
        cs.extend(col)
        fs.append(tuple(range(b, b+len(V))))

    def tint_at(k, x, y):
        q = n3((x*9, y*9, k), 1.)
        if k == 0:                                                                                 # acqua: filetti chiari lungo la corrente
            s = .5+.5*math.sin(160*(y-c51_stream(x))+5*math.sin(11*x))
            return tuple(lerp(a, b, .45*s*s) for a, b in zip(tops[0], foam))
        worn = max(0, q-.18)*1.3                                                                   # vernice consumata dalle dita
        return tuple(lerp(a*(1+.30*q), b, min(.55, worn)) for a, b in zip(tops[k], cuts[1]))

    for i in range(nx):
        for j in range(ny):
            a, b, c, d = G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]
            for T in (([a, b, c], [a, c, d]) if (i+j) % 2 else ([a, b, d], [b, c, d])):
                lo, hi = min(p[2] for p in T), max(p[2] for p in T)
                for k in range(int(math.floor(lo)), int(math.floor(hi))+1):
                    P = c51_clip(c51_clip(T, k, True), k+1, False)
                    if len(P) < 3:
                        continue
                    face([(x, y, zk(k)) for x, y, _ in P], [tint_at(k, x, y) for x, y, _ in P])
                    for p, q in zip(P, P[1:]+P[:1]):
                        if p[2] == k and q[2] == k and k > lo:                                     # il taglio verticale dello strato
                            V = [(p[0], p[1], zk(k-1)), (q[0], q[1], zk(k-1)), (q[0], q[1], zk(k)), (p[0], p[1], zk(k))]
                            w = cuts[k % 4]
                            face(V, [tuple(z*.62 for z in w)]*2+[w]*2)
                        edge = (abs(p[0]) > C51_HX-1e-5 and p[0] == q[0]) or (abs(p[1]) > C51_HY-1e-5 and p[1] == q[1])
                        for m in range(2, k) if edge else ():                                      # il bordo del plastico, strato per strato
                            w = cuts[(m+1) % 4]
                            face([(p[0], p[1], zk(m)), (q[0], q[1], zk(m)), (q[0], q[1], zk(m+1)), (p[0], p[1], zk(m+1))], [w]*4)
    c51_paint(mb, vs, fs, cs)


def c51_cedar(mb, R, x, y, z, h):
    """Piccolo cedro tornito al tornio, fitto sui pendii."""
    c = R.choice(('#3E6640', '#46704A', '#355A40', '#527446'))
    r = h*.27
    prof = [(h*.05, -.003, .6), (h*.05, h*.16, .6), (r, h*.21, .74), (r*.50, h*.52, 1), (r*.72, h*.55, .8), (0, h, 1.1)]
    turn(mb, prof, c, (x, y, z), PLASTER, 7)


def c51_giant(mb, x, y, z, h, seed):
    """Uno dei quattro cedri sacri: tronco rosso con le radici larghe, chioma a palchi alti sopra gli spilli."""
    trunk = [(.040, -.002, .6), (.027, .016, .85), (.019, .050, 1), (.016, h*.50, 1), (.011, h*.80, .9), (0, h*.86, .9)]
    turn(mb, trunk, '#A04E30', (x, y, z), W_PAINT[1], 14, wob=.05, seed=seed)
    for i, (q, r) in enumerate(((.50, .062), (.62, .055), (.745, .044), (.86, .030))):
        a = seed*2.1+i*2.4
        px, py = x+.006*math.cos(a), y+.006*math.sin(a)
        prof = [(0, .006, .5), (r*.72, 0, .55), (r, .010, .85), (r*.90, .022, 1), (r*.48, .040, 1.05), (0, h*.15+.012, 1.1)]
        turn(mb, prof, ('#2F5A48', '#35644C', '#3E6E50', '#4A7A54')[i], (px, py, z+h*q), PLASTER, 14, wob=.09, seed=seed+i)


def c51_pin(mb, x, y, z, h=.125, a=0, lean=0):
    """Spillo da carte: gambo d'osso, testa rossa e un nastrino rosso biforcuto. Uno per ogni uomo che non e' tornato."""
    with put(mb, x, y, z, a, lean):
        rod(mb, (0, 0, -.004), (0, 0, h), .0034, C51_PIN, n=7)
        soft(mb, (0, 0, h-.006), (.027, .027, .026), C51_RED, 2, 0, 9, 6)
        ring = [(.0045, h-.020, .7), (.0055, h-.014, 1), (.0045, h-.008, .8)]
        turn(mb, ring, C51_RED, (0, 0, 0), PLASTER, 8)
        c = hx(C51_RED)
        old = getattr(mb, 't', None)
        mb.t = None
        for s in (-1, 1):                                                                          # due code, visibili da ogni lato
            f = lambda u, v, s=s: Vector((.003+.060*u, s*(.002+.007*u)+.005*math.sin(7*u), h-.016-.010*u*u-.021*(v-.5)*(1-.25*u)-.016*(s > 0)*u))
            for flip in (False, True):
                sheet(mb, f, 4, 1, PLASTER, lambda u, v: tuple(q*(1-.25*u) for q in c), lambda u, v: (.4, .4), flip=flip)
        mb.t = old


def c51_hut(mb, R, x, y, z, a, wall, roof, s=1.):
    """Casetta del villaggio intagliata in un blocchetto."""
    with put(mb, x, y, z, a, s=s):
        box(mb, R, (0, 0, .013), (.052, .036, .032), wall, 0, bev=.003)
        W, D, z0, z1 = .034, .027, .026, .052
        V = [(-W, -D, z0), (W, -D, z0), (W, 0, z1), (-W, 0, z1), (W, D, z0), (-W, D, z0)]
        with tint(mb, roof):
            mb.add(V, [(0, 1, 2, 3), (4, 5, 3, 2), (1, 4, 2), (5, 0, 3), (0, 5, 4, 1)], [uv(PLASTER, .4+p[0], .4+p[1]) for p in V], [.80, .80, 1.05, 1.05, .85, .85], smooth=False)
        box(mb, R, (.016, .010, .050), (.009, .009, .018), '#8E8C98', 2, bev=.001)


def c51_trestle(mb, R, x, w=1.02, h=.68):
    """Cavalletto di testa: piede lungo, due montanti, traversa e saette curve."""
    box(mb, R, (x, 0, .045), (.095, w, .080), C51_DARK, 1, bev=.016)
    for s in (-1, 1):
        box(mb, R, (x, s*(w/2-.05), .012), (.115, .13, .024), C51_DARK, 1, bev=.006)
        seg(mb, R, (x, s*.34, .075), (x, s*.29, h-.055), (.085, .075), C51_WOOD, .012)
        c51_brace(mb, (x, s*.30, .36), (x, s*.36, .52), (x, s*.48, h-.075), (1, 0, 0), .055, .050, C51_DARK)
    box(mb, R, (x, 0, h-.035), (.10, w+.06, .072), C51_DARK, 1, bev=.014)
    box(mb, R, (x, 0, .30), (.055, .66, .10), C51_WOOD, 1, bev=.010)


def c51_plate(mb, R, x, y, z, rx, ry, t, col, seed):
    """Tavoletta sagomata: uno strato di riserva per il plastico."""
    n = 26
    P = []
    for i in range(n):
        a = 6.2832*i/n
        k = 1+.13*math.sin(2*a+seed)+.09*math.sin(3*a+2*seed)+.05*math.sin(5*a+seed)
        P.append((x+rx*k*math.cos(a), y+ry*k*math.sin(a)))
    V = [(px, py, z+t) for px, py in P]+[(px, py, z) for px, py in P]
    with tint(mb, col):
        U = [uv(W_PAINT[1], .2+.6*(p[0]-x+rx)/(2.6*rx), .2+.6*(p[1]-y+ry)/(2.6*ry)) for p in V]
        mb.add(V, [tuple(range(n)), tuple(range(n, 2*n))[::-1]], U, [1.]*n+[.6]*n, smooth=False)
        W = V[:]
        mb.add(W, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], U, [.72]*n+[.55]*n, smooth=False)


def p_c51_gorge_table(R, w=1.92, d=1.22, h=.80):
    """Il plastico del capomastro. A strati di cedro ha intagliato la gola: torrente, sentiero, villaggio, bosco. Piu' si sale verso i cedri giganti piu' il bosco e' di ceppi; gli undici spilli rossi stanno tutti li'."""
    mb = MB()
    for s in (-1, 1):
        c51_trestle(mb, R, s*.62)
    box(mb, R, (0, 0, .30), (1.52, .060, .085), C51_WOOD, 0, bev=.010)                              # catena passante, serrata dai cunei
    for s in (-1, 1):
        box(mb, R, (s*.705, 0, .315), (.030, .034, .150), C51_LIGHT, 2, bev=.006)
    for y in (-.21, 0, .21):
        box(mb, R, (0, y, .360), (1.29, .165, .024), C51_LIGHT, 0, bev=.006)                        # ripiano sopra le traverse
    for i, (x, y, a, b, c) in enumerate(((-.24, .02, .27, .18, '#B0783F'), (-.20, .00, .23, .15, '#8E5A32'), (-.26, .02, .17, .12, '#7C8A4A'))):
        c51_plate(mb, R, x, y, .373+.026*i, a, b, .024, c, 1.7*i+.4)
    for i, (y, z) in enumerate(((-.10, .372+.035), (-.028, .372+.035), (.044, .372+.035), (-.064, .372+.096), (.008, .372+.096))):
        c51_roll(mb, R, (.32, y, z), .46, .035, C51_PAPER[i % 3], (C51_GREEN, C51_BRICK, None, C51_OCHRE, None)[i])
    fw = .085
    box(mb, R, (0, 0, .695), (w-.10, d-.10, .030), C51_DARK, 0, bev=.004)
    for s in (-1, 1):                                                                              # la cornice
        box(mb, R, (0, s*(d/2-fw/2), h-.060), (w, fw, .120), C51_WOOD, 0, bev=.014)
        box(mb, R, (s*(w/2-fw/2), 0, h-.060), (fw, d-2*fw, .120), C51_WOOD, 1, bev=.014)
        box(mb, R, (0, s*(d/2+.006), h-.095), (w+.024, .026, .034), C51_DARK, 0, bev=.009)
        box(mb, R, (s*(w/2+.006), 0, h-.095), (.026, d, .034), C51_DARK, 1, bev=.009)
        for q in (-1, 1):                                                                          # cantonali di ferro con i chiodi larghi
            cx, cy = s*(w/2-fw/2), q*(d/2-fw/2)
            box(mb, R, (cx-s*.035, cy, h+.002), (fw+.074, fw-.022, .009), IRONC, 0, bev=.003)
            box(mb, R, (cx, cy-q*.074, h+.002), (fw-.022, .072, .009), IRONC, 1, bev=.003)
            for px, py in ((cx, cy), (cx-s*.085, cy), (cx, cy-q*.085)):
                soft(mb, (px, py, h+.003), (.022, .022, .010), '#6A6462', 2, 0, 8, 5)
    c51_relief(mb)
    path = [(-.86, .02), (-.70, -.02), (-.55, -.022), (-.40, -.030), (-.22, .02), (-.02, .11), (.14, .17), (.28, .185), (.40, .23), (.47, .275)]
    road = []
    for a, b in zip(path, path[1:]):
        n = max(1, round(math.hypot(b[0]-a[0], b[1]-a[1])/.021))
        road += [(lerp(a[0], b[0], i/n), lerp(a[1], b[1], i/n)) for i in range(n)]
    road += [(-.205+.012*i, -.005-.024*i) for i in range(15) if abs(-.005-.024*i-c51_stream(-.205+.012*i)) > .062]
    for x, y in road:                                                                              # il sentiero: borchie di legno chiaro
        turn(mb, [(.0098, -.002, .6), (.0092, .0045, 1), (0, .0060, 1.1)], '#E0BC78', (x, y, c51_ground(x, y)), PLASTER, 7)
    bx = -.170
    by = c51_stream(bx)
    zb = C51_Z0+C51_STEP
    for i in range(7):                                                                             # il ponte
        t = (i-3)/3
        box(mb, R, (bx+.012*-t, by+.062*t, zb+.020-.014*t*t), (.040, .019, .007), '#B07A44', 0, bev=.001)
    for s in (-1, 1):
        tube(mb, [(bx+s*.018+.013, by-.070, zb+.014), (bx+s*.018, by, zb+.036), (bx+s*.018-.013, by+.070, zb+.014)], .0028, col=C51_DARK, n=5)
    vx, vy = C51_VILLAGE
    huts = ((-.10, .045, 12, '#B0783F', C51_BRICK), (-.025, .070, -8, '#C09058', C51_TEAL), (.055, .050, 25, '#B0783F', C51_BRICK), (-.075, -.030, 80, '#C09058', C51_OCHRE), (.015, -.020, 5, '#A86E3C', C51_BRICK), (.095, -.020, -30, '#B0783F', C51_TEAL))
    for x, y, a, c, t in huts:
        c51_hut(mb, R, vx+x, vy+y, c51_ground(vx+x, vy+y)-.001, a, c, t, 1.12)
    gx, gy = C51_GIANTS
    P = []
    tries = 0
    while len(P) < 200 and tries < 9000:
        tries += 1
        x, y = R.uniform(-C51_HX+.04, C51_HX-.04), R.uniform(-C51_HY+.04, C51_HY-.04)
        g = math.hypot(x-gx, y-gy)
        if c51_level(x, y) < 1 or abs(y-c51_stream(x)) < .080 or g < .235:
            continue
        if math.hypot((x-vx)*.75, y-vy) < .115 or any(math.hypot(x-a, y-b) < .036 for a, b in road) or any(math.hypot(x-a, y-b) < (.036 if g < .42 else .043) for a, b in P):
            continue
        P.append((x, y))
        z = c51_ground(x, y)
        if g < .42:                                                                                # il taglio avanza: qui restano i ceppi
            turn(mb, [(.0125, -.003, .6), (.0100, .010, .9)], '#7A4630', (x, y, z), PLASTER, 8)
            turn(mb, [(.0100, .010, 1.1), (0, .0110, 1.1)], '#D89A62', (x, y, z), PLASTER, 8)
        else:
            c51_cedar(mb, R, x, y, z, R.uniform(.048, .080))
    for i, (x, y, q) in enumerate(((-.066, -.036, .325), (.056, -.052, .300), (-.046, .070, .345), (.074, .058, .315))):
        c51_giant(mb, gx+x, gy+y, c51_ground(gx+x, gy+y), q, i+1)
    for i in range(11):
        a = 6.2832*(i+.35)/11
        x, y = gx+.196*math.cos(a), gy+.180*math.sin(a)
        c51_pin(mb, x, y, c51_ground(x, y), .118+.016*(i % 3), math.degrees(a)+20*math.sin(5*i), 5*math.sin(3*i))
    return mb


# ==================================================================== cassettiera delle carte
def c51_drawer(mb, R, z, w, h, y, col):
    """Fronte di cassetto largo: assi dipinte di petrolio, due conchiglie di ferro, il portacartellino d'ottone."""
    box(mb, R, (0, y, z), (w, .026, h), col, 0, bev=.007)
    box(mb, R, (0, y-.015, z), (w-.075, .010, h-.044), tuple_hex(col, 1.18), 0, bev=.004)
    for s in (-1, 1):
        x = s*w*.30
        box(mb, R, (x, y-.022, z+.012), (.096, .007, .044), IRONC, 0, bev=.002)
        with put(mb, x, y-.024, z+.022):                                                           # conchiglia: un quarto di guscio aperto sotto
            f = lambda u, v: Vector((.040*math.cos(math.pi*u), -.032*math.sin(math.pi*u)*math.sin(1.571*v), .008*math.sin(math.pi*u)-.034*(1-math.cos(1.571*v))*1.0))
            for flip in (False, True):
                with tint(mb, '#7A6E64'):
                    sheet(mb, f, 10, 5, PLASTER, 1.05, lambda u, v: (.4, .4), flip=flip)
    box(mb, R, (0, y-.022, z), (.110, .007, .050), BRASS, 0, bev=.002)
    box(mb, R, (0, y-.026, z), (.090, .004, .032), C51_PAPER[0], 0, bev=.001)


def c51_pantograph(m, Q):
    """Il pantografo da carte: quattro regoli di bosso e perni d'ottone. Serviva a ingrandire la gola, un taglio alla volta."""
    A, B, C_, D, E = (-.19, -.055), (-.03, .105), (.13, -.055), (.05, .025), (-.11, .025)
    F_ = (-.03, -.055)
    for p, q, z in ((A, B, .010), (B, C_, .018), (E, F_, .018), (D, F_, .010)):
        a, b = Vector((*p, z)), Vector((*q, z))
        e = (b-a).normalized()*.012
        seg(m, Q, a-e, b+e, (.017, .0075), '#C08A48', .002)
    for x, y in (A, B, C_, D, E, F_):
        turn(m, [(.0070, .001, .7), (.0070, .023, 1), (.0100, .025, 1), (.0070, .031, 1), (0, .032, 1)], BRASS, (x, y, 0), PLASTER, 12)
    turn(m, [(.022, 0, .7), (.024, .004, 1), (.020, .010, 1), (0, .011, 1)], BRASS, (*A, 0), PLASTER, 18)       # il piede fermo
    turn(m, [(.0015, 0, .8), (.0055, .012, 1), (.0055, .070, 1), (.0085, .078, 1), (0, .086, 1)], C51_BRICK, (*C_, 0), PLASTER, 12)


def p_c51_plan_chest(R, w=1.30, d=.50, h=.85):
    """La cassettiera bassa dove stanno distese le carte dei tagli. Un cassetto e' rimasto socchiuso: qualcuno ha cercato la carta dei giganti, che ora e' aperta sul piano sotto il pantografo."""
    mb = MB()
    z0, z1, n = .110, .800, 5
    p = (z1-z0)/n
    for s in (-1, 1):                                                                              # fianchi a telaio e zoccolo coi piedi sagomati
        x = s*(w/2-.030)
        for y in (-.035, -d+.055):
            box(mb, R, (x, y, h/2-.015), (.060, .060, h-.040), C51_DARK, 2, bev=.010)
        box(mb, R, (x-s*.006, -d/2, .455), (.022, d-.13, .66), C51_WOOD, 2, bev=.003)
        for z in (.125, .455, .785):
            box(mb, R, (x, -d/2, z), (.046, d-.15, .060), C51_DARK, 1, bev=.008)
        c51_brace(mb, (s*(w/2-.07), -d+.045, .030), (s*(w/2-.09), -d+.045, .085), (s*(w/2-.26), -d+.045, .092), (0, 1, 0), .040, .045, C51_DARK)
    box(mb, R, (0, -d+.050, .098), (w-.12, .040, .030), C51_DARK, 0, bev=.006)
    box(mb, R, (0, -.018, .45), (w-.10, .022, .70), '#4A3022', 0, bev=.002)
    for i in range(n+1):
        box(mb, R, (0, -d/2+.006, z0+p*i), (w-.118, d-.060, .014), C51_DARK, 0, bev=.003)
    shut = -d+.045
    for i in range(n):
        z = z0+p*(i+.5)
        if i != 3:
            c51_drawer(mb, R, z, w-.130, p-.020, shut, C51_TEAL)
            continue
        out = .165                                                                                 # il cassetto socchiuso, con le carte dentro
        y = shut-out
        c51_drawer(mb, R, z, w-.130, p-.020, y, C51_TEAL)
        for s in (-1, 1):
            box(mb, R, (s*(w/2-.080), y+.215, z-.014), (.014, .410, p-.060), C51_LIGHT, 1, bev=.003)
        box(mb, R, (0, y+.215, z-.050), (w-.150, .410, .010), C51_LIGHT, 0, bev=.002)
        box(mb, R, (0, y+.205, z-.031), (w-.22, .350, .028), C51_PAPER[2], 0, bev=.003)
        for k, (px, a, L) in enumerate(((.10, 0, .84), (-.16, 1.5, .70), (.22, -2, .52))):
            with put(mb, px, y+.180, z-.011+.006*k, a):
                c51_paper(mb, L, .285-.02*k, C51_PAPER[k], .006)
        c51_stroke(mb, [(.02+.40*i/12, y+.13+.035*math.sin(i*.7)) for i in range(13)], .004, z+.0045, '#5E4030')
    box(mb, R, (0, -d/2-.006, h-.020), (w+.060, d+.012, .040), C51_LIGHT, 0, bev=.012)
    box(mb, R, (0, -d/2-.004, h-.048), (w+.030, d-.006, .018), C51_DARK, 0, bev=.006)
    box(mb, R, (0, -.016, h+.030), (w-.02, .022, .064), C51_DARK, 0, bev=.007)                      # sponda: i rotoli non cadono dietro
    r = .036
    rows = ((-.060, 0), (-.134, 0), (-.208, 0), (-.097, 1), (-.171, 1), (-.134, 2))
    ties = (C51_GREEN, None, C51_BRICK, C51_OCHRE, None, C51_BRICK)
    for i, (y, k) in enumerate(rows):
        c51_roll(mb, R, (-.385+.012*math.sin(4*i), y, h+r+.0625*k), .47-.02*(i % 3), r, C51_PAPER[i % 3], ties[i])
    for s in (-1, 1):                                                                              # due cunei fermano la pila
        box(mb, R, (-.385+s*.15, -.262, h+.011), (.040, .034, .022), C51_WOOD, 1, bev=.006)
    with put(mb, .285, -.275, h+.006, -5):                                                         # la carta dei giganti: la sezione del tronco e i tagli
        c51_paper(mb, .60, .385, C51_PAPER[1], .045)
        ink, zt = '#5E4030', .0036
        for q, r0 in enumerate((.030, .060, .090, .118)):
            c51_stroke(mb, [((r0*(1+.03*math.sin(3*a+q)))*math.cos(a)-.085, r0*.98*math.sin(a)+.015) for a in (6.2832*i/26 for i in range(27))], .0032, zt, ink)
        for a in (.5, 1.55, 2.6):
            c51_stroke(mb, [(-.085-.135*math.cos(a), .015-.135*math.sin(a)), (-.085+.135*math.cos(a), .015+.135*math.sin(a))], .0036, zt+.0008, C51_BRICK)
        for i in range(6):
            c51_stroke(mb, [(.085, .125-.026*i), (.085+(.12, .10, .13, .08, .12, .06)[i], .125-.026*i)], .0040, zt, ink)
    soft(mb, (.075, -.395, h), (.062, .050, .036), '#8E8C98', 2.6, .10, 12, 8)
    box(mb, R, (.500, -.130, h+.018), (.075, .046, .034), '#B8683E', 0, bev=.008)
    prop(mb, 'instrument', 'c51_pantografo', c51_pantograph, .355, -.300, h+.010, 14)
    return mb


# ==================================================================== scrittoio delle paghe
def c51_purse(mb, R, x, y, z, col, a=0, s=1.):
    """Borsellino di tela con la paga di un uomo: pancia piena, collo stretto dal cordino, piastrina di legno."""
    with put(mb, x, y, z, a, s=s):
        k = R.uniform(.94, 1.06)
        turn(mb, [(0, 0, .55), (.030*k, .001, .6), (.041*k, .016, .85), (.040*k, .036, 1), (.027*k, .058, 1), (.0135, .070, .75), (.0145, .075, .8), (.027, .096, 1.1), (.022, .095, .7), (0, .080, .45)], col, (0, 0, 0), PLASTER, 14, wob=.10, seed=R.uniform(0, 9))
        ring_rod(mb, (0, 0, .071), .0165, .0030, C51_BRICK, 10)
        tube(mb, [(.004, -.018, .071), (.007, -.034, .058), (.006, -.043, .040)], .0018, col=C51_BRICK, n=5, reg=PLASTER, k=3)
        box(mb, R, (.006, -.0455, .030), (.020, .006, .026), '#D0A468', 2, bev=.0015)


def c51_balance(mb, R, x, y, z, a=0):
    """Bilancina da monete: colonna di ferro ricurva, giogo inclinato, un piatto con le monete e uno coi pesi."""
    with put(mb, x, y, z, a):
        turn(mb, [(.066, 0, .6), (.070, .004, .9), (.066, .012, 1), (.052, .016, .8), (.050, .024, 1), (0, .026, 1)], C51_DARK, (0, .012, 0), W_PAINT[1], 24)
        tube(mb, [(0, .030, .018), (0, .044, .110), (0, .030, .215), (0, 0, .240)], .0085, .0055, IRONC, 9, PLASTER)
        soft(mb, (0, 0, .226), (.020, .024, .024), COPPER, 2, 0, 10, 7)
        L, dz = .125, .016
        tube(mb, [(-L, 0, .226-dz), (-.05, 0, .240-.004), (0, 0, .236), (.05, 0, .240+.004), (L, 0, .226+dz)], .0042, col=COPPER, n=7, reg=PLASTER)
        tube(mb, [(0, -.004, .232), (.004, -.006, .195), (.006, -.006, .160)], .0024, .0008, COPPER, 6, PLASTER)
        for s in (-1, 1):
            top = .222+s*dz
            pan = top-.142
            for q in (.5, 2.6, 4.7):
                rod(mb, (s*L, 0, top), (s*L+.040*math.cos(q), .040*math.sin(q), pan+.004), .0014, C51_CORD, n=5)
            turn(mb, [(0, pan-.012, .7), (.030, pan-.009, .8), (.045, pan+.003, 1), (.042, pan+.004, .9), (.028, pan-.005, .8), (0, pan-.008, .8)], COPPER, (s*L, 0, 0), PLASTER, 18)
        zl, zr = .222-dz-.142-.008, .222+dz-.142-.008
        turn(mb, [(.013, zl, .7), (.013, zl+.020, 1), (.006, zl+.024, .9), (.008, zl+.032, 1), (0, zl+.035, 1)], IRONC, (-L, 0, 0), PLASTER, 12)
        c51_stack(mb, L, 0, zr, 3, BRASS, .012)


def c51_ironbox(mb, R, x, y, w=.58, d=.40, h=.27):
    """Il forziere delle paghe: lamiere di ferro, coperchio bombato, fasce, due cerniere a lingua e un lucchetto. Poggia su due travetti."""
    with put(mb, x, y, 0):
        body, band = '#4A4E4C', '#625A50'
        for s in (-1, 1):
            box(mb, R, (s*w*.32, 0, .024), (.070, d+.05, .048), C51_DARK, 1, bev=.008)
        z = .048
        box(mb, R, (0, 0, z+h/2), (w, d, h), body, 0, bev=.010)
        z1 = z+h
        box(mb, R, (0, 0, z1+.007), (w+.022, d+.022, .026), band, 0, bev=.006)
        box(mb, R, (0, 0, z+.018), (w+.018, d+.018, .034), band, 0, bev=.006)
        zl, up = z1+.018, .085
        arc = lambda v, k=0.: (-(d/2+k)*math.cos(math.pi*v), zl+(up+k)*math.sin(math.pi*v))
        with tint(mb, body):
            sheet(mb, lambda u, v: Vector((w*(u-.5), *arc(v))), 4, 12, PLASTER, lambda u, v: .8+.25*math.sin(math.pi*v), lambda u, v: (.2+.5*u, .2+.5*v))
            for s in (-1, 1):
                V = [(s*w/2, *arc(i/12)) for i in range(13)]
                mb.add(V, [tuple(range(13)) if s < 0 else tuple(range(13))[::-1]], [uv(PLASTER, .3+p[1], .3+p[2]) for p in V], [.85]*13, smooth=False)
        for px in (-w*.36, 0, w*.36):
            for i in range(8):
                a, b = arc(i/8, .004), arc((i+1)/8, .004)
                seg(mb, R, (px, *a), (px, *b), (.050, .010), band, .002)
            box(mb, R, (px, -d/2-.006, z+h/2), (.050, .014, h), band, 2, bev=.003)
            for q in (.16, .50, .84):
                soft(mb, (px, -d/2-.014, z+h*q-.008), (.018, .014, .018), '#8A8078', 2, 0, 8, 6)
        for px in (-w*.18, w*.18):
            for q in (.10, .50):
                soft(mb, (px, -d/2-.012, z+h*q+.005), (.015, .012, .015), '#8A8078', 2, 0, 8, 6)
        box(mb, R, (0, -d/2-.018, z1-.020), (.070, .014, .110), BRASS, 2, bev=.004)                 # la lingua e il lucchetto
        tube(mb, [(-.018, -d/2-.034, z1-.060), (-.018, -d/2-.036, z1-.036), (0, -d/2-.036, z1-.024), (.018, -d/2-.036, z1-.036), (.018, -d/2-.034, z1-.060)], .0048, col='#8A8078', n=7, reg=PLASTER)
        box(mb, R, (0, -d/2-.036, z1-.086), (.062, .024, .058), IRONC, 0, bev=.007)
        soft(mb, (0, -d/2-.050, z1-.094), (.014, .006, .018), BRASS, 2, 0, 8, 6)
        for s in (-1, 1):                                                                          # maniglie ai fianchi
            for q in (-1, 1):
                rod(mb, (s*w/2-s*.004, q*.055, z+h*.62), (s*(w/2+.022), q*.055, z+h*.62), .008, band)
            tube(mb, [(s*(w/2+.018), -.055, z+h*.62), (s*(w/2+.024), -.050, z+h*.36), (s*(w/2+.024), .050, z+h*.36), (s*(w/2+.018), .055, z+h*.62)], .0075, col=IRONC, n=8, reg=PLASTER)


def c51_letter(m, Q):
    """La lettera d'incarico del signore: carta buona, pieghe vive, sigillo di cera sul nastro verde. Undici righe spuntate in rosso."""
    w, d = .200, .270
    fold = lambda y: .010*abs(math.sin(math.pi*(y/d+.5)*1.5+math.pi/2))
    f = lambda u, v: Vector((w*(u-.5), d*(v-.5), .002+fold(d*(v-.5))))
    c = hx('#DCCBA0')
    for flip, dz in ((False, 0), (True, -.0014)):
        sheet(m, lambda u, v, dz=dz: f(u, v)+Vector((0, 0, dz)), 4, 24, PLASTER, lambda u, v: tuple(q*(.86+.14*min(1, 12*min(u, 1-u, v, 1-v))) for q in c), lambda u, v: (.2+.3*u, .2+.4*v), flip=flip)
    lines = [(-.075+.012*(i % 3 == 0), .100-.0145*i, (.130, .145, .120, .140, .108)[i % 5]) for i in range(11)]
    for x, y, L in lines:
        z = .0034+max(fold(y-.002), fold(y+.002))
        c51_stroke(m, [(x+L*q/6, y+.0010*math.sin(9*q+40*y)) for q in range(7)], .0034, z, '#5E4030')
        c51_stroke(m, [(-.092, y+.001), (-.088, y-.003), (-.081, y+.006)], .0026, z, C51_RED)
    for s in (-1, 1):
        V = [(.040+s*.004, -.085), (.048+s*.018, -.150)]
        c51_stroke(m, V, .014, .0145, C51_GREEN)
        c51_stroke(m, [V[1], (V[1][0]+s*.004, -.162)], .012, .0085, C51_GREEN)
    turn(m, [(.024, .010, .6), (.026, .015, .9), (.023, .020, 1), (.017, .0175, .75), (.015, .0205, 1), (0, .0215, 1.05)], C51_RED, (.042, -.090, 0), PLASTER, 20, wob=.08)


def p_c51_ledger_desk(R, w=1.40, d=.62, h=.78):
    """Lo scrittoio delle paghe. In fondo, undici caselle con undici borsellini pieni: le paghe di chi non e' tornato, contate, pesate e mai prese. Il forziere sta sotto, a portata di piede."""
    mb = MB()
    for s in (-1, 1):                                                                              # due fianchi con i piedi lunghi
        x = s*(w/2-.050)
        box(mb, R, (x, -d/2, .030), (.075, d-.02, .060), C51_DARK, 1, bev=.012)
        for y in (-.070, -d+.075):
            box(mb, R, (x, y, .395), (.066, .066, .68), C51_WOOD, 2, bev=.012)
        box(mb, R, (x, -d/2, .695), (.056, d-.16, .080), C51_DARK, 1, bev=.010)
        box(mb, R, (x, -d/2, .260), (.040, d-.17, .055), C51_DARK, 1, bev=.008)
        c51_brace(mb, (x, -d+.105, .50), (x, -d+.120, .62), (x, -d+.235, .670), (1, 0, 0), .040, .040, C51_DARK)
        c51_brace(mb, (x, -.100, .50), (x, -.115, .62), (x, -.230, .670), (1, 0, 0), .040, .040, C51_DARK)
    box(mb, R, (0, -.045, .675), (w-.10, .036, .120), C51_DARK, 0, bev=.008)
    box(mb, R, (0, -.045, .260), (w-.12, .036, .070), C51_DARK, 0, bev=.008)
    box(mb, R, (-.32, -d+.062, .705), (.62, .034, .060), C51_DARK, 0, bev=.008)
    dx = .315                                                                                      # il cassetto a destra, sopra le ginocchia
    for s in (-1, 1):
        box(mb, R, (dx+s*.318, -d/2, .672), (.022, d-.12, .125), C51_DARK, 1, bev=.004)
    box(mb, R, (dx, -d/2+.01, .672), (.60, d-.14, .100), C51_WOOD, 0, bev=.003)
    box(mb, R, (dx, -d+.052, .672), (.605, .026, .112), C51_GREEN, 0, bev=.008)
    for s in (-1, 1):
        c51_knob(mb, dx+s*.17, -d+.040, .672, .016, BRASS)
    for i in range(3):                                                                             # piano di tre assi
        box(mb, R, (0, -d*(i+.5)/3, h-.021), (w+.03, d/3-.003, .042), (C51_WOOD, '#94623A', '#82532F')[i], 0, bev=.008)
    n = 11
    rw = w-.05
    p = (rw-.014)/n
    x0 = -rw/2+.007
    box(mb, R, (0, -.014, h+.095), (rw+.02, .022, .190), C51_DARK, 0, bev=.005)                     # la rastrelliera a undici caselle
    box(mb, R, (0, -.085, h+.011), (rw+.02, .150, .022), C51_DARK, 0, bev=.005)
    box(mb, R, (0, -.030, h+.196), (rw+.04, .060, .018), C51_WOOD, 0, bev=.006)
    for i in range(n+1):
        x = x0+p*i
        box(mb, R, (x, -.078, h+.050), (.011, .118, .062), C51_WOOD, 1, bev=.003)
        box(mb, R, (x, -.040, h+.130), (.011, .040, .120), C51_WOOD, 2, bev=.003)
    for i in range(n):
        x = x0+p*(i+.5)
        box(mb, R, (x, -.0270, h+.152), (.058, .004, .034), C51_PAPER[i % 3], 0, bev=.001)          # il cartellino col nome, sbiadito
        V = [(x-.020, -.0315, h+.151), (x+.018, -.0315, h+.151), (x+.018, -.0315, h+.156), (x-.020, -.0315, h+.156)]
        c51_paint(mb, V, [(0, 1, 2, 3)], [hx('#5E4030')]*4)
        if i != 7:
            c51_purse(mb, R, x, -.095, h+.022, C51_CANVAS[(i*3) % 4], R.uniform(-9, 9), 1.08)
    prop(mb, 'keepsake', 'c51_borsellino', lambda m, Q: c51_purse(m, Q, 0, 0, 0, C51_CANVAS[2], 0, 1.08), x0+p*7.5, -.095, h+.022, 4)
    box(mb, R, (.300, -.400, h+.003), (.50, .330, .008), '#4C6240', 0, bev=.003)                    # sottomano di feltro
    prop(mb, 'chart', 'c51_incarico', c51_letter, .235, -.395, h+.008, 7)
    prop(mb, 'keepsake', 'c51_spillo', c51_pin_loose, .465, -.420, h+.008, 62)
    c51_quill(mb, .600, -.235, h)
    c51_balance(mb, R, -.235, -.345, h, -8)
    for i, (x, y, k, c) in enumerate(((-.420, -.500, 7, BRASS), (-.382, -.508, 5, BRASS), (-.345, -.500, 8, BRASS), (-.402, -.468, 4, COPPER), (-.362, -.468, 6, COPPER))):
        c51_stack(mb, x, y, h, k, c)
    candle(mb, R, -.590, -.300, h, .12)
    c51_ironbox(mb, R, -.300, -.275)
    return mb


def c51_pin_loose(m, Q):
    """Il dodicesimo spillo, tolto dalla scatola e gia' pronto col suo nastro: per chi sale domani."""
    with put(m, -.060, 0, .0115, 0, 0, 90):
        rod(m, (0, 0, 0), (0, 0, .125), .0024, C51_PIN, .0024, 6)
        soft(m, (0, 0, .117), (.023, .023, .022), C51_RED, 2, 0, 12, 8)
    c = C51_RED
    c51_stroke(m, [(.040, .000), (.034, .022), (.018, .040), (-.006, .046), (-.030, .058)], .015, .0040, c)
    c51_stroke(m, [(.042, .002), (.048, .026), (.040, .050), (.046, .074)], .015, .0052, c)
    soft(m, (.041, 0, .002), (.014, .012, .017), c, 2, 0, 9, 6)


# ==================================================================== la parete delle fette
def c51_slice(mb, x, z, r, t, cuts, seed, age=0., red=False):
    """Fetta di cedro appesa: anelli veri, corteccia a scaglie, tacche incise nell'orlo. age 1 = vecchia e scurita, 0 = appena segata."""
    n = max(18, min(56, int(r*240)))
    rings = max(3, min(15, int(r*52)))
    marks = [math.pi/2+(i-(cuts-1)/2)*(.34 if cuts > 5 else .50)+.42*(1 if i >= cuts/2 else -1) for i in range(cuts)]    # ai lati del foro
    dent = min(.022, r*.24)
    if cuts:                                                                                       # la griglia ha un vertice esatto su ogni tacca
        angs = {round(6.2832*i/n, 5) for i in range(n)}
        wd = min(.13, .010/r)
        angs = {a for a in angs if all(abs((a-m+math.pi) % 6.2832-math.pi) > wd*1.3 for m in marks)}
        angs |= {round((m+q) % 6.2832, 5) for m in marks for q in (-wd, 0, wd)}
        angs = sorted(angs)
    else:
        angs = [6.2832*i/n for i in range(n)]
    n = len(angs)
    near = lambda a: any(abs((a-m+math.pi) % 6.2832-math.pi) < 1e-3 for m in marks)
    rim = [r*(1+.030*math.sin(3*a+seed)+.018*math.sin(5*a+2*seed)+.012*math.sin(11*a+seed))-(dent if near(a) else 0) for a in angs]
    y1 = -.012-t
    old = hx('#4A3022')
    heart, pale = d42_mix(hx('#B4583A'), old, .60*age), d42_mix(hx('#DDB478'), old, .60*age)
    thin = {}                                                                                      # stagioni: legno chiaro, poi un filo scuro
    qs = []
    for j in range(rings):
        for e, dark in ((.62, 1.), (.86, .55)):
            q = .955*((j+e)/rings)**.92
            qs.append(q)
            thin[q] = dark
    qs += [.955, 1.]

    def col(q, a):
        if q > .97:
            return hx('#5A3626')
        w = d42_mix(heart, pale, c51_smooth((q-.50)/.26))
        crack = .62 if q > .25 and abs((a-seed) % 2.0944-.9) < .06 and r > .09 else 1.             # spacchi del legno che asciuga
        return tuple(k*thin.get(q, 1.)*crack*(1+.05*math.sin(23*a+9*q)) for k in w)

    V, K = [(x, y1, z)], [col(0, 0)]
    for q in qs:
        for a, e in zip(angs, rim):
            V.append((x+q*e*math.cos(a), y1+(.004 if q == 1. else 0), z+q*e*math.sin(a)))
            c = col(q, a)
            K.append(tuple(k*.55 for k in (hx(C51_RED) if red else c)) if near(a) and q > .9 else c)
    F = [(0, 1+i, 1+(i+1) % n) for i in range(n)]
    F += [(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, len(qs)) for i in range(n)]
    c51_paint(mb, V, F, K)
    V, K = [], []                                                                                  # la corteccia sul bordo
    for y in (y1+.004, y1+t*.5, -.012):
        for i, (a, e) in enumerate(zip(angs, rim)):
            k = 1.012 if y == y1+t*.5 else 1.
            V.append((x+k*e*math.cos(a), y, z+k*e*math.sin(a)))
            c = hx(C51_RED) if red and near(a) else hx('#7A4A34')
            K.append(tuple(q*(1.0 if i % 2 else .62) for q in c))
    c51_paint(mb, V, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(2) for i in range(n)], K)
    if red:                                                                                        # minio dentro le undici tacche: un cuneo pieno
        for m in marks:
            e = min(rim[i] for i, a in enumerate(angs) if near(a))-.004
            P = [(e, 0), (r*.985, -.026/r*.5), (r*.985, .026/r*.5)]
            W = [(x+q*math.cos(m+s), y1-.0022, z+q*math.sin(m+s)) for q, s in P]
            c51_paint(mb, W, [(0, 1, 2)], [hx(C51_RED)]*3)


def c51_hang(mb, x, z0, z1, y):
    """Cordino doppio dal piolo (o dalla fetta sopra) al foro della fetta sotto."""
    for s in (-1, 1):
        rod(mb, (x+s*.007, y+.004, z0), (x+s*.002, y, z1), .0026, C51_CORD, n=5)
    soft(mb, (x, y-.001, z1-.007), (.014, .010, .014), '#4A3024', 2, 0, 8, 6)


def p_c51_tally_wall(R, w=1.52, h=.82):
    """La parete dei conti: una fetta per ogni cedro abbattuto. A sinistra quelle dei nonni, piccole, scure, prese dal bosco giovane; a destra l'ultima, larga come un tavolo, chiara di sega e con undici tacche rosse. Origine in basso al centro, da appendere a quota 1,10."""
    mb = MB()
    box(mb, R, (0, -.022, h-.050), (w, .044, .090), C51_DARK, 0, bev=.012)
    box(mb, R, (0, -.030, h+.004), (w+.03, .062, .020), C51_WOOD, 0, bev=.007)
    columns = ((.040, 6, 1., 1), (.053, 5, .85, 1), (.071, 4, .65, 2), (.096, 3, .42, 2), (.134, 2, .18, 3))
    x = -w/2+.012
    zp = h-.050
    for ci, (r, k, age, cuts) in enumerate(columns):
        x += r+.006
        rod(mb, (x, -.036, zp), (x, -.086, zp+.006), .009, C51_LIGHT, .011, 9, W_PAINT[1])
        t = .020+.012*ci/2
        pitch = 2*r+.014
        z = zp-.040-r
        prev = zp
        for i in range(k):
            q = r*(1-.05*((i*7+ci) % 3))
            c51_slice(mb, x+.004*math.sin(5*i+ci), z, q, t, 1+(cuts+i) % (cuts+1), ci*3.1+i*1.7, min(1, age+.05*((i*5) % 3)))
            c51_hang(mb, x, prev, z+q*.70, -.012-t-.002)
            prev = z-q*.72
            z -= pitch
        x += r+.008
    r = .300
    x += r+.006
    z = .056+r
    box(mb, R, (x, -.045, .022), (.46, .090, .044), C51_DARK, 0, bev=.010)                          # l'ultima fetta pesa: poggia su una mensola
    for s in (-1, 1):
        box(mb, R, (x+s*.165, -.048, .062), (.055, .088, .046), C51_WOOD, 1, bev=.010)
        rod(mb, (x+s*.05, -.036, zp), (x+s*.05, -.100, zp+.008), .012, C51_LIGHT, .014, 10, W_PAINT[1])
        tube(mb, [(x+s*.05, -.082, zp+.010), (x+s*.045, -.086, zp-.060), (x+s*.040, -.080, z+r*.72)], .0062, col=C51_CORD, n=7, reg=PLASTER)
        soft(mb, (x+s*.040, -.077, z+r*.72-.012), (.026, .016, .024), '#4A3024', 2, 0, 9, 6)
    c51_slice(mb, x, z, r, .060, 11, 2.2, 0., True)
    for a, q, s in ((-.9, .80, 1.), (-1.35, .88, .8), (-2.2, .84, .9), (.15, .86, .7)):             # resina ancora fresca
        px, pz = x+r*q*math.cos(a), z+r*q*math.sin(a)
        soft(mb, (px, -.074, pz-.030*s), (.013*s, .010, .040*s), '#D08A24', 2, .05, 8, 7)
    return mb
