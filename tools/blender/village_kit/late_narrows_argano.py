# ---------- la terrazza dell'argano dei Narrows (tavola narrows-dettagli-3-angoli, quarto riquadro): il piazzale di pietra in cima alla
# spiaggia, retto a valle da un muro a secco, col rimessino dei cordai. L'argano (coast_yard_winch) ci si posa sopra: il gancio sporge oltre il
# ciglio, nel varco fra i paletti, e cala i carichi accanto alle barche. Fronte verso -Y (la spiaggia), retro a filo del terreno.
ARG_X, ARG_Y, ARG_T = 4.05, 3.9, 1.35                                                             # mezza larghezza, mezza profondita', quota del lastricato
ARG_GAP = (-2.65, -.95)                                                                            # varco sotto il gancio
ARG_STEPS = (-2.75, -1.35, .165, .36, 4)                                                           # gradini sul lato destro: y0, y1, alzata, pedata, numero


def _arg_coping(mb, R, a, b, w=.40):
    """Cordolo di conci di pietra lungo il ciglio da a a b (x, y), sporgente un dito dal muro."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b-a; L = d.length; rz = math.degrees(math.atan2(d.y, d.x)); n = max(1, round(L/L3(.62, .8, 1.6)))
    for i in range(n):
        p = a.lerp(b, (i+.5)/n); dc_block(mb, R, (p.x, p.y, ARG_T-.055), (L/n-.018, w+R.uniform(-.02, .03), .25), R.choice(('#A3A09E', '#95939A', '#ADA9A2')), rz, .035)


def _arg_walls(mb, R):
    """Muro di sostegno sui tre lati a valle, scarpa di massi, cordolo, bocche di scolo."""
    X, Y, T = ARG_X, ARG_Y, ARG_T
    cl_face(mb, R, 0, -Y, 0, -X, X, -.35, T-.17); cl_face(mb, R, X, 0, 90, -Y, Y, -.1, T-.17); cl_face(mb, R, -X, 0, -90, -Y, Y, -.1, T-.17)
    y0, y1 = ARG_STEPS[:2]
    _arg_coping(mb, R, (-X-.06, -Y), (ARG_GAP[0], -Y), .42); _arg_coping(mb, R, (ARG_GAP[1], -Y), (X+.06, -Y), .42)
    with tint(mb, DRIFT): plank(mb, R, (sum(ARG_GAP)/2, -Y-.02, T-.06), (ARG_GAP[1]-ARG_GAP[0]-.02, .40, .20))   # soglia di legno: i carichi ci strisciano senza rompere la pietra
    for a, b in ((-Y+.2, y0), (y1, Y)): _arg_coping(mb, R, (X, a), (X, b), .38)
    _arg_coping(mb, R, (-X, -Y+.2), (-X, Y), .38)
    for x in (-3.3, 1.9):                                                                          # l'acqua del piazzale esce di qui, non dalle fughe
        with tint(mb, '#3A3634'): plank(mb, R, (x, -Y-.10, T-.42), (.24, .16, .15))
        with tint(mb, T_PALE): plank(mb, R, (x, -Y-.24, T-.53), (.34, .36, .08))
    for x in (ARG_GAP[0]+.25, ARG_GAP[1]-.25):                                                     # guide di legno sul muro, sotto il gancio
        with tint(mb, OLDW): log(mb, R, (x, -Y-.22, -.3), (x, -Y-.17, T-.05), .095, .085, wob=.1, seg=3)
    for _ in range(L3(13, 8, 4)): x = R.uniform(-X, X); s = R.uniform(.16, .34); cl_rock(mb, R, x, -Y-R.uniform(.18, .42), .05, (s*1.3, s, s*.8))


def _arg_floor(mb, R):
    X, Y, T = ARG_X, ARG_Y, ARG_T
    cl_flag(mb, R, -X+.15, X-.15, -Y+.18, Y, T, (.55, .85), (.6, 1.25))
    with tint(mb, '#7A6E60'): quad(mb, [(-X, -Y, T-.055), (X, -Y, T-.055), (X, Y, T-.055), (-X, Y, T-.055)], PLASTER, .55)
    y0, y1, rise, run, n = ARG_STEPS
    for i in range(n):                                                                             # l'ultimo gradino in basso sta quasi tutto nella sabbia
        z = T-rise*(i+1)
        for y, w in ((lerp(y0, y1, .27), .54), (lerp(y0, y1, .77), .46)): dc_block(mb, R, (X+run*(i+.5)-.02, y, z-.16), (run+.06, (y1-y0)*w-.015, .32), R.choice(('#A3A09E', '#95939A', '#9C9890')), 0, .03)
    dc_block(mb, R, (X-.12, (y0+y1)/2, T-.16), (.36, y1-y0-.02, .32), '#9A979A', 0, .03)                  # soglia in cima ai gradini


def _arg_ropes(mb, R):
    """Paletti e corde sul ciglio, col varco davanti all'argano."""
    X, Y, T = ARG_X-.08, ARG_Y-.08, ARG_T; h = T+.80; y0, y1 = ARG_STEPS[:2]
    runs = [[(-X, -.9), (-X, -2.4), (-X, -Y), (ARG_GAP[0]-.12, -Y)], [(ARG_GAP[1]+.12, -Y), (.85, -Y), (2.5, -Y), (X, -Y), (X, y0-.12)], [(X, y1+.14), (X, .3)]]
    out = []
    for run in runs:
        for x, y in run: cl_post(mb, R, x, y, T-.12, T+.90, .08)
        cl_rail(mb, R, [(x, y, h) for x, y in run]); cl_rail(mb, R, [(x, y, h-.36) for x, y in run], .10)
        for a, b in zip(run, run[1:]): out.append(((min(a[0], b[0])-.06, min(a[1], b[1])-.06, T), (max(a[0], b[0])+.06, max(a[1], b[1])+.06, T+.9)))
    return out


def _arg_store(mb, R):
    """Rimessino dei cordai: tre muri rosa a telaio, portale largo verso la spiaggia, dentro cime, remi e barili a portata dell'argano."""
    x0, x1, y0, y1, T, H = .75, 3.65, .85, 3.65, ARG_T, 2.35; cx, hw = (x0+x1)/2, (x1-x0)/2; top = T+H; zR = top+1.30
    for q, (x, y, rz, w) in enumerate(face_sides(x0, x1, y0, y1)):
        if q == 0: continue
        with put(mb, x, y, 0, rz):
            with _terr_lean(q == 2), thick(1.1): timber_wall(mb, R, w, H, T, PINK2, 2, brace=(), wood=OLDW)
            with tint(mb, OLDW): beam(mb, R, (-.05, top-.06), (w+.05, top-.06), .18, .20)
            with _terr_lean(), tint(mb, '#B98A74'): quad(mb, [(w, .10, T), (0, .10, T), (0, .10, top), (w, .10, top)], PLASTER, .62)   # faccia interna del muro
            if q == 3:
                with _terr_lean(), put(mb, w*.5, -.07, T+.95): win(mb, R, .7, .75, frame=OLDW, lit=True, shutters=TEAL)
    # portale: due montanti su dado di pietra, architrave e saette
    for x, s in ((x0+.06, 1), (x1-.06, -1)):
        dc_block(mb, R, (x, y0, T+.13), (.34, .34, .28), '#9C948A', 0, .03)
        with tint(mb, OLDW): log(mb, R, (x, y0, T+.24), (x, y0, top), .125, .11, wob=.1, seg=3); log(mb, R, (x, y0, top-.62), (x+s*.58, y0, top-.06), .07, wob=.08, seg=2)
    with tint(mb, OLDW): log(mb, R, (x0-.22, y0, top-.02), (x1+.22, y0, top-.02), .14, wob=.08, seg=4)
    with put(mb, cx, y0-.02, top): tri_front(mb, R, hw, 1.22, col=PINK, wood=OLDW)
    with put(mb, cx, y1, top, 180), _terr_lean(): tri_front(mb, R, hw, 1.22, col=PINK, wood=OLDW)
    with put(mb, cx, 0, 0, 90): swept_gable(mb, R, y0-.62, y1+.28, hw+.42, top-.34, zR, col=_TERR_TILE, spots=(), sag=.18, board=DRIFT, su=.40, sv=.36)
    # insegna: una puleggia di legno appesa al colmo del timpano
    t_pulley(mb, R, cx, y0-.42, top+.10, .19); cord(mb, [Vector((cx, y0-.42, top+.30)), Vector((cx, y0-.42, top+.92))], .02)
    # dentro: cime ai pioli, remi in piedi, barili e ceste
    for i, x in enumerate((x0+.62, cx, x1-.62)):
        with put(mb, x, y1-.17, T+1.50-.14*(i % 2)):
            with tint(mb, OLDW): log(mb, R, (0, .06, .20), (0, -.20, .24), .035, .03, wob=.05, seg=1)
            n = L3(3, 2, 1)
            for k in range(n): cord(mb, [Vector((math.sin(a)*(.15+.02*k), -.07-.045*k, .02+math.cos(a)*(.22+.02*k)+.0)) for a in [2*math.pi*t/L3(12, 8, 6) for t in range(L3(13, 9, 7))]], .026)
    for i in range(3): oar(mb, R, (x1-.22, y0+.75+.24*i, T+2.02), (x1-.42-.05*i, y0+.80+.24*i, T+.04))
    for x, y, r in ((x0+.42, y1-.48, .29), (x0+.44, y1-1.10, .25)):
        with put(mb, x, y, T): barrel(mb, R, r, .74)
    with put(mb, x1-.55, y1-.52, T, 6): crate(mb, R, .62, .44)
    rope_coil(mb, R, x1-.55, y1-.52, T+.45, .22, 3); coast_basket(mb, R, cx+.05, y1-.45, T, .27, .30)
    lantern(mb, R, x0+.30, y0-.18, top-.62)
    # fuori: panca e vasi lungo il muro, cima pronta
    _terr_pots(mb, R, ((x0-.28, y0+.05, 1.05), (x0-.26, y0+.52, .8)), T); rope_coil(mb, R, x1+.05, y0-.42, T+.01, .27, 4)
    return [((x0-.1, y0-.1, T), (x0+.14, y1+.1, top)), ((x1-.14, y0-.1, T), (x1+.1, y1+.1, top)), ((x0-.1, y1-.14, T), (x1+.1, y1+.1, top)), ((x0-.5, y0-.7, top), (x1+.5, y1+.3, zR)),
            ((x0+.1, y1-1.4, T), (x0+.75, y1, T+.76)), ((x0+.75, y1-.85, T), (x1, y1, T+.5)), ((x0-.5, y0-.15, T), (x0-.1, y0+.75, T+.5))]


def coast_winch_terrace(R):
    """Terrazza dell'argano: 8,1 x 7,8 m, lastricato 1,35 m sopra l'origine; l'argano va posato a (-1,80, -2,10)."""
    mb = MB(); X, Y, T = ARG_X, ARG_Y, ARG_T
    _arg_walls(mb, R); _arg_floor(mb, R); boxes = _arg_ropes(mb, R)+_arg_store(mb, R)
    tufts(mb, R, [(-3.6, -4.25), (-.4, -4.3), (1.3, -4.35), (3.7, -4.2), (4.35, -.4), (4.3, 1.9)], .8)
    with put(mb, 0, 0, T-.02): tufts(mb, R, [(-3.7, 1.2), (-3.75, 3.4), (-1.9, 3.7), (.35, 3.6), (3.85, 3.2), (.3, -3.5)], .55); flowers(mb, R, [(-3.6, 2.4), (-.3, 3.65)], '#F4F0DA')
    _terr_ivy(mb, R, 2.35, -Y-.12, 1.5, T-.1)
    y0, y1, rise, run, n = ARG_STEPS
    return mb, [((-X, -Y, -.6), (X, Y, T)), ((X, y0, -.6), (X+run*n, y1, T), T, T-rise*n, 'x')]+boxes


LATE["coast_winch_terrace"] = weathered(coast_winch_terrace, moss=.5)
