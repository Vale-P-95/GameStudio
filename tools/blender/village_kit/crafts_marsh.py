"""Oggetti del villaggio di Stillmere dalle tavole 88-91 e 95: banco, cucina, attrezzi, arredi, panni. Quota 0 = suolo."""

WOODM = '#8A6A46'
DARKW = '#5F4630'
GREENC, OCHRE, CREAMC, BLUEC = '#6F8148', '#C08A36', '#D8CCA6', '#6E8A86'


def mk_timber(mb, R, a, b, r=.05, col=WOODM):
    with tint(mb, col): log(mb, R, a, b, r*1.05, r*.95, wob=.08)


def board(mb, R, c, size, col=WOODM, rz=0, rx=0, ry=0):
    with tint(mb, col): plank(mb, R, c, size, tilt3(rx, ry, rz))


def mk_drape(mb, R, pts, w, col):
    ribbon(mb, R, pts, w, col)


def mk_jar(mb, R, x, y, z, s=1., body='#B98A5A', lid='#8E9A62'):
    with tint(mb, body): lathe(mb, [(.004, 0, .5), (.09*s, .01*s, .8), (.13*s, .10*s, 1.0), (.12*s, .20*s, 1.1), (.075*s, .25*s, .9), (.085*s, .28*s, 1.0), (.004, .28*s, .6)], PLASTER, c=(x, y, z), n=L3(12, 8, 5))
    with tint(mb, lid): lathe(mb, [(.095*s, 0, .8), (.09*s, .045*s, 1.0), (.004, .06*s, 1.1)], PLASTER, c=(x, y, z+.275*s), n=L3(12, 8, 5))
    ring_cord(mb, x, y, z+.275*s, .09*s, .010)


def coil(mb, x, y, z, r=.16, k=3):
    for i in range(k): ring_cord(mb, x, y, z+i*.04, r-i*.025, .026)


def mk_fish(mb, R, x, y, z, L=.36, rz=0, col='#9AA3A0'):
    with put(mb, x, y, z, rz), tint(mb, col):
        lathe_x = [(-.50, .005), (-.32, .045), (0, .062), (.28, .035), (.40, .008)]
        for (t0, r0), (t1, r1) in zip(lathe_x, lathe_x[1:]): log(mb, R, (t0*L, 0, 0), (t1*L, 0, 0), r0*L/.36, r1*L/.36, wob=.01, seg=1, ends=(0, 0))
        lam(mb, Vector((.38*L, 0, 0)), Vector((1, .5, 0)), .09, .03, hx('#7E8784'))
        lam(mb, Vector((.38*L, 0, 0)), Vector((1, -.5, 0)), .09, .03, hx('#7E8784'))


def marsh_eel_rack(R):
    """Rastrelliera con le anguille affumicate (tav. 88)."""
    mb = MB()
    for x in (-.85, .85):
        mk_timber(mb, R, (x, -.30, -.3), (x, 0, 1.55)); mk_timber(mb, R, (x, .30, -.3), (x, 0, 1.55))
        wrap(mb, x, 0, 1.45, .09, 3)
    mk_timber(mb, R, (-1.0, 0, 1.47), (1.0, 0, 1.47), .045); mk_timber(mb, R, (-.9, -.20, .25), (.9, -.20, .25), .035)
    for i in range(8):
        x = -.68+i*.195; P_ = [(x+.035*math.sin(t*7+i), .02*math.cos(t*5+i), 1.44-t*R.uniform(.78, .92)) for t in (0, .25, .5, .75, 1)]
        cord(mb, [Vector((x, 0, 1.50)), Vector(P_[0])], .010)
        limb(mb, R, P_, lambda t: .038*math.sin(math.pi*min(.93, t*.8+.12))+.008, R.choice(('#5A3420', '#6E4024', '#4A2A1A')), 6, .1, .08, .2, i)
    coil(mb, -.45, .05, .02, .22, 3)
    tufts(mb, R, [(-.95, .25), (.95, -.2)], .7)
    return mb, [((-.95, -.32, -.2), (.95, .32, 1.5))]


def marsh_fish_stall(R):
    """Banco del pesce con la tettoia di stuoia verde e le ceste (tav. 88)."""
    mb = MB()
    for x in (-.95, .95):
        for y, h in ((-.50, 1.95), (.50, 2.30)):
            mk_timber(mb, R, (x, y, -.2), (x, y, h), .062, DARKW); wrap(mb, x, y, h-.12, .075, 3)
        mk_timber(mb, R, (x, -.50, .35), (x, .50, .35), .035)
    for i in range(9): board(mb, R, (-1.0+i*.25, 0, .86), (.235, 1.12, .07), WOODM, rz=R.uniform(-.02, .02))
    board(mb, R, (0, -.52, .78), (2.1, .05, .12), DARKW)
    ang = math.atan2(.35, 1.0)
    for i in range(13): board(mb, R, (-1.08+i*.18, 0, 2.17), (.165, 1.45, .045), R.choice(('#7C8A46', '#8E9650', '#6D7C3E', '#A39A55')), rx=ang)
    for y, z in ((-.68, 1.93), (.0, 2.17), (.68, 2.42)): mk_timber(mb, R, (-1.18, y, z+.03), (1.18, y, z+.03), .030)
    mk_drape(mb, R, [(.55, .52, 2.24), (.57, .50, 1.75), (.60, .53, 1.20)], .62, GREENC)
    mk_drape(mb, R, [(-.55, -.30, .91), (-.55, -.58, .88), (-.57, -.61, .45)], .42, GREENC)
    for x, y in ((-.55, -.05), (.05, -.18), (.55, .12)):
        with put(mb, x, y, .89, R.uniform(0, 90)):
            with tint(mb, '#A8864A'): lathe(mb, [(.004, .01, .6), (.17, .02, .8), (.24, .10, 1.0), (.21, .10, .7), (.004, .06, .4)], CLEAN, n=L3(14, 9, 6))
            ring_cord(mb, 0, 0, .10, .235, .018)
        for k in range(L3(6, 4, 2)): mk_fish(mb, R, x+R.uniform(-.05, .05), y-.11+k*.045, 1.01+R.uniform(-.01, .02), .34, R.uniform(-30, 30))
    mk_jar(mb, R, .80, -.25, .89, .9)
    with put(mb, -.62, .1, -.02):
        with tint(mb, '#8C7040'): lathe(mb, [(.004, 0, .5), (.20, .02, .7), (.27, .28, 1.0), (.23, .34, 1.1), (.004, .30, .4)], CLEAN, n=L3(14, 9, 6))
        for z, r in ((.10, .235), (.20, .265), (.33, .245)): ring_cord(mb, 0, 0, z, r, .016, WICKER[0])
    tufts(mb, R, [(-1.1, .55), (1.1, -.55)], .7)
    return mb, [((-1.02, -.58, -.2), (1.02, .58, .90)), ((-1.02, -.56, .9), (-.89, -.44, 1.95)), ((.89, -.56, .9), (1.02, -.44, 1.95))]


def marsh_cook_pot(R):
    """Pentolone di zuppa sul fuoco tra i sassi (tav. 88)."""
    mb = MB()
    for i in range(11):
        a = 6.2832*i/11; rock(mb, R, .52*math.cos(a), .52*math.sin(a), -.10, .28, .26, .26, 0)
    embers(mb, R, 0, 0, .02, .66, .66, 16, .30)
    for a in (.4, 2.5, 4.6):
        mk_timber(mb, R, (.50*math.cos(a), .50*math.sin(a), -.1), (.30*math.cos(a), .30*math.sin(a), .80), .04, DARKW)
        wrap(mb, .31*math.cos(a), .31*math.sin(a), .72, .05, 3)
    with tint(mb, '#2E2A28'): lathe(mb, [(.004, 0, .5), (.20, .03, .7), (.34, .18, .9), (.33, .32, 1.1), (.27, .40, 1.0), (.31, .44, 1.2), (.27, .45, .6), (.004, .40, .4)], IRON, c=(0, 0, .40), n=L3(18, 11, 7))
    with tint(mb, '#B98C4E'): lathe(mb, [(.27, 0, .9), (.14, .012, 1.05), (.004, .02, 1.15)], PLASTER, c=(0, 0, .825), n=L3(18, 11, 7))
    mk_timber(mb, R, (.10, .02, .80), (.52, .10, 1.12), .022)
    for k in range(3): mk_timber(mb, R, (-.95, -.25+k*.14, .06+(k == 1)*.10), (-.55, -.10+k*.14, .06+(k == 1)*.10), .055, DARKW)
    tufts(mb, R, [(.8, .5), (-.6, .65)], .7)
    return mb, [((-.62, -.62, -.2), (.62, .62, .85))]


def marsh_pantry(R):
    """Barattoli di conserve su una stuoia, con le gallette impilate (tav. 88)."""
    mb = MB()
    for i in range(10): mk_timber(mb, R, (-.60, -.40+i*.088, .015), (.60, -.40+i*.088, .015), .020, '#B39A58')
    for x, y, s, body, lid in ((-.36, .08, 1.35, '#8A4A3A', '#8E9A62'), (-.02, .16, 1.65, '#C2A468', '#7C8A46'), (.32, .04, 1.45, '#C58A44', '#D8CCA6'), (.02, -.20, 1.05, '#D2B57A', '#B98A4A')):
        mk_jar(mb, R, x, y, .03, s, body, lid)
    for k in range(5):
        with tint(mb, R.choice(('#D9B36A', '#C99E58'))): lathe(mb, [(.004, 0, .6), (.17, 0, .8), (.185, .030, 1.1), (.17, .05, 1.0), (.004, .055, 1.15)], PLASTER, c=(.66+R.uniform(-.015, .015), -.12+R.uniform(-.015, .015), .02+k*.055), n=L3(16, 10, 6))
    tufts(mb, R, [(-.75, -.2), (.55, .45)], .55)
    return mb, []


def marsh_tool_rack(R):
    """Rastrelliera degli attrezzi: fiocina, falcetti e vanga (tav. 89)."""
    mb = MB()
    for x in (-.80, .80):
        mk_timber(mb, R, (x, 0, -.3), (x, 0, 1.15), .065, DARKW); wrap(mb, x, 0, .98, .08, 3)
    mk_timber(mb, R, (-.95, 0, 1.02), (.95, 0, 1.02), .045)
    mk_timber(mb, R, (-.62, -.30, .02), (-.45, -.08, 1.75), .028)                                     # fiocina
    for dx in (-.11, 0, .11): limb(mb, R, [(-.45, -.08, 1.75), (-.445+dx, -.075, 1.88), (-.435+dx*1.15, -.07, 2.13)], lambda t: lerp(.020, .004, t), '#7C858A', 5, .1, .02, 0, dx)
    wrap(mb, -.452, -.085, 1.70, .042, 4)
    mk_timber(mb, R, (.30, -.42, .28), (.42, -.07, 1.42), .030)                                        # vanga, lama in basso
    with tint(mb, '#5C6264'): plank(mb, R, (.28, -.47, .13), (.24, .035, .34), tilt3(-.30, 0, 0))
    mk_timber(mb, R, (.34, -.07, 1.44), (.51, -.07, 1.41), .022)
    for x0, s in ((-.12, 1.0), (.62, .75)):                                                          # falcetti appesi
        with tint(mb, DARKW): log(mb, R, (x0, -.07, 1.02), (x0, -.07, .76), .032, .036, wob=.04)
        limb(mb, R, [(x0, -.07, .76), (x0+.02*s, -.075, .62), (x0+.16*s, -.08, .50), (x0+.33*s, -.08, .54), (x0+.40*s, -.08, .66)], lambda t: lerp(.030, .004, t), '#8C969A', 5, .1, .02, 0, x0)
    coil(mb, .05, -.20, .02, .20, 3)
    for x, z in ((-.30, .02), (-.20, .02), (-.25, .09)):
        with tint(mb, '#B9954E'): log(mb, R, (x+.40, -.55, z+.03), (x+.72, -.48, z+.03), .045, .045, wob=.02)
    ring_reeds(mb, R, 1.0, .35, 6, .6)
    return mb, [((-.90, -.12, -.2), (.90, .10, 1.1))]


def marsh_work_bench(R):
    """Piano basso col mortaio, i mazzuoli, il rocchetto e il telo piegato (tav. 89)."""
    mb = MB()
    for x in (-.55, .55): board(mb, R, (x, 0, .16), (.14, .56, .34), DARKW)
    for y in (-.18, 0, .18): board(mb, R, (0, y, .37), (1.42, .175, .07), WOODM, rz=R.uniform(-.02, .02))
    with tint(mb, '#3A3836'): lathe(mb, [(.004, 0, .5), (.09, .01, .7), (.15, .09, .9), (.14, .18, 1.1), (.16, .20, 1.0), (.11, .20, .5), (.004, .14, .35)], IRON, c=(-.45, .02, .405), n=L3(14, 9, 6))
    mk_timber(mb, R, (-.47, .03, .55), (-.33, -.06, .73), .030)
    for x, y, rz in ((-.05, .10, 25), (.02, -.14, -40)):
        with put(mb, x, y, .405, rz):
            mk_timber(mb, R, (-.18, 0, .04), (.06, 0, .04), .022); board(mb, R, (.12, 0, .065), (.11, .19, .12), DARKW)
    with tint(mb, '#D2B57A'): lathe(mb, [(.075, 0, .9), (.078, .02, 1), (.045, .025, .8), (.045, .12, .9), (.078, .125, 1), (.004, .145, .8)], PLASTER, c=(.32, .06, .405), n=L3(12, 8, 5))
    for k in range(3): board(mb, R, (.55-k*.008, -.05, .425+k*.035), (.34-k*.02, .30-k*.02, .032), R.choice((GREENC, '#7C8A58')), rz=R.uniform(-.08, .08))
    coil(mb, .30, -.62, .02, .19, 3)
    tufts(mb, R, [(-.85, .2), (.85, .3)], .6)
    return mb, [((-.72, -.29, -.2), (.72, .29, .42))]


def marsh_barrel_table(R):
    """Tavolo su due botti con il telo giallo e la sedia impagliata (tav. 90)."""
    mb = MB()
    for x in (-.62, .62):
        with put(mb, x, 0, 0):
            barrel(mb, R, .27, .70)
    for y in (-.28, -.095, .095, .28): board(mb, R, (0, y, .77), (1.75, .18, .075), WOODM, rz=R.uniform(-.015, .015))
    mk_drape(mb, R, [(.40, .34, .815), (.40, -.38, .818), (.41, -.41, .60)], .30, OCHRE)
    mk_jar(mb, R, -.45, .05, .808, .75); mk_jar(mb, R, -.15, -.12, .808, .55, '#8A5A3A', '#B98A4A')
    with tint(mb, '#A97C48'): lathe(mb, [(.004, .0, .6), (.11, .005, .8), (.14, .055, 1.0), (.10, .045, .6), (.004, .02, .4)], PLASTER, c=(.02, .10, .808), n=L3(12, 8, 5))
    with put(mb, .05, -.80, 0, 168):                                                                 # sedia
        for x in (-.20, .20):
            mk_timber(mb, R, (x, -.19, -.1), (x, -.19, .46), .030, DARKW); mk_timber(mb, R, (x, .20, -.1), (x, .22, 1.02), .032, DARKW)
            mk_timber(mb, R, (x, -.19, .18), (x, .20, .18), .018)
        for z in (.68, .86): board(mb, R, (0, .215, z), (.42, .035, .10), WOODM)
        for i in range(8): cord(mb, [Vector((-.21, -.18+i*.052, .47)), Vector((.21, -.18+i*.052, .47))], .028, R.choice(('#C9A85E', '#B89650')))
    tufts(mb, R, [(-1.1, .25), (1.0, .35)], .6)
    return mb, [((-.90, -.38, -.2), (.90, .38, .82)), ((-.20, -1.02, -.2), (.30, -.58, .48))]


def marsh_herb_stand(R):
    """Scaffale delle erbe stese a seccare, con casse e teli (tav. 90)."""
    mb = MB()
    for x in (-.60, .60):
        for y in (-.30, .30): mk_timber(mb, R, (x, y, -.2), (x, y, 1.70), .045, DARKW); wrap(mb, x, y, 1.60, .055, 3)
    for z in (.28, 1.66):
        for i in range(7): board(mb, R, (-.54+i*.18, 0, z), (.168, .72, .05), WOODM)
    for y in (-.30, .30): mk_timber(mb, R, (-.68, y, 1.55), (.68, y, 1.55), .026)
    bunches(mb, R, (-.48, -.30, 1.53), (.48, -.30, 1.53), 6)
    for x in (-.30, -.20, .38):
        cord(mb, [Vector((x, .30, 1.54)), Vector((x, .30, 1.30))], .008); mk_drape(mb, R, [(x, .30, 1.32), (x+.01, .29, 1.08), (x, .30, .92)], .07, CREAMC)
    board(mb, R, (-.24, 0, .45), (.46, .40, .28), DARKW)
    for k in range(3): board(mb, R, (.26, -.02, .33+k*.065), (.42, .40, .058), (GREENC, CREAMC, OCHRE)[k], rz=R.uniform(-.06, .06))
    for k in range(2): board(mb, R, (.05, .0, 1.72+k*.045), (.55, .42, .04), (GREENC, OCHRE)[k], rz=R.uniform(-.1, .1))
    tufts(mb, R, [(-.75, .35), (.75, -.3)], .6)
    return mb, [((-.66, -.36, -.2), (.66, .36, 1.75))]


def marsh_cradle(R):
    """Culla a barchetta appesa a un treppiede (tav. 90)."""
    mb = MB()
    for x in (-.85, .85):
        for y in (-.45, .45): mk_timber(mb, R, (x, y, -.2), (x*.86, 0, 1.75), .045, DARKW)
        wrap(mb, x*.87, 0, 1.68, .08, 4)
    mk_timber(mb, R, (-.92, 0, 1.72), (.92, 0, 1.72), .045)
    for x in (-.45, .45):
        for y in (-.20, .20): cord(mb, [Vector((x*.35, 0, 1.70)), Vector((x, y, .80))], .016)
    boat_shell = [(-.62, .02, .80), (-.45, .22, .62), (0, .28, .54), (.45, .22, .62), (.62, .02, .80)]
    for k in range(7):
        t = -1+k/3.0
        P_ = [(x, t*w, z+abs(t)**1.6*(.80-z)*.9) for x, w, z in boat_shell]
        limb(mb, R, P_, lambda u: .040, ('#8C6A40', '#7A5A36')[k % 2], 6, .2, .06, .1, k)
    for y in (-.26, .26): cord(mb, [Vector((x, y*(w/.28), .80)) for x, w, z in boat_shell], .030, WICKER[0])
    mk_drape(mb, R, [(-.45, 0, .70), (0, 0, .68), (.46, 0, .71)], .40, CREAMC)
    mk_drape(mb, R, [(-.10, .26, .80), (-.08, 0, .75), (-.10, -.27, .80), (-.12, -.33, .55)], .52, GREENC)
    with tint(mb, CREAMC): boulder(mb, R, (.36, 0, .70), (.24, .30, .11), rough=.03)
    tufts(mb, R, [(-1.0, .4), (1.0, -.4)], .6)
    return mb, [((-.9, -.46, -.2), (.9, .46, .9))]


def marsh_chest(R):
    """Cassapanca ferrata col coperchio bombato (tav. 91)."""
    mb = MB()
    board(mb, R, (0, 0, .26), (1.14, .58, .48), DARKW)
    for k, (y, z) in enumerate(((-.24, .54), (-.13, .61), (0, .635), (.13, .61), (.24, .54))):
        board(mb, R, (0, y, z), (1.16, .145, .07), WOODM, rx=(.62, .30, 0, -.30, -.62)[k])
    for x in (-.55, -.20, .20, .55):
        cord(mb, [Vector((x, y, z)) for y, z in ((-.305, .03), (-.305, .50), (-.24, .60), (-.12, .665), (0, .685), (.12, .665), (.24, .60), (.305, .50), (.305, .03))], .022, '#3E3A36')
    with tint(mb, '#4A453E'): plank(mb, R, (0, -.315, .43), (.14, .03, .17))
    cord(mb, sag((-.38, 0, .70), (.38, 0, .70), -.20), .028)
    mk_drape(mb, R, [(.34, -.02, .69), (.36, -.22, .63), (.37, -.33, .46)], .20, GREENC)
    tufts(mb, R, [(-.72, .15), (.72, -.1)], .5)
    return mb, [((-.58, -.31, -.2), (.58, .31, .66))]


def basket_at(mb, R, x, y, s=1., z=0):
    with put(mb, x, y, z, R.uniform(0, 360), 0, 0, s):
        with tint(mb, '#8E7A42'): lathe(mb, [(.004, 0, .5), (.22, .02, .7), (.33, .16, .95), (.31, .34, 1.05), (.20, .46, 1.0), (.23, .50, 1.1), (.18, .49, .5), (.004, .30, .3)], CLEAN, n=L3(18, 11, 7))
        for zz, r in ((.07, .275), (.17, .335), (.28, .325), (.38, .275), (.50, .228)): ring_cord(mb, 0, 0, zz, r, .020, WICKER[int(zz*30) % 3])
        for i in range(L3(16, 8, 0)):
            a = 6.2832*i/16; cord(mb, [Vector((r*math.cos(a), r*math.sin(a), zz)) for r, zz in ((.24, .03), (.34, .17), (.32, .33), (.22, .47))], .012, WICKER[1])
        cord(mb, [Vector((.21*math.cos(a), 0, .49+.32*math.sin(a))) for a in (math.pi*j/L3(14, 8, 5) for j in range(L3(15, 9, 6)))], .028)


def marsh_basket_stack(R):
    """Ceste di giunco, una coricata, con la botticella scura e l'orcio tappato (tav. 91)."""
    mb = MB()
    basket_at(mb, R, -.30, .10, 1.15); basket_at(mb, R, .38, -.14, .82)
    with put(mb, .48, .38, 0): barrel(mb, R, .24, .55)
    mk_jar(mb, R, -.62, -.32, 0, 1.55, '#A97C52', '#C2A468')
    coil(mb, .02, -.48, .02, .17, 3)
    tufts(mb, R, [(-.85, .25), (.85, -.2), (.1, .55)], .6)
    return mb, [((-.68, -.28, -.2), (.76, .66, .55))]


def marsh_backpack(R):
    """Zaino di giunco con la stuoia arrotolata e il bastone, posato a terra (tav. 91)."""
    mb = MB()
    with put(mb, 0, 0, 0, 0, 0, 0, 1.0), tint(mb, '#93843F'): lathe(mb, [(.004, 0, .5), (.20, .02, .7), (.29, .16, .95), (.27, .34, 1.05), (.20, .48, 1.0), (.09, .55, .9), (.004, .56, .7)], CLEAN, n=L3(18, 11, 7))
    for z in (.10, .24, .38): ring_cord(mb, 0, 0, z, .292 if z < .3 else .262, .018, WICKER[int(z*20) % 3])
    board(mb, R, (0, -.28, .17), (.24, .09, .20), '#84763A')
    board(mb, R, (0, -.10, .48), (.46, .24, .06), '#A8984E', rx=.35)
    with tint(mb, '#A89850'): log(mb, R, (-.34, .02, .62), (.34, .02, .62), .11, .11, wob=.02)
    for x in (-.18, .18):
        cord(mb, [Vector((x, .02+.125*math.cos(a), .62+.125*math.sin(a))) for a in (6.2832*j/12 for j in range(13))], .018, '#6A4A34')
        cord(mb, [Vector((x, -.14, .55)), Vector((x, -.21, .35)), Vector((x, -.19, .08))], .022, '#6A4A34')
    mk_timber(mb, R, (.45, -.15, .02), (.20, .12, 1.35), .026, DARKW)
    tufts(mb, R, [(-.45, .1), (.5, .2)], .5)
    return mb, []


def marsh_net_frame(R):
    """Telaio con la rete stesa da rammendare, toppe e sugheri (tav. 95)."""
    mb = MB()
    for x in (-1.05, 1.05): mk_timber(mb, R, (x, 0, -.3), (x*.97, 0, 1.75), .055, DARKW); wrap(mb, x*.975, 0, 1.60, .07, 3)
    mk_timber(mb, R, (-1.15, 0, 1.62), (1.15, 0, 1.62), .035); mk_timber(mb, R, (-1.10, 0, .30), (1.10, 0, .30), .030)
    web(mb, R, lambda u, v: Vector((lerp(-.98, .98, u), -.07*math.sin(u*math.pi)*math.sin(v*math.pi), 1.60-v*(1.22+.08*math.sin(u*9)))), 17, 11, floats=3)
    for u, v, col in ((.22, .25, GREENC), (.34, .48, OCHRE), (.76, .20, '#8E9A62'), (.66, .58, OCHRE)):
        x, z = lerp(-.98, .98, u), 1.60-v*1.22; mk_drape(mb, R, [(x, -.085, z+.12), (x+.01, -.095, z), (x, -.085, z-.12)], .24, col)
    coil(mb, .72, -.34, .02, .18, 3)
    ring_reeds(mb, R, 1.25, .35, 7, .6)
    return mb, [((-1.12, -.08, -.2), (-.96, .08, 1.7)), ((.96, -.08, -.2), (1.12, .08, 1.7))]


def marsh_cloak_stand(R):
    """Mantello verde toppato appeso a una croce di legno (tav. 95)."""
    mb = MB()
    mk_timber(mb, R, (0, 0, -.3), (0, 0, 1.72), .050, DARKW); mk_timber(mb, R, (-.38, 0, 1.45), (.38, 0, 1.45), .035, DARKW)
    for a in (.6, 2.7, 4.8): mk_timber(mb, R, (.30*math.cos(a), .30*math.sin(a), -.1), (0, 0, .28), .030)
    n = 14
    for i in range(n):
        a = 6.2832*i/n; c, s = math.cos(a), math.sin(a); drop = .42+R.uniform(-.06, .12)
        mk_drape(mb, R, [(c*.09, s*.07, 1.55), (c*.33, s*.17, 1.36), (c*.34, s*.23, .95), (c*.38, s*.28, drop)], .17, (GREENC, '#63743F', GREENC, '#7C8A50')[i % 4])
    for x, z, col in ((-.17, .95, OCHRE), (.20, .70, CREAMC), (.05, 1.18, OCHRE)): mk_drape(mb, R, [(x, -.245, z+.09), (x+.01, -.258, z), (x, -.25, z-.09)], .14, col)
    with tint(mb, '#63743F'): boulder(mb, R, (0, .03, 1.50), (.30, .26, .26), rough=.05)
    tufts(mb, R, [(-.45, .2), (.45, -.15)], .6)
    return mb, [((-.34, -.26, -.2), (.34, .26, 1.7))]


def marsh_drying_line(R):
    """Filo dei panni tra due pali forcuti: teli, calze e sacchetti (tav. 95)."""
    mb = MB()
    for x in (-1.45, 1.45):
        mk_timber(mb, R, (x, 0, -.3), (x, 0, 1.78), .055, DARKW); wrap(mb, x, 0, 1.68, .07, 3)
    P_ = sag((-1.45, 0, 1.70), (1.45, 0, 1.70), .14); cord(mb, P_, .016)
    zat = lambda x: 1.70-.14*(1-(x/1.45)**2)
    for x, w, l, col, edge in ((-1.08, .46, .82, GREENC, OCHRE), (-.52, .34, .62, CREAMC, GREENC), (-.12, .28, .70, OCHRE, CREAMC), (.78, .38, .72, BLUEC, OCHRE)):
        mk_drape(mb, R, [(x, .004, zat(x)), (x+.02, -.03, zat(x)-l*.5), (x-.01, -.01, zat(x)-l)], w, col)
        mk_drape(mb, R, [(x+.015, -.035, zat(x)-l*.74), (x+.008, -.032, zat(x)-l*.82), (x-.005, -.022, zat(x)-l*.90)], w*.98, edge)
    for x in (.26, .38):
        cord(mb, [Vector((x, 0, zat(x))), Vector((x, 0, zat(x)-.10))], .008); mk_drape(mb, R, [(x, 0, zat(x)-.10), (x, -.01, zat(x)-.34), (x+.08, -.02, zat(x)-.40)], .08, '#B98A4A')
    with tint(mb, GREENC): boulder(mb, R, (1.14, 0, zat(1.14)-.36), (.18, .14, .22), rough=.04)
    cord(mb, [Vector((1.14, 0, zat(1.14))), Vector((1.14, 0, zat(1.14)-.16))], .010)
    ring_reeds(mb, R, 1.6, .3, 6, .55)
    return mb, [((-1.52, -.08, -.2), (-1.38, .08, 1.75)), ((1.38, -.08, -.2), (1.52, .08, 1.75))]


def marsh_rugs(R):
    """Tre stuoie colorate con le bande a zigzag, stese a terra (tav. 95)."""
    mb = MB()
    for k, (x, y, rz, base, band) in enumerate(((-.55, 0, 12, GREENC, OCHRE), (.12, -.06, -6, OCHRE, GREENC), (.74, .06, -24, BLUEC, CREAMC))):
        with put(mb, x, y, .012+k*.014, rz):
            board(mb, R, (0, 0, 0), (.78, 1.18, .022), base)
            for yy in (-.36, 0, .36):
                for i in range(6): board(mb, R, (-.32+i*.128, yy+(.055 if i % 2 else -.055), .016), (.17, .055, .008), band, rz=(.72 if i % 2 else -.72))
            for yy in (-.55, .55): board(mb, R, (0, yy, .014), (.78, .06, .01), CREAMC)
            for i in range(L3(16, 8, 0)):
                for s_ in (-1, 1): cord(mb, [Vector((-.36+i*.048, s_*.59, .01)), Vector((-.36+i*.048+R.uniform(-.02, .02), s_*.69, .004))], .006, CREAMC)
    tufts(mb, R, [(-1.1, .5), (1.25, -.45)], .45)
    return mb, []


CRAFTS_MARSH = {f.__name__: f for f in (marsh_eel_rack, marsh_fish_stall, marsh_cook_pot, marsh_pantry, marsh_tool_rack, marsh_work_bench,
                                        marsh_barrel_table, marsh_herb_stand, marsh_cradle, marsh_chest, marsh_basket_stack, marsh_backpack,
                                        marsh_net_frame, marsh_cloak_stand, marsh_drying_line, marsh_rugs)}


# I luoghi delle tavole 96-99 entrano da qui: build.py lo toccano tutti, e ogni riga in piu' li' e' un conflitto.
exec(compile(open(f"{HERE}/places.py").read(), "places.py", "exec"), globals()); CRAFTS_MARSH.update(PLACES)
for _det in ("negozi", "strumenti", "angoli", "flora", "muri"):   # tavole di dettaglio di Stillmere
    exec(compile(open(f"{HERE}/det_{_det}.py").read(), f"det_{_det}.py", "exec"), globals()); CRAFTS_MARSH.update(globals()[f"DET_{_det.upper()}"])
