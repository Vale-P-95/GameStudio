"""Eight Vales, vedute 150-153: ringhiera rossa, catena tra paletti di pietra, chiazze di neve.
Tratti di 3 m lungo X, origine al centro a terra, metri. Nomi interni col prefisso ed_."""


def mountain_red_rail(R):
    """Ringhiera laccata: due pali coi puntali di bronzo, corrimano, traverso e croce."""
    mb = MB()
    for x in (-1.45, 1.45):
        es_wood(mb, R, (x, 0, .50), (.17, .17, 1.30), '#A8402C', 2)
        es_block(mb, R, (x, 0, .04), (.34, .34, .18), '#8A8E9A', R.uniform(-8, 8), .08)
        es_dome(mb, (x, 0, 1.15), .12, '#B89050', (0, 0, 1), L3(10, 8, 6), 1.3)
    es_wood(mb, R, (0, 0, 1.02), (3.0, .13, .10), '#B8462E', 0)
    es_wood(mb, R, (0, 0, .46), (2.9, .09, .09), '#96382A', 0)
    for a, b in (((-1.36, .50), (-.02, .98)), ((.02, .50), (1.36, .98))):
        es_beam2(mb, R, (a[0], 0, a[1]), (b[0], 0, b[1]), .06, .06, '#A8402C')
        es_beam2(mb, R, (a[0], 0, b[1]), (b[0], 0, a[1]), .06, .06, '#A8402C')
    es_wood(mb, R, (0, 0, .74), (.10, .11, .56), '#A8402C', 2)
    return mb, [((-1.55, -.09, 0), (1.55, .09, 1.15))]


def mountain_chain_post(R):
    """Paletti di pietra col cappello tondo e catena di ferro che pende."""
    mb = MB()
    for x in (-1.5, 1.5):
        es_block(mb, R, (x, 0, .06), (.46, .46, .22), '#8A8E9A', R.uniform(-9, 9), .09)
        es_block(mb, R, (x, 0, .50), (.28, .28, .78), '#A8A8AE', R.uniform(-5, 5), .06)
        es_block(mb, R, (x, 0, .93), (.36, .36, .10), '#9A9CA6', R.uniform(-5, 5), .05)
        es_dome(mb, (x, 0, .97), .15, '#B4B4BA', (0, 0, 1), L3(10, 8, 6), 1.0)
    n = L3(22, 12, 6)
    at = lambda t: (lerp(-1.36, 1.36, t), 0, .80-.34*math.sin(math.pi*t))
    if C.lod < 2:
        for i in range(n):
            x, y, z = at((i+.5)/n)
            es_ring(mb, (x, y, z), .075, .020, '#4C4A52', 'y' if i % 2 else 'z', L3(10, 8, 6))
    else:
        es_tube(mb, [at(i/6) for i in range(7)], .03, '#4C4A52', 4)
    return mb, [((-1.66, -.18, 0), (-1.34, .18, 1.1)), ((1.34, -.18, 0), (1.66, .18, 1.1))]


def mountain_snow_patch(R):
    """Neve rimasta: cumuli bassi e irregolari con sassi che spuntano, si cammina sopra."""
    mb = MB()
    for i in range(14):
        a, d = R.uniform(0, 6.28), R.uniform(0, 1.0) ** .7
        x, y = math.cos(a)*d*1.7, math.sin(a)*d*1.1
        r = R.uniform(.40, .80)*(1-d*.45)
        es_dome(mb, (x, y, -.05), r, R.choice(('#EEF2FA', '#E4EAF6', '#F6F8FC')), (0, 0, 1), L3(10, 8, 6), R.uniform(.22, .36))
    for _ in range(6):
        es_block(mb, R, (R.uniform(-1.8, 1.8), R.uniform(-1.2, 1.2), .04), (R.uniform(.14, .3), R.uniform(.12, .22), .14), '#8A8E9A', R.uniform(0, 180), .25)
    es_grass(mb, R, [(-1.7, .4), (1.5, -.7), (.3, 1.1), (-.6, -1.1)], .5)
    return mb, [((-.1, -.1, -.4), (.1, .1, -.3))]


EIGHT_EDGE = {f.__name__: f for f in (mountain_red_rail, mountain_chain_post, mountain_snow_patch)}
