# ---------- Scrivenhold, quartiere ovest: mercato dei libri (quattro bancarelle, carretto) e montacarichi dei libri (tavola 6).
# Fronte verso -Y, origine a terra al centro dell'impronta, metri (Wren 1,70 x 0,70).
WB_WOOD, WB_DARK, WB_LIGHT, WB_PAPER = '#7A5236', '#5A3B28', '#A8764A', '#E9DDC0'
WB_RED, WB_BLUE, WB_CREAM, WB_GOLD = '#A3322C', '#2C4684', '#E8D5A8', '#C9A050'
WB_COVERS = ('#8C2F2F', '#2F4A6E', '#4F6B4A', '#7A5A34', '#B0883E', '#6E3E62', '#2E6A70', '#A4512C', '#4A3A30')

def wb_box(mb, x0, x1, y0, y1, z0, z1, k=1., r=PLASTER, sides='fblrtu'):
    """Parallelepipedo a spigolo vivo nel colore corrente (libri, pagine, piccole parti)."""
    P_ = {'f': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 1.), 'b': ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], .8),
          'l': ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], .88), 'r': ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], .88),
          't': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 1.1), 'u': ([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], .55)}
    for s in sides:
        pts, q = P_[s]; quad(mb, pts, r, q*k, [(.2, .2), (.6, .2), (.6, .6), (.2, .6)])

def wb_book(mb, R, x, y, z, w=.30, d=.22, h=.06, rz=0, col=None, rx=0, ry=0):
    """Libro coricato: piatti di cuoio, blocco di pagine rientrato, dorso verso -Y con due filetti dorati. Base a z."""
    col = col or R.choice(WB_COVERS); c = min(.012, h*.22)
    with put(mb, x, y, z, rz, rx, ry):
        if C.lod == 2:
            with tint(mb, col): wb_box(mb, -w/2, w/2, -d/2, d/2, 0, h, sides='fblrt')
            return
        with tint(mb, WB_PAPER): wb_box(mb, -w/2+.012, w/2-.012, -d/2+.01, d/2-.012, c, h-c, sides='blr', k=R.uniform(.9, 1.05))
        with tint(mb, col):
            wb_box(mb, -w/2, w/2, -d/2, d/2, 0, c, sides='fblrtu'); wb_box(mb, -w/2, w/2, -d/2, d/2, h-c, h, sides='fblrtu')
            wb_box(mb, -w/2, w/2, -d/2, -d/2+.018, c, h-c, sides='fblr')
        if C.lod == 0:
            with tint(mb, WB_GOLD):
                for t in (-.3, .3): wb_box(mb, t*w-.008, t*w+.008, -d/2-.003, -d/2, .004, h-.004, sides='f')

def wb_stack(mb, R, x, y, z, n, w=.30, d=.22, jit=14, rz=0):
    """Pila di libri di misure diverse; restituisce la quota in cima."""
    for i in range(n):
        h = R.uniform(.045, .085); k = 1-.25*i/max(1, n)*R.random()
        wb_book(mb, R, x+R.uniform(-.015, .015), y+R.uniform(-.015, .015), z, w*k*R.uniform(.9, 1.08), d*k*R.uniform(.9, 1.08), h, rz+R.uniform(-jit, jit)); z += h
    return z

def wb_row(mb, R, x0, x1, y, z, hmax=.30, d=.20, lean=True):
    """Fila di libri in piedi col dorso verso -Y, con qualche vuoto e qualche libro appoggiato."""
    x = x0
    while x < x1-.05:
        t = R.uniform(.045, .085)*L3(1, 1.3, 2.6); h = hmax*R.uniform(.70, 1.); col = R.choice(WB_COVERS)
        if x+t > x1: break
        if lean and R.random() < .06 and x+h*.5 < x1:
            a = 24
            with put(mb, x+h*math.sin(math.radians(a)), y, z, 0, 0, -a), tint(mb, col): wb_box(mb, 0, t, -d/2, d/2, 0, h, sides='fblrt')
            x += h*math.sin(math.radians(a))+t+.03; continue
        dy = R.uniform(-.015, .015); dd = d*R.uniform(.85, 1.)
        with tint(mb, col): wb_box(mb, x+.002, x+t-.002, y-dd/2+dy, y+dd/2+dy, z, z+h, sides='flrt' if C.lod else 'flr')
        if C.lod < 2:
            with tint(mb, WB_PAPER): quad(mb, [(x+.008, y-dd/2+dy+.015, z+h+.002), (x+t-.008, y-dd/2+dy+.015, z+h+.002), (x+t-.008, y+dd/2+dy, z+h+.002), (x+.008, y+dd/2+dy, z+h+.002)], PLASTER, 1.)
        if C.lod == 0:
            with tint(mb, WB_GOLD):
                for q in (.72, .86) if R.random() < .7 else (.3,): wb_box(mb, x+.004, x+t-.004, y-dd/2+dy-.003, y-dd/2+dy, z+h*q, z+h*q+.012, sides='f')
        x += t

def wb_open_book(mb, R, x, y, z, s=1., rz=0):
    """Libro aperto su un leggio basso."""
    with put(mb, x, y, z, rz, s=s):
        with tint(mb, WB_DARK): wb_box(mb, -.24, .24, -.17, .17, 0, .025)
        for sg in (-1, 1):
            f = lambda u, v, sg=sg: Vector((sg*.23*u, -.15+.30*v, .045+.05*math.sin(math.pi*min(1, u*1.15))*(1-.5*u)+.02*(v-.5)))
            with tint(mb, WB_PAPER): sheet(mb, f, L3(6, 3, 2), 1, PLASTER, lambda u, v: .75+.3*min(1, u*3), flip=sg < 0)
            if C.lod == 0:
                with tint(mb, '#6A5848'):
                    for i in range(6):
                        v = .14+.14*i; a, b = f(.2, v)+Vector((0, 0, .004)), f(.82, v)+Vector((0, 0, .004)); quad(mb, [a, b, b+Vector((0, .010, 0)), a+Vector((0, .010, 0))][::sg], PLASTER, 1.)

def wb_scroll(mb, R, a, b, r=.035, col=WB_PAPER):
    """Rotolo di pergamena tra due punti, con nastro."""
    a, b = Vector(a), Vector(b)
    with tint(mb, col): log(mb, R, a, b, r, r, wob=.02, seg=1)
    if C.lod < 2:
        m = a.lerp(b, .46); n = a.lerp(b, .56)
        with tint(mb, R.choice((WB_RED, WB_BLUE, '#4F6B4A'))): log(mb, R, m, n, r*1.09, r*1.09, wob=0, seg=1, ends=(0, 0))

def wb_crate(mb, R, x, y, z, w=.60, d=.45, h=.36, rz=0, fill='books'):
    """Cassa a doghe con montanti d'angolo; fill: books (dorsi in su), scrolls, closed."""
    with put(mb, x, y, z, rz):
        with tint(mb, WB_DARK):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*(w/2-.02), sy*(d/2-.02), h/2), (.055, .055, h), long=2)
        for i, q in enumerate((.17, .50, .83)):
            with tint(mb, WB_LIGHT if i % 2 else WB_WOOD):
                for sg in (-1, 1):
                    plank(mb, R, (0, sg*(d/2+.004), h*q), (w, .022, h*.29)); plank(mb, R, (sg*(w/2+.004), 0, h*q), (.022, d-.04, h*.29), long=1)
        with tint(mb, '#3A2A20'): quad(mb, [(-w/2, -d/2, .06), (w/2, -d/2, .06), (w/2, d/2, .06), (-w/2, d/2, .06)], PLASTER, 1.)
        if fill == 'books':
            for yy in (-d*.20, d*.20): wb_row(mb, R, -w/2+.05, w/2-.04, yy, h*.45, h*.78, d*.34)
        elif fill == 'scrolls':
            for i in range(L3(14, 8, 4)):
                px, py = R.uniform(-w*.32, w*.32), R.uniform(-d*.28, d*.28); wb_scroll(mb, R, (px, py, .08), (px+R.uniform(-.1, .1), py+R.uniform(-.08, .08), h+R.uniform(.08, .28)), .032)
        else:
            with tint(mb, WB_WOOD):
                for i in range(3): plank(mb, R, (0, lerp(-d/2, d/2, (i+.5)/3), h+.012), (w+.03, d/3-.008, .028))
        if C.lod == 0:
            with tint(mb, KIRON):
                for sx in (-1, 1):
                    for q in (.06, .94): wb_box(mb, sx*(w/2-.035)-.03, sx*(w/2-.035)+.03, -d/2-.022, -d/2-.014, h*q-.018, h*q+.018, sides='flrtu')

def wb_bundle(mb, R, x, y, z, n=4, rz=0):
    """Pila di libri legata con lo spago."""
    top = wb_stack(mb, R, x, y, z, n, .28, .21, 3, rz)
    if C.lod < 2:
        with put(mb, x, y, z, rz), tint(mb, '#B8945C'):
            h = top-z+.006; wb_box(mb, -.008, .008, -.115, .115, h-.008, h); wb_box(mb, -.008, .008, -.118, -.11, 0, h); wb_box(mb, -.15, .15, -.008, .008, h-.006, h+.002); wb_box(mb, -.152, -.144, -.008, .008, 0, h)

def wb_beam(mb, R, p, q, r=.05, col=WB_WOOD, ends=(1, 1)):
    with tint(mb, col): log(mb, R, p, q, r, r*.93, wob=.06, ends=ends)

def wb_counter(mb, R, x0, x1, y0, y1, z=.92, col=WB_WOOD, panels=True):
    """Banco: piano di assi che sporge, fronte a specchiature con cornici, fianchi chiusi."""
    w = x1-x0
    with tint(mb, col):
        n = 3
        for i in range(n): plank(mb, R, ((x0+x1)/2, lerp(y0-.08, y1+.04, (i+.5)/n), z-.035), (w+.14, (y1-y0+.12)/n-.01, .07))
    m = max(2, round(w/.55))
    with tint(mb, WB_DARK):
        for i in range(m+1): plank(mb, R, (lerp(x0+.05, x1-.05, i/m), y0, (z-.07)/2), (.09, .09, z-.07), long=2)
        for q in (.10, z-.14): plank(mb, R, ((x0+x1)/2, y0, q), (w-.04, .075, .09))
        for x in (x0+.05, x1-.05): plank(mb, R, (x, y1-.05, (z-.07)/2), (.09, .09, z-.07), long=2); plank(mb, R, (x, (y0+y1)/2, z-.14), (.075, y1-y0, .09), long=1)
    if panels:
        with tint(mb, WB_LIGHT):
            for i in range(m):
                a, b = lerp(x0+.05, x1-.05, i/m)+.05, lerp(x0+.05, x1-.05, (i+1)/m)-.05; k = L3(3, 2, 1)
                for j in range(k): plank(mb, R, (lerp(a, b, (j+.5)/k), y0+.03, (z-.07)/2), ((b-a)/k-.006, .03, z-.22), long=2)
                if C.lod == 0:
                    with tint(mb, WB_DARK): rod(mb, R, (a, y0+.005, .16), (b, y0+.005, z-.20), .012)
            for x, sg in ((x0+.04, -1), (x1-.04, 1)):
                for j in range(3): plank(mb, R, (x, (y0+y1)/2, .15+.24*j), (.03, y1-y0-.1, .22), long=1)

def wb_pennant(mb, R, x, y, z, h=.75, w=.30, col=WB_RED):
    """Stendardino a coda con il libro chiaro, appeso a un'asta."""
    with tint(mb, KIRON): rod(mb, R, (x-w/2-.06, y, z), (x+w/2+.06, y, z), .016)
    out = [(-w/2, 0), (w/2, 0), (w/2, -h), (0, -h+.14), (-w/2, -h)]
    for s_, k in ((-1, 1.), (1, .75)):
        P_ = [(x+a, y+.008*s_, z+b-.02) for a, b in out]
        with tint(mb, col): quad(mb, P_[::-1] if s_ > 0 else P_, PLASTER, k, [(.1, .1), (.8, .1), (.8, .8), (.5, .5), (.1, .8)][::-1 if s_ > 0 else 1])
        with tint(mb, WB_CREAM):
            for sg in (-1, 1):
                p = [(x+sg*.008, z-h*.34), (x+sg*w*.32, z-h*.29), (x+sg*w*.32, z-h*.45), (x+sg*.008, z-h*.50)]
                p = [(a, y+.018*s_, b) for a, b in p]
                quad(mb, p if (sg > 0) != (s_ < 0) else p[::-1], PLASTER, k)
    if C.lod < 2:
        with tint(mb, WB_GOLD):
            for a, b in zip(out, out[1:]+out[:1]): rod(mb, R, (x+a[0], y, z+a[1]-.02), (x+b[0], y, z+b[1]-.02), .010)

def wb_stool(mb, R, x, y):
    with put(mb, x, y, 0):
        with tint(mb, WB_WOOD): lathe(mb, [(0, .44, .8), (.17, .44, 1), (.19, .50, 1.1), (0, .51, 1)], WOODS[1], n=L3(10, 7, 5))
        for i in range(3): a = 2.1*i+.5; wb_beam(mb, R, (.19*math.cos(a), .19*math.sin(a), 0), (.08*math.cos(a), .08*math.sin(a), .46), .028, WB_DARK)

def wb_lamp(mb, R, x, y, z):
    """Lanterna quadrata dei lampionai appesa a un palmo di catena."""
    lst_hung(mb, R, x, y, z+.06, .07, .66)

@contextmanager
def wb_clean(mb):
    """Stoffe tese: senza le toppe e le scrostature che il kit mette sui muri."""
    f0 = len(mb.f)
    try: yield
    finally: SKIP.append((f0, len(mb.f)))

# ---------- bancarella A: padiglione rosso su quattro pali, banco di libri e leggio
def wb_stall_a(R):
    mb = MB(); X, Y = 1.35, .80
    for sx in (-1, 1):
        wb_beam(mb, R, (sx*X, -Y, 0), (sx*X, -Y, 2.30), .062); wb_beam(mb, R, (sx*X, Y, 0), (sx*X, Y, 2.78), .062)
        wb_beam(mb, R, (sx*X, Y, 2.68), (sx*X, -Y-.12, 2.22), .040, WB_DARK)
        for y, z in ((-Y, 2.23), (Y, 2.68)): wb_beam(mb, R, (sx*X, y, z-.48), (sx*(X-.42), y, z-.02), .032, WB_DARK)
        with tint(mb, KIRON):
            for y, z in ((-Y, 2.31), (Y, 2.79)): lathe(mb, [(.085, 0, .8), (.05, .08, 1.1), (0, .16, 1)], IRON, (sx*X, y, z), n=L3(8, 6, 4))
    for y, z in ((-Y, 2.24), (Y, 2.70)): wb_beam(mb, R, (-X-.14, y, z), (X+.14, y, z), .045, WB_DARK)
    with wb_clean(mb): canopy(mb, R, 2*X+.44, 2*Y+.20, 2.84, 2.36, WB_RED, WB_CREAM, 9)
    wb_counter(mb, R, -X+.08, X-.08, -Y+.02, -.12, .92)
    z = .92
    for x, n in ((-1.02, 5), (-.68, 3), (.98, 6), (.64, 2)): wb_stack(mb, R, x, -.34+R.uniform(-.06, .08), z, n, rz=R.uniform(-10, 10))
    wb_open_book(mb, R, .08, -.50, z, 1.05, 4)
    with tint(mb, WB_DARK): wb_box(mb, -.44, .52, -.27, -.14, z, z+.03)
    wb_row(mb, R, -.43, .51, -.205, z+.03, .28, .15)
    for i in range(3): wb_scroll(mb, R, (-.50+.02*i, -.66+.07*i, z+.035+.004*i), (-.24, -.58+.07*i, z+.035), .032)
    # scaffale di fondo aperto
    with tint(mb, WB_DARK):
        for x in (-1.22, 0, 1.22): plank(mb, R, (x, Y-.10, .92), (.07, .28, 1.84), long=2)
        for zz in (.12, .62, 1.12, 1.62): plank(mb, R, (0, Y-.10, zz), (2.50, .30, .05))
    for zz in (.145, .645, 1.145, 1.645):
        for a, b in ((-1.17, -.05), (.05, 1.17)):
            if zz == 1.645 and a < 0: wb_stack(mb, R, -.85, Y-.10, zz, 3); wb_stack(mb, R, -.40, Y-.10, zz, 2); continue
            wb_row(mb, R, a, b, Y-.11, zz, .40, .21)
    with tint(mb, WB_BLUE):
        with put(mb, 0, Y+.075, 2.66): cloth(mb, R, 2.62, .80, WB_BLUE, .05)
    wb_lamp(mb, R, -.72, -Y-.03, 2.20); wb_lamp(mb, R, .72, -Y-.03, 2.20)
    wb_pennant(mb, R, -X-.30, -Y, 2.16, .80, .30)
    wb_beam(mb, R, (-X, -Y, 2.18), (-X-.52, -Y, 2.18), .022, WB_DARK)
    wb_crate(mb, R, X+.45, -.30, 0, .58, .46, .38, 8); wb_bundle(mb, R, X+.45, -.32, .41, 3, -12)
    wb_crate(mb, R, -X-.42, .34, 0, .55, .44, .40, -6, 'scrolls')
    wb_stack(mb, R, -X-.40, -.45, 0, 8, .36, .27, 22); wb_stack(mb, R, -X-.08, -.98, 0, 4, .32, .24, 30)
    wb_stool(mb, R, .62, .30)
    tufts_at(mb, R, -X, X, Y-.05, Y+.05, 0, L3(5, 3, 1))
    return mb, [((-X-.07, -Y-.07, 0), (X+.07, -.06, .93)), ((-X-.07, Y-.27, 0), (X+.07, Y+.10, 1.9)), ((-X-.72, .10, 0), (-X-.12, .60, .45)), ((-X-.62, -.64, 0), (-X-.20, -.26, .5)), ((X+.14, -.56, 0), (X+.77, -.04, .65))]

# ---------- bancarella B: libreria alta col telone blu drappeggiato e banco in avanti
def wb_tarp(mb, R, x0, x1, pts, col, k=10, scal=.13):
    """Telone drappeggiato: pts = profilo (y, z) dal fronte al retro, pieghe lungo X, frangia a smerli davanti e sui fianchi."""
    def f(u, t):
        i = min(int(t*(len(pts)-1)), len(pts)-2); q = t*(len(pts)-1)-i; y, z = lerp(pts[i][0], pts[i+1][0], q), lerp(pts[i][1], pts[i+1][1], q)
        return Vector((lerp(x0, x1, u), y, z-.09*math.sin(math.pi*q)*(.6+.4*math.sin(u*9+i))-.035*math.sin(u*math.pi*6)*(1-.5*t)))
    for fl in (False, True):
        with tint(mb, col): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .016 if fl else 0)), L3(18, 10, 4), L3(12, 6, 2), PLASTER, lambda u, v: (.66 if fl else 1.)*(.86+.14*math.sin(u*math.pi*6+1.2))*(1-.08*math.sin(v*11)), lambda u, v: (.20+.14*u, .55+.10*v), flip=fl)
    for i in range(k):
        a, b = f(i/k, 0), f((i+1)/k, 0); m = f((i+.5)/k, 0)
        g = [a, a-Vector((0, 0, scal*.6)), m-Vector((0, 0, scal)), b-Vector((0, 0, scal*.6)), b]
        with tint(mb, col if i % 2 else '#22386A'):
            quad(mb, g, PLASTER, 1., [(.1, .5), (.1, .3), (.2, .1), (.3, .3), (.3, .5)]); quad(mb, [p+Vector((0, .012, 0)) for p in g][::-1], PLASTER, .7, [(.3, .5), (.3, .3), (.2, .1), (.1, .3), (.1, .5)])
    with tint(mb, WB_GOLD): cord(mb, [f(u/16, 0)+Vector((0, -.008, 0)) for u in range(17)], .016, WB_GOLD)

def wb_stall_b(R):
    mb = MB(); X, Y = 1.45, .85
    for sx in (-1, 1):
        x = sx*X
        wb_beam(mb, R, (x, -Y, 0), (x, -Y, 2.24), .070); wb_beam(mb, R, (x, Y, 0), (x, Y, 2.66), .070)
        wb_beam(mb, R, (x, -Y-.1, 2.20), (x, .10, 2.90), .042, WB_DARK); wb_beam(mb, R, (x, .10, 2.90), (x, Y+.08, 2.62), .042, WB_DARK)
        wb_beam(mb, R, (x, .10, 1.95), (x, .10, 2.88), .045, WB_DARK); wb_beam(mb, R, (x, Y, 2.0), (x, -Y, 2.0), .040, WB_DARK)
        for y in (-Y, Y):
            with tint(mb, '#A9A49A'): lbox(mb, x-.13, x+.13, y-.13, y+.13, -.02, .11, .95)
    for y, z in ((-Y, 2.20), (.10, 2.90), (Y, 2.62)): wb_beam(mb, R, (-X-.12, y, z), (X+.12, y, z), .048, WB_DARK)
    with wb_clean(mb): wb_tarp(mb, R, -X-.18, X+.18, [(-Y-.22, 2.20), (.10, 2.99), (Y+.14, 2.66), (Y+.20, 2.20)], WB_BLUE)
    # libreria alta di fondo
    with tint(mb, WB_WOOD):
        for x in (-1.36, -.46, .46, 1.36): plank(mb, R, (x, Y-.14, 1.02), (.075, .34, 2.02), long=2)
        for i in range(12): plank(mb, R, (-1.265+.23*i, Y+.045, 1.02), (.222, .025, 2.0), long=2)
    zs = (.10, .56, 1.02, 1.48, 1.94)
    with tint(mb, WB_DARK):
        for z in zs: plank(mb, R, (0, Y-.15, z), (2.80, .36, .05))
        plank(mb, R, (0, Y-.17, 2.04), (2.92, .42, .09))
    for j, z in enumerate(zs[:-1]):
        for k, (a, b) in enumerate(((-1.31, -.51), (-.41, .41), (.51, 1.31))):
            if (j, k) == (1, 1):
                for i in range(6): wb_scroll(mb, R, (-.28+.11*i+(0 if i < 4 else -.38), Y-.30, z+.07+(0 if i < 4 else .09)), (-.28+.11*i+(0 if i < 4 else -.38), Y-.04, z+.07+(0 if i < 4 else .09)), .045)
            elif (j, k) == (2, 0): wb_stack(mb, R, -1.10, Y-.17, z+.025, 4, .32, .24); wb_row(mb, R, -.90, b, Y-.17, z+.025, .38, .22)
            else: wb_row(mb, R, a, b, Y-.17, z+.025, .39, .23)
    # banco
    wb_counter(mb, R, -1.05, .85, -Y+.04, -.22, .90, WB_LIGHT)
    for x, n in ((-.86, 6), (-.50, 4), (.64, 3)): wb_stack(mb, R, x, -.52+R.uniform(-.06, .06), .90, n)
    with tint(mb, WB_DARK):                                                                          # leggio inclinato con tre libri di piatto
        with put(mb, .08, -.52, .99, 0, 24): wb_box(mb, -.40, .40, -.18, .18, -.02, 0)
    for i, x in enumerate((-.22, .10, .40)): wb_book(mb, R, x, -.52, .995, .24, .30, .045, R.uniform(-3, 3), rx=24)
    wb_bundle(mb, R, -.45, -.62, 0, 5, 10); wb_bundle(mb, R, .30, -.55, 0, 3, -20)
    wb_lamp(mb, R, -.55, -Y-.02, 2.17); wb_lamp(mb, R, .95, -Y-.02, 2.17)
    wb_pennant(mb, R, -X-.36, -Y, 1.98, .92, .34); wb_pennant(mb, R, X+.36, -Y, 1.98, .92, .34)
    for sx in (-1, 1): wb_beam(mb, R, (sx*X, -Y, 2.0), (sx*(X+.60), -Y, 2.0), .024, WB_DARK)
    sack(mb, R, 1.18, -.50, .9); wb_crate(mb, R, X+.40, .25, 0, .50, .60, .42, 4, 'closed'); wb_crate(mb, R, X+.42, .28, .45, .46, .50, .32, -14)
    wb_stack(mb, R, -X-.34, .50, 0, 10, .34, .26, 18); wb_stack(mb, R, -X-.38, .14, 0, 6, .36, .27, 25)
    tufts_at(mb, R, -X, X, Y+.02, Y+.1, 0, L3(5, 3, 1))
    return mb, [((-X-.1, Y-.34, 0), (X+.1, Y+.1, 2.08)), ((-1.12, -Y-.04, 0), (.92, -.17, .92)), ((X-.07, -Y-.07, 0), (X+.07, -Y+.07, 2.2)), ((-X-.07, -Y-.07, 0), (-X+.07, -Y+.07, 2.2)), ((X+.12, -.06, 0), (X+.68, .57, .8)), ((-X-.56, .0, 0), (-X-.14, .66, .7))]

# ---------- bancarella C: ombrellone tondo a spicchi, banco a giro e torretta di libri
def wb_stall_c(R):
    mb = MB(); n = 12; r0 = 1.70; z0, z1 = 2.28, 3.28
    with tint(mb, '#A9A49A'):
        lathe(mb, [(0, -.02, .7), (.42, -.02, .8), (.40, .09, 1.), (.30, .10, 1.1), (.27, .20, .9), (0, .20, 1.)], PLASTER, n=L3(12, 8, 6))
    wb_beam(mb, R, (0, 0, .15), (0, 0, 3.30), .075)
    col = ('#2E6A70', WB_CREAM, '#C08A34', WB_CREAM)
    def rim(a): return Vector((r0*math.cos(a), r0*math.sin(a), z0))
    top = Vector((0, 0, z1))
    for i in range(n):
        a, b = 2*math.pi*i/n-math.pi/2-math.pi/n, 2*math.pi*(i+1)/n-math.pi/2-math.pi/n; pa, pb = rim(a), rim(b)
        def f(u, v, pa=pa, pb=pb):
            p = pa.lerp(pb, u).lerp(top, v); p.z -= .15*math.sin(math.pi*v)+.07*math.sin(math.pi*u)*(1-v); return p
        for fl in (False, True):
            with wb_clean(mb), tint(mb, col[i % 4]): sheet(mb, lambda u, v: f(u, v)-Vector((0, 0, .014 if fl else 0)), L3(5, 3, 1), L3(6, 4, 2), PLASTER, lambda u, v: (.68 if fl else 1.)*(.9+.1*math.sin(math.pi*u)), lambda u, v: (.20+.08*u, .55+.12*v), flip=fl)
        m = f(.5, 0); g = [pa, pa-Vector((0, 0, .12)), m-Vector((0, 0, .22)), pb-Vector((0, 0, .12)), pb]
        out = Vector((m.x, m.y, 0)).normalized()*.012
        with tint(mb, WB_RED if i % 2 else col[i % 4]):
            quad(mb, g, PLASTER, 1., [(.1, .5), (.1, .3), (.2, .1), (.3, .3), (.3, .5)]); quad(mb, [p-out for p in g][::-1], PLASTER, .7, [(.3, .5), (.3, .3), (.2, .1), (.1, .3), (.1, .5)])
        cord(mb, [f(0, v/6)+Vector((0, 0, .012)) for v in range(7)], .018, WB_GOLD)
        wb_beam(mb, R, (0, 0, 2.42), tuple(pa*.97+Vector((0, 0, -.04))), .022, WB_DARK)
        if C.lod == 0:
            with tint(mb, WB_GOLD): lathe(mb, [(0, -.07, .8), (.035, -.035, 1), (.012, 0, 1), (0, .01, 1)], PLASTER, (pa.x, pa.y, pa.z-.11), n=6)
    with tint(mb, WB_GOLD): lathe(mb, [(.14, -.03, .7), (.08, .08, 1.1), (.03, .12, .9), (.08, .20, 1.2), (.02, .30, 1), (0, .48, 1.1)], PLASTER, (0, 0, z1), n=L3(10, 7, 5))
    # banco ottagonale aperto dietro
    ri, ro = .70, 1.18; ang = lambda i: math.radians(-90+45*i)
    for i in (-2, -1, 0, 1, 2):
        a = ang(i); L = 2*ro*math.tan(math.pi/8)
        with put(mb, ro*math.cos(a)*.93, ro*math.sin(a)*.93, 0, math.degrees(a)+90):
            wb_counter(mb, R, -L/2*.92, L/2*.92, -.02, .38, .88, WB_WOOD)
            if i == 0: wb_open_book(mb, R, 0, .12, .88, 1.1)
            elif i % 2: wb_stack(mb, R, -.20, .16, .88, 4); wb_stack(mb, R, .17, .12, .88, 2)
            else:
                with tint(mb, WB_DARK): wb_box(mb, -.34, .34, .14, .28, .88, .905)
                wb_row(mb, R, -.33, .33, .21, .905, .26, .15)
    # torretta di libri attorno al palo
    for z, rr in ((.95, .42), (1.40, .34), (1.80, .26)):
        with tint(mb, WB_DARK): lathe(mb, [(0, -.035, .7), (rr, -.035, .9), (rr+.02, 0, 1.1), (0, .002, 1)], WOODS[1], (0, 0, z), n=L3(16, 10, 8))
        k = L3(8, 6, 4) if rr > .3 else L3(6, 5, 4)
        for i in range(k):
            a = 360*i/k+z*40
            with put(mb, 0, 0, z, a): wb_row(mb, R, -rr*.36, rr*.36, -rr*.72, .004, .27 if z < 1.7 else .22, rr*.42, False)
    for x, y in ((-.55, .45), (.50, .55)): wb_crate(mb, R, x, y, 0, .52, .42, .34, R.uniform(-25, 25), 'scrolls' if x > 0 else 'books')
    wb_stack(mb, R, .02, .62, 0, 9, .34, .26, 24); wb_bundle(mb, R, -.02, .95, 0, 4, 30)
    wb_lamp(mb, R, -.92, -.92, 2.22); wb_lamp(mb, R, .92, -.92, 2.22)
    wb_stool(mb, R, 1.55, .55)
    tufts_at(mb, R, -.3, .3, .2, .3, 0, L3(3, 2, 1))
    k = ro*.94
    return mb, [((-.55, -k-.04, 0), (.55, -.55, .9)), ((-k-.04, -.55, 0), (-.55, .55, .9)), ((.55, -.55, 0), (k+.04, .55, .9)), ((-1.0, -1.0, 0), (-.45, -.45, .9)), ((.45, -1.0, 0), (1.0, -.45, .9)), ((-.45, -.45, 0), (.45, .45, 2.1))]

# ---------- bancarella D: tettoia di ardesia blu, scaffali sui fianchi, banco, scala
def wb_stall_d(R):
    mb = MB(); X, Y = 1.50, .95
    with tint(mb, '#A9A49A'):
        nx, ny = 5, 3
        for i in range(nx):
            for j in range(ny): lbox(mb, lerp(-X-.3, X+.3, i/nx)+.008, lerp(-X-.3, X+.3, (i+1)/nx)-.008, lerp(-Y-.25, Y+.2, j/ny)+.008, lerp(-Y-.25, Y+.2, (j+1)/ny)-.008, -.04, .08+R.uniform(-.006, .006), R.uniform(.82, .98))
    B = .08
    for sx in (-1, 1):
        x = sx*X
        wb_beam(mb, R, (x, -Y, B), (x, -Y, 2.38), .085); wb_beam(mb, R, (x, Y, B), (x, Y, 2.38), .085)
        for y, sy in ((-Y, 1), (Y, -1)): wb_beam(mb, R, (x, y, 1.82), (x, y+sy*.45, 2.34), .040, WB_DARK); wb_beam(mb, R, (x, y, 1.82), (x-sx*.45, y, 2.34), .040, WB_DARK)
        wb_beam(mb, R, (x, -Y-.12, 2.40), (x, Y+.12, 2.40), .072, WB_DARK)
        wb_beam(mb, R, (x, 0, 2.40), (x, 0, 3.10), .055, WB_DARK)
        for sy in (-1, 1): wb_beam(mb, R, (x, sy*(Y+.18), 2.38), (x, 0, 3.12), .060, WB_DARK)
    for y in (-Y, Y): wb_beam(mb, R, (-X-.18, y, 2.42), (X+.18, y, 2.42), .070, WB_DARK)
    wb_beam(mb, R, (-X-.22, 0, 3.12), (X+.22, 0, 3.12), .065, WB_DARK)
    for sg in (-1, 1): roof_face(mb, R, gable_f(-X-.30, X+.30, sg*(Y+.34), 2.34, 3.20), 'slate', AROOF, su=.30, sv=.25, T=.07)
    wb_beam(mb, R, (-X-.34, 0, 3.24), (X+.34, 0, 3.24), .055, WB_DARK)
    # parete di fondo di assi e libreria
    with put(mb, -X+.08, Y-.02, B): plank_wall(mb, R, 2*X-.16, 2.28, 0, WB_WOOD, step=.22)
    with tint(mb, WB_DARK):
        for z in (.60, 1.08, 1.56): plank(mb, R, (0, Y-.18, z), (2*X-.18, .28, .045))
        for x in (-.72, .72): plank(mb, R, (x, Y-.17, .92), (.06, .28, 1.68), long=2)
    for j, z in enumerate((.62, 1.10, 1.58)):
        for k, (a, b) in enumerate(((-1.38, -.76), (-.68, .68), (.76, 1.38))):
            if (j+k) % 3 == 2:
                for i in range(3): wb_stack(mb, R, a+.14+(b-a-.28)*i/2, Y-.18, z, R.randrange(2, 5), .22, .22, 8)
            else: wb_row(mb, R, a, b, Y-.18, z, .36, .21)
    wb_counter(mb, R, -1.40, .45, -Y+.10, -.38, B+.90)
    z = B+.90
    wb_open_book(mb, R, -.45, -.66, z, 1.0, -8); wb_stack(mb, R, -1.14, -.62, z, 5); wb_stack(mb, R, .18, -.64, z, 3)
    for i in range(4): wb_scroll(mb, R, (-.98+.06*i, -.80, z+.034), (-.86+.06*i, -.50, z+.034), .030)
    with put(mb, -.02, -.82, z):                                                                   # calamaio e penna
        with tint(mb, '#2A2E48'): lathe(mb, [(0, 0, .8), (.05, 0, 1), (.055, .06, 1.1), (.025, .08, .9), (.03, .10, 1), (0, .09, .5)], PLASTER, n=L3(10, 7, 5))
        with tint(mb, '#F0E8D8'): rod(mb, R, (0, 0, .07), (.07, -.02, .30), .008)
        with tint(mb, '#F0E8D8'): quad(mb, [(.035, -.01, .18), (.09, -.025, .26), (.11, -.03, .36), (.05, -.015, .29)], PLASTER, 1.)
    ladder(mb, R, (1.12, .18, B), (1.12, .72, 2.05), .46)
    wb_crate(mb, R, .95, -.55, B, .62, .48, .40, -5); wb_crate(mb, R, 1.00, -.55, B+.43, .50, .40, .30, 10, 'closed'); wb_bundle(mb, R, 1.0, -.55, B+.76, 3, -8)
    wb_crate(mb, R, -X-.36, -.20, 0, .46, .60, .40, 3, 'scrolls'); wb_stack(mb, R, X+.34, -.60, 0, 9, .34, .26, 20); wb_stack(mb, R, X+.36, -.20, 0, 5, .36, .27, 25)
    wb_stool(mb, R, -.55, .18)
    wb_lamp(mb, R, -.80, -Y-.02, 2.34); wb_lamp(mb, R, .80, -Y-.02, 2.34)
    wb_pennant(mb, R, -X+.01, -Y-.14, 2.16, .90, .32); wb_pennant(mb, R, X-.01, -Y-.14, 2.16, .90, .32)
    tufts_at(mb, R, -X, X, Y+.22, Y+.26, 0, L3(6, 3, 1))
    return mb, [((-X-.3, -Y-.25, -.04), (X+.3, Y+.2, B)), ((-X, Y-.34, 0), (X, Y+.08, 2.36)), ((-1.48, -Y+.0, 0), (.52, -.34, z)), ((.62, -.82, 0), (1.34, -.28, .85)), ((-X-.62, -.52, 0), (-X-.10, .12, .45))] + [((sx*X-.09, sy*Y-.09, 0), (sx*X+.09, sy*Y+.09, 2.4)) for sx in (-1, 1) for sy in (-1, 1)]

# ---------- carretto dei libri
def wb_wheel(mb, R, r=.50):
    """Ruota a raggi nel piano XZ con cerchione di ferro e mozzo."""
    n = L3(16, 12, 8)
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        with tint(mb, WB_DARK): plank(mb, R, (math.cos(a)*(r-.05), 0, math.sin(a)*(r-.05)), (2*math.pi*r/n+.012, .075, .09), Matrix.Rotation(-a+math.pi/2, 4, 'Y'), bev=.01)
    cord(mb, [Vector((r*math.cos(a), 0, r*math.sin(a))) for a in (2*math.pi*i/L3(24, 16, 8) for i in range(L3(25, 17, 9)))], .016, KIRON)
    for i in range(L3(10, 8, 4)):
        a = 2*math.pi*i/L3(10, 8, 4); wb_beam(mb, R, (.07*math.cos(a), 0, .07*math.sin(a)), (math.cos(a)*(r-.08), 0, math.sin(a)*(r-.08)), .026, WB_LIGHT)
    with put(mb, 0, 0, 0, 0, 90):
        with tint(mb, WB_WOOD): lathe(mb, [(0, -.10, .8), (.08, -.09, 1), (.11, 0, 1), (.08, .09, 1), (0, .10, .8)], WOODS[1], n=L3(12, 8, 6))
        with tint(mb, KIRON): lathe(mb, [(.05, -.13, .8), (.04, -.10, 1), (.04, .10, 1), (.05, .13, .8), (0, .14, 1)], IRON, n=L3(8, 6, 4))

def wb_barrow(R):
    mb = MB(); r = .50; bx0, bx1, W, zb = -.80, .72, .40, .56
    for sg in (-1, 1):
        with put(mb, -.12, sg*(W+.13), r+.012): wb_wheel(mb, R, r)
    with tint(mb, KIRON): rod(mb, R, (-.12, -W-.14, r+.012), (-.12, W+.14, r+.012), .028)
    for sg in (-1, 1):
        wb_beam(mb, R, (bx0-.04, sg*(W-.04), zb), (bx1+.62, sg*(W-.10), zb+.14), .045, WB_DARK)
        wb_beam(mb, R, (bx1-.02, sg*(W-.08), zb+.04), (bx1+.08, sg*(W-.02), .0), .045, WB_DARK)
        for x in (bx0, -.30, .22, bx1): wb_beam(mb, R, (x, sg*W, zb), (x-.02 if x == bx0 else x, sg*(W+.035), zb+.40), .030, WB_DARK)
        with tint(mb, WB_LIGHT):
            for z in (zb+.14, zb+.29): plank(mb, R, ((bx0+bx1)/2, sg*(W+.018), z), (bx1-bx0+.06, .028, .12))
    with tint(mb, WB_WOOD):
        for i in range(5): plank(mb, R, ((bx0+bx1)/2, lerp(-W, W, (i+.5)/5), zb+.055), (bx1-bx0, 2*W/5-.008, .035))
        for z in (zb+.14, zb+.29):
            for x in (bx0, bx1): plank(mb, R, (x, 0, z), (.028, 2*W, .12), long=1)
    wb_beam(mb, R, (bx1+.60, -W+.08, zb+.14), (bx1+.60, W-.08, zb+.14), .028, WB_WOOD)
    z = zb+.075
    for yy in (-.22, .05): wb_row(mb, R, bx0+.05, -.10, yy, z, .44, .25)
    wb_stack(mb, R, -.60, .27, z, 6, .30, .20, 8); wb_stack(mb, R, .10, -.20, z, 8, .34, .28); wb_stack(mb, R, .50, -.18, z, 5, .32, .28); wb_stack(mb, R, .48, .18, z, 9, .32, .26); wb_stack(mb, R, .10, .16, z, 6, .32, .28)
    wb_stack(mb, R, -.42, -.06, z+.45, 3, .34, .26, 30)
    for i in range(3): wb_scroll(mb, R, (bx0+.04, -.14+.12*i, zb+.53+.02*(i % 2)), (-.02, -.08+.12*i, zb+.56), .034)
    wb_bundle(mb, R, .52, -.10, z+.34, 3, 15)
    wb_beam(mb, R, (bx0+.02, -W, zb+.3), (bx0-.05, -W, zb+1.02), .022, WB_DARK)
    wb_beam(mb, R, (bx0-.05, -W, zb+1.0), (bx0-.32, -W, zb+1.02), .016, WB_DARK)
    wb_lamp(mb, R, bx0-.28, -W, zb+1.0)
    wb_bundle(mb, R, -.55, -.80, 0, 4, 24); wb_stack(mb, R, .50, -.78, 0, 3, .34, .25, 30)
    return mb, [((bx0-.05, -W-.2, 0), (bx1+.1, W+.2, 1.10))]

# ---------- montacarichi dei libri
def wb_post_xy(z, s=1.50, t=1.20, H=7.9): return lerp(s, t, min(1., z/H))

def wb_iron_plate(mb, R, x, y, z, ax='x'):
    """Piastra di ferro chiodata su un nodo."""
    with put(mb, x, y, z, 0 if ax == 'x' else 90), tint(mb, KIRON):
        cut_box(mb, -.12, .12, -.018, .018, .10, .20, .9, .004)
        if C.lod == 0:
            for px in (-.07, .07):
                for pz in (-.055, .055):
                    for sg in (-1, 1): wb_box(mb, px-.018, px+.018, sg*.018-.008, sg*.018+.008, pz-.018, pz+.018, 1.5)

def wb_big_pulley(mb, R, c, r):
    """Carrucola grande nel piano YZ (asse lungo X), a raggi, tra due staffe."""
    c = Vector(c)
    with put(mb, c.x, c.y, c.z):
        n = L3(18, 12, 8)
        for sx in (-.07, .07):
            for i in range(n):
                a = 2*math.pi*(i+.5)/n
                with tint(mb, WB_LIGHT): plank(mb, R, (sx, math.cos(a)*r, math.sin(a)*r), (.05, 2*math.pi*r/n+.012, .10), Matrix.Rotation(a+math.pi/2, 4, 'X'), long=1)
        for i in range(6): a = math.pi*i/3; wb_beam(mb, R, (0, 0, 0), (0, math.cos(a)*(r-.04), math.sin(a)*(r-.04)), .035, WB_DARK)
        with tint(mb, KIRON): rod(mb, R, (-.30, 0, 0), (.30, 0, 0), .045)
        cord(mb, [Vector((0, (r-.02)*math.cos(a), (r-.02)*math.sin(a))) for a in (math.pi*i/12 for i in range(13))], .030, ROPE)

def wb_platform(mb, R, z, hw=.92):
    """Piattaforma del montacarichi: assi, telaio, ringhiere sui fianchi, quattro funi al gancio."""
    with tint(mb, WB_DARK):
        for sg in (-1, 1): plank(mb, R, (0, sg*(hw-.06), z-.09), (2*hw, .14, .15)); plank(mb, R, (sg*(hw-.06), 0, z-.09), (.14, 2*hw-.26, .15), long=1)
    k = L3(8, 6, 3)
    for i in range(k):
        with tint(mb, WB_WOOD if i % 2 else WB_LIGHT): plank(mb, R, (lerp(-hw, hw, (i+.5)/k), 0, z+.012), (2*hw/k-.012, 2*hw, .05), long=1)
    with tint(mb, KIRON):
        for sx in (-1, 1):
            for sy in (-1, 1): cut_box(mb, sx*hw-.09, sx*hw+.09, sy*hw-.09, sy*hw+.09, z+.055, .22, .9, .008)

WB_RISE = 4.8   # dislivello servito dal montacarichi: dal giardino dei copisti al mercato dei libri

def wb_hoist(R):
    """Montacarichi dei libri: incastellatura di legno, braccio per i carichi, argano. Si sale davanti (-Y) e si scende dietro (+Y), WB_RISE piu' in alto.
    Piattaforma e fune sono parti mobili (machines.json): la fune e' lunga da carrucola ad anello e nel gioco si accorcia."""
    mb = MB(); H = 7.9; P = wb_post_xy; boxes = []
    # zoccoli di calcare e soglia
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*1.50, sy*1.50
            lbox(mb, x-.34, x+.34, y-.34, y+.34, -.10, .22, .90); lbox(mb, x-.27, x+.27, y-.27, y+.27, .22, .50, 1.05); lbox(mb, x-.30, x+.30, y-.30, y+.30, .50, .60, 1.15)
    n = 5
    for i in range(n):
        a, b = lerp(-1.16, 1.16, i/n), lerp(-1.16, 1.16, (i+1)/n)
        lbox(mb, a+.006, b-.006, -1.72, -1.16, -.05, .07, R.uniform(.86, 1.02))
    for sg in (-1, 1): lbox(mb, sg*1.16-.10, sg*1.16+.10, -1.16, 1.16, -.05, .10, .8)
    lbox(mb, -1.06, 1.06, 1.06, 1.26, -.05, .10, .8)
    # montanti rastremati
    for sx in (-1, 1):
        for sy in (-1, 1):
            zz = (.55, 2.75, 4.55, 6.30, 8.50)
            for a, b in zip(zz, zz[1:]): timber(mb, R, (sx*P(a), sy*P(a), a-.02), (sx*P(b), sy*P(b), b+.02), .24, .24, WB_WOOD)
            boxes.append(((sx*1.40-.16, sy*1.40-.16, 0), (sx*1.40+.16, sy*1.40+.16, 3.0)))
    # traversi, crociere e piastre: fronte libero al piano terra, retro libero allo sbarco
    levels = (2.75, 4.55, 6.30, 7.90)
    for z in levels:
        q = P(z)
        for sg in (-1, 1):
            if not (sg > 0 and z == 6.30): timber(mb, R, (-q-.14, sg*q, z), (q+.14, sg*q, z), .17, .19, WB_DARK, (0, 0, 1))    # dietro, allo sbarco, niente traversa ad altezza del viso
            timber(mb, R, (sg*q, -q, z-.02), (sg*q, q, z-.02), .17, .19, WB_DARK, (0, 0, 1))
        for sx in (-1, 1):
            for sy in (-1, 1): wb_iron_plate(mb, R, sx*q, sy*(q+.125), z); wb_iron_plate(mb, R, sx*(q+.125), sy*q, z, 'y')
    bays = ((.60, 2.75), (2.75, 4.55), (4.55, 6.30), (6.30, 7.90))
    for j, (a, b) in enumerate(bays):
        qa, qb = P(a+.12), P(b-.12)
        for side in ('l', 'r', 'f', 'b'):
            if (side == 'f' and j in (0, 3)) or (side == 'b' and j in (0, 2, 3)): continue
            for d in (-1, 1):
                if side in 'lr':
                    s = -1 if side == 'l' else 1; timber(mb, R, (s*(qa+.02*d), d*qa, a+.12), (s*(qb+.02*d), -d*qb, b-.12), .10, .09, WB_WOOD, (1, 0, 0))
                else:
                    s = -1 if side == 'f' else 1; timber(mb, R, (d*qa, s*(qa+.02*d), a+.12), (-d*qb, s*(qb+.02*d), b-.12), .10, .09, WB_WOOD, (0, 1, 0))
            with tint(mb, KIRON):
                m, zc = (qa+qb)/2, (a+b)/2
                if side in 'lr': s = -1 if side == 'l' else 1; lathe(mb, [(.09, -.08, .8), (.12, 0, 1.1), (.09, .08, .8), (0, .09, 1)], IRON, (s*m, 0, zc), n=8)
                else: wb_box(mb, -.10, .10, (-m if side == 'f' else m)-.08, (-m if side == 'f' else m)+.08, zc-.10, zc+.10, r=IRON)
        if j in (0, 3):                                                                             # saette agli angoli del fronte e del retro
            for s in (-1, 1):
                for sx in (-1, 1): timber(mb, R, (sx*P(b-.75), s*P(b-.75), b-.75), (sx*(P(b)-.60), s*P(b), b-.05), .11, .10, WB_DARK, (0, 1, 0))
    # ballatoio di sbarco sul retro, a filo della terrazza alta
    zd = WB_RISE-.03; y0, y1, hx = 1.00, 2.55, 1.75
    with tint(mb, WB_DARK):
        for x in (-1.55, -.55, .55, 1.55): plank(mb, R, (x, (y0+y1)/2, zd-.12), (.15, y1-y0+.1, .17), long=1)
    k = L3(14, 10, 4)
    for i in range(k):
        with tint(mb, WB_WOOD if i % 3 else WB_LIGHT): plank(mb, R, (lerp(-hx, hx, (i+.5)/k), (y0+y1)/2, zd), (2*hx/k-.012, y1-y0, .06), long=1)
    for x in (-1.55, 1.55): timber(mb, R, (x*P(3.0)/1.55, P(3.0), 3.1), (x, y1-.25, zd-.2), .14, .13, WB_WOOD, (1, 0, 0))
    for x in (-.55, .55): timber(mb, R, (x, P(3.7), 3.65), (x, y1-.55, zd-.2), .11, .10, WB_WOOD, (1, 0, 0))
    for sg in (-1, 1):
        a, b = (sg*(hx-.06), P(zd)+.14), (sg*(hx-.06), y1-.06); rail(mb, R, (a[0], a[1], zd+.02), (b[0], b[1], zd+.02), 1.0)
    wb_crate(mb, R, -1.36, 1.95, zd+.03, .42, .48, .40, 6); wb_crate(mb, R, 1.36, 2.00, zd+.03, .40, .46, .36, -9, 'closed'); wb_bundle(mb, R, 1.36, 2.00, zd+.42, 4, 12)
    wb_lamp(mb, R, -1.55, y1+.02, zd+.98); wb_lamp(mb, R, 1.55, y1+.02, zd+.98)
    boxes.append(((-hx, P(zd)-.1, zd-.2), (hx, y1, zd+.03)))
    for x0, x1, a, b in ((-hx, -hx+.12, 1.3, y1), (hx-.12, hx, 1.3, y1)): boxes.append(((x0, a, zd), (x1, b, zd+1.05)))
    # tetto a padiglione d'ardesia blu
    q = P(H)
    for y in (-q, q):
        timber(mb, R, (-q-.3, y, 8.48), (q+.3, y, 8.48), .20, .20, WB_DARK, (0, 0, 1))
    for x in (-q, 0, q): timber(mb, R, (x, -q-.3, 8.56), (x, q+.3, 8.56), .18, .18, WB_DARK, (0, 0, 1))
    e, zr, zt = 1.90, 8.55, 10.05
    for rz in (0, 90, 180, 270):
        with put(mb, 0, 0, 0, rz):
            roof_face(mb, R, hip_f(e, e, zr, zt-zr, .04, .25), 'slate', AROOF, su=.40, sv=.30, T=.08)
            wb_beam(mb, R, (-e, -e, zr+.03), (-.08, -.08, zt+.03), .065, WB_DARK)
    with tint(mb, KIRON): lathe(mb, [(.20, 0, .7), (.11, .14, 1.1), (.05, .18, .9)], IRON, (0, 0, zt-.03), n=8)
    with tint(mb, WB_GOLD): lathe(mb, [(.05, .18, .8), (.13, .30, 1.2), (.04, .42, 1.), (.02, .50, .9), (0, .72, 1.1)], PLASTER, (0, 0, zt-.03), n=L3(10, 7, 5))
    # braccio di sollevamento sul fronte, carrucole e carico appeso
    ya, za = -2.55, 7.90
    for sx in (-.17, .17): timber(mb, R, (sx, 1.2, za+.17), (sx, ya-.22, za+.17), .13, .17, WB_WOOD, (1, 0, 0))
    timber(mb, R, (0, -P(6.3), 6.45), (0, ya+.45, za+.05), .17, .16, WB_DARK, (1, 0, 0))
    timber(mb, R, (-P(6.3), -P(6.3)-.02, 6.45), (P(6.3), -P(6.3)-.02, 6.45), .14, .14, WB_DARK, (0, 0, 1))
    wb_big_pulley(mb, R, (0, ya, za-.14), .26)
    wb_big_pulley(mb, R, (0, 0, 7.98), .50)
    for sx in (-.20, .20):
        with tint(mb, KIRON): cut_box(mb, sx-.025, sx+.025, -.10, .10, 8.46, .56, .9, .004); cut_box(mb, sx-.025, sx+.025, ya-.08, ya+.08, za+.12, .34, .9, .004)
    yl = ya-.26; hook = 4.25
    cord(mb, [Vector((0, yl, za-.14)), Vector((0, yl, hook))], .026, ROPE)
    with tint(mb, KIRON): cord(mb, [Vector((0, yl+.07*math.sin(a), hook-.12+.11*math.cos(a))) for a in (5.2*i/10 for i in range(11))], .022, KIRON)
    zl = 3.05
    with tint(mb, WB_DARK):
        for i in range(4): plank(mb, R, (-.36+.24*i, yl, zl), (.22, .78, .06), long=1)
    for sx in (-.44, .44):
        for sy in (-.35, .35): cord(mb, [Vector((sx, yl+sy, zl)), Vector((0, yl, hook-.20))], .020, ROPE)
    wb_crate(mb, R, -.17, yl-.05, zl+.04, .48, .50, .36, 4, 'closed'); wb_bundle(mb, R, .25, yl+.10, zl+.04, 6, 14); wb_bundle(mb, R, -.15, yl, zl+.44, 3, -20)
    cord(mb, [Vector((0, ya+.26, za-.14)), Vector((0, -.50, 7.98))], .024, ROPE)
    cord(mb, [Vector((.0, .50, 7.98)), Vector((1.0, .34, 4.0)), Vector((1.83, .26, 1.16))], .026, ROPE)
    # piattaforma, parte mobile: zp = piano a terra; la spondina dietro non c'e', si scende di la'
    pf = MB(); zp = .24; ring = 2.62; wb_platform(pf, R, 0)
    for sx in (-.86, .86):
        for sy in (-.86, .86): cord(pf, [Vector((sx, sy, .04)), Vector((sx*.80, sy*.80, 1.95)), Vector((0, 0, ring-.09))], .022, ROPE)
        for sy in (-.86, .86): wb_beam(pf, R, (sx, sy, 0), (sx, sy, .95), .035, WB_DARK)
        wb_beam(pf, R, (sx, -.90, .93), (sx, .90, .93), .032, WB_WOOD)
    with tint(pf, KIRON): cord(pf, [Vector((.10*math.cos(a), 0, ring+.10*math.sin(a))) for a in (2*math.pi*i/10 for i in range(11))], .022, KIRON)
    wb_crate(pf, R, -.62, .60, .04, .36, .42, .38, 4); wb_stack(pf, R, -.62, .16, .04, 6, .30, .24, 10)
    MOVERS.append(("platform", pf, [0, 0, zp], "z", "slide", 0, WB_RISE-zp, None))
    rp = MB(); top = 7.98; cord(rp, [Vector((0, 0, 0)), Vector((0, 0, zp+ring+.10-top))], .028, ROPE)
    MOVERS.append(("rope", rp, [0, 0, top], "z", "stretch", 0, WB_RISE-zp, None))
    # argano sul fianco destro: tamburo, ruota a pioli, manovella
    xw, zw = 1.83, .92
    for y in (-.62, .62):
        for s in (-1, 1): timber(mb, R, (xw, y+s*.30, 0), (xw, y, zw+.14), .13, .12, WB_DARK, (1, 0, 0))
        timber(mb, R, (xw, y-.22, .28), (xw, y+.22, .28), .09, .09, WB_WOOD, (1, 0, 0))
    with tint(mb, KIRON): rod(mb, R, (xw, -1.05, zw), (xw, .80, zw), .040)
    wb_beam(mb, R, (xw, -.48, zw), (xw, .50, zw), .17, WB_LIGHT)
    for i in range(L3(9, 5, 0)): cord(mb, [Vector((xw+.185*math.cos(a), -.05+.062*i, zw+.185*math.sin(a))) for a in (2*math.pi*j/L3(12, 8, 6) for j in range(L3(13, 9, 7)))], .028, ROPE)
    with put(mb, xw, -.86, zw, 0):
        n = L3(16, 12, 8)
        for i in range(n):
            a = 2*math.pi*(i+.5)/n
            with tint(mb, WB_WOOD): plank(mb, R, (math.cos(a)*.62, 0, math.sin(a)*.62), (2*math.pi*.62/n+.02, .10, .10), Matrix.Rotation(-a+math.pi/2, 4, 'Y'))
        for i in range(8): a = math.pi*i/4; wb_beam(mb, R, (0, 0, 0), (.82*math.cos(a), 0, .82*math.sin(a)), .034, WB_DARK)
    boxes.append(((1.62, -1.0, 0), (2.30, .92, 1.6)))
    # scala a pioli sul fianco sinistro, insegna, stendardo, lanterne
    ladder(mb, R, (-2.02, -.35, 0), (-1.34, -.35, 6.45), .52)
    with put(mb, 0, -P(2.75)-.13, 2.72):
        with tint(mb, WB_DARK): cut_box(mb, -.62, .62, -.07, .02, .28, .52, 1.)
        with tint(mb, WB_GOLD): [cut_box(mb, a, b, -.09, -.06, c, d, 1., .004) for a, b, c, d in ((-.58, .58, .25, .035), (-.58, .58, -.175, .035))]
        with tint(mb, WB_PAPER):
            for sg in (-1, 1): quad(mb, [(sg*.01, -.085, -.13), (sg*.34, -.085, -.07), (sg*.34, -.085, .20), (sg*.01, -.085, .14)][::sg], PLASTER, 1.)
    wb_pennant(mb, R, -.95, -P(4.55)-.22, 4.50, 1.55, .55)
    wb_pennant(mb, R, .95, -P(4.55)-.22, 4.50, 1.55, .55)
    for sx in (-1, 1): wb_lamp(mb, R, sx*(P(2.6)+.02), -P(2.6)-.25, 2.66); wb_beam(mb, R, (sx*P(2.7), -P(2.7), 2.70), (sx*P(2.6), -P(2.6)-.30, 2.68), .030, WB_DARK)
    wb_crate(mb, R, -1.95, -1.35, 0, .62, .52, .44, -18); wb_crate(mb, R, -2.00, .75, 0, .56, .60, .42, 7, 'closed'); wb_crate(mb, R, -2.00, .75, .45, .46, .44, .32, -12, 'scrolls')
    wb_stack(mb, R, -1.92, -.95, 0, 7, .36, .27, 25); sack(mb, R, 1.95, 1.28, 1.0); sack(mb, R, 1.55, 1.95, .85, '#B8A47E')
    wb_bundle(mb, R, 1.62, -1.55, 0, 5, 20)
    boxes.append(((-2.30, -1.62, 0), (-1.64, -.80, .46))); boxes.append(((-2.32, .42, 0), (-1.68, 1.08, .75)))
    tufts_at(mb, R, -1.5, 1.5, 1.62, 1.75, 0, L3(7, 4, 1))
    return mb, boxes

WEST_BOOKMARKET = {"hold_arch_stall_a": wb_stall_a, "hold_arch_stall_b": wb_stall_b, "hold_arch_stall_c": wb_stall_c, "hold_arch_stall_d": wb_stall_d,
                   "hold_arch_bookhoist": wb_hoist, "hold_arch_bookbarrow": wb_barrow}
