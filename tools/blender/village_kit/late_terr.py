# ---------- terrazze e osservatorio dei Narrows (tavole narrows-estensione-3 e 4): schiere rosa coi ballatoi, pino del ciglio, gradinata del planetario, orto
# Fronte verso -Y, quota 0 = piano d'appoggio. Il ballatoio delle schiere sta a 3,25 m, la stessa quota del gradino di terra a monte.
_TERR_F, _TERR_TILE, _TERR_TILE2 = 3.25, '#B0664A', '#9C5A48'
_TERR_WARM = ('#A8835A', '#93704C', '#B8926A')


@contextmanager
def _terr_lean(on=True, lod=1):
    """Dentro il blocco i pezzi minuti o in ombra si fanno col secondo livello di dettaglio: meno triangoli dove non si vedono."""
    global C
    o = C; C = LodCfg(max(lod, o.lod)) if on else o
    try: yield
    finally: C = o


def _terr_panel(mb, R, X, Y, z, H, doors=(), wins=(), col='#E0917C', bays=(3, 2), full=(0,)):
    """Muri a telaio come panel_house; solo i lati in `full` hanno tutto il dettaglio, il retro e' piu' leggero."""
    for q, (x, y, rz, w) in enumerate(face_sides(-X, X, -Y, Y)):
        with put(mb, x, y, 0, rz):
            with _terr_lean(lod=1+(q == 2)), thick(1.10): timber_wall(mb, R, w, H, z, col, bays[q % 2], brace=(), wood=OLDW)
            with _terr_lean(), tint(mb, OLDW): beam(mb, R, (-.05, z+H-.05), (w+.05, z+H-.05), .19, .20)
            with _terr_lean(q not in full):
                for d in doors:
                    if d[0] == q:
                        with put(mb, d[1], -.05, z): door(mb, R, .98, 1.95, arch=False, col=d[2], stones=False, step=False)
            with _terr_lean():
                for v in wins:
                    if v[0] == q:
                        with put(mb, v[1], -.07, z+.92): win(mb, R, v[2], v[3], frame=OLDW, lit=True, shutters=v[4] if len(v) > 4 else None, box=len(v) > 4 and q == 0 and z > 2)


def _terr_post(mb, R, x, y, z0, z1, r=.11):
    """Montante di legno di mare su un sasso, legato in alto."""
    with tint(mb, OLDW): log(mb, R, (x, y, z0), (x+R.uniform(-.03, .03), y, z1), r*1.12, r*.92, wob=.13, seg=4)
    wrap(mb, x, y, z1-.32, r*1.15, 2)
    if z0 < .1:
        with _terr_lean(): stones_foot(mb, R, x, y, 4)


def _terr_basket(mb, R, *a):
    with _terr_lean(): coast_basket(mb, R, *a)


def _terr_plinth(mb, R, *a):
    with _terr_lean(): stone_plinth(mb, R, *a)


def _terr_net(mb, R, *a):
    with _terr_lean(): hung_net(mb, R, *a)


def _terr_knee(mb, R, x, y, z, dx, dy=0., k=.55):
    """Saetta fra montante e trave."""
    with tint(mb, OLDW): log(mb, R, (x, y, z-k), (x+dx*k, y+dy*k, z), .06, wob=.1, seg=2)


def _terr_gable(mb, R, x, hw, y0, y1, zE, zR, col, wall):
    """Timpano verso il mare: colmo lungo Y da y0 (fronte) a y1, muro dipinto e una finestrella accesa."""
    with put(mb, x, 0, 0, 90): swept_gable(mb, R, y0-.55, y1, hw+.5, zE-.36, zR+.12, col=col, spots=(), sag=.24, board=DRIFT, su=.42, sv=.38)
    with put(mb, x, y0, zE): tri_front(mb, R, hw, zR-zE-.05, col=wall, wood=OLDW); glow(mb, R, 0, -.06, .30, .42, .44, False)


def _terr_shed(mb, R, x0, x1, y0, y1, z0, z1):
    """Tettoia d'assi: gronda y0 a quota z0, attacco al muro y1 a quota z1."""
    n = max(3, round((x1-x0)/L3(.27, .4, .8))); L = math.hypot(y1-y0, z1-z0); a = math.atan2(z1-z0, y1-y0)
    for i in range(n):
        x = lerp(x0, x1, (i+.5)/n); o = R.uniform(-.09, .05)
        with tint(mb, R.choice(('#A08055', '#8C7050', '#B09064', '#7E6A50'))): plank(mb, R, (x, (y0+y1)/2+o, (z0+z1)/2+.05*(i % 2)), ((x1-x0)/n*1.12, L+.25, .05), Matrix.Rotation(a, 4, 'X'), long=1)
    with tint(mb, OLDW):
        for t in (.06, .9): log(mb, R, (x0-.12, lerp(y0, y1, t), lerp(z0, z1, t)-.09), (x1+.12, lerp(y0, y1, t), lerp(z0, z1, t)-.09), .07, wob=.09, seg=4)
    for _ in range(L3(int((x1-x0)*3), 4, 0)):
        t = R.random(); cushion(mb, R, Vector((R.uniform(x0, x1), lerp(y0, y1, t), lerp(z0, z1, t)+.07)), R.uniform(.07, .15), R.choice(('#7E9443', '#8FA24C', '#6B8238')))


def _terr_ivy(mb, R, x, y, w, top, rz=0):
    """Edera che sale dal piede del muro, foglie in terza superficie."""
    with put(mb, x, y, 0, rz): vines(mb, R, [w*q for q in (.2, .5, .85)], top, d=.12, dens=1.7, lim=(0, w))


def _terr_pots(mb, R, spots, z=0.):
    """Vasi di coccio con erbe e fiori."""
    for x, y, s in spots:
        with put(mb, x, y, z), tint(mb, R.choice(('#B96F4C', '#A8603F', '#C48660'))): lathe(mb, rounded([(.11*s, 0, .6), (.17*s, .22*s, 1), (.19*s, .28*s, 1.1), (.16*s, .28*s, .6), (0, .24*s, .4)]), PLASTER, n=L3(14, 9, 6))
        greens = [hx(c) for c in ('#5F8F3E', '#7DA64A', '#4B7836')]; bl = hx(R.choice(('#E0709A', '#F2E3D2', '#E58B4A', '#B58AD0')))
        for _ in range(L3(46, 20, 7)):
            a = R.uniform(0, 6.28); lam(mb, Vector((x+math.cos(a)*.06*s, y+math.sin(a)*.06*s, z+.25*s)), Vector((math.cos(a), math.sin(a), R.uniform(.5, 2.4))), R.uniform(.18, .34)*s, L3(.022, .035, .06), R.choice(greens), R.uniform(.7, 1.1))
        for _ in range(L3(9, 5, 2)): a = R.uniform(0, 6.28); d = R.uniform(.05, .2)*s; f_puff(mb, R, (x+math.cos(a)*d, y+math.sin(a)*d, z+R.uniform(.42, .6)*s), .036, bl)


def _terr_seat(mb, R, x, y, rz=0):
    """Panca coi cuscini accanto alla porta."""
    with put(mb, x, y, 0, rz):
        with tint(mb, SEA_WOOD):
            for i in range(2): plank(mb, R, (0, -.11+.22*i, .44), (1.35, .2, .06))
            for s in (-.52, .52): plank(mb, R, (s, 0, .21), (.09, .38, .42), long=2)
        for i, c in enumerate(('#C85A3E', '#2F8C8A', '#E0B65A')):
            with put(mb, -.42+.4*i, .1, .62, R.uniform(-12, 12), 18), tint(mb, c): plank(mb, R, (0, 0, 0), (.36, .13, .34), bev=.055)


def _terr_table(mb, R, x, y):
    """Tavolo tondo con due sgabelli e le ciotole."""
    with put(mb, x, y):
        with tint(mb, '#A77A4E'): lathe(mb, [(.12, 0, .6), (.07, .1, .9), (.07, .62, .9), (.46, .66, .7), (.48, .70, 1), (.46, .73, 1.1), (0, .73, 1)], W_PAINT[0], n=L3(18, 11, 7))
        for a, c in ((.4, AQUA), (2.4, CREAM), (4.4, TERRA_P)):
            with tint(mb, c): lathe(mb, [(.03, .73, .8), (.075, .79, 1.05), (.06, .79, .5), (0, .75, .4)], PLASTER, (.26*math.cos(a), .26*math.sin(a), 0), n=L3(10, 7, 5))
        for a in (.3, 3.0):
            with tint(mb, SEA_WOOD2): lathe(mb, [(.15, 0, .6), (.12, .2, .9), (.17, .4, 1), (.16, .44, 1.1), (0, .44, 1)], W_PAINT[1], (.75*math.cos(a), .75*math.sin(a), 0), n=L3(12, 8, 6))


def _terr_rails(mb, R, pts, z):
    """Parapetti del ballatoio e relative scatole."""
    out = []
    for a, b in pts:
        rail(mb, R, (*a, z), (*b, z), .92); out.append(((min(a[0], b[0])-.05, min(a[1], b[1])-.05, z), (max(a[0], b[0])+.05, max(a[1], b[1])+.05, z+.95)))
    return out


def _terr_row_gallery(R):
    """Schiera lunga 10 m: botteghe a terra, ballatoio continuo con scala esterna a sinistra, timpano alto sul fronte a destra, tettoia d'assi sul resto."""
    mb = MB(); X, Y, z, F = 5., 1.9, .28, _TERR_F; H1, H2 = F-z, 2.4; top = F+H2; yg = -Y-1.55
    _terr_plinth(mb, R, X+.1, Y+.1, z)
    _terr_panel(mb, R, X, Y, z, H1, doors=((0, 4.35, TEAL), (0, 8.7, '#2F7A78')), wins=((0, 2.3, .8, .85, TEAL), (0, 6.6, 1.15, .95, TEAL), (1, 1.9, .9, .85, TEAL), (3, 1.9, .9, .85, TEAL)), col=PINK2, bays=(6, 2))
    _terr_panel(mb, R, X, Y, F, H2, doors=((0, 2.9, TEAL), (2, 6.4, TEAL)), wins=((0, 1.05, .75, .8, TEAL), (0, 4.9, .85, .8, TEAL), (0, 7.45, .7, .85, TEAL), (0, 9.0, .7, .85, TEAL), (1, 1.9, .9, .8, TEAL), (3, 1.9, .9, .8, TEAL), (2, 2.4, .8, .8, TEAL)), col=PINK, bays=(6, 2))
    swept_gable(mb, R, -X-.6, X+.55, Y+.62, top-.40, top+1.55, col=_TERR_TILE, spots=(), sag=.34, board=DRIFT, su=.42, sv=.38)
    for x, rz in ((-X, -90), (X, 90)):
        with put(mb, x, 0, top, rz): tri_front(mb, R, Y, 1.45, col=PINK, wood=OLDW)
    # timpano grande a destra, che copre il ballatoio
    gx, hw = 3.25, 1.72; _terr_gable(mb, R, gx, hw, yg+.12, .2, top-.05, top+1.75, _TERR_TILE2, PINK2)
    # ballatoio
    slab(mb, R, -X-.2, X+.25, yg, -Y+.05, F); slab(mb, R, -.62, .62, yg-1.05, yg+.1, F)
    for x in (-X+.05, -1.55, gx-hw, X-.03):
        _terr_post(mb, R, x, yg+.12, -.35, F-.12); _terr_post(mb, R, x, yg+.12, F, top-(.12 if x > 0 else .62), .09)
        with tint(mb, OLDW): log(mb, R, (x, yg+.1, F-.34), (x, -Y, F-.34), .09, wob=.08, seg=2)
        _terr_knee(mb, R, x, yg+.12, F-.28, 1 if x < 4 else -1)
    for x, s in ((gx-hw, 1), (gx+hw, -1)): _terr_knee(mb, R, x, yg+.12, top-.08, s)
    with tint(mb, OLDW): log(mb, R, (gx-hw-.25, yg+.1, top-.06), (gx+hw+.2, yg+.1, top-.06), .12, wob=.08, seg=4)
    _terr_shed(mb, R, -X-.25, gx-hw-.25, yg-.28, -Y-.02, top-.52, top-.10)
    for x in (-.55, .55): _terr_post(mb, R, x, yg-.95, -.35, F-.12, .1)
    # scala esterna: dal selciato al pianerottolo
    s0, s1, sy = -5.35, -.6, yg-.52
    stair(mb, R, (s0, sy, 0), (s1, sy, F), .98, rails=(-1,)); rail(mb, R, (s0+.1, sy+.5, .1), (s1-1.6, sy+.5, F-1.1), .9, 3)
    boxes = [((-X-.12, -Y-.12, -.5), (X+.12, Y+.12, top+.5)), ((-X-.2, yg, F-.22), (X+.25, -Y+.05, F)), ((-.62, yg-1.05, F-.22), (.62, yg, F)), ((s0, sy-.5, -.3), (s1, sy+.5, 0), 0., F, 'x')]
    boxes += _terr_rails(mb, R, (((-X-.12, yg+.05), (-.66, yg+.05)), ((.62, yg+.05), (X+.16, yg+.05)), ((-X-.12, yg+.05), (-X-.12, -Y)), ((X+.16, yg+.05), (X+.16, -Y)), ((-.55, yg-1.0), (.55, yg-1.0)), ((.56, yg-1.0), (.56, yg))), F)
    boxes += [((x-.12, y-.12, -.3), (x+.12, y+.12, F-.2)) for x, y in ((-1.55, yg+.12), (gx-hw, yg+.12), (X-.03, yg+.12), (-.55, yg-.95), (.55, yg-.95))]
    # vita di ogni giorno: a destra la bottega del pesce, al centro la porta di casa, sopra reti e panni
    with put(mb, 1.35, -Y-.02, 0): _terr_shed(mb, R, -.95, .95, -.95, 0, 2.28, 2.55)
    table(mb, R, 1.5, -Y-.6, 1.6, .7, .85); _terr_basket(mb, R, 1.15, -Y-.6, .89, .24, .13, 'fish'); _terr_basket(mb, R, 1.8, -Y-.58, .89, .24, .13, 'mussel')
    with tint(mb, SEA_WOOD): log(mb, R, (gx-hw, yg+.12, 2.42), (X-.05, yg+.12, 2.46), .045, wob=.1, seg=3)
    fish_row(mb, R, (gx-hw+.15, yg+.12, 2.40), (gx-.3, yg+.12, 2.40), 6, .42)
    _terr_seat(mb, R, 2.75, -Y-.34); _terr_net(mb, R, 1.7, 3.6, yg-.02, F+.88, 1.35, 2.)
    draped(mb, R, -4.1, yg+.05, F+.95, .8, .85, '#2F8C8A', '#EADFC0'); draped(mb, R, -3.15, yg+.05, F+.95, .55, .6, '#E6D6B0', '#D77F54'); draped(mb, R, 4.35, yg+.05, F+.95, .5, .7, '#C85A3E', '#E8C978')
    for i, (x, l) in enumerate(((-2.4, .5), (-2.05, .75), (-2.7, .85))):
        cord(mb, [Vector((x, yg+.0, F-.2)), Vector((x, yg+.0, F-.2-l))], .012)
        with put(mb, x, yg+.0, F-.46-l), tint(mb, ('#6FB6A8', '#C98E52', '#8FB0B8')[i]): lathe(mb, [(0, 0, .7), (.09, .04, 1), (.12, .13, 1.2), (.09, .22, 1.1), (0, .26, 1)], PLASTER, n=L3(10, 7, 5))
    for p in ((-1.35, yg+.02, F-.42), (gx, yg-.18, top-.32), (-.1, -Y-.3, 2.45), (-3.4, yg+.05, top-.78), (4.55, -Y-.3, 2.45)): lantern(mb, R, *p)
    goods(mb, R, 0, (('barrel', -2.4, -Y-.55), ('barrel', -3.0, -Y-.5), ('crate', -3.75, -Y-.55), ('trap', -4.5, -Y-.5), ('barrel', 4.6, yg-.3), ('basket', 4.05, yg-.35), ('rope', -1.75, yg-.0)))
    with _terr_lean(): goods(mb, R, F+.02, (('trap', -4.6, -Y-.4), ('crate', -.4, -Y-.36), ('basket', 1.1, -Y-.4), ('barrel', 4.7, -Y-.45)))
    _terr_pots(mb, R, ((-.95, -Y-.35, 1.1), (.25, -Y-.4, .95), (3.0+1.6, -Y-.32, 1.)), 0); _terr_pots(mb, R, ((-1.25, -Y-.3, .8), (2.1, -Y-.3, .9), (3.45, -Y-.3, .8)), F+.02)
    _terr_ivy(mb, R, 1.95, -Y-.06, .7, 2.6); _terr_ivy(mb, R, -X-.06, 1.6, 1.8, 4.6, -90); brick_stack(mb, R, -2.6, .75, top+.55, top+2.35, .21)
    tufts_at(mb, R, -X, X, Y+.12, Y+.45, 0, L3(14, 6, 3)); cushions_(mb, R, [(R.uniform(-X, X), Y+.25, 0, R.uniform(.15, .28)) for _ in range(6)])
    return mb, boxes


def _terr_row_workshop(R):
    """Schiera di 9,4 m: a sinistra la sala bassa col grande timpano ondulato, a destra due piani col ballatoio, la tettoia dell'essiccatoio e la scala sul fianco."""
    mb = MB(); F = _TERR_F; Y, z = 1.9, .28
    # sala bassa
    ax, aw, ay, aH = -2.75, 1.95, 2.45, 2.62; at = z+aH
    with put(mb, ax, 0, 0):
        for q, (x, y, rz, w) in enumerate(face_sides(-aw-.1, aw+.1, -ay-.1, Y+.1)):
            with put(mb, x, y, 0, rz), tint(mb, '#B9AEA2'): stone_wall(mb, R, w, z, z0=-.5, row=(.22, .34), wd=(.3, .62))
        for q, (x, y, rz, w) in enumerate(face_sides(-aw, aw, -ay, Y)):
            with put(mb, x, y, 0, rz):
                with _terr_lean(lod=1+(q in (1, 2))), thick(1.15): timber_wall(mb, R, w, aH, z, PINK, 3 if q % 2 == 0 else 2, brace=(), wood=OLDW)
                if q == 0:
                    with put(mb, 1.45, -.05, z): door(mb, R, 1.35, 2.1, arch=False, col=TEAL, stones=False, step=False)
                    with _terr_lean(), put(mb, 3.05, -.07, z+.85): win(mb, R, .8, .9, frame=TEAL, shutters=TEAL, lit=True)
                elif q == 3:
                    with _terr_lean(), put(mb, w/2, -.07, z+.9): win(mb, R, .9, .85, frame=TEAL, shutters=TEAL, lit=True)
    _terr_gable(mb, R, ax, aw, -ay-.72, Y+.3, at-.02, at+1.7, _TERR_TILE, PINK2)
    for sx in (-1, 1):
        _terr_post(mb, R, ax+sx*(aw+.05), -ay-.72, -.3, at-.05, .13); _terr_knee(mb, R, ax+sx*(aw+.05), -ay-.72, at-.08, -sx)
        with tint(mb, OLDW): log(mb, R, (ax+sx*(aw+.02), -ay-.8, at-.02), (ax+sx*(aw+.02), Y, at-.02), .12, wob=.08, seg=4)
    with tint(mb, OLDW): log(mb, R, (ax-aw-.3, -ay-.75, at), (ax+aw+.3, -ay-.75, at), .14, wob=.09, seg=5)
    planks_y(mb, R, ax-1.2, ax+.35, -ay-1.0, -ay-.1, z-.05); _terr_seat(mb, R, ax+1.25, -ay-.32)
    # corpo a due piani
    bx, X = 1.98, 2.75; top = F+2.35; yg = -Y-1.45
    with put(mb, bx, 0, 0):
        _terr_plinth(mb, R, X+.1, Y+.1, z)
        _terr_panel(mb, R, X, Y, z, F-z, doors=((0, 4.55, '#2F7A78'),), wins=((0, 2.95, .8, .85, TEAL), (1, 2.6, .8, .85, TEAL)), col=PINK2, bays=(4, 2), full=(0, 1))
        _terr_panel(mb, R, X, Y, F, top-F, doors=((0, 1.75, TEAL), (1, 2.7, TEAL)), wins=((0, .75, .55, .75), (0, 3.3, .75, .85, TEAL), (0, 4.7, .75, .85, TEAL), (3, 1.9, .9, .8, TEAL), (2, 1.6, .8, .8, TEAL), (2, 4.0, .8, .8, TEAL)), col=PINK, bays=(4, 2), full=(0, 1))
        swept_gable(mb, R, -X-.5, X+.6, Y+.7, top-.40, top+1.5, col=COAL_, spots=(), sag=.32, board=DRIFT, su=.44, sv=.38)
        for x, rz in ((-X, -90), (X, 90)):
            with put(mb, x, 0, top, rz): tri_front(mb, R, Y, 1.4, col=PINK, wood=OLDW); glow(mb, R, 0, -.06, .3, .4, .42, False)
    x0, x1 = bx-X+.55, bx+X+.05
    slab(mb, R, x0, x1, yg, -Y+.05, F)
    for x in (x0+.1, 2.1, x1-.12):
        _terr_post(mb, R, x, yg+.12, -.35, F-.12); _terr_knee(mb, R, x, yg+.12, F-.28, 1 if x < 4 else -1)
        with tint(mb, OLDW): log(mb, R, (x, yg+.1, F-.34), (x, -Y, F-.34), .085, wob=.08, seg=2)
    for x in (x0+.1, x1-.12): _terr_post(mb, R, x, yg+.12, F, top-.5, .085)
    _terr_shed(mb, R, x0-.1, x1+.1, yg-.2, -Y-.04, top-.58, top-.16)
    _terr_shed(mb, R, x0+.05, 3.35, yg-1.35, yg+.0, 2.2, 2.62)                                  # tettoia bassa dell'essiccatoio
    for x in (x0+.25, 3.2): _terr_post(mb, R, x, yg-1.2, -.3, 2.12, .085)
    for y, h in ((yg-1.2, 1.98), (yg-.15, 2.12)):
        with tint(mb, SEA_WOOD): log(mb, R, (x0+.25, y, h), (3.2, y, h), .04, wob=.1, seg=3)
    fish_row(mb, R, (x0+.4, yg-1.2, 1.96), (3.05, yg-1.2, 1.96), 8, .44); fish_row(mb, R, (x0+.6, yg-.15, 2.1), (2.3, yg-.15, 2.1), 6, .42)
    # scala sul fianco destro, fino al pianerottolo della porta di sopra
    sx, sy0, sy1 = 5.45, -4.75, -.05
    slab(mb, R, bx+X+.02, 6.0, sy1, 1.55, F); stair(mb, R, (sx, sy0, 0), (sx, sy1, F), .98, rails=(-1,))
    for y in (.15, 1.35): _terr_post(mb, R, 5.85, y, -.35, F-.12, .1)
    boxes = [((ax-aw-.12, -ay-.12, -.5), (ax+aw+.12, Y+.12, at+.9)), ((bx-X-.1, -Y-.12, -.5), (bx+X+.12, Y+.12, top+.5)), ((x0, yg, F-.22), (x1, -Y+.05, F)), ((sx-.5, sy0, -.3), (sx+.5, sy1, 0), 0., F), ((bx+X, sy1, F-.22), (6.0, 1.55, F))]
    boxes += _terr_rails(mb, R, (((x0+.08, yg+.05), (x1-.08, yg+.05)), ((x0+.08, yg+.05), (x0+.08, -Y)), ((x1-.05, yg+.05), (x1-.05, -Y)), ((5.93, sy1), (5.93, 1.5)), ((bx+X+.1, 1.48), (5.93, 1.48))), F)
    boxes += [((x-.12, y-.12, -.3), (x+.12, y+.12, 2.1)) for x, y in ((ax-aw-.05, -ay-.72), (ax+aw+.05, -ay-.72), (x0+.25, yg-1.2), (3.2, yg-1.2), (2.1, yg+.12))]
    # brace e lavoro
    bcx, bcy = 1.25, yg-.65
    for i in range(9):
        a = 2*math.pi*i/9
        with tint(mb, R.choice((T_STONE, '#8F877C'))): boulder(mb, R, (bcx+.4*math.cos(a), bcy+.4*math.sin(a), .08), (.15, .13, .11), .14)
    for i in range(5):
        with tint(mb, '#3E2E26'): log(mb, R, (bcx+.3*math.cos(i*1.26), bcy+.3*math.sin(i*1.26), .05), (bcx-.05*math.cos(i*1.26), bcy-.05*math.sin(i*1.26), .24), .05, wob=.2, seg=1)
    with tint(mb, '#F2A23E'): lathe(mb, [(.22, .02, 1), (.13, .1, 1), (0, .13, 1)], FIRE, (bcx, bcy, 0), n=L3(9, 7, 5))
    table(mb, R, 1.55, -Y-.5, 1.4, .62, .84); _terr_basket(mb, R, 1.35, -Y-.5, .88, .24, .13, 'salt'); wood_rick_ = put(mb, 0, -Y-.04, 0)
    with wood_rick_: wood_rick(mb, R, .1, 1.0, .9)
    _terr_net(mb, R, 2.2, 4.3, yg-.02, F+.88, 1.2, 5.); draped(mb, R, .3, yg+.05, F+.95, .75, .8, '#2F8C8A', '#EADFC0'); draped(mb, R, 1.2, yg+.05, F+.95, .5, .6, '#D77F54', '#E8D8B0')
    for p in ((ax-.95, -ay-.95, at-.35), (x1-.3, yg-.02, F-.42), (.9, yg+.05, top-.84), (5.6, .05, F+1.0)): lantern(mb, R, *p)
    _terr_post(mb, R, 5.9, .05, F, F+1.35, .06)
    goods(mb, R, 0, (('barrel', -4.95, -ay-.5), ('basket', -.55, -ay-.75), ('crate', 1.55, -Y-1.85), ('barrel', 2.65, -Y-1.75), ('rope', 1.6, -Y-2.5), ('barrel', 5.5, .7), ('trap', 5.4, 1.3)))
    with _terr_lean(): goods(mb, R, F+.02, (('basket', 2.35, -Y-.4), ('trap', 4.2, -Y-.45)))
    _terr_pots(mb, R, ((-4.35, -ay-.45, 1.15), (-.75, -Y-.4, 1.), (2.95, -Y-.35, 1.05))); _terr_pots(mb, R, ((1.8, -Y-.32, .85), (3.5, -Y-.32, .85)), F+.02)
    _terr_ivy(mb, R, -.95, -ay-.02, .5, 2.7, 0); _terr_ivy(mb, R, 4.52, -Y-.06, .34, 5.0); _terr_ivy(mb, R, ax-aw-.06, 1.5, 1.5, 2.6, -90)
    brick_stack(mb, R, 3.4, .7, top+.55, top+2.2, .21); brick_stack(mb, R, ax-1.0, 1.0, at+.5, at+2.3, .19)
    tufts_at(mb, R, -4.6, 4.6, Y+.12, Y+.45, 0, L3(14, 6, 3)); cushions_(mb, R, [(R.uniform(-4.6, 4.6), Y+.25, 0, R.uniform(.15, .28)) for _ in range(6)])
    return mb, boxes


# ---------- il pino del ciglio
def _terr_pad(mb, R, c, rx, ry, rz, k):
    """Nuvola d'aghi: cuscino piatto scuro sotto, ciuffi a raggiera chiari in cima."""
    c = Vector(c); sd = R.randrange(90)
    f = lambda a, e: (lambda d: (c+Vector((d.x*rx, d.y*ry, max(-.22, d.z)*rz))*(1+.34*n3(d*2.2, 1., sd)), d))(Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))
    with tint(mb, '#3A6234'): sheet(mb, lambda u, v: c+(f(2*math.pi*u, math.pi*(v-.5))[0]-c)*.86, L3(14, 9, 6), L3(7, 5, 3), PLASTER, lambda u, v: .40+.8*v, lambda u, v: (.3+.3*tri_wave(u*2), .3+.4*v))
    cols = [hx(q) for q in ('#4E7F3A', '#6B9A42', '#3C6A34', '#8BB04E', '#5C8C46')]
    for _ in range(L3(k, k//3, k//11)):
        e = math.asin(R.uniform(-.28, 1.)); p, d = f(R.uniform(0, 6.28), e); p = c+(p-c)*.86; col = R.choice(cols); ax = (d+Vector((R.gauss(0, .3), R.gauss(0, .3), .35))).normalized()
        for _ in range(L3(5, 4, 2)): lam(mb, p, ax+Vector((R.gauss(0, .42), R.gauss(0, .42), R.gauss(.1, .3))), R.uniform(.22, .36)*L3(1, 1.35, 2.4), L3(.026, .04, .085), col, .62+.55*max(0, d.z))


def _terr_brimpine(R):
    """Pino da scogliera, 8 m: tronco rosso a esse portato dal vento verso +X, chiome piatte a nuvola su rami lunghi, radici che stringono la roccia."""
    mb = MB(); B = '#A2593A'
    T = [(-.25, 0, -.6), (0, 0, .35), (.75, .12, 1.35), (1.75, .10, 2.35), (1.95, -.12, 3.5), (1.25, -.05, 4.6), (1.15, .10, 5.6), (1.95, .05, 6.4), (2.7, 0, 6.85)]
    root(mb, R, T, .50, .13, B, .55)
    P_ = ((3, (3.2, .55, 3.0), (4.5, .8, 3.35), 1.55, 1.05, .42), (3, (.9, -1.2, 2.9), (.35, -2.2, 3.35), 1.05, .95, .36), (4, (3.1, -.9, 4.0), (4.4, -1.35, 4.45), 1.6, 1.1, .45), (5, (.0, .5, 5.0), (-1.15, .9, 5.3), 1.35, 1.0, .42),
          (5, (.9, 1.3, 4.9), (.9, 2.3, 5.2), 1.1, 1.0, .4), (6, (.4, -.9, 6.0), (-.3, -1.7, 6.3), 1.2, 1.0, .42), (7, (2.6, 1.0, 6.5), (3.1, 1.75, 6.75), 1.25, 1.0, .42), (7, (3.3, -.6, 6.2), (4.6, -.8, 6.3), 1.7, 1.1, .46), (8, (3.1, 0, 7.0), (3.3, 0, 7.3), 1.75, 1.35, .55), (7, (1.3, .1, 6.9), (.8, .1, 7.2), 1.3, 1.05, .46))
    for j, m, e, rx, ry, rz in P_:
        a, m, e = Vector(T[j]), Vector(m), Vector(e); root(mb, R, [a, m, e+Vector((0, 0, -.08))], .19 if j < 7 else .14, .05, B, .8)
        k = round(105*rx*ry); _terr_pad(mb, R, e+Vector((0, 0, .06)), rx*.78, ry*.80, rz, k); g = R.uniform(0, 6.28)
        for h in range(4):
            q = g+1.57*h; s = R.uniform(.42, .56); c = e+Vector((math.cos(q)*rx*.74, math.sin(q)*ry*.74, R.uniform(-.22, .12)))
            with tint(mb, B): log(mb, R, m.lerp(e, .7), c-Vector((0, 0, .05)), .045, .025, wob=.15, seg=1) if C.lod < 2 else None
            _terr_pad(mb, R, c, rx*s, ry*s*1.1, rz*.8, round(k*s*.55))
    for i, (a, l) in enumerate(((.3, 1.5), (1.3, 1.2), (2.3, 1.7), (3.2, 1.9), (4.2, 1.6), (5.2, 1.3))): root(mb, R, [(-.02, 0, .35), (math.cos(a)*l*.45, math.sin(a)*l*.45, .18), (math.cos(a)*l, math.sin(a)*l, -.35)], .26, .06, B, .9)
    for i in range(L3(9, 6, 4)):
        a = i*.7; d = R.uniform(.9, 1.5); s = R.uniform(.18, .42)
        with tint(mb, R.choice(('#A39C92', '#8F8880', '#B7AE9F'))): boulder(mb, R, (math.cos(a)*d, math.sin(a)*d, -.08), (s*1.3, s, s*.8), .18)
        cushion(mb, R, Vector((math.cos(a)*d, math.sin(a)*d, s*.55)), s*.5, R.choice(('#7E9443', '#8FA24C')))
    with tint(mb, '#3E2A20'): root(mb, R, [(1.4, .1, 3.9), (.55, .55, 4.05), (.1, .9, 3.8)], .07, .02, '#8A7A6A', 1.4)       # un ramo secco
    tufts_at(mb, R, -1.4, 1.4, -1.2, 1.2, 0, L3(16, 7, 3))
    return mb, [((-.45, -.42, -.5), (.5, .42, 1.4)), ((.3, -.35, 1.1), (1.9, .5, 2.4))]


# ---------- osservatorio
def _terr_tide_dais(R):
    """Gradinata tonda del planetario (raggio 4,2 m, piano a 0,32 m) con la mezza cupola d'ardesia alle spalle, aperta verso il mare (-Y); il planetario ci poggia sopra."""
    mb = MB(); r0, r1, r2, h1, h2 = 4.2, 3.75, 3.3, .16, .32
    for rr, z0, z1 in ((r0, -.5, h1), (r1, -.1, h2)):
        with tint(mb, '#8E8474'): lathe(mb, [(rr-.05, z0, .6), (rr-.05, z1-.05, .8), (0, z1-.05, .7)], PLASTER, n=L3(48, 26, 14), rep=6)
        drum_stones(mb, R, rr-.06, z0, z1-.05, .08, row=(.14, .2), wd=(.45, .8))
    def ring(ra, rb, z, n, off, cols):                                                              # lastre a settore, giunti sfalsati
        n = max(6, round(n/L3(1, 1.5, 2.6)))
        for i in range(n):
            g = .012; a0, a1 = 2*math.pi*(i+off)/n+g/rb, 2*math.pi*(i+1+off)/n-g/rb; t = R.uniform(-.012, .012); m = 2
            P_ = [Vector((math.cos(a)*q, math.sin(a)*q, z+t+dz)) for q, dz in ((ra+.012, -.02), (ra+.04, 0), (rb-.05, 0), (rb-.012, -.035), (rb-.012, -.12)) for a in (lerp(a0, a1, k/m) for k in range(m+1))]
            F_ = [(j*(m+1)+k, (j+1)*(m+1)+k, (j+1)*(m+1)+k+1, j*(m+1)+k+1) for j in range(4) for k in range(m)]; s_ = R.choice(S_PAINT); u0 = R.random()*.5; e = R.uniform(.88, 1.08)
            with tint(mb, R.choice(cols)): mb.add(P_, F_, [uv(s_, .1+.4*((p.x*.7+u0) % 1), .1+.4*((p.y*.7+u0) % 1)) for p in P_], [e*(.8, 1.08, 1.0, .72, .55)[j] for j in range(5) for k in range(m+1)], smooth=False)
    pale = (T_PALE, T_STONE, '#D0C0A2', '#BFB29A')
    ring(r1-.12, r0+.05, h1, 40, .3, pale); ring(2.62, r1+.05, h2, 30, 0, pale); ring(1.95, 2.62, h2, 24, .5, pale); ring(1.0, 1.95, h2, 16, .2, pale); ring(.02, 1.0, h2, 8, 0, (T_STONE, T_PALE))
    t_ring(mb, (0, 0, h2+.004), 2.62, .022, T_BRASS, 60)
    for i in range(8):                                                                              # tacche d'ottone delle ore di marea
        a = math.pi*i/4+.2
        with tint(mb, '#7FE0CF' if i % 2 else T_BRASS): boulder(mb, R, (2.28*math.cos(a), 2.28*math.sin(a), h2+.01), (.075, .075, .03), .05)
    # mezza cupola: quattro pilastri di pietra, architrave curvo, falda d'ardesia con costoloni
    rc, zb = 3.12, 2.75; A = [math.radians(q) for q in (0, 60, 120, 180)]
    for a in A:
        x, y = math.cos(a)*rc, math.sin(a)*rc
        with put(mb, x, y, h2, math.degrees(a)+90):
            with tint(mb, T_PALE): lathe(mb, [(.36, 0, .7), (.36, .22, 1), (.28, .28, 1.1), (.23, .4, .9), (.21, 1.95, 1), (.30, 2.08, 1.1), (.34, 2.2, 1), (.34, 2.4, .9), (0, 2.4, .8)], PLASTER, n=L3(16, 10, 7))
            t_course(mb, R, (-.36, 0), (.36, 0), .0, .22, .72)
    n = L3(18, 10, 6)
    for q0, q1, t, c in ((zb, zb+.24, .19, '#6E5038'),):
        Q = [Vector((math.cos(a)*rc, math.sin(a)*rc, zb+.12)) for a in (math.pi*i/n for i in range(n+1))]
        with tint(mb, c): [log(mb, R, a, b, t, t, wob=.05, seg=1, ends=(0, 0)) for a, b in zip(Q, Q[1:])]
    with tint(mb, '#6E5038'): log(mb, R, (-rc, .1, zb+.12), (-rc, -.9, zb+.10), .17, .13, wob=.06, seg=2); log(mb, R, (rc, .1, zb+.12), (rc, -.9, zb+.10), .17, .13, wob=.06, seg=2)
    hc = 2.75
    def fc(u, v):                                                                                   # quarto di sfera con la gronda svasata e la visiera in avanti
        a = math.pi*(1-u); e = v*math.pi/2*.985; q = (rc+.38*(1-v)**3)*math.cos(e); return Vector((math.cos(a)*q, math.sin(a)*q+.0*v, zb+.22+hc*math.sin(e)-.10*(1-v)**4))
    roof_face(mb, R, fc, 'slate', '#5E6E7E', su=.40, sv=.36, T=.12, curved=3)
    m = L3(14, 9, 6)
    arch = lambda k, dy, dr=0.: [Vector((math.cos(a)*(rc+dr)*k, dy, zb+.22+math.sin(a)*(hc+dr)*k)) for a in (math.pi*i/m for i in range(m+1))]
    def hood(u, v): a = math.pi*(1-u); return Vector((math.cos(a)*(rc+.10+.10*(1-v)), lerp(-.95, .06, v), zb+.22+math.sin(a)*(hc+.08+.08*(1-v))))
    for fl, k in ((False, 1.), (True, .965)):
        with tint(mb, '#5E6E7E' if not fl else '#8A6542'): sheet(mb, lambda u, v: Vector((hood(u, v).x*k, hood(u, v).y, zb+.22+(hood(u, v).z-zb-.22)*k)), L3(28, 16, 9), L3(4, 3, 2), W_PAINT[1], lambda u, v: (.75+.25*((int(u*28)+int(v*4)) % 2)) if not fl else .6, lambda u, v: (tri_wave(u*6), tri_wave(v*2)), flip=not fl, smooth=False)
    for dy, r_, c in ((-.95, .17, '#7C5A3C'), (.02, .12, T_BRASS)):
        Q = arch(1., dy, .10)
        with tint(mb, c): [log(mb, R, a, b, r_, r_, wob=.04, seg=1, ends=(0, 0)) for a, b in zip(Q, Q[1:])]
    for deg in (36, 72, 108, 144):
        a = math.radians(deg); u = 1-a/math.pi; Q = [fc(u, v)+Vector((0, 0, .07)) for v in (0, .2, .4, .6, .8, 1.)]
        with tint(mb, T_BRASS): [log(mb, R, p, q, .055, .055, wob=.02, seg=1, ends=(0, 0)) for p, q in zip(Q, Q[1:])]
    with tint(mb, T_BRASS):
        lathe(mb, [(.24, 0, .9), (.12, .14, 1.1), (.17, .28, 1.15), (.05, .42, .9), (.022, 1.2, 1), (0, 1.22, 1)], PLASTER, (0, .05, zb+hc+.22), n=L3(12, 8, 6)); zv = zb+hc+1.38; log(mb, R, (-.30, .05, zv), (.34, .05, zv), .022, wob=0, seg=1)
        for P_ in ([(.34, zv+.09), (.56, zv), (.34, zv-.09)], [(-.20, zv), (-.48, zv+.17), (-.62, zv+.13), (-.50, zv), (-.62, zv-.13), (-.48, zv-.17)]): mb.add([Vector((x, .05, z)) for x, z in P_], [tuple(range(len(P_))), tuple(range(len(P_)))[::-1]], [uv(PLASTER, .3, .3)]*len(P_), [1.1]*len(P_), smooth=False)
    # banchi delle misure contro i pilastri, cassa, carte e lanterne
    for rz, xx in ((0, 2.1), (-68, 2.2), (68, 2.2)):
        with put(mb, 0, 0, h2, rz), put(mb, 0, xx+.35, 0): table(mb, R, 0, 0, 1.35, .5, .72); [log(mb, R, (-.45+.22*i, -.12, .80), (-.35+.22*i, .16, .80), .035, wob=.05, seg=1) for i in range(4)]; goods(mb, R, 0, (('basket' if rz else 'crate', 1.0, .05),))
    for x in (-rc, rc): lantern(mb, R, x*.99, -.80, zb-.35)
    # due pilastrini col lume ai lati della salita, verso il mare
    for sg in (-1, 1):
        a = math.radians(-90+sg*27); x, y = math.cos(a)*3.95, math.sin(a)*3.95
        with put(mb, x, y, 0, math.degrees(a)+90):
            for q, (w, a_, b_) in enumerate(((.62, -.3, .34), (.52, .34, .60))): t_course(mb, R, (-w/2, 0), (w/2, 0), a_, b_, w)
            t_course(mb, R, (-.36, 0), (.36, 0), .60, .70, .72, T_PALE)
            with put(mb, 0, 0, .70):
                with tint(mb, T_BRASS): lathe(mb, [(.17, 0, .8), (.15, .05, 1.1), (.09, .08, .9), (.09, .10, .9)], PLASTER, n=L3(10, 7, 5)); lathe(mb, [(.17, .36, .8), (.10, .44, 1.1), (.03, .52, 1), (0, .54, 1)], PLASTER, n=L3(10, 7, 5)); [log(mb, R, (.12*math.cos(q), .12*math.sin(q), .06), (.12*math.cos(q), .12*math.sin(q), .38), .014, wob=0, seg=1) for q in (.8, 2.37, 3.94, 5.5)]
                with tint(mb, '#F2B04E'): lathe(mb, [(.09, .1, 1), (.10, .22, 1.1), (.05, .34, 1), (0, .35, 1)], FIRE, n=L3(8, 6, 5))
    for i in range(L3(20, 10, 4)):
        a = R.uniform(0, 6.28); tufts_at(mb, R, math.cos(a)*4.3-.15, math.cos(a)*4.3+.15, math.sin(a)*4.3-.15, math.sin(a)*4.3+.15, 0, 1) if not -2.1 < a-6.28 < -1.05 else None
    boxes = [((-rr*.5, -rr*.87, -.5), (rr*.5, rr*.87, zz), 'rot', 60*k) for rr, zz in ((r0, h1), (r1, h2)) for k in range(3)]
    boxes += [((math.cos(a)*rc-.3, math.sin(a)*rc-.3, 0), (math.cos(a)*rc+.3, math.sin(a)*rc+.3, zb+.2)) for a in A]
    boxes += [((-.68, 2.15, h2), (.68, 2.75, 1.1))]+[((x-.3, 3.95*math.sin(math.radians(-63))-.3, 0), (x+.3, 3.95*math.sin(math.radians(-63))+.3, 1.2)) for x in (3.95*math.cos(math.radians(-63)), -3.95*math.cos(math.radians(-63)))]
    BM = [((-rc-.3, 0, zb+.2), (rc+.3, rc+.2, zb+1.6)), ((-1.9, 0, zb+1.6), (1.9, 1.9, zb+2.8))]
    return mb, boxes+BM


def _terr_beds(R):
    """Due aiuole a cassetta, 2,4 x 2,9 m: cavoli, insalate, erbe e fagioli in fila dritta, vialetto in mezzo da 0,7 m con le assi."""
    mb = MB()
    for s in (-1, 1):
        with put(mb, 0, s*.92, 0):
            with tint(mb, '#8A6848'):
                for h in (.10, .27):
                    for sy in (-1, 1): plank(mb, R, (0, sy*.55, h), (2.45, .08, .165))
                    for sx in (-1, 1): plank(mb, R, (sx*1.2, 0, h), (.08, 1.12, .165), long=1)
                for sx in (-1, 1):
                    for sy in (-1, 1): log(mb, R, (sx*1.2, sy*.55, -.15), (sx*1.2, sy*.55, .44), .055, wob=.1, seg=1)
            with tint(mb, '#5E4230'): sheet(mb, lambda u, v: Vector((lerp(-1.17, 1.17, u), lerp(-.52, .52, v), .26+.05*math.sin(v*math.pi*6)**2)), L3(6, 4, 2), L3(12, 8, 3), PLASTER, lambda u, v: .7+.3*math.sin(v*math.pi*6)**2, lambda u, v: (u, v))
            for r_ in range(3):
                y = lerp(-.35, .35, r_/2); kind = (r_+(s > 0)*2) % 4
                for i in range(L3(7, 6, 4)):
                    x = lerp(-1.0, 1.0, (i+.5)/L3(7, 6, 4))+R.uniform(-.03, .03); p = Vector((x, y, .29))
                    if kind == 0:                                                                   # cavolo
                        with tint(mb, '#8FB56A'): boulder(mb, R, (x, y, .36), (.10, .10, .09), .05)
                        for k in range(L3(9, 6, 4)): a = k*2.4; lam(mb, p, Vector((math.cos(a), math.sin(a), .55+.12*(k % 3))), .22, .085, hx(('#7FA765', '#9CC07C', '#6C9858')[k % 3]))
                    elif kind == 1:                                                                 # erba cipollina coi fiori
                        for k in range(L3(14, 8, 4)): a = R.uniform(0, 6.28); lam(mb, p, Vector((math.cos(a)*.35, math.sin(a)*.35, 1)), R.uniform(.24, .38), L3(.012, .02, .05), hx('#5E9148'))
                        if i % 2: [f_puff(mb, R, (x+R.gauss(0, .05), y+R.gauss(0, .05), .29+R.uniform(.3, .38)), .032, hx('#B58AD0')) for _ in range(L3(3, 2, 1))]
                    elif kind == 2:                                                                 # insalata rossa
                        for k in range(L3(12, 8, 4)): a = k*2.4; lam(mb, p, Vector((math.cos(a), math.sin(a), .35+.09*(k % 5))), .17, .07, hx(('#A8553E', '#8DAA4C', '#B5684A')[k % 3]))
                    else:                                                                           # fagioli sui bastoni
                        with tint(mb, '#A88A5E'): log(mb, R, (x, y, .2), (x+R.uniform(-.03, .03), y, 1.15), .014, wob=.1, seg=1)
                        for k in range(L3(16, 9, 4)): h = R.uniform(0, .85); a = h*14+k; lam(mb, Vector((x, y, .3+h)), Vector((math.cos(a), math.sin(a), .1)), .13, .045, hx(R.choice(('#5F9440', '#7DAE50', '#4C7E38'))))
                        if C.lod < 2: [f_puff(mb, R, (x+R.gauss(0, .06), y+R.gauss(0, .06), R.uniform(.5, 1.1)), .025, hx('#D9503C')) for _ in range(2)]
    tufts_at(mb, R, -1.4, 1.4, 1.35, 1.6, 0, L3(5, 3, 2))
    for i in range(L3(4, 3, 2)):
        with tint(mb, R.choice(('#9A8468', '#AF9878'))): plank(mb, R, (lerp(-1.0, 1.0, i/(L3(4, 3, 2)-1)), 0, .015), (.5, .42, .05), Matrix.Rotation(R.uniform(-.08, .08), 4, 'Z'))
    return mb, [((-1.26, -1.5, -.3), (1.26, -.34, .42)), ((-1.26, .34, -.3), (1.26, 1.5, .42))]


def _terr_pergola(R):
    """Pergola dell'orto, 3,2 x 1,9 m: quattro montanti, travetti, vite e fagioli rampicanti; sotto si passa (2,2 m) e c'e' una panca."""
    mb = MB(); X, Y, H = 1.5, .85, 2.3
    for x in (-X, X):
        for y in (-Y, Y): _terr_post(mb, R, x, y, -.3, H, .075)
        with tint(mb, SEA_WOOD2): log(mb, R, (x, -Y-.3, H+.02), (x, Y+.3, H+.02), .06, wob=.1, seg=2)
    with tint(mb, SEA_WOOD):
        for y in (-Y, 0, Y): log(mb, R, (-X-.35, y, H+.11), (X+.35, y, H+.11), .05, wob=.1, seg=3)
        for i in range(L3(7, 5, 3)): x = lerp(-X-.2, X+.2, i/(L3(7, 5, 3)-1)); log(mb, R, (x, -Y-.28, H+.19), (x, Y+.28, H+.19), .03, wob=.1, seg=2)
        for z in (.55, 1.05, 1.55, 2.0): log(mb, R, (-X, Y, z), (X, Y, z), .022, wob=.12, seg=3)
        for i in range(1, 6): log(mb, R, (lerp(-X, X, i/6), Y, 0), (lerp(-X, X, i/6), Y, H), .02, wob=.12, seg=2)
    g = [hx(c) for c in ('#5F9440', '#7DAE50', '#4C7E38', '#97BE5E')]
    for x, y in ((-X, Y), (0, Y), (X, Y), (-X, -Y)): root(mb, R, [(x+.1, y-.06, -.1), (x-.06, y+.08, .8), (x+.09, y-.05, 1.6), (x*.8, y*.7, H+.2), (x*.2, y*.2, H+.27)], .035, .014, '#7A5A3E', 1.4)
    for _ in range(L3(1000, 360, 90)):
        if R.random() < .36: p = Vector((R.uniform(-X, X), Y+R.uniform(-.06, .1), R.uniform(.2, H))); d = Vector((R.gauss(0, .5), R.choice((-1, 1)), R.uniform(-.6, .4)))
        else: p = Vector((R.uniform(-X-.3, X+.3), R.uniform(-Y-.25, Y+.25), H+R.uniform(.08, .32))); d = Vector((R.gauss(0, .8), R.gauss(0, .8), R.uniform(-.5, .5)))
        lam(mb, p, d, R.uniform(.14, .24)*L3(1, 1.3, 2.2), L3(.06, .085, .17), R.choice(g), R.uniform(.7, 1.1))
    for i in range(L3(9, 5, 0)):                                                                     # grappoli
        p = Vector((R.uniform(-X, X), R.uniform(-Y, Y*.6), H+.05))
        for k in range(L3(9, 4, 1)): f_puff(mb, R, p+Vector((R.gauss(0, .03), R.gauss(0, .03), -.03*k)), .035, hx('#6E4A86'))
    tufts_at(mb, R, -1.4, 1.4, 1.35, 1.6, 0, L3(5, 3, 2))
    _terr_seat(mb, R, 0, Y-.32)
    return mb, [((x-.1, y-.1, -.3), (x+.1, y+.1, H)) for x in (-X, X) for y in (-Y, Y)]+[((-X, Y-.05, 0), (X, Y+.08, 1.9)), ((-.7, Y-.55, 0), (.7, Y-.1, .5))]


def _terr_greenhouse(R):
    """Piccola serra di vetro e legno verde rame, 2,8 x 2,1 m: zoccolo di pietra, vetri con le righe chiare, banchetto di vasi dentro, porta sul fronte."""
    mb = MB(); X, Y, z, H, Z = 1.4, 1.05, .42, 1.95, 2.75; col = '#4F9690'
    for x, y, rz, w in face_sides(-X, X, -Y, Y):
        with put(mb, x, y, 0, rz):
            for a, b in (((0, w),) if rz else ((0, w/2-.45), (w/2+.45, w))): t_course(mb, R, (a, 0), (b, 0), -.3, .12, .24); t_course(mb, R, (a, 0), (b, 0), .12, z, .22, T_PALE)
    def bar(a, b, r=.04): plank(mb, R, (Vector(a)+Vector(b))/2, ((Vector(b)-Vector(a)).length+.03, r*1.6, r*1.6), (Vector(b)-Vector(a)).to_track_quat('X', 'Z').to_matrix().to_4x4())
    glass = hx('#A9D3CC')
    def pane(p):                                                                                     # velo di vetro solo ai bordi e nei riflessi: la serra resta trasparente
        a, b, c, d = map(Vector, p); o = getattr(mb, 't', None); mb.t = None
        for u0, u1, v0, v1 in ((.12, .24, 0, 1), (.30, .34, .1, .9), (0, 1, 0, .10)):
            q = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v); s = .22 if u0 else 0
            mb.add([q(u0, v0), q(u1, v0), q(min(1, u1+s), v1), q(min(1, u0+s), v1)], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(PLASTER, .5, .5)]*4, [tuple(min(1, g*1.25) for g in glass)]*4, smooth=False)
        mb.t = o
    with tint(mb, col):
        for x in (-X, X):
            for y in (-Y, 0, Y): bar((x, y, z), (x, y, H if y else Z-.02), .045)
            for s in (-1, 1): bar((x, s*Y, H), (x, 0, Z), .045)
            bar((x, -Y, z+.02), (x, Y, z+.02)); bar((x, -Y, H), (x, Y, H)); bar((x, -Y, 1.2), (x, Y, 1.2), .03)
        for i in range(5):
            x = lerp(-X, X, i/4)
            for s in (-1, 1):
                if not (s < 0 and i == 2): bar((x, s*Y, z if s > 0 or abs(x) > .5 else 0), (x, s*Y, H), .036)
                bar((x, s*(Y+.12), H-.09), (x, 0, Z), .036)
        for s in (-1, 1): bar((-X-.05, s*(Y+.1), H-.07), (X+.05, s*(Y+.1), H-.07), .045); bar((-X, s*Y*.5, (H+Z)/2), (X, s*Y*.5, (H+Z)/2), .03)
        bar((-X, Y, 1.2), (X, Y, 1.2), .03); bar((-X-.1, 0, Z+.03), (X+.1, 0, Z+.03), .06)
    for i in range(4):
        xa, xb = lerp(-X, X, i/4), lerp(-X, X, (i+1)/4)
        for s in (-1, 1):
            pane([(xa, s*(Y+.12), H-.09), (xb, s*(Y+.12), H-.09), (xb, 0, Z), (xa, 0, Z)])
            if s > 0 or i in (0, 3): pane([(xa, s*Y, z), (xb, s*Y, z), (xb, s*Y, H), (xa, s*Y, H)])
    for x in (-X, X):
        for a, b in ((-Y, 0), (0, Y)): pane([(x, a, z), (x, b, z), (x, b, H), (x, a, H)])
    with tint(mb, '#A9855A'): [plank(mb, R, (0, Y-.42+.2*i, .78), (2.5, .19, .05)) for i in range(2)]; [log(mb, R, (x, Y-.3, 0), (x, Y-.3, .76), .045, wob=.1, seg=1) for x in (-1.1, 0, 1.1)]
    _terr_pots(mb, R, [(lerp(-1.1, 1.1, i/5), Y-.32, .8+.15*(i % 2)) for i in range(6)], .81); _terr_pots(mb, R, ((-1.05, -.45, 1.4), (-1.0, .15, 1.2), (1.0, -.2, 1.5)))
    with tint(mb, '#A2906F'): [worn_slab(mb, R, -.42, .42, -Y-.1-.45*(i+1), -Y-.1-.45*i-.03, .05, .12) for i in range(2)]
    tufts_at(mb, R, -1.4, 1.4, 1.35, 1.6, 0, L3(5, 3, 2))
    goods(mb, R, 0, (('basket', 1.15, -Y-.4), ('pot', -1.1, -Y-.4)))
    return mb, [((-X-.12, Y-.55, -.3), (X+.12, Y+.12, H)), ((-X-.12, -Y-.12, -.3), (-X+.1, Y, H)), ((X-.1, -Y-.12, -.3), (X+.12, Y, H)), ((-X, -Y-.12, -.3), (-.5, -Y+.1, H)), ((.5, -Y-.12, -.3), (X, -Y+.1, H))]


def _terr_brim(R):
    """Bordura fiorita per il lato interno del parapetto, 3 m x 0,6: spighe viola, margherite, rose e verde che scavalca il muretto (il muretto sta a +Y)."""
    mb = MB(); g = [hx(c) for c in ('#5E8A42', '#7DA64E', '#4C7838', '#93B25A', '#6F9A72')]
    with tint(mb, '#7A5E44'): sheet(mb, lambda u, v: Vector((lerp(-1.5, 1.5, u), lerp(-.32, .32, v), .07*math.sin(math.pi*v)+.02*math.sin(u*19))), L3(12, 7, 4), L3(4, 3, 2), PLASTER, .8, lambda u, v: (tri_wave(u*3), v))
    for _ in range(L3(10, 7, 4)):
        s = R.uniform(.07, .13)
        with tint(mb, R.choice(F_STONE)): boulder(mb, R, (R.uniform(-1.45, 1.45), -.32, -.01), (s*1.3, s, s*.7), .2)
    k = L3(26, 18, 9)
    for i in range(k):
        x = lerp(-1.42, 1.42, (i+R.random())/k); y = R.uniform(-.22, .28); t = R.choice((0, 0, 1, 1, 2)); h = R.uniform(.4, .8) if t < 2 else R.uniform(.3, .5); p = Vector((x, y, .03))
        for _ in range(L3(11, 6, 3)): a = R.uniform(0, 6.28); lam(mb, p+Vector((math.cos(a)*.04, math.sin(a)*.04, 0)), Vector((math.cos(a)*.6, math.sin(a)*.6, R.uniform(.7, 1.6))), h*R.uniform(.45, .85), L3(.022, .036, .075), R.choice(g), R.uniform(.7, 1.05))
        c = hx(('#9A7CC8', '#F4EBDD', '#E77B96')[t] if R.random() < .8 else '#EDA04C')
        for _ in range(L3(4, 3, 2)):
            q = p+Vector((R.gauss(0, .08), R.gauss(0, .07), h*R.uniform(.8, 1.05)))
            if t == 0: [f_puff(mb, R, q+Vector((0, 0, .045*j)), .032-.004*j, c) for j in range(L3(4, 2, 1))]
            else: f_puff(mb, R, q, L3(.045, .055, .075) if t == 2 else .036, c)
    tufts_at(mb, R, -1.4, 1.4, -.35, -.2, 0, L3(6, 4, 2))
    for x in (-1.05, .15, 1.1):                                                                      # tralci che salgono sulla copertina e ricadono fuori
        P_ = [Vector((x, .25, .1)), Vector((x+.05, .30, .5)), Vector((x+.12, .5, .72)), Vector((x+.2, .85, .66)), Vector((x+.24, .97, .35)), Vector((x+.2, 1.0, 0.))]
        for a, b in zip(P_, P_[1:]):
            twig(mb, a, b, .012, .010)
            for _ in range(L3(11, 6, 2)): lam(mb, a.lerp(b, R.random())+Vector((R.gauss(0, .09), R.gauss(0, .04), R.gauss(0, .04))), Vector((R.gauss(0, 1), R.gauss(0, .6), R.uniform(-.4, .6))), R.uniform(.09, .15)*L3(1, 1.3, 2), L3(.04, .055, .1), R.choice(g))
            for _ in range(L3(2, 1, 0)): f_puff(mb, R, a.lerp(b, R.random())+Vector((R.gauss(0, .08), R.gauss(0, .04), .05)), .036, hx(R.choice(('#E0709A', '#F0C8D4'))))
    return mb, []


LATE.update({'coast_row_gallery': weathered(_terr_row_gallery), 'coast_row_workshop': weathered(_terr_row_workshop), 'coast_brim_pine': _terr_brimpine, 'coast_tide_dais': _terr_tide_dais,
             'coast_garden_beds': _terr_beds, 'coast_garden_pergola': _terr_pergola, 'coast_garden_greenhouse': _terr_greenhouse, 'coast_brim_flowers': _terr_brim})
BARE |= {'coast_tide_dais', 'coast_brim_flowers', 'coast_garden_beds', 'coast_garden_greenhouse', 'coast_garden_pergola'}
