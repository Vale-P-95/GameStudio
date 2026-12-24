# Pezzo forest_* mancante dalle tavole di Cedar Deep (estensione 5, dettagli 5): modulo di palizzata. Prefisso pl_.
# Solo materiale del kit e superficie dell'erba (obbligatoria): due disegni. Modulo di 2 m, i paletti stanno a passo
# 0,25 m anche fra un modulo e l'altro e le due traverse finiscono esatte a x = -1 e x = +1.
WPALISADE = {}
PL_STAKE_R, PL_RAIL_R, PL_RAIL_Y = .074, .036, .098          # raggio paletto, raggio traversa, traversa dietro (+Y)


def pl_add(mb, vs, fs, col, shade):
    """Facce piatte del kit sulla striscia di legno pulita; col esadecimale, shade = chiaroscuro per vertice."""
    old, mb.t = getattr(mb, "t", None), None
    base = hx(col)
    mb.add(vs, fs, [uv(CLEAN, .15 + .7 * ((i * .37) % 1), .1 + .8 * ((i * .21) % 1)) for i in range(len(vs))],
           [tuple(min(1., c * q) for c in base) for q in shade], smooth=False)
    mb.t = old


def pl_stake(mb, x, h, r, turn, jag, col):
    """Tronchetto scortecciato a solchi, piantato 15 cm sotto terra, con la punta a colpi d'ascia."""
    n = L3(10, 7, 5)
    def ring(z, k, z_jag=0.):
        out = []
        for i in range(n):
            a = turn + 6.2832 * i / n
            q = r * k * (1. if i % 2 == 0 or C.lod == 2 else .90)
            out.append(Vector((x + math.cos(a) * q, math.sin(a) * q, z + z_jag * jag[i])))
        return out
    bands = lambda m: [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                       for j in range(m) for i in range(n)]
    levels = [(-.15, 1.10), (.62, 1.0), (h - .26, .96)] if C.lod < 2 else [(-.15, 1.08), (h - .26, .96)]
    body = [p for j, (z, k) in enumerate(levels) for p in ring(z, k, .035 if j == len(levels) - 1 else 0.)]
    shade = [(.62 if j == 0 else 1.) * (1.08 if i % 2 == 0 else .68) for j in range(len(levels)) for i in range(n)]
    pl_add(mb, body, bands(len(levels) - 1), col, shade)
    tip = Vector((x, 0, h))
    pl_add(mb, ring(h - .26, .96, .035) + [tip], [(i, (i + 1) % n, n) for i in range(n)], "#D99A5C",
           [1.12 if i % 2 == 0 else .80 for i in range(n)] + [1.15])


def pl_rail(mb, z, bow):
    """Traversa dietro i paletti: capi fissi a x = +-1 (i moduli si accostano), leggera pancia al centro."""
    n, m = L3(7, 5, 4), L3(4, 2, 1)
    vs = []
    for j in range(m + 1):
        t = j / m
        for i in range(n):
            a = 6.2832 * i / n
            vs.append(Vector((-1. + 2. * t, PL_RAIL_Y + math.cos(a) * PL_RAIL_R,
                              z + bow * math.sin(math.pi * t) + math.sin(a) * PL_RAIL_R)))
    pl_add(mb, vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                    for j in range(m) for i in range(n)], "#8A4A28",
           [.85 + .3 * max(0, math.sin(6.2832 * i / n)) for j in range(m + 1) for i in range(n)])
    for j, face in ((0, tuple(range(n))[::-1]), (m, tuple(range(n)))):          # teste chiare
        pl_add(mb, vs[j * n:(j + 1) * n], [face], "#C98A52", [1.] * n)


def pl_lash(mb, x, z, tilt):
    """Legatura: due giri di corda attorno a paletto e traversa, e la croce sul davanti."""
    a_ = PL_STAKE_R + .004
    if C.lod == 0:
        path = [(a_ * math.cos(math.radians(d)), a_ * math.sin(math.radians(d))) for d in (180, 225, 270, 315, 360)]
        path += [(.05, PL_RAIL_Y + .012), (0., PL_RAIL_Y + PL_RAIL_R + .006), (-.05, PL_RAIL_Y + .012)]
    else:
        path = [(-a_, 0.), (0., -a_), (a_, 0.), (0., PL_RAIL_Y + PL_RAIL_R)]
    n = len(path)
    for k, dz in enumerate((.032, -.032) if C.lod == 0 else (0.,)):
        half = .026 if C.lod == 0 else .048
        vs = []
        for px, py in path:
            out = Vector((px, py - .035, 0)).normalized() * .026
            p = Vector((x + px, py, z + dz + tilt * px / a_))
            vs += [p + Vector((0, 0, half)), p + out, p - Vector((0, 0, half))]
        faces = [(i * 3 + q, (i + 1) % n * 3 + q, (i + 1) % n * 3 + q + 1, i * 3 + q + 1)
                 for i in range(n) for q in (0, 1)]
        pl_add(mb, vs, [f[::-1] for f in faces], "#D8AE6C", [1.12, 1.02, .66] * n)
    if C.lod == 0:
        for sg in (-1, 1):
            a = Vector((x - .062 * sg, -a_ * .80 - .012, z - .085))
            m = Vector((x, -a_ - .022 - .004 * sg, z))
            b = Vector((x + .062 * sg, -a_ * .80 - .012, z + .085))
            w = Vector((-.015 * sg, 0, .011))
            quads = [(0, 1, 3, 2), (2, 3, 5, 4)]
            pl_add(mb, [a - w, a + w, m - w, m + w, b - w, b + w],
                   [f if sg < 0 else f[::-1] for f in quads], "#C89A58", [.9, .9, 1.15, 1.15, .9, .9])


def pl_ground(mb):
    """Ai piedi: aghi rossi caduti e ciuffi d'erba, entro i 2 m del modulo. Seme proprio: uguale in tutti i LOD."""
    G = random.Random(4117)
    needles = [(G.uniform(-.94, .94), G.uniform(-.24, .24), G.uniform(0, 6.28), G.uniform(.05, .09),
                G.choice(("#A85A32", "#C0703C", "#8A4628"))) for _ in range(44)]
    for i, (x, y, a, l, col) in enumerate(needles[:L3(44, 16, 0)]):
        d = Vector((math.cos(a), math.sin(a), 0)) * l * L3(1, 1.3, 1.6)
        s = Vector((-d.y, d.x, 0)).normalized() * .011
        p = Vector((x, y, .006 + .0002 * i))
        pl_add(mb, [p - d / 2, p - s, p + d / 2, p + s], [(0, 1, 2, 3)], col, [.9, 1., 1.1, 1.])
    for x in (-.86, -.70, -.52, -.31, -.10, .12, .36, .63, .76, .90):
        y = G.choice((-.13, -.10, .17))
        for _ in range(L3(7, 4, 2)):
            blade(mb, G, (x + G.gauss(0, .035), y + G.gauss(0, .025), -.01), G.uniform(.10, .23),
                  L3(.020, .034, .06), G.uniform(.3, .9), G.uniform(0, 6.28), G.choice((0, 1, 2)), .7)


def forest_palisade(R):
    """Palizzata di tronchetti appuntiti legati a due traverse: modulo di 2 m, alto 1,6 m, fronte -Y."""
    mb = MB()
    heights = (1.54, 1.58, 1.52, 1.60, 1.55, 1.57, 1.61, 1.63)
    for i, h in enumerate(heights):
        x = -.875 + .25 * i
        h += R.uniform(-.012, .012)
        r = PL_STAKE_R * R.uniform(.96, 1.04)
        turn = R.uniform(0, 6.28)
        jag = [R.uniform(-1, 1) for _ in range(10)]
        col = R.choice(("#9C4C2A", "#8C4226", "#A8582F"))
        pl_stake(mb, x, h, r, turn, jag, col)
        for z in (.40, 1.04):
            pl_lash(mb, x, z + R.uniform(-.014, .014), R.uniform(-.018, .018))
    for z in (.40, 1.04):
        pl_rail(mb, z, R.uniform(-.012, .012))
    pl_ground(mb)
    cp_seed(mb)
    return mb, [((-1.0, -.09, 0), (1.0, .14, 1.6))]


WPALISADE["forest_palisade"] = forest_palisade
BARE.update(WPALISADE)                                                                            # l'erba ai piedi e' gia' nel pezzo
