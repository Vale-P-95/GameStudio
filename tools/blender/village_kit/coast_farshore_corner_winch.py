# ---------- riva ovest dei Narrows: angolo dell'argano del sale (tavola angoli, quarto riquadro, senza la casa)
# Zoccolo di pietra con l'argano (tamburo, manovella), capra con carrucole e gancio sul lato +X, pietre legate a contrappeso,
# casse con corde, barile e telo. Alle saline alza il sale dalle vasche. Fronte verso -Y.
CW_WOOD, CW_WOOD2, CW_END, CW_IRON, CW_ROPE, CW_ROPE2 = '#9A6A44', '#825634', '#B4875A', '#55525C', '#C49C62', '#B08A55'
CW_STONE = ('#A296B0', '#B0A4B8', '#948AA6', '#B8ACB4')
CW_DARK = ('#77708C', '#857A92', '#6C6880', '#8E8090')
CW_H = .62   # piano dello zoccolo


def cw_rope(mb, pts, r=.03, col=CW_ROPE):
    """Corda lunga a tratti corti (cord da' al massimo 64 sezioni per tratto)."""
    P_ = [Vector(p) for p in pts]
    for a, b in zip(P_, P_[1:]): cord(mb, [a, a.lerp(b, .5), b], r, col)


def cw_smooth(pts, k=5):
    """Curva di Catmull-Rom per i punti dati."""
    P_ = [Vector(p) for p in pts]; P_ = [P_[0]]+P_+[P_[-1]]; out = []
    for i in range(1, len(P_)-2):
        a, b, c, d = P_[i-1:i+3]
        for j in range(k):
            t = j/k; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t*t*t))
    return out+[P_[-2]]


def cw_beam(mb, R, a, b, w=.18, t=None, col=CW_WOOD, side=None):
    timber(mb, R, a, b, w, t, col, side, .024)


def cw_bolt(mb, x, y, z, axis='y', r=.035):
    mc_disc(mb, CW_IRON, r, .04, (x, y, z), axis, 8)


def cw_lash(mb, a, b, t, r, k=5, th=.024):
    """Legatura: giri di corda attorno all'asta a->b nel punto t."""
    if C.lod == 2: return
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s_ = d.orthogonal().normalized(); u = d.cross(s_); c = a.lerp(b, t)
    for i in range(L3(k, 3, 1)):
        o = c+d*(i-(k-1)/2)*th*1.9
        cord(mb, [o+(s_*math.cos(q)+u*math.sin(q))*r for q in (6.2832*j/L3(12, 8, 5) for j in range(L3(13, 9, 6)))], th, CW_ROPE)


def cw_coil(mb, R, x, y, z, r=.19, k=3):
    for i in range(L3(k, 2, 1)):
        for j, rr in enumerate((r, r*.68)):
            if i == k-1 and j: continue
            ox, oy = R.uniform(-.015, .015), R.uniform(-.015, .015)
            cord(mb, [Vector((x+ox+math.cos(a)*rr, y+oy+math.sin(a)*rr, z+.025+.042*i+.006*math.sin(3*a))) for a in (6.2832*q/L3(18, 10, 7) for q in range(L3(19, 11, 8)))], .025, CW_ROPE2 if j else CW_ROPE)


def cw_crate(mb, R, x, y, z, w, d, h, rz=0):
    """Cassa di assi con montanti agli spigoli, saette sui fianchi e coperchio a doghe."""
    with put(mb, x, y, z, rz):
        with tint(mb, '#4E3A2C'): plank(mb, R, (0, 0, h/2), (w-.07, d-.07, h-.05))
        for i in range(3):
            zz = .02+(h-.04)*(i+.5)/3; hh = (h-.04)/3-.012
            with tint(mb, R.choice((CW_WOOD, CW_WOOD2, '#8F6440'))):
                for sg in (-1, 1): plank(mb, R, (0, sg*(d/2-.02), zz), (w-.06, .035, hh)); plank(mb, R, (sg*(w/2-.02), 0, zz), (.035, d-.06, hh), long=1)
        with tint(mb, CW_END):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*(w/2-.025), sy*(d/2-.025), h/2), (.07, .07, h+.015), long=2)
            for sy in (-1, 1):
                L = math.hypot(w-.14, h-.12); plank(mb, R, (0, sy*(d/2+.004), h/2), (L, .022, .06), Matrix.Rotation(-math.atan2(h-.12, w-.14)*(1 if sy < 0 else -1), 4, 'Y'))
                for zz in (.035, h-.035): plank(mb, R, (0, sy*(d/2+.006), zz), (w-.1, .03, .065))
        with tint(mb, CW_WOOD):
            n = max(3, round(d/.15))
            for i in range(n): plank(mb, R, (0, -d/2+d*(i+.5)/n, h+.006), (w+.01, d/n-.012, .035))


def cw_plinth(mb, R, x0, x1, y0, y1, h):
    """Zoccolo di conci viola-grigi con le lastre di copertura sporgenti."""
    with tint(mb, '#4C4652'): plank(mb, R, ((x0+x1)/2, (y0+y1)/2, h/2-.04), (x1-x0-.14, y1-y0-.14, h-.1))
    for x, y, rz, w in face_sides(x0, x1, y0, y1):
        with put(mb, x, y, 0, rz):
            z = -.04
            for row, hh in enumerate((.29, .24)):
                q = 0.
                while q < w-.05:
                    l = R.uniform(.34, .58); l = w-q if w-q-l < .22 else l
                    with tint(mb, R.choice(CW_STONE)): block(mb, R, ((q+.006, z+.008), (q+l-.006, z+.008), (q+l-.006+R.uniform(-.015, .015), z+hh-.006), (q+.006, z+hh-.006)), .10, .02)
                    q += l
                z += hh
    nx, ny = 6, 3
    for i in range(nx):
        for j in range(ny):
            a, b = x0-.07+(x1-x0+.14)*i/nx, x0-.07+(x1-x0+.14)*(i+1)/nx; c, d = y0-.07+(y1-y0+.14)*j/ny, y0-.07+(y1-y0+.14)*(j+1)/ny
            with tint(mb, R.choice(('#B4A8BC', '#C0B2B8', '#A89EB4'))), put(mb, 0, 0, h-.065, 0, -90): stone(mb, R, a, c, b-a, d-c, .06)


def cw_drum(mb, R, cx, cy, cz):
    """Tamburo lungo X con flange di doghe, corda avvolta, perno di ferro e manovella verso +X."""
    r, hw = .27, .50
    with put(mb, cx, cy, cz, 0, 0, 90):                       # asse Z locale = +X
        with tint(mb, CW_WOOD2): lathe(mb, [(r, -hw, .8), (r*.96, 0, 1.), (r, hw, .8)], W_PAINT[1], n=L3(20, 12, 8), rep=4)
        for s_ in (-1, 1):
            z = s_*hw
            with tint(mb, CW_WOOD): lathe(mb, [(.001, z-.065, .8), (.50, z-.065, .8), (.535, z-.04, 1.), (.535, z+.04, 1.05), (.50, z+.065, 1.1), (.001, z+.065, .95)], CLEAN, n=L3(24, 14, 9), rep=3)
            with tint(mb, CW_END): lathe(mb, [(.001, z+s_*.11, 1.1), (.15, z+s_*.11, 1.), (.17, z+s_*.06, .8)][::s_], CLEAN, n=L3(14, 9, 6))
    for s_ in (-1, 1):                                       # crociera e chiodi sulle flange
        x = cx+s_*(hw+.078)
        for a in (20, 110):
            with tint(mb, CW_WOOD2): plank(mb, R, (x, cy, cz), (.03, .92, .09), Matrix.Rotation(math.radians(a), 4, 'X'), long=1)
        for k in range(L3(8, 4, 0)):
            a = 6.2832*k/L3(8, 4, 1); cw_bolt(mb, x, cy+math.cos(a)*.43, cz+math.sin(a)*.43, 'x', .025)
    n = L3(9, 8, 5); step = (2*hw-.17)/n                     # spire di corda: anelli tondi affiancati, solco scuro fra l'uno e l'altro
    for i in range(n):
        z = -hw+.085+step*i
        with put(mb, cx, cy, cz, 0, 0, 90), tint(mb, CW_ROPE if i % 3 else CW_ROPE2): lathe(mb, [(r+.02, z, .45), (r+.07, z+step*.2, .9), (r+.088, z+step*.5, 1.12), (r+.07, z+step*.8, .9), (r+.02, z+step, .45)], PLASTER, n=L3(22, 14, 9), rep=6)
    mc_disc(mb, CW_IRON, .065, 1.66, (cx+.05, cy, cz), 'x', L3(12, 8, 6))
    x = cx+.88                                              # manovella
    mc_disc(mb, CW_IRON, .11, .08, (x-.02, cy, cz), 'x', 12)
    e = Vector((x+.02, cy-.28, cz-.24))
    cw_beam(mb, R, (x+.02, cy+.04, cz+.035), e, .09, .06, CW_WOOD2, (1, 0, 0))
    sp_post(mb, R, (e.x-.02, e.y, e.z), (e.x+.30, e.y, e.z), .042, .036, CW_END, .05)
    mc_disc(mb, CW_IRON, .055, .05, (e.x+.02, e.y, e.z), 'x', 10)


def cw_frame(mb, R, cx, cy, cz):
    """Telaio di base e i due fianchi a cavalletto che reggono il perno."""
    z = CW_H+.08
    for y in (cy-.46, cy+.46): cw_beam(mb, R, (cx-.86, y, z), (cx+.86, y, z), .18, .16)
    for s_ in (-1, 1):
        x = cx+s_*.68
        cw_beam(mb, R, (x, cy-.58, z+.09), (x, cy+.58, z+.09), .17, .15, CW_WOOD2)
        cw_beam(mb, R, (x, cy-.47, z+.1), (x, cy-.09, cz+.12), .15, .13)
        cw_beam(mb, R, (x, cy+.47, z+.1), (x, cy+.09, cz+.12), .15, .13)
        cw_beam(mb, R, (x, cy, z+.1), (x, cy, cz-.08), .14, .11, CW_WOOD2)
        with tint(mb, CW_END): plank(mb, R, (x, cy, cz), (.19, .32, .28), bev=.07)
        for yy in (-.09, .09): cw_bolt(mb, x+s_*.105, cy+yy, cz+.08, 'x')
        for yy in (-.46, .46): cw_bolt(mb, x, cy+yy-.1*(1 if yy < 0 else -1), z+.19, 'z', .04)


def cw_sheave(mb, R, c, r=.17):
    """Carrucola nel piano XZ fra due staffe."""
    x, y, z = c
    with put(mb, x, y, z, 0, 90):
        with tint(mb, CW_END): lathe(mb, [(.001, -.05, .8), (r, -.05, 1.), (r*.78, 0, .6), (r, .05, 1.), (.001, .05, .9)], CLEAN, n=L3(18, 11, 7))
    for s_ in (-.08, .08):
        cw_beam(mb, R, (x, y+s_, z-.09), (x, y+s_, z+r+.07), .09, .035, CW_WOOD2, (1, 0, 0))
    mc_disc(mb, CW_IRON, .04, .23, c, 'y', 8)


def cw_derrick(mb, R):
    """Capra: due montanti dietro l'argano che si chiudono in alto, braccio verso +X, puntoni e traverse."""
    top = Vector((.55, .50, 3.42))
    feet = (Vector((-1.12, .74, CW_H-.02)), Vector((.78, .98, CW_H-.02)))
    for i, f in enumerate(feet):
        e = f.lerp(top+Vector((0, -.07 if i == 0 else .07, 0)), 1.09)
        cw_beam(mb, R, f, e, .20, .18, CW_WOOD)
        with tint(mb, CW_WOOD2): plank(mb, R, (f.x, f.y, CW_H+.05), (.36, .34, .11))
    a, b = feet[0].lerp(top, .46), feet[1].lerp(top, .46)
    d = (b-a).normalized(); cw_beam(mb, R, a-d*.14, b+d*.14, .14, .12, CW_WOOD2)
    cw_lash(mb, feet[0], top, .46, .15, 3); cw_lash(mb, feet[1], top, .46, .15, 3)
    cw_beam(mb, R, feet[0].lerp(top, .72), (.05, .55, 1.62), .10, .09, CW_WOOD2)
    tip = Vector((2.28, .22, 3.30)); root = Vector((.05, .62, 3.26))
    cw_beam(mb, R, root, tip+(tip-root).normalized()*.14, .19, .17, CW_WOOD)
    cw_beam(mb, R, (.68, .93, 1.55), root.lerp(tip, .70)+Vector((0, .02, -.08)), .15, .13, CW_WOOD2)          # puntone del braccio
    cw_beam(mb, R, top+Vector((-.02, .02, .22)), root.lerp(tip, .86)+Vector((0, 0, .05)), .07, .07, CW_WOOD2)  # tirante
    cw_lash(mb, feet[0], top, 1.0, .20, 6, .03)
    cw_lash(mb, root, tip, .70, .14, 4); cw_lash(mb, root, tip, .95, .14, 3)
    for p in (feet[0].lerp(top, .46), feet[1].lerp(top, .46), root.lerp(tip, .3)): cw_bolt(mb, p.x, p.y-.12, p.z, 'y', .045)
    s1 = Vector((.55, .30, 3.12)); s2 = Vector((tip.x, tip.y, 3.00))
    cw_sheave(mb, R, (s1.x, s1.y, s1.z), .15); cw_sheave(mb, R, (s2.x, s2.y, s2.z), .17)
    return s1, s2


def cw_chain(mb, x, y, z0, z1, l=.13):
    n = max(2, int((z0-z1)/(l*.74))); m = L3(10, 7, 5)
    for i in range(n):
        z = lerp(z0, z1, (i+.5)/n); flat = i % 2
        cord(mb, [Vector((x+(0 if flat else math.cos(a)*l*.34), y+(math.cos(a)*l*.34 if flat else 0), z+math.sin(a)*l*.54)) for a in (6.2832*j/m for j in range(m+1))], .016, CW_IRON)


def cw_hook(mb, x, y, z):
    """Gancio di ferro: z e' l'occhiello."""
    mc_disc(mb, CW_IRON, .065, .11, (x, y, z-.07), 'y', 12)
    pts = cw_smooth([(x, y, z-.05), (x, y, z-.28), (x+.10, y, z-.40), (x+.11, y, z-.53), (x, y, z-.61), (x-.12, y, z-.55), (x-.14, y, z-.43)], L3(4, 2, 1))
    for i in range(len(pts)-1): cord(mb, [pts[i], pts[i+1]], .046*(1-.6*max(0, i/len(pts)-.6)/.4), CW_IRON)


def cw_ballast(mb, R, x, y, z):
    """Contrappeso: pietre scure accatastate sul tavolato e strette da due corde."""
    with tint(mb, CW_WOOD2): plank(mb, R, (x, y, z+.035), (.86, .66, .07))
    zz = z+.07
    for row, (nx, w, d) in enumerate(((2, .80, .60), (2, .74, .54), (2, .66, .48))):
        cut = .5+R.uniform(.08, .14)*(1 if row % 2 else -1); xs = (-w/2, -w/2+w*cut, w/2)
        for a, b in zip(xs, xs[1:]):
            with tint(mb, R.choice(CW_DARK)), put(mb, x+(a+b)/2, y+R.uniform(-.015, .015), zz+.085, R.uniform(-4, 4)): chunk(mb, R, (0, 0, 0), (b-a, d*R.uniform(.96, 1.05), .19), rot=False, fine=C.lod == 0)
        zz += .17
    for dx in (-.22, .22):
        loop = [(x+dx, y-.35, z+.09), (x+dx, y-.33, zz-.05), (x+dx, y-.24, zz+.015), (x+dx, y+.24, zz+.015), (x+dx, y+.33, zz-.05), (x+dx, y+.35, z+.09)]
        cw_rope(mb, loop, .03)
        if C.lod == 0:
            with put(mb, x+dx, y-.375, z+.33): coil(mb, 0, 0, -.02, .04, 2)


def cw_spanner(mb, x, y, z, rz):
    with put(mb, x, y, z, rz):
        cord(mb, [Vector((-.17, 0, .02)), Vector((.15, 0, .02))], .022, CW_IRON)
        for s_, r in ((-1, .06), (1, .045)):
            cord(mb, [Vector((s_*.2+math.cos(a)*r, math.sin(a)*r, .02)) for a in (s_*.6+(0 if s_ > 0 else math.pi)+5.1*j/8+.6 for j in range(9))], .02, CW_IRON)


def cw_lamp(mb, R, x, y, z):
    """Lanterna posata."""
    with put(mb, x, y, z):
        mc_round(mb, CW_IRON, [(.001, 0, .7), (.085, 0, .9), (.085, .035, 1.), (.06, .045, .8)], n=8)
        with tint(mb, '#F2A23E'): lathe(mb, [(.052, .045, 1), (.062, .12, 1), (.052, .19, 1)], FIRE, n=8)
        for k in range(4):
            a = k*math.pi/2+.4; cord(mb, [Vector((math.cos(a)*.068, math.sin(a)*.068, .03)), Vector((math.cos(a)*.068, math.sin(a)*.068, .2))], .009, CW_IRON)
        mc_round(mb, CW_IRON, [(.085, .19, .8), (.09, .21, 1.), (.035, .265, 1.1), (.001, .27, .9)], n=8)
        cord(mb, [Vector((math.cos(a)*.035, 0, .295+math.sin(a)*.035)) for a in (6.2832*j/8 for j in range(9))], .007, CW_IRON)


def cw_tarp(mb, R, x, y):
    """Telo di canapa buttato contro lo zoccolo: cade a pieghe fonde, orlo irregolare e un lembo risvoltato a terra."""
    def f(u, v):
        a = (u-.5)*2; spread = .20+.46*v**.8; fold = math.sin(u*17+math.sin(v*4)*1.3)*math.sin(math.pi*min(1, .15+v*.85))
        z = .60*(1-v)**1.7*(1-.55*a*a)+.03+.075*fold*(1-.5*v)+.035*math.sin(v*13+u*5)*v
        return Vector((x+a*spread+.07*math.sin(v*6)*v, y-v*(.66+.14*math.sin(u*8.3))-.04*fold, max(.012, z)))
    nu, nv = L3(24, 12, 6), L3(16, 8, 4)
    for fl, sh, dz, col in ((False, 1., 0, '#C4D0D2'), (True, .7, -.008, '#9FACB0')):
        with tint(mb, col): sheet(mb, lambda u, v: f(u, v)+Vector((0, 0, dz)), nu, nv, PLASTER, lambda u, v, sh=sh: sh*(.86+.20*math.sin(u*17+math.sin(v*4)*1.3+.9)), flip=fl, uvf=lambda u, v: (.3+.12*u, .4+.16*v))
    cw_rope(mb, [f(i/6, 1)+Vector((0, 0, .012)) for i in range(7)], .012, '#8F7650')


def coast_far_winch(R):
    """Argano del sale con la capra, lo zoccolo di pietra e gli attrezzi attorno."""
    mb = MB(); H = CW_H; cx, cy, cz = -.30, -.02, H+.72
    cw_plinth(mb, R, -1.45, 1.55, -.78, 1.15, H)
    cw_frame(mb, R, cx, cy, cz); cw_drum(mb, R, cx, cy, cz)
    s1, s2 = cw_derrick(mb, R)
    # fune: dal tamburo alla carrucola in testa, lungo il braccio e giu' fino alla catena col gancio
    cw_rope(mb, [(cx+.22, cy-.02, cz+.35), (s1.x-.15, s1.y, s1.z+.02)], .032)
    cw_rope(mb, [(s1.x, s1.y, s1.z+.16), (s2.x, s2.y, s2.z+.18)], .032)
    cw_rope(mb, [(s2.x+.17, s2.y, s2.z), (s2.x+.17, s2.y, 2.22)], .034)
    wrap(mb, s2.x+.17, s2.y, 2.24, .045, 3, CW_ROPE2)
    cw_chain(mb, s2.x+.17, s2.y, 2.20, 1.66)
    cw_hook(mb, s2.x+.17, s2.y, 1.68)
    # capo libero della fune: scende dal fronte dello zoccolo e si raccoglie a terra
    cw_rope(mb, cw_smooth([(cx-.30, cy-.30, cz-.06), (cx-.34, -.62, H+.14), (cx-.36, -.88, H+.03), (cx-.34, -.94, .30), (cx-.25, -1.02, .035), (cx+.02, -1.20, .03), (cx+.30, -1.04, .03), (cx+.10, -.93, .03)], L3(5, 3, 2)), .028)
    cw_coil(mb, R, cx-.02, -1.12, 0, .17, 2)
    cw_ballast(mb, R, 1.02, -.20, H)
    cw_lamp(mb, R, .50, -.58, H); cw_spanner(mb, .92, -.66, H, 8); cw_spanner(mb, 1.22, -.62, H, -28)
    # casse, corde, barile, telo
    cw_crate(mb, R, -1.72, -.72, 0, .62, .52, .42, 16); cw_crate(mb, R, -1.95, -.10, 0, .52, .48, .34, -8)
    with put(mb, -1.72, -.72, .36, 16):
        with tint(mb, CW_END): plank(mb, R, (.04, .02, .11), (.5, .09, .03), Matrix.Rotation(math.radians(-12), 4, 'Y'))
    cw_crate(mb, R, -.78, -1.30, 0, .70, .56, .50, -9); cw_coil(mb, R, -.82, -1.30, .525, .19, 3)
    cw_crate(mb, R, .52, -1.42, 0, .72, .54, .46, 12); cw_coil(mb, R, .45, -1.45, .485, .18, 2)
    cw_lamp(mb, R, .71, -1.34, .485)
    cw_rope(mb, cw_smooth([(.62, -1.52, .53), (.82, -1.70, .50), (.88, -1.75, .22), (.82, -1.80, .03), (.57, -1.90, .028), (.27, -1.82, .028)], L3(4, 3, 2)), .024)
    with put(mb, 1.98, -.55, 0, 20):
        barrel(mb, R, .31, .80)
        with tint(mb, '#7A5236'): lathe(mb, [(.235, .755, 1.), (.001, .765, 1.)], CLEAN, n=L3(12, 8, 6))
    cw_tarp(mb, R, 1.34, -.95)
    # ciuffi, sassi e sale caduto
    for x, y in ((-1.50, -.95), (.25, -.92), (1.70, .30), (-1.55, .80), (.30, 1.28), (2.25, -.75), (-1.25, -1.05)):
        for _ in range(L3(10, 5, 2)): blade(mb, R, (x+R.gauss(0, .07), y+R.gauss(0, .07), 0), R.uniform(.12, .28), L3(.024, .034, .06), R.uniform(.2, .6), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)
    for _ in range(L3(14, 7, 0)):
        x, y = R.uniform(-2.0, 2.2), R.uniform(-1.9, -.95); s = R.uniform(.025, .06)
        with tint(mb, R.choice(CW_STONE)): chunk(mb, R, (x, y, s*.35), (s*2, s*1.6, s), fine=False)
    _salt_mound(mb, R, 2.45, .22, 0, .34, .26)
    coast_basket(mb, R, 2.32, .72, 0, .25, .22, 'salt')
    boxes = [((-1.52, -.85, 0), (1.62, 1.22, H)), ((-1.18, -.55, H), (.70, .55, H+1.25)), ((.60, -.55, H), (1.48, .16, H+.6)),
             ((-1.15, .55, H), (.90, 1.08, 2.6)), ((-2.22, -1.04, 0), (-1.42, .16, .42)), ((-1.14, -1.60, 0), (-.42, -1.0, .54)),
             ((.14, -1.72, 0), (.90, -1.12, .50)), ((1.66, -.87, 0), (2.30, -.23, .82))]
    return mb, boxes


FARSHORE_corner_winch = {"coast_far_winch": coast_far_winch}
