# ---------- barche e pontili fitti di Stillmere (concept 05-stillmere-palafitte e tavola 43 dei trasporti)
# Quota 0 = pelo dell'acqua; prua verso +X. Scafi aperti: il pagliolo sta sopra il pelo dell'acqua.
BOAT_DARK, BOAT_HONEY, BOAT_RUST, TEAL, SACK = '#4A4243', '#B8834A', '#8E5238', '#3F7F72', '#C9B48E'


def boat_hull(mb, R, L, W, col, rise=(.55, .80), sheer=.42, strakes=6, cols=None):
    """Scafo aperto a fasciame: mezza lunghezza L, mezza larghezza W, rise = (poppa, prua).
    Restituisce f(u, v), B(t), g(t)."""
    B = lambda t: W*max(0, 1-abs(t)**2.3)**.8+.03
    k = lambda t: -.20+(rise[1] if t > 0 else rise[0])*.9*abs(t)**3.6
    g = lambda t: sheer+(rise[1] if t > 0 else rise[0])*abs(t)**2.6
    f = hull(mb, R, L, B, k, g, col, strakes, inner=True)
    if cols and C.lod < 2:                                       # corsi di altro colore sul fianco
        for v, c in cols:
            for side in (v, 1-v):
                pts = [f(lerp(.03, .97, i/L3(14, 9, 5)), side) for i in range(L3(15, 10, 6))]
                with tint(mb, c):
                    for p, q in zip(pts, pts[1:]): log(mb, R, p, q, .055, wob=.04, seg=1, ends=(0, 0), flat=.6)
    blade(mb, R, (0, 0, -.08), .05, .012, .1, 0, 1, .6)          # erba nascosta: la prima superficie non porta i colori
    with tint(mb, '#8A6844'):
        n = L3(12, 8, 4)                                         # pagliolo
        for i in range(n):
            t = lerp(-.78, .78, (i+.5)/n)
            plank(mb, R, (L*t, 0, .09), (1.56*L/n-.02, max(.06, 1.55*B(t)-.16), .05), long=1)
        for t in (-.52, -.08, .40):                              # banchi
            plank(mb, R, (L*t, 0, g(t)-.10), (.24, 2*B(t)-.04, .055), long=1)
    return f, B, g


def oar(mb, R, a, b):
    """Remo appoggiato da a (manico) a b (pala)."""
    a, b = Vector(a), Vector(b)
    with tint(mb, '#A07C52'):
        log(mb, R, a, b, .030, wob=.05)
        d = (b-a).normalized()
        plank(mb, R, b+d*.22, (.52, .17, .032), d.to_track_quat('X', 'Z').to_matrix().to_4x4(), bev=.012)


def stern_lamp(mb, R, x, z, h=.95):
    """Palo ricurvo con lanterna appesa verso l'interno della barca."""
    with tint(mb, BOAT2):
        log(mb, R, (x, 0, z-.25), (x-.04, 0, z+h), .050, .040, wob=.06)
        log(mb, R, (x-.04, 0, z+h), (x+.26, 0, z+h+.14), .038, .030, wob=.06)
        log(mb, R, (x+.26, 0, z+h+.14), (x+.44, 0, z+h-.02), .030, .022, wob=.06)
    hang_lamp(mb, R, x+.44, 0, z+h-.02, drop=.08, s=.8)


def sacks(mb, R, x, y, z, n=3):
    """Sacchi e involti legati."""
    for i in range(n):
        px, py = x+R.uniform(-.28, .28), y+R.uniform(-.14, .14)
        with tint(mb, R.choice((SACK, '#A8906A', '#8C7A5E')), False):
            log(mb, R, (px-.22, py, z+.13+.10*(i == 2)), (px+.22, py+R.uniform(-.08, .08), z+.15+.10*(i == 2)),
                .17, .13, wob=.16)
        wrap(mb, px, py, z+.14+.10*(i == 2), .16, 1)


def heron_prow(mb, R, L, z):
    """Polena ad airone di legno scuro con bandelle verde rame."""
    pts = [Vector(p) for p in ((L-.20, 0, z-.18), (L+.12, 0, z+.22), (L+.20, 0, z+.62), (L+.06, 0, z+.98),
                               (L+.10, 0, z+1.24), (L+.34, 0, z+1.36))]
    widths = (.15, .12, .095, .078, .072, .085)
    with tint(mb, BOAT_DARK):
        for p, q, a, b in zip(pts, pts[1:], widths, widths[1:]): log(mb, R, p, q, a, b, wob=.03, seg=1)
        head = pts[-1]
        log(mb, R, head+Vector((-.07, 0, -.01)), head+Vector((.16, 0, -.03)), .105, .070, wob=.04, seg=2)
        for i, (dx, dz) in enumerate(((-.36, .10), (-.34, .0), (-.28, .18))):      # ciuffo
            limb(mb, R, [head+Vector((-.04, 0, .06)), head+Vector((dx*.6, 0, dz*.7+.08)), head+Vector((dx, 0, dz))],
                 lambda t: lerp(.028, .002, t), BOAT_DARK, 6, .1, .1, .3, i)
    with tint(mb, '#C9A660'):                                    # becco lungo e occhi
        log(mb, R, head+Vector((.14, 0, -.03)), head+Vector((.62, 0, -.17)), .048, .006, wob=.01, seg=1)
        for sg in (-1, 1): log(mb, R, head+Vector((.05, sg*.085, .02)), head+Vector((.07, sg*.115, .02)), .022, wob=.0, seg=1)
    with tint(mb, TEAL):
        for i, a in ((0, .17), (2, .115), (3, .095)):
            p, q = pts[i], pts[i+1]
            log(mb, R, p.lerp(q, .02), p.lerp(q, .30), a, a*.96, wob=.01, seg=1)


def boat_trident(mb, R, a, b):
    """Fiocina a tre punte posata di traverso."""
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); s = d.cross(Vector((0, 0, 1))).normalized()
    with tint(mb, SACK):
        log(mb, R, a, b, .026, wob=.03)
        log(mb, R, b-s*.13, b+s*.13, .022, wob=.02, seg=1)
        for off in (-.12, 0, .12):
            log(mb, R, b+s*off, b+s*off+d*(.30 if off == 0 else .24), .018, .004, wob=.01, seg=1)


def marsh_boat_heron(R):
    """Barca scura con la polena ad airone: sacchi, lanterna a poppa, fiocina e pertica. 6 m."""
    mb = MB(); L = 2.9
    f, B, g = boat_hull(mb, R, L, .74, BOAT_DARK, rise=(.55, .70), cols=((.16, '#6A5550'),))
    heron_prow(mb, R, L, g(1)-.04)
    stern_lamp(mb, R, -L+.35, g(-.88))
    with tint(mb, TEAL):
        for t in (-.62, .60):
            for sg in (-1, 1): plank(mb, R, (L*t, sg*(B(t)+.015), g(t)-.08), (.14, .05, .24), long=2)
    sacks(mb, R, -1.25, 0, .10)
    boat_trident(mb, R, (-.9, -.28, g(0)+.02), (1.55, .24, g(.5)+.10))
    oar(mb, R, (-1.4, .34, g(0)+.04), (.9, .68, g(.3)+.04))
    with put(mb, .75, 0, .12): [cord(mb, [Vector((math.cos(a)*r_, math.sin(a)*r_, .02+.05*q)) for a in (2*math.pi*j/L3(14, 8, 5) for j in range(L3(15, 9, 6)))], .030) for q, r_ in enumerate((.24, .21, .17))]
    return mb, [((-2.2, -.74, -.3), (2.2, .74, .40))]


def marsh_boat_fisher(R):
    """Barca da pesca: due pertiche con la rete stesa, pila di nasse e lanterna. 5,4 m."""
    mb = MB(); L = 2.7
    f, B, g = boat_hull(mb, R, L, .72, '#5A4A40', rise=(.60, .62), cols=((.14, '#7A5C42'),))
    with tint(mb, BOAT2):
        for x in (-1.25, .05): log(mb, R, (x, -.40, .05), (x+.06, -.46, 1.62), .045, .034, wob=.08)
        log(mb, R, (-1.38, -.46, 1.55), (.24, -.47, 1.60), .032, wob=.10)
    web(mb, R, lambda u, v: Vector((lerp(-1.20, .10, u), -.50-.20*v+.06*math.sin(u*9)*v, 1.55-.12*math.sin(math.pi*u)*(1-v)-v*(1.28-.30*math.cos(u*7)))),
        14, 11, floats=4)
    for x, y, z, r in ((.95, -.22, .12, .26), (1.28, .22, .12, .24), (1.12, .0, .52, .22), (-1.75, .0, .14, .22)):
        trap(mb, R, x, y, z, r, r*1.7)
    goods(mb, R, .12, (('basket', -.45, .24), ('rope', .45, -.18)))
    stern_lamp(mb, R, -L+.35, g(-.88), .75)
    oar(mb, R, (-1.1, .30, g(0)+.04), (1.2, .64, g(.4)+.05))
    return mb, [((-2.1, -.72, -.3), (2.1, .72, .40))]


def marsh_boat_awning(R):
    """Barca coperta: telo verde acqua su quattro centine, giaciglio e lanterna. 5,8 m."""
    mb = MB(); L = 2.9
    f, B, g = boat_hull(mb, R, L, .82, BOAT_DARK, rise=(.75, .85), cols=((.17, '#53605A'),))
    x0, x1, H = -1.45, .95, 1.08
    def roof(u, v):
        x = lerp(x0, x1, u); t = x/L; a = math.pi*v
        sag = .045*math.sin(u*3*math.pi)**2*math.sin(a)
        return Vector((x, -(B(t)-.02)*math.cos(a), g(t)-.03+H*math.sin(a)**.75-sag))
    with tint(mb, TEAL):
        for fl in (False, True):
            sheet(mb, lambda u, v: roof(u, v)*1.0+Vector((0, 0, -.012 if fl else 0)), L3(18, 10, 5), L3(14, 9, 5),
                  PLASTER, lambda u, v: (.55 if fl else .78)+.28*math.sin(math.pi*v)+.10*math.sin(u*17), flip=fl)
    with tint(mb, '#6E523A'):
        for u in (0, .333, .667, 1.):
            pts = [roof(u, i/L3(12, 8, 5))+Vector((0, 0, .02)) for i in range(L3(13, 9, 6))]
            for p, q in zip(pts, pts[1:]): log(mb, R, p, q, .036, wob=.04, seg=1, ends=(0, 0))
        for v in (.30, .70): log(mb, R, roof(0, v)+Vector((0, 0, .03)), roof(1, v)+Vector((0, 0, .03)), .030, wob=.05)
    with tint(mb, '#C9B48E'):
        with put(mb, x1-.02, 0, g(.33)+H-.10): pass
    with tint(mb, '#D8CDB0', False): log(mb, R, (-.95, -.22, .20), (.35, -.22, .20), .11, .10, wob=.10)
    with tint(mb, '#9C4A38', False): log(mb, R, (-.90, .20, .19), (-.35, .22, .19), .13, .12, wob=.12)
    sacks(mb, R, .45, .18, .10, 2)
    lantern(mb, R, x1+.06, -.30, g(.33)+H-.30)
    stern_lamp(mb, R, -L+.35, g(-.88), .80)
    oar(mb, R, (1.0, -.30, g(.3)+.04), (2.3, .10, g(.8)+.08))
    goods(mb, R, .12, (('rope', 1.75, 0),))
    return mb, [((-2.2, -.82, -.3), (2.2, .82, .40)), ((x0, -.7, .5), (x1, .7, 1.45))]


def marsh_boat_raft(R):
    """Chiatta piatta di assi scure: paletti con la corda, lanterna, casse e pertica. 4,6 x 2,2 m."""
    mb = MB(); X, Y, F = 2.3, 1.1, .26
    with tint(mb, '#6E5646'):
        for i in range(L3(8, 8, 4)):
            y = lerp(-Y, Y, (i+.5)/L3(8, 8, 4))
            plank(mb, R, (R.uniform(-.06, .06), y, F-.05), (2*X+R.uniform(-.14, .14), 2*Y/L3(8, 8, 4)-.025, .09), long=0)
    with tint(mb, BOAT_DARK):
        for y in (-Y-.04, -.38, .38, Y+.04): log(mb, R, (-X-.10, y, .03), (X+.10, y, .03), .15, wob=.08)
        for x in (-X+.12, X-.12): log(mb, R, (x, -Y-.14, F+.02), (x, Y+.14, F+.02), .075, wob=.08)
    posts = [(x, y) for x in (-2.15, -.72, .72, 2.15) for y in (-1.0, 1.0)]
    with tint(mb, BOAT2):
        for x, y in posts: log(mb, R, (x, y, F-.1), (x+R.uniform(-.03, .03), y, F+.62+R.uniform(-.05, .08)), .055, .048, wob=.07)
    for y in (-1.0, 1.0):
        xs = (-2.15, -.72, .72, 2.15)
        for a, b in zip(xs, xs[1:]): cord(mb, sag((a, y, F+.56), (b, y, F+.56), .09), .022)
    for x, y in posts: wrap(mb, x, y, F+.55, .065, 2)
    goods(mb, R, F, (('crate', .95, .30), ('barrel', 1.50, -.35), ('rope', -1.20, -.45), ('basket', -.25, .50)))
    sacks(mb, R, -1.35, .35, F, 3)
    stern_lamp(mb, R, -X+.18, F+.25, .85)
    oar(mb, R, (-.8, -.72, F+.06), (1.9, -.66, F+.10))
    blade(mb, R, (0, 0, .05), .05, .012, .1, 0, 1, .6)
    return mb, [((-X, -Y, -.2), (X, Y, F))]


def marsh_boat_skiff(R):
    """Barchetta di legno color miele coi due remi (concept 05). 4,4 m."""
    mb = MB(); L = 2.2
    f, B, g = boat_hull(mb, R, L, .70, BOAT_HONEY, rise=(.22, .46), sheer=.40, strakes=8, cols=((.10, BOAT_RUST),))
    for sg in (-1, 1):
        oar(mb, R, (-.75, -sg*.22, g(0)+.02), (1.05, sg*.60, g(.3)+.06))
    goods(mb, R, .12, (('rope', 1.25, 0), ('basket', -1.35, 0)))
    with tint(mb, BOAT2): log(mb, R, (L-.12, 0, g(1)-.20), (L+.04, 0, g(1)+.16), .055, .045, wob=.04, seg=2)
    wrap(mb, L-.03, 0, g(1)-.02, .065, 4)
    return mb, [((-1.7, -.70, -.3), (1.7, .70, .40))]


def marsh_pier_nets(R):
    """Pontile di lavoro di 4 m lungo Y, piano a 0,6 m: su un fianco le reti stese tra i pali, nasse ai piedi."""
    mb = MB(); F, W, L = .6, 1.2, 2.
    planks_y(mb, R, -W, W, -L, L, F, gone=(), th=.09, wide=.26)
    with tint(mb, BOAT2):
        for x in (-.85, .85): log(mb, R, (x, -L, F-.20), (x, L, F-.20), .10, .10, wob=.07)
        for y in (-1.45, 0, 1.45): log(mb, R, (-W-.25, y, F-.38), (W+.25, y, F-.38), .12, .11, wob=.14)
    for y in (-1.8, -.6, .6, 1.8):
        pile(mb, R, W+.10, y, -2., F+1.05+R.uniform(-.1, .1), .10, .05, F+.90)
        pile(mb, R, -W-.10, y, -2., F+R.uniform(.05, .30), .12, .05, None)
        wrap(mb, -W-.10, y, F-.10, .14, 3)
    with tint(mb, BOAT2): log(mb, R, (W+.10, -1.85, F+.98), (W+.10, 1.85, F+1.02), .045, wob=.10)
    for a, b, s in ((-1.75, -.65, 0), (-.55, .55, 1), (.65, 1.75, 2)):
        web(mb, R, lambda u, v: Vector((W+.04-.10*math.sin(u*7+s)*v, lerp(a, b, u), F+.96-v*(.80+.12*math.sin(u*5+s)))),
            11, 8, floats=2)
    goods(mb, R, F+.01, (('trap', .75, -1.1), ('rope', -.75, .5), ('trap', .80, 1.25)))
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(1.4, 2.0), R.uniform(-1.9, 1.9)) for _ in range(10)], 1.2)
    return mb, [((-W, -L, F-.35), (W, L, F)), ((W-.02, -1.9, F), (W+.22, 1.9, F+1.05))]


def marsh_jetty_narrow(R):
    """Pontiletto stretto di 4 m lungo Y, piano a 0,45 m: assi storte su pali sottili, un palo alto per ormeggiare."""
    mb = MB(); F, W, L = .45, .62, 2.
    planks_y(mb, R, -W, W, -L, L, F, gone=(.62,), th=.07, wide=.23)
    with tint(mb, BOAT2):
        for x in (-.42, .42): log(mb, R, (x, -L, F-.14), (x, L, F-.14), .07, .07, wob=.09)
    for y in (-1.7, 0, 1.7):
        for sg in (-1, 1):
            tall = y > 0 and sg > 0
            pile(mb, R, sg*(W+.06), y, -2., F+(.85 if tall else R.uniform(.0, .22)), .085, .08, F+.62 if tall else None)
    wrap(mb, W+.06, 1.7, F+.30, .10, 4)
    cord(mb, sag((W+.06, 1.7, F+.34), (W+.55, 1.0, .12), .14), .022)
    reeds(mb, R, [(R.choice((-1, 1))*R.uniform(.9, 1.4), R.uniform(-1.8, 1.8)) for _ in range(7)], 1.1)
    return mb, [((-W, -L, F-.25), (W, L, F))]


def marsh_mooring_cluster(R):
    """Gruppo di bricole legate con la fune, una con la lanterna, e nasse affioranti."""
    mb = MB()
    spots = ((0, 0, 1.55), (.34, .10, 1.10), (.10, -.34, .85), (1.45, .55, .95), (-1.20, .40, .70))
    for x, y, h in spots: pile(mb, R, x, y, -2., h, .115, .08, h-.20)
    for z in (.62, .72): cord(mb, [Vector(p) for p in ((-.11, .0, z), (.02, -.45, z-.03), (.44, .08, z), (.04, .16, z), (-.11, .0, z))], .034)
    cord(mb, sag((.34, .10, .90), (1.45, .55, .78), .26), .024)
    cord(mb, sag((0, 0, .95), (-1.20, .40, .55), .24), .024)
    with tint(mb, BOAT2): log(mb, R, (0, 0, 1.45), (-.02, -.55, 1.58), .042, wob=.08)
    hang_lamp(mb, R, -.02, -.52, 1.57, drop=.10, s=.9)
    with put(mb, .85, -.30, -.16, 20): trap(mb, R, 0, 0, 0, .32, .55, 14)
    with put(mb, -.60, -.35, -.05, 70, 78): barrel(mb, R, .26, .62)
    reeds(mb, R, [(R.uniform(-1.6, 1.9), R.uniform(-.9, 1.0)) for _ in range(9)], 1.0)
    return mb, [((-.15, -.45, -.4), (.50, .25, 1.3)), ((1.32, .42, -.4), (1.58, .68, .95)), ((-1.33, .27, -.4), (-1.07, .53, .70))]


BOATS = {"marsh_boat_heron": marsh_boat_heron, "marsh_boat_fisher": marsh_boat_fisher,
         "marsh_boat_awning": marsh_boat_awning, "marsh_boat_raft": marsh_boat_raft,
         "marsh_boat_skiff": marsh_boat_skiff, "marsh_pier_nets": marsh_pier_nets,
         "marsh_jetty_narrow": marsh_jetty_narrow, "marsh_mooring_cluster": marsh_mooring_cluster}
