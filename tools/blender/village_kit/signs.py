"""Lumi, segnali e offerte di Stillmere dalle tavole 92-94. Quota 0 = suolo o pelo dell'acqua."""

WICKER = ('#8C7A44', '#7A6A3A', '#9A8650')
TATTER = ('#C9BF9C', '#8E9A62', '#B98A4A', '#D8CFAE')


def flame(mb, R, x, y, z, h=.11, w=.028):
    """Fiammella a due lame nella cella accesa dell'atlante."""
    L_ = [(-w, 0), (-w*.9, .35), (0, 1.0), (w*.9, .35), (w, 0)]
    o = getattr(mb, 't', None); mb.t = None
    for dx, dy in ((1, 0), (0, 1)):
        for sg in (0, 1):
            pts = [(x+a*dx-.003*sg*dy, y+a*dy+.003*sg*dx, z+c*h) for a, c in L_]
            mb.add(pts, [tuple(range(5))[::-1] if sg else tuple(range(5))], [uv(LITC, 1-.75*c, .5) for a, c in L_],
                   [tuple(lerp(p, q, c**.7) for p, q in zip((1., .82, .30), (1., .26, .05))) for a, c in L_], smooth=False)
    mb.t = o


def candle(mb, R, x, y, z, h=.16, r=.045):
    with tint(mb, '#E8D7AC'): lathe(mb, [(r, 0, .75), (r*.96, h, 1.0), (r*.55, h+.012, 1.15), (.004, h+.008, .9)], PLASTER, c=(x, y, z), n=L3(10, 6, 4))
    flame(mb, R, x, y, z+h+.012)


def ring_cord(mb, x, y, z, r, th=.03, col=ROPE, sq=1.0):
    cord(mb, [Vector((x+r*math.cos(a), y+r*sq*math.sin(a), z)) for a in (6.2832*j/L3(24, 12, 7) for j in range(L3(25, 13, 8)))], th, col)


def tatters(mb, R, x, y, z, k=4, l=.45, w=.05):
    """Stracci e nastri votivi che pendono da un punto."""
    for i in range(L3(k, k, 2)):
        px, py = x+R.uniform(-.09, .09), y+R.uniform(-.09, .09); d = l*R.uniform(.6, 1.1)
        ribbon(mb, R, [(px, py, z), (px+R.uniform(-.04, .04), py-.02, z-d*.5), (px+R.uniform(-.09, .09), py-.01, z-d)], w, R.choice(TATTER))


def marsh_lamp_hanging(R):
    """Palo torto con la lanterna coperta di canne (tav. 92), 2,9 m."""
    mb = MB()
    with tint(mb, BOAT2): limb(mb, R, [(0, 0, -.5), (.07, 0, .8), (-.03, 0, 1.8), (.04, 0, 2.75), (-.20, 0, 2.95), (-.68, 0, 2.80)], lambda t: lerp(.085, .045, t), '#6A573E', 8, .2, .14, .9, 3)
    wrap(mb, .04, 0, 2.62, .09, 4); wrap(mb, -.01, 0, 1.55, .09, 3)
    cord(mb, [Vector((-.66, 0, 2.80)), Vector((-.66, 0, 2.52))], .020)
    with tint(mb, '#5F7240'): lathe(mb, [(.30, 0, .7), (.20, .12, 1.0), (.09, .22, 1.1), (.015, .29, .9)], CLEAN, c=(-.66, 0, 2.23), n=L3(14, 9, 6))
    with tint(mb, '#FFB04A'): lathe(mb, [(.15, 0, .9), (.17, .20, 1.1), (.15, .40, 1.0)], FIRE, c=(-.66, 0, 1.83), n=6)
    with tint(mb, '#5A4630'):
        for i in range(6):
            a = 6.2832*i/6; log(mb, R, (-.66+.165*math.cos(a), .165*math.sin(a), 1.80), (-.66+.165*math.cos(a), .165*math.sin(a), 2.26), .019, wob=.02)
        lathe(mb, [(.005, 0, .6), (.19, 0, .8), (.19, .045, 1.0), (.005, .045, .8)], CLEAN, c=(-.66, 0, 1.77), n=6)
    ring_cord(mb, -.66, 0, 2.03, .178, .012)
    cord(mb, sag((-.66, 0, 1.77), (-.52, 0, 1.40), .10), .016); tatters(mb, R, -.52, 0, 1.40, 3, .3)
    tatters(mb, R, .03, 0, 1.55, 3, .5)
    for k in range(5): a = 6.28*k/5; rock(mb, R, .28*math.cos(a), .28*math.sin(a), -.14, .28, .26, .24, 0)
    ring_reeds(mb, R, .45, .45, 7, .8)
    return mb, [((-.10, -.10, -.4), (.12, .10, 2.9))]


def marsh_lamp_crook(R):
    """Pentola a olio appesa a un treppiede basso (tav. 92)."""
    mb = MB()
    for a in (.5, 2.6, 4.7):
        with tint(mb, BOAT2): log(mb, R, (.46*math.cos(a), .46*math.sin(a), -.2), (.14*math.cos(a), .14*math.sin(a), .66), .055, .045, wob=.12)
    with tint(mb, '#4A3A2A'): lathe(mb, [(.005, 0, .5), (.17, .02, .7), (.28, .15, .9), (.27, .27, 1.0), (.21, .33, 1.05), (.25, .37, 1.1), (.20, .38, .6), (.005, .33, .4)], CLEAN, c=(0, 0, .42), n=L3(16, 10, 6))
    for a in (0, 2.1, 4.2): cord(mb, [Vector((.24*math.cos(a), .24*math.sin(a), .78)), Vector((0, 0, 1.28))], .018)
    with tint(mb, BOAT2): limb(mb, R, [(.62, 0, -.4), (.55, 0, .9), (.34, 0, 1.45), (-.05, 0, 1.36)], lambda t: lerp(.07, .035, t), '#6A573E', 7, .2, .14, .8, 5)
    wrap(mb, .56, 0, .86, .075, 3)
    flame(mb, R, 0, 0, .77, .17, .040)
    ring_reeds(mb, R, .6, .55, 7, .6)
    return mb, [((-.3, -.3, -.3), (.3, .3, .8))]


def marsh_candle_raft(R):
    """Zattera di canne legate con la candela in un vasetto (tav. 92): galleggia."""
    mb = MB()
    for i in range(8):
        y = -.34+i*.097
        with tint(mb, R.choice(('#A08C50', '#8E7C44', '#AC9858'))): log(mb, R, (-.55+R.uniform(-.04, .04), y, .03), (.55+R.uniform(-.04, .04), y, .03), .048, .044, wob=.05)
    for x in (-.36, .36): cord(mb, [Vector((x, -.40, .03)), Vector((x, -.34, .085)), Vector((x, .34, .085)), Vector((x, .40, .03))], .018)
    with tint(mb, '#5A4630'): lathe(mb, [(.10, 0, .7), (.12, .07, 1.0), (.09, .10, .9), (.005, .09, .5)], CLEAN, c=(0, 0, .07), n=L3(10, 7, 5))
    candle(mb, R, 0, 0, .15, .15)
    for _ in range(L3(14, 8, 3)):
        a = R.uniform(0, 6.28); lam(mb, Vector((.14*math.cos(a), .12*math.sin(a), .09)), Vector((math.cos(a), math.sin(a), .25)), R.uniform(.14, .26), .022, hx('#6F8A44'))
    tufts(mb, R, [(-.45, .2)], .6)
    return mb, []


def marsh_fire_bowl(R):
    """Braciere di vimini e argilla su tre piedi, con le braci accese (tav. 92)."""
    mb = MB()
    with tint(mb, '#5C4A30'): lathe(mb, [(.30, 0, .6), (.44, .16, .9), (.47, .40, 1.0), (.52, .48, 1.1), (.44, .50, .7), (.005, .40, .4)], CLEAN, c=(0, 0, .14), n=L3(18, 11, 7))
    for z, r in ((.27, .45), (.36, .475), (.56, .51), (.62, .525)): ring_cord(mb, 0, 0, z, r, .030, WICKER[0])
    for i in range(L3(18, 10, 0)):
        a = 6.2832*i/18; cord(mb, [Vector((.45*math.cos(a), .45*math.sin(a), .22)), Vector((.49*math.cos(a+.12), .49*math.sin(a+.12), .58))], .020, WICKER[1])
    for a in (.3, 2.4, 4.5):
        with tint(mb, BOAT2): log(mb, R, (.46*math.cos(a), .46*math.sin(a), -.2), (.30*math.cos(a), .30*math.sin(a), .34), .07, .075, wob=.1)
    embers(mb, R, 0, 0, .54, .66, .66, 22, .42)
    ring_reeds(mb, R, .75, .75, 8, .6)
    return mb, [((-.45, -.45, -.3), (.45, .45, .66))]


def marsh_post_notched(R):
    """Palo delle piene: tacche scavate, pioli e corda annodata (tav. 93)."""
    mb = MB()
    with tint(mb, BOAT2):
        plank(mb, R, (0, 0, .85), (.21, .19, 2.9), tilt3(0, .02, 0), long=2)
        log(mb, R, (-.04, 0, 1.92), (.36, 0, 1.98), .038, wob=.06)
        log(mb, R, (-.30, 0, 2.20), (.08, 0, 2.16), .038, wob=.06)
    with tint(mb, '#2C2118'):
        for i in range(11): plank(mb, R, (.02, -.098, .35+i*.135), (.12, .02, .045))
    wrap(mb, 0, 0, 1.92, .16, 3); wrap(mb, 0, 0, 2.20, .15, 3)
    cord(mb, sag((.30, 0, 1.96), (.34, 0, .55), .02), .022)
    for z in (1.6, 1.25, .9): ring_cord(mb, .325, 0, z, .030, .022)
    moss(mb, R, (0, 0, 2.31), .10, R.choice(SMUSCHIO), .5, .1)
    ring_reeds(mb, R, .38, .38, 8, .8)
    return mb, [((-.12, -.11, -.4), (.12, .11, 2.3))]


def marsh_heron_totem(R):
    """Palo scolpito con l'airone verde in cima, segno delle Vales dell'acqua (tav. 93), 3,3 m."""
    mb = MB(); BODY, PALE, DARK, BEAK = '#6E8454', '#A9B48A', '#46603C', '#C79A3E'
    with tint(mb, BOAT2):
        log(mb, R, (0, 0, -.5), (0, 0, 1.95), .17, .13, wob=.08)
        log(mb, R, (.02, 0, 1.45), (.40, 0, 1.49), .035, wob=.05)
    for z in (.62, .72, 1.62): wrap(mb, 0, 0, z, .17, 3)
    with tint(mb, '#2C2118'):
        for z in (.95, 1.2): plank(mb, R, (0, -.15, z), (.06, .03, .12), tilt3(0, .785, 0))
    with tint(mb, BODY):
        limb(mb, R, [(-.34, 0, 1.55), (-.14, 0, 1.98), (.02, 0, 2.30), (.10, 0, 2.52)], lambda t: .045+.19*math.sin(math.pi*min(1, t*.85+.08))**1.2, BODY, 12, .12, .06, .2, 2)
    for s_ in (-1, 1):
        for i in range(L3(9, 6, 3)):
            t = i/8; p = Vector((lerp(.02, -.24, t), s_*(.20-.05*t), lerp(2.36, 1.86, t)))
            lam(mb, p, Vector((-.35-.3*t, s_*.10, -1)), lerp(.34, .62, t), lerp(.075, .05, t), hx(R.choice((BODY, DARK, PALE))), 1.05, up=Vector((0, s_, 0)).cross(Vector((0, 0, 1))))
    with tint(mb, PALE):
        limb(mb, R, [(.08, 0, 2.46), (.02, 0, 2.70), (-.01, 0, 2.90), (.10, 0, 3.08), (.20, 0, 3.12)], lambda t: lerp(.095, .058, t), PALE, 9, .08, .04, .1, 4)
    with tint(mb, PALE): boulder(mb, R, (.24, 0, 3.035), (.24, .16, .17), rough=.03)
    with tint(mb, BEAK): log(mb, R, (.32, 0, 3.12), (.80, 0, 3.00), .046, .006, wob=.01)
    with tint(mb, '#1E1A14'):
        for s_ in (-1, 1): boulder(mb, R, (.28, s_*.068, 3.11), (.045, .025, .045), rough=.0)
    with tint(mb, DARK):
        for k in range(3): limb(mb, R, [(.16, 0, 3.17), (-.02-k*.04, 0, 3.22-k*.015), (-.20-k*.07, 0, 3.14-k*.06)], lambda t: lerp(.022, .004, t), DARK, 5, .1, .02, 0, k)
    ring_reeds(mb, R, .48, .48, 11, 1.15)
    return mb, [((-.18, -.18, -.4), (.18, .18, 2.4))]


def marsh_shell_chime(R):
    """Ramo a braccio con la campana chiara, le conchiglie e le nappe di canne (tav. 93)."""
    mb = MB()
    with tint(mb, BOAT2):
        limb(mb, R, [(.55, 0, -.4), (.52, 0, .7), (.56, 0, 1.55), (.52, 0, 2.0)], lambda t: lerp(.08, .055, t), '#6A573E', 8, .2, .14, .8, 7)
        limb(mb, R, [(.60, 0, 1.78), (.20, 0, 1.92), (-.25, 0, 2.12), (-.55, 0, 2.22)], lambda t: lerp(.065, .03, t), '#6A573E', 7, .2, .16, .9, 9)
    wrap(mb, .54, 0, 1.78, .09, 4)
    moss(mb, R, (.52, 0, 2.02), .08, R.choice(SMUSCHIO), .5, .1); moss(mb, R, (-.20, 0, 2.14), .07, R.choice(SMUSCHIO), .4, .1)
    cord(mb, [Vector((-.34, 0, 2.15)), Vector((-.34, 0, 1.78))], .014)
    with tint(mb, '#D8CFA8'): lathe(mb, [(.155, 0, .8), (.13, .04, 1.0), (.095, .20, 1.1), (.05, .27, 1.0), (.005, .29, .8)], PLASTER, c=(-.34, 0, 1.50), n=L3(12, 8, 5))
    tatters(mb, R, -.34, 0, 1.50, 3, .26, .035)
    for x, n_ in ((-.52, 4), (-.16, 3), (-.45, 2)):
        cord(mb, [Vector((x, 0, 2.18)), Vector((x, 0, 1.95-n_*.14))], .009)
        for k in range(n_):
            p = Vector((x+R.uniform(-.02, .02), R.uniform(-.02, .02), 1.92-k*.14))
            for i in range(L3(5, 4, 3)):
                a = math.radians(-64+32*i); lam(mb, p, Vector((math.sin(a)*.8, R.uniform(-.15, .15), -math.cos(a))), .12, .022, hx('#E4DCC4'), R.uniform(.9, 1.1), up=Vector((0, -1, 0)).cross(Vector((0, 0, 1))))
    ring_reeds(mb, R, .75, .35, 6, .7)
    return mb, [((.45, -.09, -.4), (.63, .09, 1.95))]


def marsh_marker_stakes(R):
    """Coppia di paline a fasce che segnano il guado, legate tra loro (tav. 93)."""
    mb = MB()
    for x, h, lean in ((-.28, 1.75, -.05), (.28, 1.50, .07)):
        a, b = Vector((x, 0, -.5)), Vector((x+lean*2, 0, h)); d = (b-a).normalized()
        with tint(mb, BOAT2): log(mb, R, a, b, .075, .062, wob=.03)
        with tint(mb, '#8A6A4C'): log(mb, R, b-d*.01, b+d*.16, .060, .006, wob=.01)
        for k in range(4):
            p = b-d*(.14+k*.27)
            with tint(mb, ('#D8CFA8', '#66803F')[k % 2]): log(mb, R, p-d*.065, p+d*.065, .078, .078, wob=.0, ends=(0, 0))
        wrap(mb, x+lean, 0, h*.52, .09, 3)
    cord(mb, sag((-.33, 0, .92), (.37, 0, .80), .09), .022)
    tatters(mb, R, .02, 0, .80, 3, .34, .035)
    ring_reeds(mb, R, .5, .3, 9, .75)
    return mb, [((-.45, -.09, -.4), (.55, .09, 1.6))]


def marsh_tether_stump(R):
    """Bricola corta e inclinata col traverso e la cima avvolta (tav. 93)."""
    mb = MB()
    with tint(mb, BOAT2):
        log(mb, R, (0, 0, -.5), (.24, 0, .90), .17, .14, wob=.14)
        log(mb, R, (-.16, -.02, .60), (.50, .02, .74), .075, .07, wob=.12)
    for z in (.58, .68): wrap(mb, .17, 0, z, .17, 4)
    cord(mb, [Vector(p) for p in ((.30, -.12, .66), (.46, -.14, .30), (.62, -.22, .05), (.95, -.18, .03), (1.05, .05, .03))], .030)
    for k in range(3): ring_cord(mb, .98, .02, .03+k*.04, .17-k*.03, .028)
    moss(mb, R, (.24, 0, .92), .10, R.choice(SMUSCHIO), .5, .1)
    ring_reeds(mb, R, .6, .5, 8, .75)
    return mb, [((-.15, -.17, -.4), (.40, .17, .9))]


def wicker_bowl(mb, R, r, h, z=0, n_rib=20):
    with tint(mb, '#4E4126'): lathe(mb, [(r*.55, 0, .6), (r*.90, h*.45, .9), (r, h, 1.1), (r*.90, h*1.02, .7), (.005, h*.55, .45)], CLEAN, c=(0, 0, z), n=L3(20, 12, 7))
    for k, q in ((.10, .66), (.42, .89), (.72, .96), (1.0, 1.03), (1.07, .97)): ring_cord(mb, 0, 0, z+h*k, r*q, r*.050, WICKER[int(k*7) % 3])
    for i in range(L3(n_rib, n_rib//2, 0)):
        a = 6.2832*i/n_rib; cord(mb, [Vector((r*q*math.cos(a), r*q*math.sin(a), z+h*k)) for k, q in ((0, .60), (.5, .97), (1.08, 1.02))], r*.028, ROPE)


def marsh_offering_basket(R):
    """Grande cesta delle offerte sull'acqua: candela, foglie, sassi e un panno (tav. 94)."""
    mb = MB(); r = .72
    wicker_bowl(mb, R, r, .38, -.06, 24)
    candle(mb, R, -.30, -.10, .17, .22, .06)
    for _ in range(L3(34, 16, 6)):
        a, q = R.uniform(0, 6.28), R.uniform(0, .5); lam(mb, Vector((q*math.cos(a), q*math.sin(a), .20+R.uniform(0, .05))), Vector((math.cos(a), math.sin(a), R.uniform(-.1, .35))), R.uniform(.18, .30), .034, hx(R.choice(('#6F8A44', '#86964E', '#A9A25C'))))
    for x, y in ((.05, -.28), (.18, -.16), (-.08, .12)):
        with tint(mb, '#B7B0A0'): boulder(mb, R, (x, y, .17), (.15, .12, .09), rough=.08)
    ribbon(mb, R, [(.25, .25, .24), (.52, .40, .37), (.66, .50, .22), (.70, .54, -.02)], .15, '#C9BF9C')
    ribbon(mb, R, [(.20, .36, .24), (.40, .56, .36), (.48, .68, .10)], .08, '#8E9A62')
    for _ in range(L3(8, 5, 2)):
        a = R.uniform(1.8, 3.0); cane(mb, R, (.45*math.cos(a), .45*math.sin(a), .18), R.uniform(.45, .75), .035, R.uniform(.2, .5), a, '#B9A660', '#8A6A3A')
    ring_reeds(mb, R, .95, .95, 5, .55)
    return mb, [((-r, -r, -.3), (r, r, .36))]


def marsh_offering_boats(R):
    """Tre lumini in barchette di foglie e ciotoline che vanno sull'acqua (tav. 94)."""
    mb = MB()
    for x, y, s, rz in ((0, 0, 1.0, 20), (.75, .30, .8, -40), (-.55, .55, .72, 110)):
        with put(mb, x, y, 0, rz, 0, 0, s):
            wicker_bowl(mb, R, .24, .12, -.01, 14)
            candle(mb, R, 0, 0, .06, .11, .035)
            for _ in range(L3(9, 5, 3)):
                a = R.uniform(0, 6.28); lam(mb, Vector((.10*math.cos(a), .10*math.sin(a), .09)), Vector((math.cos(a), math.sin(a), .2)), R.uniform(.14, .24), .030, hx('#86964E'))
            tatters(mb, R, .25, 0, .11, 2, .14, .030)
    tufts(mb, R, [(-.2, -.45), (.95, .55)], .7)
    return mb, []


def marsh_offering_box(R):
    """Cassetta di legno scuro col coperchio scostato, ossi e panni, legata di corda (tav. 94)."""
    mb = MB()
    with tint(mb, '#6A4E36'):
        for y in (-.23, .23): plank(mb, R, (0, y, .17), (.78, .05, .30))
        for x in (-.37, .37): plank(mb, R, (x, 0, .17), (.05, .44, .30))
        plank(mb, R, (0, 0, .035), (.76, .46, .05))
        plank(mb, R, (.04, .20, .41), (.82, .30, .06), tilt3(.55, .04, .03))
    with tint(mb, '#D8CFAE'):
        for k in range(3):
            y = -.14+k*.09; a, b = Vector((-.24+R.uniform(-.04, .04), y, .27+k*.01)), Vector((.14, y+R.uniform(-.06, .06), .29)); log(mb, R, a, b, .022, wob=.05)
            for p in (a, b): boulder(mb, R, (p.x, p.y, p.z-.03), (.075, .06, .06), rough=.05)
        lathe(mb, [(.005, 0, .7), (.09, .03, 1.0), (.07, .11, .9), (.005, .13, .8)], PLASTER, c=(.22, -.02, .22), n=L3(10, 6, 4))
    for x in (-.24, .24): cord(mb, [Vector((x, -.262, .02)), Vector((x, -.262, .33)), Vector((x, .262, .33)), Vector((x, .262, .02))], .018)
    tatters(mb, R, .36, -.22, .30, 4, .27, .05)
    ring_cord(mb, -.62, -.10, .025, .14, .025)
    tufts(mb, R, [(-.55, .25), (.55, -.2), (.45, .3)], .9)
    return mb, [((-.40, -.26, -.2), (.40, .26, .34))]


def marsh_stone_cairn(R):
    """Ometto di sassi piatti fasciato di canne e nastri (tav. 94)."""
    mb = MB(); z = -.10
    for k, (r, n_) in enumerate(((.46, 4), (.34, 3), (.24, 2), (.15, 1))):
        for i in range(n_):
            a = 6.28*i/n_+k*.9; q = 0 if n_ == 1 else r*.55
            with tint(mb, R.choice(('#8C8E86', '#777B74', '#A09E92'))): boulder(mb, R, (q*math.cos(a), q*math.sin(a), z), (r*1.35 if n_ == 1 else r*1.15, r, .16+.02*(3-k)), rough=.10)
        z += .15+.015*(3-k)
    for zz, r in ((.20, .50), (.38, .34)): ring_cord(mb, 0, 0, zz, r, .016, sq=.82)
    tatters(mb, R, .42, -.20, .24, 4, .24, .04); tatters(mb, R, -.28, -.24, .40, 2, .22, .04)
    for _ in range(L3(6, 4, 2)): cane(mb, R, (R.uniform(-.14, .14), .10, z-.06), R.uniform(.25, .42), .022, R.uniform(.25, .6), R.uniform(0, 6.28), '#B9A660', '#8A6A3A')
    ring_reeds(mb, R, .65, .55, 6, .55)
    return mb, [((-.45, -.4, -.3), (.45, .4, .55))]


def marsh_wish_willow(R):
    """Salice giovane piangente coi nastri dei desideri (tav. 94)."""
    mb = MB(); WOOD = '#6A563E'
    Q = limb(mb, R, [(0, 0, -.5), (.08, 0, .55), (-.10, .04, 1.15), (.04, 0, 1.75), (.02, 0, 2.2)], lambda t: lerp(.16, .05, t), WOOD, 9, .18, .2, 1.3, 5)
    for i in range(5):
        a = 6.28*i/5; d = Vector((math.cos(a), math.sin(a), 0)); limb(mb, R, [d*.05+Vector((0, 0, .25)), d*.26+Vector((0, 0, .03)), d*.48+Vector((0, 0, -.18))], lambda t: lerp(.08, .02, t), WOOD, 6, .18, .2, .6, i)
    greens = [hx(c) for c in ('#8E9C54', '#A3AC62', '#77884A')]
    for k in range(9):
        a = k*2.4+R.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), 0)); p0 = Q[round((.55+.45*k/9)*(len(Q)-1))]; l = R.uniform(.6, 1.05)
        P_ = [p0, p0+d*l*.4+Vector((0, 0, .34)), p0+d*l*.8+Vector((0, 0, .28)), p0+d*l+Vector((0, 0, -.05))]
        B_ = limb(mb, R, P_, lambda t: lerp(.045, .010, t), WOOD, 5, .2, .14, .5, k)
        for j in range(L3(7, 4, 2)):
            p = B_[round((.35+.65*j/7)*(len(B_)-1))]; drop = R.uniform(.45, 1.1); g = R.choice(greens)
            cord(mb, [p, p+Vector((d.x*.05, d.y*.05, -drop*.5)), p+Vector((d.x*.07, d.y*.07, -drop))], .006, '#7C7A46')
            for i in range(L3(13, 6, 3)):
                t = i/13; lam(mb, p+Vector((d.x*.06*t, d.y*.06*t, -drop*t)), Vector((R.gauss(0, .6), R.gauss(0, .6), -1)), R.uniform(.10, .17)*L3(1, 1.5, 2.4), .017*L3(1, 1.6, 3), g, R.uniform(.9, 1.15))
        if k % 2 == 0: p = B_[round(.7*(len(B_)-1))]; tatters(mb, R, p.x, p.y, p.z, 2, .5, .045)
    moss(mb, R, (.10, -.08, .08), .14, R.choice(SMUSCHIO))
    ring_reeds(mb, R, .65, .65, 7, .6)
    return mb, [((-.16, -.16, -.4), (.16, .16, 1.9))]


SIGNS = {f.__name__: f for f in (marsh_lamp_hanging, marsh_lamp_crook, marsh_candle_raft, marsh_fire_bowl, marsh_post_notched,
                                 marsh_heron_totem, marsh_shell_chime, marsh_marker_stakes, marsh_tether_stump,
                                 marsh_offering_basket, marsh_offering_boats, marsh_offering_box, marsh_stone_cairn, marsh_wish_willow)}
