# Pezzi forest_* dei nuclei a ovest (tavole "dettagli 2 strumenti", "dettagli 5 muri", "estensione 5 moduli").
# Attrezzi raggruppati (cavalletto, banco a cavallo, rastrelliera) e moduli di recinzione/muro lunghi 2 m.
# Origine al centro a terra, fronte -Y, metri. L'erba ai piedi e' messa qui (nomi in BARE). Prefisso wt_.
WALL_TOOLS = {}
WT_WOOD = ('#8E5028', '#9C5A30', '#7E4424', '#A4602E')
WT_WITHY = ('#7A4626', '#8E5430', '#6A3A22', '#9A6034')
WT_STONE = ('#8A8A84', '#96948C', '#7C7E7A', '#A09C90')
WT_COPPER = ('#A0582E', '#8A4626', '#B46A38')


def wt_post(mb, R, x, y, h, r, col=None, lash=()):
    """Palo in piedi con la testa a legno vivo e le legature di corda alle quote date."""
    bark_log(mb, R, (x, y, -.02), (x + R.uniform(-.012, .012), y, h), r * 1.06, r * .94, col=col or R.choice(CO_BARK), seg=L3(3, 2, 1))
    for z in lash:
        cp_lash(mb, (x, y, z), r * 1.08, k=3)


# ---------- attrezzi del carbonaio: cavalletto
def forest_tools_collier(R):
    """Cavalletto a traversa con tenaglie, raffio, sega e falcetto appesi; davanti il rastrello nel carbone e un ceppo con l'accetta."""
    mb = MB()
    for sg in (-1, 1):
        for y in (-.30, .30):
            cc_beam(mb, R, (sg * .90, y, -.02), (sg * .82, -y * .12, 1.46), .045, R.choice(WT_WOOD), seg=2)
        cc_beam(mb, R, (sg * .87, -.20, .46), (sg * .87, .20, .46), .030, CC_DARK, seg=1)
        cp_lash(mb, (sg * .825, 0, 1.33), .075, k=3)
    cc_beam(mb, R, (-1.0, 0, 1.33), (1.0, 0, 1.33), .048, '#8A4A26', seg=3)
    cc_beam(mb, R, (-.88, .02, .46), (.88, .02, .46), .032, CC_DARK, seg=2)
    co_tongs(mb, R, -.55, -.07, 1.34)
    co_hook(mb, R, -.20, -.07, 1.31)
    co_saw(mb, R, .18, -.07, 1.32, .66)
    co_sickle(mb, R, .62, -.07, 1.31)
    for x in (-.55, -.20, .18, .62):
        cp_loop(mb, (x, -.015, 1.33), .056, .056, .011, CP_ROPE, k=L3(10, 7, 5), plane='yz')
    # mucchio di carbone col rastrello piantato
    with surf(mb, "charcoal", scale=.5):
        mound(mb, R, -.34, -.40, .30, .22, .14, '#FFFFFF')
        for _ in range(L3(46, 20, 8)):
            a, d = R.uniform(0, 6.28), R.random() ** .6
            cc_coal(mb, R, (-.34 + math.cos(a) * d * .34, -.40 + math.sin(a) * d * .24, .03 + .13 * (1 - d)), R.uniform(.035, .075) * L3(1, 1.2, 1.6), '#C8C0C0')
    co_rake(mb, R, (-.30, -.42, .24), 20, 0)
    cp_block(mb, R, .50, -.28, .17, .34)
    o = mb.M.copy()                                                  # accetta col filo piantato nel ceppo
    mb.M = o @ Matrix.Translation(Vector((.50, -.28, .34))) @ Matrix.Rotation(math.radians(20), 4, 'Z') @ Matrix.Translation(Vector((-.547, 0, .015))) @ Matrix.Rotation(math.radians(75), 4, 'Y')
    cp_hatchet(mb, R)
    mb.M = o
    co_tufts(mb, R, ((-.92, -.30), (.92, -.28), (.88, .32), (-.90, .30), (.20, -.46), (-.68, -.52)))
    return mb, [((-1.0, -.32, 0), (1.0, .32, 1.40)), ((-.68, -.62, 0), (.02, -.32, .24)), ((.32, -.46, 0), (.68, -.10, .42))]


# ---------- attrezzi della resina: cavalletto da scortecciare
def wt_smoker(mb, R, x, y, z):
    """Affumicatoio di rame con becco a cono e soffietto."""
    n = L3(16, 10, 7)
    cp_turn(mb, R.choice(WT_COPPER), [(0, 0, .6), (.085, 0, .8), (.088, .20, 1.1), (.078, .215, 1)], (x, y, z), n=n)
    for h in (.015, .095, .19):
        cp_turn(mb, '#6A3420', [(.089, h - .012, .8), (.097, h, 1.2), (.089, h + .012, .8)], (x, y, z), n=n)
    with put(mb, x, y, z + .21, 0, 0, -22):
        cp_turn(mb, WT_COPPER[0], [(.080, 0, .9), (.030, .13, 1.15), (.022, .17, .8), (0, .165, .4)], n=n)
    cp_loop(mb, (x - .10, y, z + .13), .035, .045, .010, CP_IRON, k=L3(10, 7, 5), plane='xz')
    with surf(mb, "bark_shred", scale=.4):
        cp_prism(mb, R, [(x + .09, z + .01), (x + .12, z + .01), (x + .21, z + .25), (x + .09, z + .22)], .15, '#FFFFFF', y=y, wood=False)
    for sg in (-1, 1):
        cp_box(mb, R, (x + .155 + .012 * sg, y + sg * .082, z + .13), (.028, .014, .27), '#8A4A28', long=2, bev=.004, rot=Matrix.Rotation(math.radians(14), 4, 'Y'))


def forest_tools_resin(R):
    """Banco a cavallo rosso con morsa a leva e cinghia; sopra coltello da corteccia e affumicatoio, a lato il secchio di resina col raschietto."""
    mb = MB()
    red = ('#9E4026', '#AE4A28', '#8E3822')
    for i, y in enumerate((-.085, .085)):
        cp_box(mb, R, (-.10, y, .52), (1.20, .165, .07), red[i], long=0, bev=.012)
    for x in (-.60, .40):
        for sg in (-1, 1):
            cc_beam(mb, R, (x + (.07 if x > 0 else -.07), sg * .24, -.02), (x, sg * .10, .50), .038, '#7E3420', seg=1)
        cc_beam(mb, R, (x, -.17, .20), (x, .17, .20), .024, '#6A2E1C', seg=1)
    # morsa: traversa, montanti, leva col manico
    for sg in (-1, 1):
        cp_box(mb, R, (.26, sg * .20, .66), (.085, .055, .30), '#8A3822', long=2, bev=.01)
    for z, c in ((.63, red[0]), (.77, red[1])):
        cp_box(mb, R, (.26, 0, z), (.12, .50, .06), c, long=1, bev=.01)
    cc_beam(mb, R, (.30, -.06, .74), (.44, -.06, .96), .026, '#7E3420', seg=1)
    cc_beam(mb, R, (.43, -.06, .945), (.50, -.06, 1.07), .040, '#9C5A30', seg=1)
    with put(mb, .28, -.06, .73, 0, 90):
        cp_turn(mb, CP_IRON, [(0, -.06, .7), (.045, -.05, 1.1), (.045, .05, 1.1), (0, .06, .7)])
    for x, z in ((.26, .70), (-.66, .55)):
        cp_lash(mb, (x, -.23 if x > 0 else -.12, z), .045, ax='x', k=3)
    cord(mb, [Vector(p) for p in ((-.66, -.18, .50), (-.45, -.20, .28), (-.10, -.21, .22), (.18, -.22, .36), (.30, -.23, .58))], .018, '#8A6A3A')
    cp_box(mb, R, (-.72, 0, .12), (.20, .36, .04), '#7E3420', long=1, bev=.008)
    wt_smoker(mb, R, -.45, .02, .555)
    # coltello da corteccia e ricciolo di corteccia sul banco
    cc_beam(mb, R, (-.20, -.05, .575), (-.03, -.09, .575), .022, '#94562C', seg=1)
    with put(mb, -.03, -.09, .570, -13):
        cp_flat(mb, [Vector((0, -.012, 0)), Vector((.19, -.045, 0)), Vector((.21, .040, 0)), Vector((0, .014, 0))], [(0, 1, 2, 3)], '#B8BEC6', both=True)
    cp_loop(mb, (.09, .07, .59), .05, .04, .016, '#8A3A20', k=L3(10, 7, 5), a0=-.5, a1=3.8, plane='xz')
    # secchio di resina col raschietto a uncino e listelli di corteccia
    cc_bucket(mb, R, .70, -.16, 0, r=.18, h=.36, handle=False)
    co_iron(mb, R, [(.70, -.10, .24), (.82, -.19, .48), (.84, -.21, .60), (.79, -.19, .67), (.73, -.17, .63), (.73, -.17, .56)], .020, CP_IRON)
    co_iron(mb, R, [(.78, -.16, .41), (.89, -.20, .48)], .014, CP_IRON)
    with surf(mb, "bark_shred", scale=.5):
        for i in range(L3(5, 3, 2)):
            cp_box(mb, R, (.82 + .03 * i, .10 + .05 * i, .08 + .012 * i), (.09, .025, .36), '#FFFFFF', long=2, bev=.004, rot=Matrix.Rotation(math.radians(8 * i - 14), 4, 'Z') @ Matrix.Rotation(math.radians(-58), 4, 'Y'))
    co_tufts(mb, R, ((-.66, -.26), (-.68, .24), (.46, .24), (.55, -.30), (.90, -.02)))
    return mb, [((-.82, -.26, 0), (.50, .26, .82)), ((.50, -.36, 0), (1.02, .34, .40))]


# ---------- attrezzi dell'erbolaria: rastrelliera
def wt_lantern(mb, R, x, y, z):
    """Lanterna di ferro a sei montanti con la candela accesa; (x, y, z) e' l'anello in cima."""
    n = L3(6, 6, 5)
    cp_loop(mb, (x, y, z - .025), .028, .028, .008, CP_IRON, k=L3(10, 7, 5), plane='xz')
    cp_turn(mb, CP_IRON, [(0, -.045, .9), (.035, -.06, 1.1), (.105, -.11, 1), (.095, -.125, .7)], (x, y, z), n=n)
    cp_turn(mb, CP_IRON, [(.09, -.34, .7), (.10, -.33, 1.1), (.085, -.30, .9), (0, -.30, .6)], (x, y, z), n=n)
    for i in range(n):
        a = 6.283 * i / n
        co_iron(mb, R, [(x + math.cos(a) * .08, y + math.sin(a) * .08, z - .31), (x + math.cos(a) * .08, y + math.sin(a) * .08, z - .12)], .008, CP_IRON)
    with tint(mb, '#FFE0A0'):
        lathe(mb, [(0, -.30, 1), (.028, -.29, 1.1), (.028, -.22, 1.2), (.012, -.19, 1.4), (0, -.15, 1.5)], LITC, (x, y, z), n=L3(8, 6, 4))


def forest_tools_herb(R):
    """Rastrelliera con tettuccio: mazzi d'erbe, falcetto, fune col rampino, lanterna; ripiano col mortaio e le erbe tagliate."""
    mb = MB()
    for x in (-.78, .78):
        wt_post(mb, R, x, 0, 1.68, .055, lash=(1.52,))
        for sg in (-1, 1):
            cc_beam(mb, R, (x, sg * .28, .02), (x, 0, .34), .030, CC_DARK, seg=1)
        cc_beam(mb, R, (x, -.32, .03), (x, .32, .03), .036, CC_DARK, seg=1)
    cc_beam(mb, R, (-.92, 0, 1.52), (.92, 0, 1.52), .040, '#8A4A26', seg=2)
    for i, y in enumerate((-.11, .09)):
        cp_box(mb, R, (0, y, .66), (1.62, .185, .05), WT_WOOD[i], long=0, bev=.01)
    for i, x in enumerate((-.56, -.36, -.17, .04)):
        cp_hang_bunch(mb, R, x, -.045, 1.49, i, .40)
    co_sickle(mb, R, .36, -.06, 1.50)
    wt_lantern(mb, R, .62, -.08, 1.47)
    cp_loop(mb, (.62, -.04, 1.52), .048, .048, .010, CP_ROPE, k=L3(10, 7, 5), plane='yz')
    # fune col rampino, a sinistra sul ripiano
    with put(mb, -.52, -.03, .685):
        cp_coil(mb, R, 0, 0, .17, .09, L3(3, 2, 1), .020)
    cord(mb, [Vector(p) for p in ((-.38, -.12, .72), (-.34, -.23, .70), (-.34, -.23, .46))], .018, CP_ROPE)
    co_iron(mb, R, [(-.34, -.23, .47), (-.34, -.23, .34)], .016, CP_IRON)
    for sg in (-1, 1):
        co_iron(mb, R, [(-.34, -.23, .35), (-.34 + sg * .07, -.23, .33), (-.34 + sg * .095, -.23, .41)], .013, CP_IRON)
    # mortaio di pietra col pestello, erbe tagliate e semi
    with surf(mb, "moss_stone", scale=.4):
        cp_turn(mb, '#C8CCC8', [(0, 0, .5), (.09, 0, .7), (.085, .035, .8), (.15, .09, 1), (.17, .21, 1.15), (.135, .22, .8), (.105, .14, .5), (0, .12, .4)], (.10, -.03, .685), n=L3(16, 11, 7))
    cc_beam(mb, R, (.09, -.03, .83), (.22, -.06, 1.03), .030, '#5E625E', seg=1)
    for _ in range(L3(70, 30, 10)):
        x, y = .48 + R.gauss(0, .09), -.05 + R.gauss(0, .05)
        blade(mb, R, (x, y, .69), R.uniform(.07, .15), L3(.03, .045, .09), R.uniform(1.2, 1.5), R.uniform(0, 6.28), R.choice((0, 1, 3)), .8)
    for x in (-.62, .58):
        cp_pot(mb, R, x, .06, .055, .12, .25, CP_CLAY, lid='#8A5A34')
    co_tufts(mb, R, ((-.80, -.22), (.80, -.24), (.78, .24), (-.76, .26), (0, .12)))
    return mb, [((-.94, -.32, 0), (.94, .32, .72)), ((-.86, -.08, .72), (.86, .08, 1.70))]


# ---------- moduli di recinzione e muro, 2 m
def forest_fence_twisted(R):
    """Siepe morta intrecciata: due pali legati alle testate, picchetti e vimini che passano davanti e dietro."""
    mb = MB()
    for x, h in ((-.93, 1.18), (.93, 1.34)):
        wt_post(mb, R, x, 0, h, .070, lash=(.22, h - .24))
    xs = (-.93, -.56, -.19, .19, .56, .93)
    for x in xs[1:-1]:
        cc_beam(mb, R, (x, 0, -.02), (x + R.uniform(-.03, .03), 0, R.uniform(1.06, 1.20)), .030, R.choice(WT_WITHY), seg=2)
    rows = L3(10, 10, 5)
    for i in range(rows):
        z = lerp(.13, .97, i / (rows - 1))
        side = 1 if i % 2 else -1
        for k, dz in enumerate((0, .034)[:L3(2, 1, 1)]):
            pts = [Vector((x, 0 if j in (0, 5) else side * (1 if j % 2 else -1) * (.052 - .008 * k), z + dz + R.uniform(-.022, .022) + .03 * (x + .0) * side)) for j, x in enumerate(xs)]
            cp_curve(mb, R, pts, L3(.022, .030, .038), R.choice(WT_WITHY), .017 if C.lod == 0 else .03, m=L3(3, 2, 1))
    for _ in range(L3(14, 6, 0)):
        x, z = R.uniform(-.85, .85), R.uniform(.15, .95)
        cp_stick(mb, R, (x, -.06, z), (x + R.uniform(-.12, .12), -.11, z + R.uniform(.03, .11)), .009, col=R.choice(WT_WITHY), seg=1)
    co_tufts(mb, R, ((-.90, -.10), (-.52, .09), (-.12, -.09), (.40, .10), (.66, -.10), (.92, .09)))
    return mb, [((-1.0, -.09, 0), (1.0, .09, 1.20))]


def forest_wall_logs(R):
    """Muro di tronchi di cedro orizzontali, incastrati alle testate con monconi di traverso."""
    mb = MB()
    r = .135
    for i in range(5):
        z = r * .9 + i * r * 1.76
        q = R.uniform(.95, 1.05)
        bark_log(mb, R, (-1.0, R.uniform(-.012, .012), z), (1.0, R.uniform(-.012, .012), z), r * q, r * q * .97, col=R.choice(CO_BARK), seg=L3(5, 3, 2))
        zc = z + r * .80                                                   # monconi sfalsati di mezzo corso
        for x in (-.86, .86):
            if i < 4:
                bark_log(mb, R, (x, -.25, zc), (x, .25, zc), r * .80, r * .78, col=R.choice(CO_BARK), seg=L3(2, 1, 1))
        if C.lod == 0 and i < 4:
            for _ in range(2):
                cushion(mb, R, Vector((R.uniform(-.7, .7), -.085, z + r * .78)), R.uniform(.025, .045), R.choice(('#5F7A34', '#6E8A3C', '#4F6A2E')))
    co_tufts(mb, R, ((-.90, -.27), (-.45, -.17), (.05, -.18), (.55, -.17), (.90, -.27), (-.3, .17), (.4, .17)))
    return mb, [((-1.0, -.25, 0), (1.0, .25, 1.34))]


def forest_wall_stone_moss(R):
    """Muretto a secco di pietre tonde a corsi sfalsati, copertine piatte e muschio."""
    mb = MB()
    with surf(mb, "moss_stone", scale=1.7):
        z = 0.
        for h, d, k in ((.30, .46, 5), (.26, .42, 6), (.23, .38, 5), (.13, .46, 4)):
            ws = [R.uniform(.75, 1.25) for _ in range(k)]
            x = -1.0
            for w in ws:
                w *= 2.0 / sum(ws)
                with put(mb, x + w / 2, R.uniform(-.015, .015), z + h / 2, R.uniform(-4, 4), 0, R.uniform(-3, 3)):
                    cp_puff(mb, R, (0, 0, 0), (w * 1.0, d * R.uniform(.9, 1.06), h * 1.14), R.choice(('#D0CEC4', '#E4E0D4', '#BEC0B8')), p=4.2, n=L3(18, 11, 7), m=L3(10, 6, 4), rough=.11)
                x += w
            z += h * .97
    for x, y, zz, s in ((-.72, -.05, .90, .11), (-.30, .06, .89, .08), (.22, -.08, .90, .12), (.70, .02, .90, .09), (-.50, -.21, .55, .07), (.48, -.22, .28, .08), (.05, -.20, .76, .06), (-.85, -.22, .26, .07)):
        cp_moss(mb, R, [(x, y, zz - .015), (x + .08, y + .01, zz - .025)], s * .65)
    co_tufts(mb, R, ((-.88, -.26), (-.42, -.27), (.10, -.27), (.62, -.26), (.95, -.20), (-.5, .26), (.4, .26)))
    return mb, [((-1.0, -.25, 0), (1.0, .25, .92))]


WALL_TOOLS = {n_: ch_seeded(f_, 9980 + k_ * 29) for k_, (n_, f_) in enumerate((
    ("forest_tools_collier", forest_tools_collier), ("forest_tools_resin", forest_tools_resin), ("forest_tools_herb", forest_tools_herb),
    ("forest_fence_twisted", forest_fence_twisted), ("forest_wall_logs", forest_wall_logs), ("forest_wall_stone_moss", forest_wall_stone_moss)))}
BARE.update(WALL_TOOLS)
