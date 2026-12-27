# ---------- Scrivenhold, oggetti di rito e fuochi (tavole 202 e 200): edicola con le candele, forzieri sigillati, bacile, bilancia, carte legate, braciere.
SSEAL, SPAPER, SCHEST = '#9E2B25', '#E4D6B0', '#3A2E28'

def _seal(mb, x, y, z, r=.07):
    with tint(mb, SSEAL): lathe(mb, [(r, 0, .9), (r*.8, .02, 1.15), (r*.35, .03, 1.0), (0, .025, 1.1)], PLASTER, c=(x, y, z), n=L3(12, 8, 5))

def candle202(mb, R, x, y, z, h=.22, r=.04):
    with tint(mb, '#EADCB0'): lathe(mb, [(r, 0, .8), (r*.95, h, 1.05), (r*.5, h+.012, 1.15), (.004, h+.006, .9)], PLASTER, c=(x, y, z), n=L3(10, 6, 4))
    with tint(mb, '#FFB040'): lathe(mb, [(.004, h+.02, 1), (.02, h+.05, 1.1), (.012, h+.08, 1.1), (0, h+.12, 1)], FIRE, c=(x, y, z), n=6)

def chest202(mb, R, w, d, h):
    """Forziere con fasce di ferro, coperchio e sigillo di ceralacca; centrato in (0,0), base z = 0, fronte -Y."""
    with tint(mb, SCHEST): cut_box(mb, -w/2, w/2, -d/2, d/2, h*.72, h*.72, 1.); cut_box(mb, -w/2-.015, w/2+.015, -d/2-.015, d/2+.015, h, h*.27, 1.15)
    with tint(mb, KIRON):
        for x in (-w*.34, w*.34): cut_box(mb, x-.03, x+.03, -d/2-.03, d/2+.03, h+.015, h+.015, 1.)
    with tint(mb, KGOLD): cut_box(mb, -.05, .05, -d/2-.035, -d/2, h*.74, .13, 1.1)
    with put(mb, w*.14, -d/2-.02, h*.56, 0, 90, 0): _seal(mb, 0, 0, 0, min(.06, h*.14))

def shrine(R):
    """Edicola di calcare con nicchia, timpano d'ardesia, candele colate e forziere votivo. Muro su y = 0, fronte -Y."""
    mb = MB()
    lbox(mb, -.75, .75, -.62, 0, 0, .28, 1.0); lbox(mb, -.62, .62, -.55, 0, .28, .95, 1.06); lbox(mb, -.72, .72, -.62, 0, .95, 1.10, 1.16)
    for sg in (-1, 1): lbox(mb, *sorted((sg*.38, sg*.60)), -.50, 0, 1.10, 2.15, 1.04)
    lbox(mb, -.38, .38, -.12, 0, 1.10, 2.15, .6); lbox(mb, -.66, .66, -.55, 0, 2.15, 2.32, 1.15)
    with tint(mb, AROOF):
        for sg in (-1, 1):
            with put(mb, sg*.38, -.28, 2.55, 0, 0, sg*30): cut_box(mb, -.46, .46, -.32, .32, .05, .09, 1.)
    lbox(mb, -.09, .09, -.45, -.12, 2.32, 2.66, 1.1)
    for x, y, h in ((-.22, -.30, .34), (-.07, -.40, .22), (.10, -.28, .42), (.24, -.42, .18)): candle202(mb, R, x, y, 1.10, h)
    for x, h in ((-.55, .16), (.52, .24), (.62, .12)): candle202(mb, R, x, -.56, .28, h, .035)
    with put(mb, 0, -.57, .36): chest202(mb, R, .62, .28, .40)
    return mb, [((-.75, -.62, 0), (.75, 0, 2.4))]

def chest_stack(R):
    """Tre forzieri sigillati, due a terra e uno sopra."""
    mb = MB()
    with put(mb, -.48, 0, 0, 6): chest202(mb, R, .86, .52, .55)
    with put(mb, .50, .04, 0, -9): chest202(mb, R, .72, .46, .46)
    with put(mb, -.40, .02, .55, -14): chest202(mb, R, .56, .38, .36)
    return mb, [((-.95, -.30, 0), (.90, .30, .9))]

def papers(R):
    """Risme legate con nastro rosso e rotoli, per banchi e tavoli."""
    mb = MB(); z = 0
    for i in range(3):
        with put(mb, R.uniform(-.02, .02), R.uniform(-.02, .02), z, R.uniform(-8, 8)):
            with tint(mb, SPAPER): cut_box(mb, -.24, .24, -.17, .17, .07, .07, 1.+.06*i)
        z += .072
    with tint(mb, SSEAL): cut_box(mb, -.022, .022, -.182, .182, z+.008, z+.008, 1.); cut_box(mb, -.255, .255, -.022, .022, z+.012, z+.012, 1.)
    _seal(mb, 0, 0, z+.012, .045)
    for i, (x, y) in enumerate(((.42, -.08), (.42, .06), (.43, -.01))):
        zz = .045 if i < 2 else .12
        with tint(mb, SPAPER): rod(mb, R, (x-.16, y, zz), (x+.18, y+.02, zz), .045)
        with tint(mb, SSEAL): rod(mb, R, (x-.012, y, zz), (x+.028, y+.003, zz), .048)
    return mb, []

def basin(R):
    """Bacile di pietra delle ceneri su piede tornito."""
    mb = MB()
    with tint(mb, '#A8A49A'): lathe(mb, [(.34, 0, .8), (.36, .10, 1.0), (.18, .20, .85), (.16, .50, .95), (.30, .62, .9), (.52, .92, 1.1), (.55, .98, 1.15), (.47, .98, .9), (.40, .86, .5), (0, .84, .45)], PLASTER, n=L3(24, 14, 8))
    with tint(mb, '#55504C'):
        for _ in range(L3(40, 18, 0)): a, q = R.uniform(0, 6.28), R.uniform(0, .36); boulder(mb, R, (q*math.cos(a), q*math.sin(a), .87), (.05, .045, .025), .25)
    return mb, [((-.55, -.55, 0), (.55, .55, .98))]

def scales(R):
    """Bilancia d'ottone a due piatti, per i banchi."""
    mb = MB()
    with tint(mb, KGOLD):
        lathe(mb, [(.14, 0, .8), (.13, .04, 1.1), (.03, .07, .9), (.022, .46, 1.0), (.04, .50, 1.15), (0, .55, 1.)], PLASTER, n=L3(14, 9, 6))
        rod(mb, R, (-.28, 0, .48), (.28, 0, .48), .012)
        for x, drop in ((-.27, .30), (.27, .24)):
            for a in (0, 2.09, 4.19): rod(mb, R, (x, 0, .48), (x+.11*math.cos(a), .11*math.sin(a), .48-drop), .004)
            lathe(mb, [(0, -.02, .8), (.09, -.012, 1.0), (.125, .012, 1.15), (.11, .01, .7), (0, 0, .7)], PLASTER, c=(x, 0, .48-drop), n=L3(14, 9, 6))
    with tint(mb, SPAPER): cut_box(mb, -.33, -.21, -.05, .05, .205, .04, 1.)
    return mb, []

def brazier(R):
    """Braciere di ferro su tre zampe con braci e fiamme."""
    mb = MB()
    with tint(mb, KIRON):
        for a in (0, 2.09, 4.19):
            cord(mb, [Vector((r*math.cos(a), r*math.sin(a), z)) for r, z in ((.40, 0), (.28, .14), (.24, .34), (.34, .55))], .032, KIRON)
        lathe(mb, [(0, .52, .6), (.30, .56, .8), (.46, .78, 1.0), (.50, .90, 1.15), (.44, .90, .7), (.40, .82, .5)], PLASTER, n=L3(22, 14, 8))
    with tint(mb, '#3A2A22'):
        for _ in range(L3(30, 14, 5)): a, q = R.uniform(0, 6.28), R.uniform(0, .34); boulder(mb, R, (q*math.cos(a), q*math.sin(a), .83), (.07, .065, .045), .3)
    for _ in range(L3(14, 8, 3)):
        a, q = R.uniform(0, 6.28), R.uniform(0, .24); h = R.uniform(.18, .42)
        with tint(mb, R.choice(('#FF8A20', '#FFB040', '#E8601C'))): lathe(mb, [(.055, 0, 1), (.045, h*.4, 1.1), (.018, h*.75, 1.1), (0, h, 1)], FIRE, c=(q*math.cos(a), q*math.sin(a), .85), n=6)
    return mb, [((-.5, -.5, 0), (.5, .5, .95))]

RITES202 = {"hold_shrine": shrine, "hold_chest_stack": chest_stack, "hold_papers": papers, "hold_ash_basin": basin, "hold_scales": scales, "hold_brazier": brazier}
