"""Eight Vales, il lontano (tavole 35 e 150): la fortezza sulla guglia piu' alta e la campata dei ponti di pietra.

Si vedono solo da 350-800 metri (src/levels/dressing/far_spires.gd), quindi un'unita' qui vale quattro metri nel gioco: tegole, conci e
finestre restano leggibili da laggiu' e il numero di triangoli e' quello di una casa. Quota 0 = lastricato della fortezza, piano della strada del ponte."""
_FORT_RED, _FORT_POST, _FORT_PANEL = '#C9583C', '#7A3226', '#E2C79A'
_FORT_STONE = ('#C9CCD6', '#B4BAC8', '#D6D4D0', '#A9B0C2')


def _fort_wall(mb, R, half, deep, low, lean, stones=_FORT_STONE):
    """Quattro muri a scarpa di grossi conci, col lato alto lungo 2 x half e il piede a -low; cantonali agli spigoli."""
    run = low*math.tan(math.radians(lean)); foot = half+run, deep+run
    for x, y, rz, w in face_sides(-half, half, -deep, deep):
        with put(mb, x, y, 0, rz), put(mb, 0, 0, 0, 0, -lean):
            z = -low
            while z < -.05:                                                             # a fasce: ognuna un poco piu' stretta della precedente
                h = min(1.3, -z); a = -z*math.tan(math.radians(lean))
                with tint(mb, R.choice(stones)): stone_field(mb, R, -a, w+a, z, z+h, .16, row=(.34, .60), wd=(.55, 1.35))
                quad(mb, [(-a, .02, z), (w+a, .02, z), (w+a, .02, z+h), (-a, .02, z+h)], S_PAINT[2], (.10, .11, .13)); z += h
    for sx in (-1, 1):
        for sy in (-1, 1):
            z = -low; k = 0
            while z < -.1:
                h = R.uniform(.42, .62); t = -(z+h/2)/low; c = Vector((sx*lerp(half, foot[0], t), sy*lerp(deep, foot[1], t), z+h/2)); k += 1
                with tint(mb, R.choice(stones)): chunk(mb, R, c, (.95 if k % 2 else .60, .60 if k % 2 else .95, h*1.02), False, False)
                z += h


def _fort_storey(mb, R, X, Y, z, H, n, side):
    """Un piano rosso a telaio, con una fila di finestre accese e pannelli chiari fra i montanti."""
    row = lambda w, k: [lerp(0, w, (i+.5)/k) for i in range(k)]
    wins = [(q, x, .46, H*.40) for q, w, k in ((0, 2*X, n), (1, 2*Y, side), (2, 2*X, n), (3, 2*Y, side)) for x in row(w, k)]
    panel_house(mb, R, X, Y, z, H, wins=wins, col=_FORT_RED, wood=_FORT_POST, bays=(n, side), stone_h=0)
    with tint(mb, _FORT_PANEL):
        for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):                    # fascia chiara sotto la gronda
            with put(mb, x, y, 0, rz): plank(mb, R, (w/2, -.07, z+H-.30), (w*.97, .05, .20), long=0)


def _fort_gallery(mb, R, X, Y, z, out=.55):
    """Ballatoio con ringhiera sopra la gronda."""
    planks_y(mb, R, -X-out, X+out, -Y-out, Y+out, z)
    with tint(mb, _FORT_POST):
        for x, y, rz, L in face_sides(-X-out+.06, X+out-.06, -Y-out+.06, Y+out-.06):
            with put(mb, x, y, 0, rz): beam(mb, R, (-.05, z-.06), (L+.05, z-.06), .15, .16); rail(mb, R, (0, 0, z+.02), (L, 0, z+.02), .52, max(4, round(L/.7)))


def _fort_finial(mb, R, z, s=1.):
    """Puntale d'oro ad anelli in cima al tetto."""
    with put(mb, 0, 0, z, s=s), tint(mb, '#F0C25A'):
        lathe(mb, [(.0, -.2, .8), (.24, -.2, .8), (.26, .0, 1), (.12, .10, .9), (.10, .30, 1), (.20, .38, 1.1), (.10, .48, .9), (.09, .62, 1), (.17, .70, 1.1), (.08, .80, .9), (.07, .95, 1), (.13, 1.02, 1.1), (.05, 1.12, .9), (.0, 1.75, 1.2)], PLASTER, n=L3(12, 8, 6))


def mountain_far_fortress(R):
    """Mastio di quattro piani coi tetti ricurvi d'ardesia su una terrazza a scarpa, due torri d'angolo, il corpo di guardia e la scala."""
    mb = MB(); A, B = 5.4, 4.8
    _fort_wall(mb, R, A, B, 9.1, 7.)
    with tint(mb, '#C4C6CC'):                                                            # lastricato e parapetto
        n = L3(11, 9, 5)
        for i in range(n):
            for j in range(n):
                with put(mb, lerp(-A, A, (i+.5)/n), lerp(-B, B, (j+.5)/n), 0, 0, -90): stone(mb, R, -A/n, -B/n, 2*A/n, 2*B/n, .10)
    for q, (x, y, rz, w) in enumerate(face_sides(-A, A, -B, B)):
        for a, b in (((0, w/2-1.0), (w/2+1.0, w)) if q == 0 else ((0, w),)):
            with put(mb, x, y, 0, rz), tint(mb, R.choice(_FORT_STONE)): stone_field(mb, R, a, b, -.02, .62, .20, row=(.26, .36), wd=(.5, 1.1)); plank(mb, R, ((a+b)/2, .02, .68), (b-a+.1, .52, .14), long=0)
    X, Y, z = 3.15, 2.85, .5                                                             # il mastio
    with tint(mb, '#B9BECA'): [stone_field_at(mb, R, x, y, rz, w, -.05, z) for x, y, rz, w in face_sides(-X-.25, X+.25, -Y-.25, Y+.25)]
    for k in range(4):
        H = 1.95-.12*k; last = k == 3; _fort_storey(mb, R, X, Y, z, H, 5-(k+1)//2, 4-(k+1)//2); top = z+H; X2, Y2 = X-.52, Y-.50
        if last:
            swept_hip(mb, R, X, Y, 1.15, top-.34, 1.0, X*.62, Y*.40, up=.55, su=.42, sv=.36); zg = top+.52
            swept_gable(mb, R, -X*.72, X*.72, Y*.52, zg-.10, zg+1.15, spots=(), sag=.34, su=.42, sv=.36)
            for x, rz in ((-X*.60, -90), (X*.60, 90)):
                with put(mb, x, 0, zg-.03, rz): tri_front(mb, R, Y*.44, 1.02, wood=_FORT_POST, col=_FORT_PANEL)
            [_fort_finial_at(mb, R, sg*X*.70, zg+1.62) for sg in (-1, 1)]; break
        swept_hip(mb, R, X, Y, 1.10-.06*k, top-.34, .98, X2+.05, Y2+.05, up=.55, su=.42, sv=.36); z = top+.72
        _fort_gallery(mb, R, X2, Y2, z, .46); X, Y = X2, Y2
    with put(mb, 0, -Y0_FORT, .5): _fort_door(mb, R)
    for sg, dy in ((-1, -1), (1, 1)):                                                    # le torri, su angoli opposti della terrazza
        with put(mb, sg*(A-.55), dy*(B-.55), 0):
            _fort_wall(mb, R, 1.12, 1.12, 6.0, 4.); _fort_storey(mb, R, .98, .98, .05, 1.9, 2, 2); swept_hip(mb, R, .98, .98, .72, 1.64, .62, .62, .62, up=.36, su=.40, sv=.34)
            _fort_storey(mb, R, .66, .66, 2.35, 1.15, 1, 1); swept_hip(mb, R, .66, .66, .66, 3.20, 1.25, .05, .05, up=.36, su=.40, sv=.34); _fort_finial(mb, R, 4.62, .55)
    with put(mb, 0, -B+.25, 0):                                                          # il corpo di guardia sopra la scala
        for sg in (-1, 1):
            with put(mb, sg*1.35, 0, 0): _fort_storey(mb, R, .52, .60, 0, 1.55, 1, 1)
        with tint(mb, _FORT_POST): plank(mb, R, (0, 0, 1.50), (3.9, 1.3, .16), long=2)
        with put(mb, 0, 0, 1.55): _fort_storey(mb, R, 1.55, .58, .05, .85, 3, 1)
        swept_gable(mb, R, -2.35, 2.35, 1.15, 2.05, 3.05, spots=(), sag=.32, su=.42, sv=.36)
        for x, rz in ((-1.62, -90), (1.62, 90)):
            with put(mb, x, 0, 2.38, rz): tri_front(mb, R, .62, .66, wood=_FORT_POST, col=_FORT_PANEL)
    with tint(mb, '#CDCBC6'):                                                            # la scala che scende verso il ponte
        for i in range(L3(18, 14, 8)):
            n = L3(18, 14, 8); zz = -3.6*(i+1)/n; yy = -B-.35-3.9*i/n
            plank(mb, R, (0, yy, zz-.18), (1.9, .40*18/n, .36), long=0)
            [plank(mb, R, (sg*1.08, yy, zz+.05-.55), (.30, .42*18/n, 1.5), long=2) for sg in (-1, 1)]
    return mb, []


def stone_field_at(mb, R, x, y, rz, w, z0, z1):
    with put(mb, x, y, 0, rz): stone_field(mb, R, 0, w, z0, z1, .16, row=(.24, .34), wd=(.4, .9))


Y0_FORT = 2.85


def _fort_door(mb, R):
    """Portone a due battenti sotto una tettoia: dice quanto e' grande la fortezza."""
    with tint(mb, '#5A2A20'): plank(mb, R, (0, -.12, .72), (1.05, .10, 1.44), long=2); [plank(mb, R, (sg*.62, -.16, .78), (.16, .20, 1.60), long=2) for sg in (-1, 1)]; plank(mb, R, (0, -.18, 1.58), (1.6, .24, .18), long=0)


def _fort_finial_at(mb, R, x, z):
    with put(mb, x, 0, 0): _fort_finial(mb, R, z, .62)


def mountain_far_bridge(R):
    """Una campata di ponte: arco a conci, spalle, pila alta che scende nelle nubi e parapetti. Lunga 8,5 unita' (34 m), la pila sta all'inizio."""
    mb = MB(); L, W, r, low = 8.5, 1.05, 3.45, 12.; c = L/2; spring = -4.45
    for sg in (-1, 1):
        with put(mb, 0, sg*W, 0, 0 if sg < 0 else 180):
            f = 1 if sg < 0 else -1; X_ = lambda x: x*f
            n = L3(17, 13, 9)
            for i in range(n):                                                          # ghiera dell'arco
                a = math.pi*(i+.5)/n; p = Vector((X_(c+math.cos(a)*(r+.24)), -.06, spring+math.sin(a)*(r+.24)))
                with tint(mb, R.choice(('#D8D6D2', '#C6CAD4', '#B7BCC9'))), put(mb, p.x, p.y, p.z, 0, 0, math.degrees(math.pi/2-a)*f): plank(mb, R, (0, 0, 0), (math.pi*(r+.24)/n*.95, .30, .56), long=0)
            k = L3(26, 20, 12)
            for i in range(k):                                                          # muro sopra l'arco, a strisce che seguono la curva
                x0, x1 = L*i/k, L*(i+1)/k; m = (x0+x1)/2-c; z0 = spring+math.sqrt(max(0, (r+.46)**2-m*m)) if abs(m) < r+.46 else spring
                a, b = sorted((X_(x0), X_(x1)))
                with tint(mb, R.choice(_FORT_STONE)):
                    if z0 < -.12: stone_field(mb, R, a, b, z0, 0, .10, row=(.30, .46), wd=(.3, .7))
            with tint(mb, '#CFD0D4'): a, b = sorted((X_(0), X_(L))); stone_field(mb, R, a, b, 0, .55, .22, row=(.26, .32), wd=(.5, 1.0)); plank(mb, R, ((a+b)/2, .0, .60), (L, .46, .13), long=0); [plank(mb, R, (X_(L*(i+.5)/4), 0, .78), (.34, .40, .30), long=0) for i in range(4)]
    quad(mb, [(0, -W, .0), (L, -W, .0), (L, W, .0), (0, W, .0)], S_PAINT[2], (.55, .56, .60))
    m = L3(18, 14, 8)
    for i in range(m):                                                                  # intradosso
        a, b = math.pi*i/m, math.pi*(i+1)/m; P = [(c+math.cos(q)*r, y, spring+math.sin(q)*r) for q, y in ((a, W), (a, -W), (b, -W), (b, W))]; quad(mb, P[::-1], S_PAINT[2], (.34, .36, .42))
    for x in (0., L):                                                                   # mezza pila a ogni capo, cosi' le campate si sommano
        with put(mb, x, 0, spring): _fort_wall(mb, R, L/2-r, W+.12, low, 2.2)
        with put(mb, x, 0, spring+.02), tint(mb, '#D2D2D4'): plank(mb, R, (0, 0, 0), (2*(L/2-r)+.35, 2*W+.65, .26), long=0)
    cushions_(mb, R, [(R.uniform(.2, L-.2), R.choice((-W, W))+R.uniform(-.12, .12), .66, R.uniform(.12, .26)) for _ in range(16)]); tufts(mb, R, [(R.uniform(.4, L-.4), R.choice((-W+.2, W-.2))) for _ in range(12)], 1.4)   # muschio sui parapetti, erba sul piano
    return mb, []


LATE.update({'mountain_far_fortress': mountain_far_fortress, 'mountain_far_bridge': mountain_far_bridge})
