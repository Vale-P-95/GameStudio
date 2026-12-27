# Pezzo forest_* mancante dalle tavole di Cedar Deep (estensione 5, dettagli 5): tettoia a una falda
# da mettere davanti ai moduli muro lunghi 2 m. Origine al centro della linea del muro a terra, fronte -Y.
# Falda e travi finiscono a x = +-1: i moduli si accostano testa a testa. Prefisso wr_.
WROOF = {}
WR_Y = (-1.40, -.04)                     # gronda, colmo contro il muro
WR_Z = (2.30, 2.82)
WR_POST = (.90, -1.22)                   # x (+-) e y dei due pali


def forest_roof_leanto(R):
    """Tettoia a una falda di scandole di cedro, 2 x 1,4 m, su due pali davanti e la banchina contro il muro."""
    mb = MB()
    (y0, y1), (z0, z1), (px, py) = WR_Y, WR_Z, WR_POST
    zf = lambda y: lerp(z0, z1, (y - y0) / (y1 - y0))
    f = lambda u, v: Vector((lerp(-1.0, 1.0, u), lerp(y0, y1, v), lerp(z0, z1, v)))
    # falda: solo le scandole prendono la superficie, l'assito sotto resta legno del kit
    f0 = len(mb.f)
    cc_shingles(mb, R, f, .25, .29)
    f1 = len(mb.f) - L3(6, 4, 2) * 2
    del mb.f[f1:], mb.uv[f1:], mb.m[f1:], mb.sm[f1:]                   # via la fodera di cc_shingles (i vertici li toglie tidy)
    tilt = Matrix.Rotation(math.atan2(z1 - z0, y1 - y0), 4, 'X')
    for i in range(L3(5, 4, 2)):
        n = L3(5, 4, 2); v = (i + .5) / n
        with tint(mb, R.choice(('#6E4228', '#7A4A2C'))):
            plank(mb, R, (0, lerp(y0, y1, v), lerp(z0, z1, v) - .025), (2.0, math.hypot(y1 - y0, z1 - z0) / n - .006, .03), tilt, long=0, bev=0)
    tile = CS_LIB.tile("cedar_shakes")
    scale = 2.0 / (max(1, round(2.0 / (tile * 1.3))) * tile)          # un numero intero di tegole di texture in 2 m
    sr_skin(mb, f0, f1, "cedar_shakes", None, scale, sr_slope(f(.5, 0), f(.5, 1)))
    # travi: banchina dietro (appoggio sul muro) e trave di gronda sui pali
    for y, z, r in ((-.12, zf(-.12) - .11, .065), (py, zf(py) - .17, .070)):
        cc_beam(mb, R, (-1.0, y, z), (1.0, y, z), r, CW_DARK, seg=2)
    for x in (-px, 0, px):                                             # travetti
        cc_beam(mb, R, (x, y0 + .03, zf(y0 + .03) - .085), (x, y1 - .02, zf(y1 - .02) - .085), .045, CW_WOOD, seg=1)
    top = zf(py) - .17
    for sg in (-1, 1):
        x = sg * px
        cc_beam(mb, R, (x, py, -.02), (x, py, top), .072, CO_BARK[0 if sg < 0 else 1], seg=3)          # palo
        cp_lash(mb, (x, py, top - .16), .078)
        cc_beam(mb, R, (x, py, 1.76), (x - sg * .34, py, top - .02), .040, CW_DARK, seg=1)       # saetta sotto la gronda
        # dietro: ritto appoggiato al muro e saetta, cosi' la banchina non resta in aria sui muri alti 2-2,2 m
        cc_beam(mb, R, (x, -.12, 1.72), (x, -.12, zf(-.12) - .11), .045, CW_DARK, seg=1)
        cc_beam(mb, R, (x, -.13, 1.80), (x, -.56, zf(-.56) - .11), .038, CW_DARK, seg=1)
        with tint(mb, '#8C8A86'):                                                                 # sasso al piede
            hb_rock(mb, R, (x + sg * .03, py - .07, .03), (.20, .17, .11), '#8C8A86', R.uniform(0, 180), p=2.6, n=L3(6, 5, 4), m=L3(3, 3, 2))
    for u, v, s in ((.16, .80, .10), (.27, .68, .065), (.74, .10, .08), (.88, .55, .06)) if C.lod < 2 else ():
        cushion(mb, R, f(u, v) + Vector((0, 0, .045)), s, R.choice(('#5F6E2E', '#6E7C34')))
    co_tufts(mb, R, ((-px - .08, py), (-px + .06, py + .09), (px + .07, py + .02), (px - .08, py + .08)), k=(7, 4, 2))
    cp_seed(mb)
    return mb, [((x - .08, py - .08, 0), (x + .08, py + .08, top)) for x in (-px, px)]


WROOF["forest_roof_leanto"] = forest_roof_leanto
BARE.add("forest_roof_leanto")                                        # l'erba ai piedi dei pali e' gia' messa a mano
