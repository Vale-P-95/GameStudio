# ---------- angolo dei panni (riva ovest, tavola angoli, terzo riquadro): stenditoio alto, scala di corda, ferramenta, vasi e nasse. Fronte verso -Y.
CL_CREAM, CL_TEAL, CL_CORAL, CL_WAVE, CL_IRON = '#EADFC2', '#3F9C96', '#D9745C', '#2F7F80', '#55545A'
CL_X, CL_TOP = 1.95, 3.0   # pali a x = +-CL_X, corda a CL_TOP: sotto i teli Wren (1,7 m) passa


def _cl_line(x): return CL_TOP-.10*(1-(x/CL_X)**2)


def _cl_wave(mb, first, cx, w, z_band, col=CL_WAVE, curl=True):
    """Onda ricamata appoggiata sul telo gia' simulato: un raggio per punto trova la stoffa, davanti e dietro."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([tuple(p) for p in mb.v], [tuple(f) for f in mb.f[first:]]); inv = mb.M.inverted()

    def ribbon(line, half, side, col):
        vs, us, run = [], [], []
        def flush():
            if len(run) > 1:
                n = len(vs)//2
                for p, dz in run:
                    for q in (-half, half):                                           # UV della stoffa come in linen.py: stesso vento del telo sotto
                        v_ = p+Vector((0, 0, q)); vs.append(v_); us.append((min(.99, max(.01, (v_.x-cx)/2.4+.5))/4, max(0, min(1, (_cl_line(v_.x)-v_.z)/2))))
                F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n, len(vs)//2-1)]; faces.extend(F if side < 0 else [f[::-1] for f in F])
            run.clear()
        faces = []
        for x, z in line:
            o = mb.M @ Vector((x, side*.6, z)); hit = T.ray_cast(o, Vector((0, -side, 0)), 1.2)[0]
            if hit is None: flush(); continue
            run.append((inv @ hit+Vector((0, side*.007, 0)), 0))
        flush()
        if faces:
            with tint(mb, col): mb.add(vs, faces, us, [1.]*len(vs), 3, False)

    n = L3(64, 36, 18); wav = []
    for i in range(n+1):                                     # creste arricciate: la x torna un poco indietro in cima a ogni onda
        t = i/n; a = 2*math.pi*3*t
        wav.append((cx-w*.43+w*.86*t-.030*math.sin(a), _cl_line(cx)-z_band+.045*(1-math.cos(a))-.045))
    for side in (-1, 1):
        if curl: ribbon(wav, .020, side, col)
        for dz, half in ((-.11, .016), (.10, .008)) if curl else ((-.035, .020), (.035, .008)): ribbon([(cx-w*.45+w*.9*i/20, _cl_line(cx)-z_band+dz) for i in range(21)], half, side, col)


def _cl_peg(mb, R, x, z):
    """Molletta: come quella di linen.py, che nel build viene coperta dal peg della segheria."""
    with put(mb, x, 0, z, R.uniform(-5, 5), R.uniform(-9, 9), 0), tint(mb, R.choice(('#C9A06A', '#B98A55', '#D2B07C'))):
        for sg in (-1, 1): plank(mb, R, (0, sg*.017, .006), (.021, .011, .098), Matrix.Rotation(math.radians(sg*4), 4, 'X'), long=2, bev=.003)


def _cl_towel(mb, R, x, w, h, col, trim, wave=False, band=None):
    first = len(mb.f); g = globals(); old = g['peg']; g['peg'] = _cl_peg
    try:
        with put(mb, x, 0, 0): garment(mb, R, 'telo', w, h, col, 0, trim, lambda t: _cl_line(x+t))
    finally: g['peg'] = old
    if wave: _cl_wave(mb, first, x, w, h*.70)
    elif band: _cl_wave(mb, first, x, w, h*.80, band, False)


def _cl_frame(mb, R):
    """Telaio a cavalletto con la scala di corda buttata sopra: scende davanti a pioli, il capo avanzato arrotolato a terra."""
    H, hw, foot = 2.05, .46, .55
    with tint(mb, SEA_WOOD2):
        for sx in (-1, 1):
            x = sx*hw
            log(mb, R, (x*1.12, -.12, 0), (x, .10, H+.10), .055, .045, wob=.10)
            log(mb, R, (x*1.12, .72, 0), (x, .08, H+.04), .055, .045, wob=.10)
            wrap(mb, x, .09, H, .075, 3)
        log(mb, R, (-hw-.16, .09, H), (hw+.16, .09, H), .058, wob=.08)
        log(mb, R, (-hw-.02, .44, .95), (hw+.02, .44, .95), .032, wob=.08, seg=2)
    top, low = Vector((0, -.02, H+.07)), Vector((0, -foot-.05, .06)); hr = .27
    at = lambda t: top.lerp(low, t)+Vector((0, -.07*math.sin(math.pi*t), 0))
    for sx in (-1, 1):
        o = Vector((sx*hr, 0, 0))
        cord(mb, [Vector((sx*hr, .20, H-.30)), Vector((sx*hr, .16, H+.02)), Vector((sx*hr, .09, H+.09))]+[at(i/10)+o for i in range(11)], .024)
    for i in range(7):
        p = at((i+.6)/7.3); tilt = R.uniform(-.015, .015)
        with tint(mb, R.choice((SEA_WOOD, '#B8905C'))): log(mb, R, p+Vector((-hr-.07, -.02, tilt)), p+Vector((hr+.07, -.02, -tilt)), .034, wob=.08, seg=2)
        for sx in (-1, 1): wrap(mb, sx*hr, p.y-.005, p.z, .036, 2)
    for sx in (-1, 1):
        cord(mb, [Vector((sx*hr+.11*math.cos(a)*(1-.03*j)-.11, -foot-.12+.10*math.sin(a), .03+.004*j)) for j, a in enumerate(i*.55 for i in range(L3(22, 14, 8)))], .022)


def _cl_crate(mb, R, s, h, lid=False):
    with tint(mb, SEA_WOOD): crate(mb, R, s, h)
    with tint(mb, SEA_WOOD2):
        for sx in (-1, 1):
            for sy in (-1, 1): plank(mb, R, (sx*s*.5, sy*s*.5, h*.5), (.07, .07, h+.02))
        log(mb, R, (-s*.44, -s*.53, h*.10), (s*.44, -s*.53, h*.90), .028, wob=.04, seg=1, flat=.5)
        if lid:
            for i in range(4): plank(mb, R, (0, -s/2+s*(i+.5)/4, h+.015), (s+.05, s/4-.012, .035))


def _cl_hardware(mb, R, s, h):
    """Ferramenta nella cassa: chiave, ganci, anelli, maglie di catena, chiodi e un rotolo di cima."""
    z = h*.66
    with tint(mb, CL_IRON):
        log(mb, R, (-.22, -.16, z+.06), (.14, .12, z+.20), .022, wob=.02, seg=1)
        for c, d in (((.14, .12, z+.20), 1), ((-.22, -.16, z+.06), -1)):                     # chiave: due ganasce aperte
            for a in (-1, 1): log(mb, R, c, (c[0]+d*.07-a*.035, c[1]+d*.04+a*.045, c[2]+d*.035), .020, .012, wob=.02, seg=1)
    def ring(c, r, rx, ry, col=CL_IRON, th=.014):
        M = Matrix.Rotation(math.radians(rx), 3, 'X') @ Matrix.Rotation(math.radians(ry), 3, 'Y')
        cord(mb, [Vector(c)+M @ Vector((math.cos(a)*r, math.sin(a)*r, 0)) for a in (2*math.pi*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], th, col)
    ring((.17, -.13, z+.10), .085, 25, 15); ring((-.14, .15, z+.09), .06, -30, 40)
    for i in range(6): ring((s*.5-.06+.022*min(i, 2), -.05-.055*i if i < 3 else -.16-.02*i, h+.01-.065*max(0, i-2)), .038, 90 if i % 2 else 10, 0 if i % 2 else 75, th=.011)
    for x, y in ((.02, .19), (-.19, .02)):                                                   # ganci a J
        cord(mb, [Vector((x, y, z+.32))]+[Vector((x+.06-.06*math.cos(a), y, z+.13-.06*math.sin(a))) for a in (math.pi*i/6 for i in range(7))], .016, CL_IRON)
        ring((x, y, z+.35), .032, 90, 0, th=.010)
    for i in range(L3(14, 7, 3)):
        p = Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), z+R.uniform(.02, .07))); a = R.uniform(0, 6.28)
        with tint(mb, R.choice((CL_IRON, '#7A5A48'))): log(mb, R, p, p+Vector((math.cos(a)*.12, math.sin(a)*.12, .02)), .012, .006, wob=.02, seg=1)


def _cl_pot(mb, R, x, y, s, bloom=None):
    with put(mb, x, y, 0, R.uniform(0, 360)):
        merge(mb, pot(R, s, False))
        leaves(mb, R, (0, 0, .42*s), (.15*s, .15*s, .11*s), L3(70, 26, 8), s=L3(.085, .13, .2)*s**.5)
        if bloom:
            with tint(mb, bloom):
                for _ in range(L3(16, 8, 3)):
                    a = R.uniform(0, 6.28); d = R.random()**.5*.15*s
                    lathe(mb, [(0, -.006, .8), (.028*s, .006, 1.1), (0, .022, 1.2)], PLASTER, (math.cos(a)*d, math.sin(a)*d, .42*s+.10*s*(1-(d/(.17*s))**2)+.02), n=5)


def _cl_planter(mb, R, x, y, w):
    """Fioriera di assi con piedini, piena di verde e fiori."""
    with put(mb, x, y, 0, R.uniform(-4, 4)):
        for sx in (-1, 1): plank(mb, R, (sx*(w/2-.08), 0, .035), (.10, .34, .07), long=1)
        with tint(mb, SEA_WOOD):
            for z in (.13, .25):
                for sy in (-1, 1): plank(mb, R, (0, sy*.15, z), (w, .035, .112))
                for sx in (-1, 1): plank(mb, R, (sx*w/2, 0, z), (.035, .30, .112), long=1)
        with tint(mb, SEA_WOOD2):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*w/2, sy*.15, .20), (.06, .06, .30))
        quad(mb, [(-w/2, -.15, .27), (w/2, -.15, .27), (w/2, .15, .27), (-w/2, .15, .27)], DARK, 1.)
        for i in range(4): leaves(mb, R, (-w/2+w*(i+.5)/4, R.uniform(-.03, .03), .36+R.uniform(-.02, .05)), (w*.15, .15, .12), L3(48, 20, 6), s=L3(.08, .13, .22))
        for col in ('#E9A0A8', '#F2E4C4', '#D9745C'):
            with tint(mb, col):
                for _ in range(L3(9, 4, 2)):
                    lathe(mb, [(0, -.006, .8), (.026, .006, 1.1), (0, .022, 1.2)], PLASTER, (R.uniform(-w*.46, w*.46), R.uniform(-.17, .06), R.uniform(.43, .50)), n=5)


def farshore_corner_laundry(R):
    mb = MB()
    for x in (-CL_X, CL_X):
        sx = 1 if x > 0 else -1
        pile(mb, R, x, 0, -.5, CL_TOP+.22, .085, .012)
        with tint(mb, SEA_WOOD2):
            log(mb, R, (x, -.30, CL_TOP+.12), (x, .30, CL_TOP+.12), .045, wob=.08, seg=2)                 # traversa dello stenditoio
            for sy in (-1, 1): log(mb, R, (x, 0, CL_TOP-.24), (x, sy*.24, CL_TOP+.08), .028, wob=.08, seg=1)
        wrap(mb, x, 0, CL_TOP, .105, 4); wrap(mb, x, 0, .55, .11, 3)
        cord(mb, [Vector((x+sx*.08, 0, CL_TOP-.03)), Vector((x+sx*.11, -.03, CL_TOP-.28)), Vector((x+sx*.09, -.02, CL_TOP-.48))], .016)
    m = L3(30, 14, 6); cord(mb, [Vector((x, 0, _cl_line(x))) for x in (-CL_X+2*CL_X*i/m for i in range(m+1))], L3(.019, .018, .024))
    _cl_towel(mb, R, -1.30, .80, .98, CL_CREAM, CL_WAVE, True)
    _cl_towel(mb, R, -.38, .68, 1.02, CL_TEAL, '#2C736F', band='#8FC4B8')
    _cl_towel(mb, R, .46, .60, .74, '#E6D3AA', None, band='#C99A6A')
    _cl_towel(mb, R, 1.33, .80, .96, CL_CORAL, '#B4533F', band='#EFD3A8')
    # sinistra: telaio con la scala di corda, nasse
    with put(mb, -2.78, .25, 0, 16): _cl_frame(mb, R)
    trap(mb, R, -3.45, -.62, 0, .34, .60); trap(mb, R, -2.86, -.98, .24, .27, .48, 80, -35)
    # destra: casse con la ferramenta, rotolo di cima
    with put(mb, 2.55, -.22, 0, -12): _cl_crate(mb, R, .66, .48); _cl_hardware(mb, R, .66, .48)
    with put(mb, 2.98, .48, 0, 14):
        _cl_crate(mb, R, .52, .42, True)
        cord(mb, [Vector((math.cos(a)*(.19-.0022*j), math.sin(a)*(.19-.0022*j), .455+.0018*j)) for j, a in enumerate(i*.5 for i in range(L3(36, 22, 12)))], .026)
    # vasi e fioriera ai piedi dei pali
    _cl_planter(mb, R, 1.55, .36, .95)
    _cl_pot(mb, R, -1.72, -.20, 1.45, '#E9A0A8'); _cl_pot(mb, R, -1.40, .12, 1.0); _cl_pot(mb, R, 2.12, -.42, .95, '#F2E4C4')
    tufts(mb, R, [(-CL_X-.15, .1), (-CL_X+.1, -.18), (CL_X-.12, -.12), (CL_X+.18, .14), (-3.2, .1), (3.3, .3)], .8)
    boxes = [((x-.11, -.11, -.4), (x+.11, .11, CL_TOP+.2)) for x in (-CL_X, CL_X)]
    boxes += [((2.21, -.56, 0), (2.89, .12, .50)), ((2.70, .20, 0), (3.26, .76, .46))]
    return mb, boxes


FARSHORE_CORNER_LAUNDRY = {"coast_far_laundry": farshore_corner_laundry}
