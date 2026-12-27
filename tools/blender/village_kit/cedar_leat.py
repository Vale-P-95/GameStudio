# Cedar Deep: il canale di legno che porta l'acqua dalla chiusa di tronchi alla ruota della segheria (tavola 36).
# Stesse assi, tinte e telai di forest_log_flume (sawmill.py). In tutti i pezzi il fondo del canale sta a z = 0 e il pelo a z = 0,2;
# i cavalletti scendono sotto terra, quindi lo stesso modulo segue ogni pendio. L'acqua e' "M_cedar_water" (cas_slot di cedar_cascade.py).
LEAT_L, LEAT_HW, LEAT_FALL, LEAT_LEG = 7.75, .46, .07, 5.0


def leat_water(mb, x0, x1, y0, y1, z0, z1, n=1):
    """Pelo dell'acqua: u attraverso, v lungo la corrente (verso -X)."""
    V, us = [], []
    for i in range(n + 1):
        t = i / n
        for y in (y0, y1):
            V.append((lerp(x1, x0, t), y, lerp(z1, z0, t)))
            us.append((0. if y == y0 else 1., abs(x1 - x0) * t / 2))
    mb.add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::-1] for i in range(n)], us, [1.] * len(V), mat=cas_slot())


def leat_trough(mb, R, x0, x1, z):
    """Fondo di tre assi, sponde di due, correnti in testa; z(x) = quota del fondo."""
    k_ = max(1, L3(round((x1 - x0) / 1.95), round((x1 - x0) / 2.6), 1))
    for k in range(k_):
        a, b = lerp(x0, x1, k / k_), lerp(x0, x1, (k + 1) / k_)
        for y in (-.30, 0, .30):
            timber(mb, R, (a, y, z(a) - .04), (b, y, z(b) - .04), .295, .08, R.choice(('#8E603E', '#7E5436', '#9A6A44')), (0, 1, 0), .01)
        for sg in (-1, 1):
            for j, col in enumerate((('#8A5A3A', '#7A5034'), ('#9A6A44', '#86583A'))):
                y, dz = sg * (LEAT_HW + .02), .07 + j * .215
                timber(mb, R, (a, y, z(a) + dz), (b, y, z(b) + dz), .07, .205, R.choice(col), (0, 1, 0), .012)
    for sg in (-1, 1):
        timber(mb, R, (x0, sg * (LEAT_HW + .02), z(x0) + .43), (x1, sg * (LEAT_HW + .02), z(x1) + .43), .13, .07, MILL_DARK, (0, 1, 0), .012)
        timber(mb, R, (x0, sg * .40, z(x0) - .16), (x1, sg * .40, z(x1) - .16), .16, .18, MILL_WOOD, (0, 1, 0))


def leat_frame(mb, R, x, z):
    """Telaio a U che stringe le sponde."""
    for sg in (-1, 1):
        timber(mb, R, (x, sg * (LEAT_HW + .11), z - .22), (x, sg * (LEAT_HW + .11), z + .52), .11, .11, MILL_DARK)
        if C.lod == 0:
            [peg(mb, R, (x, sg * (LEAT_HW + .17), z + dz), (0, sg, 0)) for dz in (.07, .29)]
    timber(mb, R, (x, -LEAT_HW - .22, z - .17), (x, LEAT_HW + .22, z - .17), .14, .15, MILL_DARK, (1, 0, 0))


def leat_trestle(mb, R, x, z):
    """Cavalletto a gambe aperte con due croci; la parte bassa finisce nel terreno."""
    top, out = z - .3, lambda q: 1.25 - .73 * (q + LEAT_LEG) / (top + LEAT_LEG)
    for sg in (-1, 1):
        timber(mb, R, (x, sg * out(-LEAT_LEG), -LEAT_LEG), (x, sg * .52, z + .12), .2, .2, MILL_WOOD, (1, 0, 0))
    timber(mb, R, (x, -.78, top), (x, .78, top), .18, .18, MILL_DARK, (1, 0, 0))
    for za, zc in ((-1.75, -.5), (-3.3, -1.9)):
        timber(mb, R, (x - .06, -out(za), za), (x - .06, out(zc), zc), .12, .09, MILL_DARK, (1, 0, 0))
        timber(mb, R, (x + .06, out(za), za), (x + .06, -out(zc), zc), .12, .09, MILL_DARK, (1, 0, 0))
        timber(mb, R, (x, -out(zc) - .1, zc + .05), (x, out(zc) + .1, zc + .05), .12, .12, MILL_WOOD, (1, 0, 0))
    lash(mb, x, -out(z - .5), z - .5, .15, 3)


def leat_moss(mb, R, x0, x1, z, n):
    for _ in range(L3(n, n // 2, 0)):
        x = R.uniform(x0, x1)
        cushion(mb, R, V3(x, R.choice((-1, 1)) * (LEAT_HW + .07), z(x) - .02), R.uniform(.06, .13), R.choice(MILL_MOSS))


def forest_mill_leat(R):
    """Modulo di canale su due cavalletti: da x = 0 (a valle, fondo z = 0) a x = 7,75 (a monte, z = 0,07)."""
    mb, z = MB(), lambda x: LEAT_FALL * x / LEAT_L
    leat_trough(mb, R, 0, LEAT_L, z)
    for x in (.12, 1.6, 3.1, 4.65, 6.1, LEAT_L - .12):
        leat_frame(mb, R, x, z(x))
    for x in (1.6, 6.1):
        leat_trestle(mb, R, x, z(x))
    leat_water(mb, 0, LEAT_L, -LEAT_HW + .02, LEAT_HW - .02, .2, .2 + LEAT_FALL, 3)
    leat_moss(mb, R, .3, LEAT_L - .3, z, 14)
    blade(mb, R, (3., -.55, .3), .12, .02, .2, 0, 1)
    return mb, [((0, -LEAT_HW - .15, -.3), (LEAT_L, LEAT_HW + .15, .47))] + [((x - .15, sg * .85 - .3, -LEAT_LEG), (x + .15, sg * .85 + .3, -.3)) for x in (1.6, 6.1) for sg in (-1, 1)]


def forest_leat_box(R):
    """Vasca d'angolo 1,2 x 1,2 su quattro pali: raccorda due tratti di canale che cambiano direzione. Origine al centro."""
    mb, h = MB(), .6
    for y in (-.4, 0, .4):
        timber(mb, R, (-.6, y, -.04), (.6, y, -.04), .395, .08, R.choice(('#8E603E', '#7E5436')), (0, 1, 0), .01)
    for sg in (-1, 1):                                                       # sponde basse: i canali entrano dall'alto, da ogni lato
        for a, b, s in (((-.66, sg * .62), (.66, sg * .62), (0, 1, 0)), ((sg * .62, -.66), (sg * .62, .66), (1, 0, 0))):
            timber(mb, R, (*a, .02), (*b, .02), .08, .26, R.choice(('#8A5A3A', '#7A5034')), s, .012)
        for q in (-1, 1):
            timber(mb, R, (sg * .72, q * .72, -LEAT_LEG), (sg * .66, q * .66, h), .19, .19, MILL_WOOD, (1, 0, 0))
        timber(mb, R, (-.8, sg * .66, -.24), (.8, sg * .66, -.24), .15, .16, MILL_DARK, (0, 1, 0))
        timber(mb, R, (sg * .66, -.8, -.4), (sg * .66, .8, -.4), .15, .16, MILL_DARK, (1, 0, 0))
        timber(mb, R, (-.7, sg * .71, -2.3), (.7, sg * .71, -.6), .11, .09, MILL_DARK, (0, 1, 0))
        timber(mb, R, (sg * .71, .7, -2.3), (sg * .71, -.7, -.6), .11, .09, MILL_DARK, (1, 0, 0))
    leat_water(mb, -.58, .58, -.58, .58, .14, .14)
    for q in ((-.6, .62), (.64, -.5), (.3, -.66)):
        if C.lod < 2:
            cushion(mb, R, V3(*q, .14), .12, R.choice(MILL_MOSS))
    blade(mb, R, (.66, .2, .1), .12, .02, .2, 0, 1)
    return mb, [((-.76, -.76, -.3), (.76, .76, .5))] + [((sg * .7 - .12, q * .7 - .12, -LEAT_LEG), (sg * .7 + .12, q * .7 + .12, -.3)) for sg in (-1, 1) for q in (-1, 1)]


def forest_leat_gate(R):
    """Presa d'acqua: dal bacino della chiusa (x = 0, z = 0) alla vasca (x = 2,4), con la paratoia che si alza a leva e regola la portata."""
    mb, L, z = MB(), 2.4, lambda x: 0.
    leat_trough(mb, R, 0, L, z)
    leat_frame(mb, R, .15, 0)
    leat_frame(mb, R, 2.2, 0)
    gx = 1.45
    for sg in (-1, 1):                                                       # portale con le guide della paratoia
        timber(mb, R, (gx, sg * .66, -1.4), (gx, sg * .66, 1.75), .17, .17, MILL_WOOD, (1, 0, 0))
        timber(mb, R, (gx + .02, sg * .53, .0), (gx + .02, sg * .53, 1.6), .06, .05, MILL_DARK, (1, 0, 0), .01)
        lash(mb, gx, sg * .66, 1.55, .13, 3)
    timber(mb, R, (gx, -.9, 1.72), (gx, .9, 1.72), .2, .18, MILL_RED, (1, 0, 0))
    for j in range(3):                                                       # la paratoia, alzata a meta': sotto passa l'acqua
        timber(mb, R, (gx, -.42, .21 + j * .2), (gx, .42, .21 + j * .2), .05, .19, R.choice(('#8A5A3A', '#9A6A44', '#7A5034')), (1, 0, 0), .01)
    timber(mb, R, (gx - .04, 0, .15), (gx - .04, 0, 2.15), .10, .06, MILL_DARK, (1, 0, 0), .01)
    if C.lod < 2:
        for j in range(6):
            peg(mb, R, (gx - .08, 0, .95 + j * .2), (-1, 0, 0), .028)        # fori e pioli: ogni piolo e' un'altezza
        timber(mb, R, (gx - .16, -.35, 1.86), (gx - .16, .95, 2.02), .07, .07, '#9A6A44', (1, 0, 0), .012)
        log_iron(mb, R, (gx - .13, 0, 1.80), (gx - .13, 0, 1.98))
    leat_water(mb, 0, L, -LEAT_HW + .02, LEAT_HW - .02, .2, .2)
    leat_moss(mb, R, .2, L - .2, z, 6)
    blade(mb, R, (.6, -.55, .3), .12, .02, .2, 0, 1)
    return mb, [((0, -LEAT_HW - .15, -.3), (L, LEAT_HW + .15, .47)), ((gx - .12, -.75, .47), (gx + .12, .75, 1.8))]


LEAT = {k: _seeded(fn, 8800 + i * 13) for i, (k, fn) in enumerate((("forest_mill_leat", forest_mill_leat), ("forest_leat_box", forest_leat_box), ("forest_leat_gate", forest_leat_gate)))}
BARE.update(LEAT)
