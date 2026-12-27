# ---------- riva ovest dei Narrows (tavole di estensione, PR 660): case su palafitte e vasche delle saline
# Quota 0 = pelo dell'acqua per le palafitte, suolo per le saline. Fronte verso -Y.
WATER_WALL, WATER_WALL2, CORAL_SHUT, SALT, SALT_HI, BRINE, BRINE2, CLAY = '#93C4BE', '#6C9FA8', '#D8744C', '#F1EDE2', '#FFFCF4', '#0F9FAE', '#22B9BC', '#C7A477'
PINK_WALL, PINK_WALL2 = '#E0917C', '#D77F68'                                              # il rosa della tavola, sulla casa grande
STILT_F = 2.4   # calpestio delle palafitte sull'acqua


def _stilt_house(R, X, x1, big):
    """Casa su pali: ballatoio sul fronte con ringhiera e scala fino al pontile (0,5 m), reti e barili sotto."""
    mb = MB(); F = STILT_F; Y, yc = 1.45, .55; x0, y0, y1 = -x1, -2.55, yc+Y+.35
    xs = (x0+.3, 0, x1-.3); ys = (y0+.3, -.35, y1-.3)
    legs(mb, R, xs, ys, F, .14); slab(mb, R, x0, x1, y0, y1, F)
    H = 2.25; rise = 1.5 if big else 1.35
    with put(mb, 0, yc, 0):
        panel_house(mb, R, X, Y, F, H, doors=((0, X*2-1.0 if big else X, WATER_WALL2 if big else CORAL_SHUT),),
                    wins=(((0, 1.0, .85, .80, CORAL_SHUT), (0, 2.3, .60, .66), (1, Y, .75, .75, CORAL_SHUT), (2, 1.2, .80, .75, CORAL_SHUT), (2, 3.6, .70, .70), (3, Y, .75, .75, CORAL_SHUT)) if big else
                          ((1, Y, .75, .75, CORAL_SHUT), (2, X, .85, .80, CORAL_SHUT), (3, Y, .75, .75, CORAL_SHUT), (0, .62, .60, .66))),
                    col=PINK_WALL if big else WATER_WALL, wood=OLDW, bays=(4 if big else 3, 2), stone_h=0)
        top = F+H
        swept_gable(mb, R, -X-.55, X+.55, Y+.68, top-.40, top+rise+.10, col=COAL_, spots=(), sag=.38, board=DRIFT, su=.46, sv=.40)
        for x, rz in ((-X, -90), (X, 90)):
            with put(mb, x, 0, top, rz): tri_front(mb, R, Y, rise-.06, col=PINK_WALL2 if big else WATER_WALL2, wood=OLDW)
    front = yc-Y
    rail(mb, R, (x0+.1, y0+.1, F), (-.72, y0+.1, F), .95, 2); rail(mb, R, (.72, y0+.1, F), (x1-.1, y0+.1, F), .95, 2)
    for sg in (-1, 1): rail(mb, R, (sg*(x1-.1), y0+.1, F), (sg*(x1-.1), y1-.12, F), .95, 4)
    rail(mb, R, (x0+.1, y1-.12, F), (x1-.1, y1-.12, F), .95, 4)
    stair(mb, R, (0, y0-2.95, .5), (0, y0+.02, F), 1.15, rails=(1, -1))
    for x in (-.62, .62): pile(mb, R, x, y0-2.9, -1.6, .52, .10, .04)
    lantern(mb, R, -x1+.55, front-.34, F+2.0); log(mb, R, (x1-.12, y0+.1, F), (x1-.12, y0+.1, F+2.05), .07, .06, wob=.1); lantern(mb, R, x1-.38, y0+.1, F+1.9)
    # in casa: reti stese alla ringhiera, pesce sotto la gronda, barili e nasse sul ballatoio e sotto i pali
    hung_net(mb, R, x0+.15, x0+1.7, y0+.04, F+.92, 1.7, 1.)
    log(mb, R, (.55, front-.42, F+2.0), (x1-.6, front-.42, F+2.0), .028, wob=.1); fishes(mb, R, (.7, front-.42, F+1.95), (x1-.75, front-.42, F+1.95), 5 if big else 4, .34)
    draped(mb, R, x1-.95, y0+.1, F+.97, .62, .58, CORAL_SHUT, '#E6D6B0')
    goods(mb, R, F+.01, (('barrel', x0+.45, y0+.55), ('pot', x1-.45, front-.35), ('crate', x1-.55, y0+.55)))
    coast_basket(mb, R, x0+1.05, y0+.45, F, .24, .22, 'weed')
    for x, y, t in ((x0+.9, -1.5, 'trap'), (x0+1.5, -1.2, 'trap'), (x1-.9, .9, 'barrel'), (x1-1.5, 1.3, 'crate'), (.3, 1.4, 'rope')):
        with put(mb, 0, 0, .12): goods(mb, R, 0, ((t, x, y),))
    web(mb, R, lambda u, v: Vector((x1-.34, lerp(y0+.4, y1-.5, u), F-.30-v*(1.5+.25*math.sin(u*7)))), 16, 12)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(x1-.2, x1+.8), R.uniform(y0, y1+.6)) for _ in range(12)], 1.1)
    boxes = [((x0, y0, F-.3), (x1, y1, F)), ((-X, yc-Y, F), (X, yc+Y, F+H+.6)),
             ((-.62, y0-2.95, .2), (.62, y0, F), .5, F),
             ((x0, y0, F), (-.72, y0+.16, F+1)), ((.72, y0, F), (x1, y0+.16, F+1)), ((x0, y0, F), (x0+.16, y1, F+1)), ((x1-.16, y0, F), (x1, y1, F+1)), ((x0, y1-.16, F), (x1, y1, F+1))]
    return mb, boxes+leg_boxes(xs, ys, F)


def stilt_house_a(R): return _stilt_house(R, 1.75, 2.55, False)
def stilt_house_b(R): return _stilt_house(R, 2.45, 3.15, True)


def _salt_crust(mb, R, x0, x1, y0, y1, z, k):
    for _ in range(L3(k, k//2, 0)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); s = R.uniform(.025, .075)
        a = R.uniform(0, 6.28); c, d = math.cos(a)*s, math.sin(a)*s; e = R.uniform(.7, 1.3)          # cristallo: ottaedro schiacciato, 8 triangoli
        V_ = [(x+c, y+d, z), (x-d*e, y+c*e, z), (x-c, y-d, z), (x+d*e, y-c*e, z), (x, y, z+s*.75), (x, y, z-s*.3)]
        with tint(mb, R.choice((SALT, SALT_HI, '#E8E2D4'))): mb.add(V_, [f for i in range(4) for f in ((i, (i+1) % 4, 4), ((i+1) % 4, i, 5))], [uv(PLASTER, .2+.15*i, .4) for i in range(6)], [1., .96, 1.02, .94, 1.12, .8], smooth=False)


def _salt_mound(mb, R, x, y, z, r, h):
    with put(mb, x, y, z), tint(mb, SALT): lathe(mb, [(r, 0, .84), (r*.72, h*.45, .96), (r*.3, h*.86, 1.1), (0, h, 1.14)], PLASTER, n=L3(18, 10, 6), wob=.16)
    _salt_crust(mb, R, x-r*.9, x+r*.9, y-r*.9, y+r*.9, z, int(r*60))


POOL_W, POOL_D, POOL_RIM = 1.85, 1.65, .22


def _pans(mb, R, nx, ny):
    """Griglia di vasche dal bordo basso di legno (Wren ci cammina sopra): acqua chiara, velo di sale agli orli."""
    W, D = nx*POOL_W, ny*POOL_D; x0, y0 = -W/2, -D/2
    with tint(mb, CLAY): quad(mb, [(x0-.32, y0-.32, .015), (-x0+.32, y0-.32, .015), (-x0+.32, -y0+.32, .015), (x0-.32, -y0+.32, .015)], S_PAINT[2], .9)
    for i in range(nx):
        for j in range(ny):
            a, b = x0+i*POOL_W+.09, y0+j*POOL_D+.09; c, d = a+POOL_W-.18, b+POOL_D-.18; n = L3(6, 4, 2); col = BRINE if (i+j) % 2 else BRINE2
            for u in range(n):
                for v in range(n):
                    p = [(lerp(a, c, (u+du)/n), lerp(b, d, (v+dv)/n), .11) for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1))]
                    with tint(mb, col): quad(mb, p, PLASTER, R.uniform(.82, 1.0))
            if R.random() < .75:                                                                  # riflesso chiaro in diagonale
                u, v, l = R.uniform(a+.2, c-.5), R.uniform(b+.2, d-.3), R.uniform(.35, .7)
                with tint(mb, '#E4F6F0'): quad(mb, [(u, v, .114), (u+l, v+.04, .114), (u+l+.08, v+.11, .114), (u+.05, v+.07, .114)], PLASTER, 1.1)
            for ex0, ex1, ey0, ey1 in ((a, c, b, b+.10), (a, c, d-.10, d), (a, a+.10, b, d), (c-.10, c, b, d)): _salt_crust(mb, R, ex0, ex1, ey0, ey1, .11, 5)
    for i in range(nx+1):
        x = x0+i*POOL_W
        with tint(mb, R.choice((SEA_WOOD, SEA_WOOD2))): log(mb, R, (x, y0-.14, POOL_RIM*.55), (x+R.uniform(-.03, .03), -y0+.14, POOL_RIM*.55), .095, .085, wob=.12, flat=.95)
        _salt_crust(mb, R, x-.06, x+.06, y0, -y0, POOL_RIM-.02, 4)
    for j in range(ny+1):
        y = y0+j*POOL_D
        with tint(mb, R.choice((SEA_WOOD, SEA_WOOD2))): log(mb, R, (x0-.16, y, POOL_RIM*.5), (-x0+.16, y+R.uniform(-.03, .03), POOL_RIM*.5), .088, .08, wob=.12, flat=.95)
    for x in (x0, -x0):
        for y in (y0, -y0): pile(mb, R, x, y, -.3, .55, .11, .02, .36)
    return W, D


def _rake(mb, R, x, y, rz):
    with put(mb, x, y, .1, rz):
        with tint(mb, SEA_WOOD): log(mb, R, (0, 0, .08), (.1, 1.9, 1.25), .033, .028, wob=.06)
        with tint(mb, SEA_WOOD2): plank(mb, R, (0, -.02, .07), (.95, .09, .10))
        for i in range(8):
            with tint(mb, SEA_WOOD2): log(mb, R, (-.42+.12*i, -.02, .05), (-.42+.12*i, -.04, -.08), .016, .01, wob=.04, seg=1)


def salt_pans_a(R):
    """Sei vasche (3 x 2) col rastrello e la cassa del sale raccolto."""
    mb = MB(); W, D = _pans(mb, R, 3, 2)
    _rake(mb, R, W/2-.9, -.1, -28)
    x, y = -W/2-.72, -D/2+.35
    with put(mb, x, y, 0, 8): crate(mb, R, .62, .46)
    _salt_mound(mb, R, x, y, .40, .28, .22)
    coast_basket(mb, R, -W/2-.62, D/2-.3, 0, .26, .22, 'salt')
    _salt_crust(mb, R, x-.6, x+.6, y-.5, y+.5, .01, 20)
    return mb, [((x-.34, y-.34, 0), (x+.34, y+.34, .46))]


def salt_pans_b(R):
    """Quattro vasche (2 x 2) con la paratoia di legno, il mucchio di sale, sacchi e ceste."""
    mb = MB(); W, D = _pans(mb, R, 2, 2); gx = W/2+.3
    for y in (-.45, .45): pile(mb, R, gx, y, -.3, .95, .08, .02)
    with tint(mb, BOAT2): log(mb, R, (gx, -.6, .86), (gx, .6, .86), .06, wob=.1); plank(mb, R, (gx, 0, .36), (.07, .80, .46))
    with tint(mb, SEA_WOOD): log(mb, R, (gx, 0, .5), (gx, 0, 1.12), .025, wob=.05, seg=1)
    x, y = -W/2-.95, .25
    _salt_mound(mb, R, x, y, 0, .62, .50)
    coast_basket(mb, R, x+.15, y-.95, 0, .24, .20, 'salt'); coast_basket(mb, R, x-.35, y+.92, 0, .28, .24, 'salt')
    with put(mb, x+.2, y+.85, 0): jar(mb, R, 0, 0, 0, .14, AQUA, CREAM, False)
    _rake(mb, R, -W/2+.7, -.3, 34)
    return mb, [((x-.45, y-.45, 0), (x+.45, y+.45, .42)), ((gx-.1, -.55, 0), (gx+.1, .55, .9))]


FARSHORE = {"coast_stilt_house_a": stilt_house_a, "coast_stilt_house_b": stilt_house_b, "coast_salt_pans_a": salt_pans_a, "coast_salt_pans_b": salt_pans_b}
for _p, _d in (("flora1", "FARSHORE_flora1"), ("flora2", "FARSHORE_flora2"), ("corner_landing", "FARSHORE_CORNER_LANDING"), ("corner_rest", "FARSHORE_corner_rest"), ("corner_laundry", "FARSHORE_CORNER_LAUNDRY"), ("corner_winch", "FARSHORE_corner_winch")):
    exec(compile(open(f"{HERE}/coast_farshore_{_p}.py").read(), f"coast_farshore_{_p}.py", "exec"), globals()); FARSHORE.update(globals()[_d])   # angoli e flora della riva ovest, in coda
