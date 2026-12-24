# ---------- Scrivenhold, mobili e contenitori (concept 198, 199): scrittoio, tavolata con le panche, schedario, pila di casse, astucci e sacchi.
# Fronte verso -Y, origine a terra, metri. Usa le tinte dell'Archivio (chancery.py): KWOOD, KIRON, KGOLD, KPAPER, KSTONE, ABLUE, AWAX.
G199_DARK, G199_LEATHER, G199_SACK, G199_SACKB = '#4A3022', '#6E4630', '#A89C86', '#77828A'

def g199_box(x0, x1, y0, y1, h):
    return ((x0, y0, -.1), (x1, y1, h))

def g199_plank(mb, R, c, size, col=KWOOD, long=0, rot=None, bev=.01):
    with tint(mb, col): plank(mb, R, c, size, rot, long, bev)

def g199_iron(mb, R, x, y, z, sx, sy, sz, col=KIRON):
    g199_plank(mb, R, (x, y, z), (sx, sy, sz), col, max(range(3), key=lambda i: (sx, sy, sz)[i]), None, .005)

def g199_stud(mb, x, y, z, r=.016, col=KGOLD, rz=0):
    """Borchia sul piano rivolto verso -Y (rz gira la faccia)."""
    if C.lod == 2: return
    with put(mb, x, y, z, rz, 90), tint(mb, col): lathe(mb, [(r, 0, .7), (r*.8, r*.5, 1.15), (0, r*.75, 1)], PLASTER, n=L3(8, 6, 4))

def g199_ring(mb, x, y, z, r=.04, col=KGOLD, th=.008):
    if C.lod == 2: return
    n = L3(10, 7, 4); cord(mb, [Vector((x+r*math.sin(2*math.pi*i/n), y, z-r*math.cos(2*math.pi*i/n))) for i in range(n+1)], th, col)

def g199_handle(mb, R, x, y, z, w=.18):
    if C.lod == 2: return
    pts = [(x-w/2, y, z), (x-w/2+.015, y-.035, z-.012), (x+w/2-.015, y-.035, z-.012), (x+w/2, y, z)]
    with tint(mb, KGOLD):
        for a, b in zip(pts, pts[1:]): rod(mb, R, a, b, .010)

def g199_sheet(mb, x, y, z, w, d, rz=0):
    with put(mb, x, y, z, rz), tint(mb, KPAPER): cut_box(mb, -w/2, w/2, -d/2, d/2, .006, .006, 1.05, .001)

def g199_seal_cord(mb, x, y, z, drop=.12, r=.038):
    """Cordoncino rosso col sigillo che pende davanti a una faccia."""
    if C.lod == 2: return
    cord(mb, [Vector((x, y, z)), Vector((x+.006, y-.012, z-drop*.5)), Vector((x, y-.014, z-drop))], .007, AWAX)
    seal(mb, x, z-drop-r*.6, y-.012, r)

def hold_clerk_desk(R):
    """Scrittoio dello scrivano (tav. 198): due fianchi a cassetti con specchiature blu, piano inclinato, alzata con lume, calamai, risme e rotolo."""
    mb = MB()
    for s_ in (-1, 1):                                                                              # i due corpi laterali
        x = s_*.66
        g199_plank(mb, R, (x, 0, .45), (.46, .70, .66), G199_DARK, 2)
        for xx in (x-.23, x+.23):
            for yy in (-.36, .36):
                g199_plank(mb, R, (xx, yy, .43), (.10, .10, .80), KWOOD, 2, bev=.014)
                for z, h in ((.055, .11), (.73, .08)): g199_iron(mb, R, xx, yy, z, .12, .12, h)
                g199_stud(mb, xx, yy-.062, .73); g199_stud(mb, xx, yy-.062, .06)
        for z in (.12, .75): g199_plank(mb, R, (x, -.37, z), (.38, .05, .09), KWOOD2)
        g199_plank(mb, R, (x, -.357, .435), (.34, .02, .52), ABLUE, 2, bev=.004)
        for dx in (-.14, .14):
            for z in (.21, .66): g199_stud(mb, x+dx, -.37, z, .012)
        with put(mb, s_*.90, 0, 0, s_*90):                                                          # fianco: cassetto e specchiatura
            g199_plank(mb, R, (0, -.005, .60), (.58, .02, .22), ABLUE, bev=.004); g199_plank(mb, R, (0, -.015, .30), (.58, .04, .24), KWOOD)
            g199_handle(mb, R, 0, -.038, .31, .15)
    g199_plank(mb, R, (0, .31, .48), (.86, .04, .70), G199_DARK)                                    # schienale del vano gambe
    g199_plank(mb, R, (0, .285, .48), (.70, .015, .48), ABLUE, bev=.003)
    for x, w in ((-.69, .60), (.69, .60)): g199_plank(mb, R, (x, -.01, .83), (w, .86, .08), KWOOD, 1, bev=.016)
    g199_plank(mb, R, (0, -.36, .755), (.82, .08, .17), KWOOD); g199_handle(mb, R, 0, -.402, .765, .26)
    g199_ring(mb, -.44, -.43, .66, .042)
    with put(mb, 0, -.42, .875, 0, 20):                                                             # piano inclinato
        for i in range(L3(4, 4, 1)):
            n = L3(4, 4, 1); g199_plank(mb, R, (0, .72*(i+.5)/n, -.02), (.98, .72/n-.006, .05), KWOOD, 0, bev=.007)
        g199_plank(mb, R, (0, .015, .018), (1.02, .045, .045), KWOOD2)
        for xx in (-.50, .50): g199_plank(mb, R, (xx, .37, .01), (.07, .76, .09), KWOOD2, 1)
        g199_sheet(mb, .05, .34, .008, .30, .40, -8)
        with tint(mb, KIRON): rod(mb, R, (-.24, .18, .022), (-.13, .42, .022), .012)
        with tint(mb, KGOLD): rod(mb, R, (-.13, .42, .022), (-.112, .46, .020), .008)
    for xx in (-.50, .50):                                                                          # spalle piene sotto il piano
        with tint(mb, KWOOD2):
            p = [(xx-.03, -.40, .86), (xx-.03, .26, .86), (xx-.03, .26, 1.09), (xx+.03, -.40, .86), (xx+.03, .26, .86), (xx+.03, .26, 1.09)]
            for f in ((0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4)):
                mb.add([p[i] for i in f], [tuple(range(len(f)))], [uv(PLASTER, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))[:len(f)]], [.8]*len(f), smooth=False)
    g199_plank(mb, R, (0, .34, .98), (1.04, .20, .24), G199_DARK)                                   # alzata
    g199_plank(mb, R, (0, .34, 1.14), (1.14, .25, .07), KWOOD, bev=.016)
    for z, x, w in ((.93, .70, .34), (1.05, .72, .28)):                                             # cassettini a gradino a destra
        g199_plank(mb, R, (x, .26, z), (w, .28, .115), KWOOD2); g199_plank(mb, R, (x, .115, z), (w-.04, .015, .085), KWOOD)
        g199_ring(mb, x, .095, z-.012, .025, KGOLD, .006)
    for x, y, z in ((-.36, .33, 1.175), (.72, -.10, .87)):                                          # calamai
        with put(mb, x, y, z):
            with tint(mb, KIRON): lathe(mb, [(.055, 0, .8), (.06, .05, 1.1), (.035, .075, .9), (.038, .09, 1), (0, .09, .4)], IRON, n=L3(10, 7, 5))
            with tint(mb, KGOLD): lathe(mb, [(.040, .082, .9), (.044, .095, 1.15), (.028, .098, .8)], PLASTER, n=L3(10, 7, 5))
    for i in range(L3(7, 4, 2)):                                                                    # risma
        n = L3(7, 4, 2); g199_sheet(mb, -.74+R.uniform(-.012, .012), .02+R.uniform(-.012, .012), .87+.085*(i+1)/n-.006, .28, .34, R.uniform(-4, 4))
        with tint(mb, '#D9C9A6'): cut_box(mb, -.875, -.605, -.14, .18, .87+.085*(i+1)/n-.012, .085/n-.008, 1, .002)
    scroll(mb, R, -.68, -.29, .87, .34, .042, 14)
    with put(mb, -.34, .33, 1.175):                                                                 # lume
        with tint(mb, KIRON): lathe(mb, [(.075, 0, .8), (.078, .035, 1.1), (.045, .06, .9)], IRON, n=L3(10, 7, 5))
    with put(mb, -.34, .33, 1.235): lantern_box(mb, R, .055, .068, .17, KIRON)
    hidden_tuft(mb, R, 0, -1.0)
    return mb, [g199_box(-.93, .93, -.43, .45, 1.2)]

def hold_long_table(R):
    """Tavolata con due panche (tav. 198): piano di assi, cavalletti a piede largo, traverse passanti, angolari di ferro."""
    mb = MB()
    def trestle(x, y, top, d, L):
        for xx in (-L, L):
            g199_plank(mb, R, (x+xx, y, .05), (.13, d+.10, .10), KWOOD2, 1, bev=.022)
            g199_plank(mb, R, (x+xx, y, top-.035), (.11, d, .07), KWOOD2, 1, bev=.015)
            for yy in ((-d*.28, d*.28) if d > .4 else (0,)):
                g199_plank(mb, R, (x+xx, y+yy, top/2), (.10, .11 if d > .4 else .16, top-.1), KWOOD, 2)
                g199_iron(mb, R, x+xx, y+yy, .13, .115, (.125 if d > .4 else .175), .055)
            for yy in (-1, 1): g199_iron(mb, R, x+xx, y+yy*(d/2+.02), .05, .145, .065, .075)
            if d > .4: g199_plank(mb, R, (x+xx, y, top*.42), (.08, d*.62, .09), KWOOD2, 1)
        g199_plank(mb, R, (x, y, top*.34), (2*L+.24, .07, .10), KWOOD2)
        for s_ in (-1, 1): g199_plank(mb, R, (x+s_*(L+.11), y, top*.34), (.035, .11, .14), KWOOD)
    for i in range(4): g199_plank(mb, R, (0, -.39+.26*i, .755), (2.9+R.uniform(-.02, .02), .252, .075), KWOOD, 0, bev=.012)
    for x in (-1.40, 1.40): g199_plank(mb, R, (x, 0, .70), (.07, .98, .05), KWOOD2, 1)
    trestle(0, 0, .72, .72, 1.12)
    for s_ in (-1, 1):
        y = s_*.80
        for i in range(2): g199_plank(mb, R, (0, y-.085+.17*i, .44), (2.7, .165, .075), KWOOD, 0, bev=.014)
        trestle(0, y, .405, .30, 1.10)
    hidden_tuft(mb, R, 0, -1.0)
    return mb, [g199_box(-1.46, 1.46, -.52, .52, .79), g199_box(-1.36, 1.36, -.97, -.63, .48), g199_box(-1.36, 1.36, .63, .97, .48)]

def hold_drawer_cabinet(R):
    """Schedario (tav. 198): zoccolo, lesene e cappello di pietra, dodici cassetti blu col cartellino e un cassettone in basso."""
    mb = MB()
    g199_plank(mb, R, (0, .02, .74), (.86, .50, 1.20), G199_DARK, 2)
    with tint(mb, KSTONE):
        cut_box(mb, -.53, .53, -.33, .33, .14, .14)
        cut_box(mb, -.54, .54, -.34, .34, 1.46, .11, 1.05)
        for x in (-.44, .44):
            for y in (-.26, .26):
                cut_box(mb, x-.055, x+.055, y-.055, y+.055, 1.35, 1.21)
                cut_box(mb, x-.07, x+.07, y-.07, y+.07, .26, .12)
    for x in (-.44, .44):
        for z in (.20, 1.30):
            g199_iron(mb, R, x, -.265, z, .15, .13, .08)
            for dx in (-.04, .04): g199_stud(mb, x+dx, -.332, z, .014, KSTONE)
    for r_ in range(4):
        z = .60+.19*r_
        for k in range(3):
            x = -.248+.248*k
            g199_plank(mb, R, (x, -.248, z), (.232, .05, .172), KWOOD, bev=.008)
            if C.lod == 2: continue
            g199_plank(mb, R, (x, -.277, z), (.185, .012, .125), ABLUE, bev=.002)
            g199_iron(mb, R, x, -.286, z+.022, .115, .006, .064, KGOLD)
            g199_iron(mb, R, x, -.290, z+.022, .09, .006, .042, KPAPER)
            g199_stud(mb, x, -.283, z-.042, .022)
    g199_plank(mb, R, (0, -.253, .33), (.73, .05, .30), KWOOD, bev=.012)
    g199_iron(mb, R, 0, -.282, .34, .17, .008, .08, KGOLD); g199_iron(mb, R, 0, -.287, .34, .135, .006, .05, KPAPER)
    hidden_tuft(mb, R, 0, -1.0)
    return mb, [g199_box(-.54, .54, -.34, .34, 1.46)]

def g199_crate(mb, R, x, z, w, d, h, rz, label=True, wax=False):
    """Cassa della tav. 199: assi orizzontali, cantonali di ferro chiodati, maniglia, cartellino."""
    with put(mb, x, 0, z, rz):
        g199_plank(mb, R, (0, 0, h/2), (w-.06, d-.06, h-.04), G199_DARK)
        n = L3(3, 3, 1)
        for s_ in (-1, 1):
            for i in range(n):
                zz = h*(i+.5)/n
                g199_plank(mb, R, (0, s_*(d/2-.018), zz), (w-.02, .03, h/n-.008), KWOOD, bev=.006)
                g199_plank(mb, R, (s_*(w/2-.018), 0, zz), (.03, d-.02, h/n-.008), KWOOD, 1, bev=.006)
            g199_iron(mb, R, s_*w*.34, -d/2-.002, h/2, .045, .012, h)
        m = L3(4, 3, 1)
        for i in range(m): g199_plank(mb, R, (0, -d/2+d*(i+.5)/m, h-.012), (w-.02, d/m-.008, .028), KWOOD2 if i % 2 else KWOOD, bev=.006)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = sx*(w/2-.035), sy*(d/2-.035)
                g199_iron(mb, R, cx, cy, h/2, .08, .08, h-.02, KWOOD2)
                for zz in (.045, h-.045):
                    g199_iron(mb, R, cx, cy, zz, .11, .11, .095)
                    for dx in (-.026, .026): g199_stud(mb, cx+dx, sy*(d/2+.020), zz, .012, '#7A7D88', 0 if sy < 0 else 180)
        if label: g199_iron(mb, R, -w*.14, -d/2-.010, h*.52, w*.26, .008, h*.34, KPAPER)
        g199_handle(mb, R, w*.20, -d/2-.012, h*.55, .13)
        if wax: g199_seal_cord(mb, w*.10, -d/2-.03, h-.04, .16, .048)

def hold_crate_stack(R):
    """Tre casse dell'Archivio una sull'altra, sempre piu' piccole (tav. 199)."""
    mb = MB()
    g199_crate(mb, R, 0, 0, 1.05, .74, .52, -3)
    g199_crate(mb, R, -.03, .52, .88, .64, .46, 4)
    g199_crate(mb, R, .01, .98, .70, .54, .40, -5, wax=True)
    hidden_tuft(mb, R, 0, -1.0)
    return mb, [g199_box(-.54, .54, -.39, .39, .98), g199_box(-.36, .36, -.29, .29, 1.38)]

def g199_tube(mb, R, x, y, z, L, r, col, rz, scroll_=False, strap=True):
    """Astuccio coricato lungo X: corpo, ghiere di ferro chiodate, bocca scura o rotolo che sporge, tracolla e sigillo."""
    with put(mb, x, y, z+r*1.1, rz):
        with put(mb, 0, 0, 0, 0, 0, 90):
            n = L3(18, 11, 7)
            with tint(mb, col): lathe(mb, [(r*.96, -L/2, .8), (r, -L*.2, 1.05), (r, L*.2, 1), (r*.96, L/2, .8)], PLASTER, n=n)
            for s_ in (-1, 1):
                for a, w in ((L/2-.035, .07), (L/2-.16, .035)):
                    with put(mb, 0, 0, s_*a), tint(mb, KIRON): lathe(mb, [(r*1.0, -w/2, .7), (r*1.1, -w*.35, 1.15), (r*1.1, w*.35, 1), (r*1.0, w/2, .7)], IRON, n=n)
                with put(mb, 0, 0, s_*L/2):
                    if scroll_:
                        with tint(mb, KPAPER): lathe(mb, [(r*.72, -.01, .9), (r*.72, s_*.09, 1.05), (r*.3, s_*.095, .75), (0, s_*.09, .6)] if s_ < 0 else [(r*.72, -.01, .9), (r*.72, .02, 1), (0, .02, .6)], PLASTER, n=n)
                    else:
                        with tint(mb, '#1D1714'): lathe(mb, [(r*.96, 0, .9), (r*.6, -s_*.02, .6), (0, -s_*.02, .4)], PLASTER, n=n)
        if strap and C.lod < 2:
            pts = [Vector((-L*.34, -r*.95, r*.4)), Vector((-L*.15, -r*1.25, -r*.35)), Vector((L*.1, -r*1.3, -r*.6)), Vector((L*.32, -r*.95, r*.3))]
            cord(mb, pts, .016, G199_LEATHER)
            g199_iron(mb, R, L*.1, -r*1.32, -r*.6, .065, .02, .05, KGOLD)
        g199_seal_cord(mb, L*.30, -r*1.1, 0, r*.55, .034)

def g199_sack(mb, R, x, y, prof, col, sx=1., sy=1., rz=0, patch=None):
    with put(mb, x, y, 0, rz):
        o = mb.M.copy(); mb.M = o @ Matrix.Diagonal((sx, sy, 1, 1))
        with tint(mb, col): lathe(mb, prof, PLASTER, n=L3(20, 12, 7), wob=.09, seed=R.randrange(99))
        mb.M = o
        if patch and C.lod < 2:
            px, pr, pz = patch
            g199_iron(mb, R, px, -pr*sy-.006, pz, .09, .014, .09, '#9A8768')

def hold_scroll_tubes_sacks(R):
    """Astucci da rotoli, due sacchi legati e una bisaccia blu (tav. 199)."""
    mb = MB()
    g199_tube(mb, R, -.42, .16, 0, .96, .12, ABLUE, 8)
    g199_tube(mb, R, -.55, -.16, 0, .58, .078, KWOOD, 17)
    g199_tube(mb, R, -.17, -.36, 0, .36, .058, '#77828A', 30, True, False)
    g199_sack(mb, R, .43, .10, [(0, 0, .6), (.19, .005, .7), (.245, .09, .95), (.23, .26, 1.05), (.16, .43, 1), (.065, .52, .85), (.05, .545, .6), (.085, .62, 1.05), (.10, .65, .9), (0, .61, .5)], G199_SACK, 1, .85, 0, (-.06, .24, .24))
    with put(mb, .43, .10, 0):
        wrap(mb, 0, 0, .535, .056, 2, AWAX)
    g199_seal_cord(mb, .45, .10-.175, .50, .14, .036)
    g199_sack(mb, R, .72, -.17, [(0, 0, .6), (.19, .005, .7), (.235, .07, .95), (.20, .17, 1.05), (.10, .235, 1), (.045, .26, .7), (.07, .30, 1), (0, .28, .5)], G199_SACKB, 1.05, .9, -8, (.05, .23, .10))
    if C.lod < 2: cord(mb, [Vector(p) for p in ((.72, -.22, .265), (.60, -.34, .18), (.52, -.40, .012), (.62, -.45, .012))], .009, G199_LEATHER)
    with put(mb, .16, -.30, 0, -12):                                                                # bisaccia
        g199_plank(mb, R, (0, 0, .14), (.34, .15, .27), ABLUE, bev=.045)
        g199_plank(mb, R, (0, -.014, .235), (.36, .175, .11), '#2C4A7A', bev=.035)
        g199_plank(mb, R, (0, -.095, .17), (.35, .016, .06), '#2C4A7A', bev=.005)
        for x in (-.095, .095):
            g199_iron(mb, R, x, -.108, .17, .032, .012, .21, G199_LEATHER)
            g199_iron(mb, R, x, -.118, .11, .046, .012, .035, KGOLD)
        g199_iron(mb, R, 0, -.11, .165, .05, .016, .06, KGOLD)
        if C.lod < 2:
            cord(mb, [Vector(p) for p in ((-.17, 0, .23), (-.25, -.02, .10), (-.27, -.08, .014), (-.14, -.17, .014), (.10, -.16, .014), (.22, -.05, .05), (.17, 0, .22))], .014, G199_LEATHER)
    hidden_tuft(mb, R, 0, -1.0)
    return mb, [g199_box(-.90, .08, .0, .34, .27), g199_box(.20, .66, -.10, .31, .62), g199_box(.50, .97, -.38, .04, .28)]

GOODS199 = {'hold_clerk_desk': hold_clerk_desk, 'hold_long_table': hold_long_table, 'hold_drawer_cabinet': hold_drawer_cabinet, 'hold_crate_stack': hold_crate_stack, 'hold_scroll_tubes_sacks': hold_scroll_tubes_sacks}
