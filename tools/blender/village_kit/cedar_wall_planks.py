# Pezzo forest_* mancante dalle tavole di Cedar Deep (estensione 5, dettagli 5).
# Muro di assi verticali di cedro, modulo da 2 m componibile testa a testa: mezzo palo a ogni capo (due
# moduli accostati fanno un palo intero), due traverse chiodate e la controventatura sul fronte (-Y).
# Solo atlante del kit ed erba: due superfici, nessun `surf`. Prefisso wp_.
WPLANKS = {}
WP_BOARD = ('#9C5030', '#8A4628', '#A65A34', '#934E30', '#7E4228')
WP_RED, WP_FRAME, WP_DARK = '#B4522C', '#6E3A24', '#3E2014'


def wp_board(mb, R, x, w, h, col, depth=.08):
    """Asse in piedi col taglio in testa storto."""
    i0, slope = len(mb.v), R.uniform(-.35, .35)
    with tint(mb, col):
        plank(mb, R, (x, 0, h/2-.015), (w, depth, h+.03), long=2, bev=.011)
    for i in range(i0, len(mb.v)):
        if mb.v[i].z > h*.8:
            mb.v[i].z += slope*(mb.v[i].x-x)


def wp_stud(mb, x, y, z, r=.028):
    """Chiodo di ferro a testa piramidale."""
    o = getattr(mb, 't', None); mb.t = None
    V = [Vector((x-r, y, z)), Vector((x, y, z-r)), Vector((x+r, y, z)), Vector((x, y, z+r)), Vector((x, y-r*.8, z))]
    mb.add(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(IRON, .3, .3), uv(IRON, .7, .3), uv(IRON, .7, .7), uv(IRON, .3, .7), uv(IRON, .5, .5)],
           [.9, .9, .9, .9, 1.35], smooth=False)
    mb.t = o


def wp_split(mb, R, x, z, l, w=.012):
    """Spacco scuro lungo la fibra, appena davanti all'asse."""
    with tint(mb, WP_DARK):
        dx = R.uniform(-.012, .012)
        mb.add([Vector((x, -.0445, z)), Vector((x+w/2+dx, -.0445, z+l*.45)), Vector((x+dx*.5, -.0445, z+l)), Vector((x-w/2+dx, -.0445, z+l*.55))],
               [(0, 1, 2, 3)], [uv(PLASTER, .5, .5)]*4, [1.]*4, smooth=False)


def forest_wall_planks(R):
    """Muro di assi verticali di cedro: 2 x 2 m, origine al centro a terra, fronte -Y."""
    R = random.Random(5105)                       # aspetto fisso, anche se cambia l'ordine del catalogo
    mb = MB()
    # mezzi pali ai capi: facce esterne esattamente a x = -1 e x = +1
    for sg in (-1, 1):
        with tint(mb, WP_FRAME):
            plank(mb, R, (sg*.945, 0, 1.005), (.11, .23, 2.07), long=2, bev=.014)
    # assi tra i pali; la seconda da sinistra e' quella nuova, piu' rossa (tavola dettagli 5)
    widths = [R.uniform(.82, 1.18) for _ in range(9)]
    k, x = 1.78/sum(widths), -.89
    for i, q in enumerate(widths):
        w, h = q*k, R.uniform(1.89, 1.99)
        wp_board(mb, R, x+w/2, w, h, WP_RED if i == 1 else WP_BOARD[(i*2+1) % len(WP_BOARD)])
        if C.lod == 0 and i % 2 == 0:
            wp_split(mb, R, x+w*R.uniform(.3, .7), R.choice((.62, .80, 1.68))+R.uniform(-.03, .03), R.uniform(.18, .34) if i else .22)
        x += w
    # traverse sul fronte
    for z in (.42, 1.55):
        with tint(mb, WP_FRAME):
            plank(mb, R, (0, -.072, z), (1.778, .065, .15), bev=.014)
        if C.lod < 2:
            for x in (-.82, -.30, .14, .82):
                wp_stud(mb, x, -.105, z+R.uniform(-.012, .012))
    # controventatura sulla meta' destra, da traversa a traversa
    a, b = Vector((.10, 0, .525)), Vector((.83, 0, 1.445))
    d = b-a
    with tint(mb, '#86462A'):
        plank(mb, R, ((a.x+b.x)/2, -.064, (a.z+b.z)/2), (d.length, .05, .11), Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y'), bev=.012)
    # piede: pietra, muschio, erba e aghi di cedro, tutto dentro i due metri
    if C.lod < 2:
        with tint(mb, '#8C8880'):
            hb_rock(mb, R, (.80, -.13, .065), (.14, .10, .10), '#8C8880', 8., p=3., n=L3(8, 6, 4), m=L3(4, 3, 2))
        for x, y, z, s in ((-.82, -.13, -.005, .10), (-.62, -.07, -.005, .08), (-.05, -.08, -.005, .07), (.55, -.10, -.005, .09),
                           (.79, -.13, .095, .06), (-.40, .08, -.005, .09), (.45, .08, -.005, .07)):
            cushion(mb, R, Vector((x, y, z)), s, R.choice(MK_MOSSC))
    for x, y, h in ((-.86, -.17, .22), (-.52, -.12, .14), (.34, -.11, .12), (.66, -.17, .19), (-.20, .11, .15), (.80, .12, .17)):
        mk_grass(mb, R, x, y, 0., k=8, h=(h*.6, h), r=.08)
    mk_needles(mb, R, 0, -.04, .66, .14, 26)
    return mb, [((-1., -.115, 0.), (1., .115, 2.0))]


WPLANKS.update({"forest_wall_planks": forest_wall_planks})
BARE.update(WPLANKS)                                   # niente zoccolo automatico: il piede e' gia' nel pezzo
