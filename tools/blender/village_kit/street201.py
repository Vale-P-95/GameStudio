# ---------- Scrivenhold, arredi di strada (tavole 201 e 203): insegne a mensola, colonna della campana, cippi con catena, bucato e tende a righe.
SBLUE, SCREAM, SRED = '#2E4A78', '#E4D8BC', '#A83A30'

def _icon(mb, R, kind, y):
    """Simbolo d'ottone sul pannello (piano XZ, faccia verso y)."""
    with tint(mb, KGOLD):
        if kind == 'book':
            for sg in (-1, 1): cut_box(mb, *sorted((sg*.015, sg*.20)), y-.015, y, .12, .25, 1.1)
        elif kind == 'key':
            cord(mb, [Vector((-.11+.07*math.cos(a), y, .07*math.sin(a))) for a in (6.2832*i/12 for i in range(13))], .018, KGOLD)
            rod(mb, R, (-.04, y, 0), (.18, y, 0), .018); rod(mb, R, (.12, y, 0), (.12, y, -.08), .016); rod(mb, R, (.17, y, 0), (.17, y, -.07), .016)
        elif kind == 'boot':
            cut_box(mb, -.10, .04, y-.015, y, .15, .24, 1.1); cut_box(mb, -.10, .16, y-.015, y, -.07, .09, 1.0)
        elif kind == 'mug':
            cut_box(mb, -.11, .08, y-.015, y, .11, .22, 1.1); cord(mb, [Vector((.08+.07*math.sin(a), y, .07*math.cos(a))) for a in (math.pi*i/8 for i in range(9))], .018, KGOLD)
        else:                                                                             # incudine
            cut_box(mb, -.18, .16, y-.015, y, .09, .08, 1.15); cut_box(mb, -.06, .06, y-.015, y, .02, .09, .95); cut_box(mb, -.12, .12, y-.015, y, -.07, .06, 1.05)

def shop_sign(kind):
    def go(R):
        """Insegna a bandiera: muro su y = 0, sporge verso -Y. z = 0 e' il centro del pannello."""
        mb = MB()
        with tint(mb, KIRON):
            rod(mb, R, (0, 0, .50), (0, -1.0, .50), .028); rod(mb, R, (0, 0, .05), (0, -.55, .50), .018)
            cord(mb, [Vector((0, -.55-.45*math.sin(t*math.pi/2), .50-.22*(1-math.cos(t*math.pi/2)))) for t in (i/6 for i in range(7))], .016, KIRON)
            for y in (-.40, -.82): rod(mb, R, (0, y, .50), (0, y, .34), .010)
        with put(mb, 0, -.61, 0, 90):                                                     # pannello di taglio al muro, leggibile dalla strada
            with tint(mb, SBLUE): cut_box(mb, -.32, .32, -.035, .035, .34, .62, 1.0)
            with tint(mb, KIRON):
                for z in (.34, -.28): cut_box(mb, -.35, .35, -.05, .05, z+.02, .05, 1.)
            for sg in (-1, 1):
                with put(mb, 0, 0, 0, 0 if sg < 0 else 180): _icon(mb, R, kind, -.05)
        return mb, [((-.05, -1.0, .45), (.05, 0, .55))]
    return go

def bell_post(R):
    """Colonna di calcare con lanterna in cima e campanella su mensola."""
    mb = MB()
    lbox(mb, -.55, .55, -.55, .55, 0, .30, 1.0); lbox(mb, -.42, .42, -.42, .42, .30, .60, 1.12)
    lbox(mb, -.24, .24, -.24, .24, .60, 3.1, 1.05); lbox(mb, -.33, .33, -.33, .33, 1.7, 1.86, 1.16); lbox(mb, -.36, .36, -.36, .36, 3.1, 3.3, 1.18)
    with tint(mb, '#FFC45C'): lathe(mb, [(.20, 3.3, 1), (.24, 3.75, 1)], FIRE, n=6)
    with tint(mb, KIRON):
        for i in range(6): a = 6.2832*i/6; rod(mb, R, (.21*math.cos(a), .21*math.sin(a), 3.3), (.25*math.cos(a), .25*math.sin(a), 3.75), .018)
        lathe(mb, [(.38, 3.75, .9), (.10, 4.05, 1.), (.03, 4.3, 1.1), (0, 4.34, 1.)], PLASTER, n=6)
        rod(mb, R, (.2, 0, 2.55), (.85, 0, 2.55), .03); rod(mb, R, (.2, 0, 2.15), (.65, 0, 2.55), .018)
    with tint(mb, KGOLD): lathe(mb, [(0, 2.45, 1), (.07, 2.43, 1.1), (.10, 2.25, 1), (.17, 2.14, 1.15), (.13, 2.15, .6), (0, 2.2, .5)], PLASTER, c=(.72, 0, 0), n=L3(14, 9, 6))
    return mb, [((-.55, -.55, 0), (.55, .55, .6)), ((-.25, -.25, .6), (.25, .25, 3.3))]

def chain_stones(R):
    """Tre cippi di calcare uniti da catene, 3 m lungo X."""
    mb = MB()
    for x in (-1.5, 0, 1.5):
        lbox(mb, x-.17, x+.17, -.17, .17, 0, .14, 1.0); lbox(mb, x-.12, x+.12, -.12, .12, .14, .78, 1.08); lbox(mb, x-.15, x+.15, -.15, .15, .78, .90, 1.18)
        with tint(mb, KIRON): lathe(mb, [(.06, .90, 1), (.075, .97, 1.1), (0, 1.02, 1)], PLASTER, c=(x, 0, 0), n=8)
    for a, b in ((-1.5, 0), (0, 1.5)):
        cord(mb, [Vector((lerp(a+.12, b-.12, i/10), 0, .72-.22*math.sin(math.pi*i/10))) for i in range(11)], .022, KIRON)
    return mb, [((-1.67, -.17, 0), (1.67, .17, .9))]

def laundry(R):
    """Filo del bucato tra due case, 6 m lungo X, z = 0 il filo: panni a tinta unita e a righe."""
    mb = MB()
    pts = [Vector((lerp(-3, 3, i/16), 0, -.25*math.sin(math.pi*i/16))) for i in range(17)]
    cord(mb, pts, .012, ROPE)
    x = -2.6
    for i, (w, h, col) in enumerate(((.55, .80, SCREAM), (.40, .55, SBLUE), (.90, 1.0, SCREAM), (.35, .45, SRED), (.60, .75, SBLUE), (.75, .65, SCREAM))):
        z = -.25*math.sin(math.pi*(x+w/2+3)/6)
        with put(mb, x+w/2, 0, z):
            cloth(mb, R, w, h, col, .06)
            if col == SCREAM:
                with tint(mb, SRED if i % 3 else SBLUE): [cut_box(mb, -w/2+.02, w/2-.02, -.075, .045, -h*f, .05, 1.) for f in (.72, .84)]
        x += w+.22
    return mb, []

def blue_awning(R):
    """Tenda a righe bianche e blu su due bracci: muro su y = 0, z = 0 l'attacco, 2,8 m di fronte."""
    mb = MB(); awning(mb, R, 2.8, 1.1, .45, SBLUE, SCREAM, 8)
    with tint(mb, KIRON):
        for x in (-1.35, 1.35): rod(mb, R, (x, 0, -.95), (x, -1.07, -.47), .022)
        rod(mb, R, (-1.4, -1.1, -.45), (1.4, -1.1, -.45), .02)
    return mb, []

STREET201 = {**{"hold_sign_"+k: shop_sign(k) for k in ('book', 'key', 'boot', 'mug', 'anvil')}, "hold_bell_post": bell_post, "hold_chain_stones": chain_stones, "hold_laundry": laundry, "hold_awning_blue": blue_awning}
