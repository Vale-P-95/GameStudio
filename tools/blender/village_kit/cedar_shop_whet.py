# ---- nuclei a ovest di Cedar Deep, tavole di dettaglio approvate il 24/12
# Officina dell'affilatore: tettoia di scandole a una falda, mola a ruota con vasca, banco, rastrelliere di lame, asce e seghe. Prefisso cw_.
CW_WOOD, CW_DARK, CW_PALE, CW_LEATHER = '#8A4A26', '#5E301A', '#D9A060', '#6E3E28'
CW_STEEL, CW_IRON, CW_GRIT, CW_WHET = '#8C939C', '#4A4644', '#8A8680', '#8E9078'
CW_HANDLE = ('#9C5A30', '#8A4A26', '#A8642E')
def cw_chain(mb, a, b, r=.011):
    """Catena: maglie alternate sui due piani."""
    a, b = Vector(a), Vector(b); n = max(2, round((b-a).length/.11))
    if C.lod: cord(mb, [a, b], r*1.5, CW_IRON); return
    n = max(2, round(n*.7))
    for i in range(n): cp_loop(mb, a.lerp(b, (i+.5)/n), .026, .046, r, CW_IRON, k=4, plane='xz' if i % 2 else 'yz')
def cw_blade(mb, R, x, y, z, L, kind=0):
    """Attrezzo appeso per l'anello: 0 coltello, 1 lima, 2 raschietto, 3 sega; z = punto di aggancio."""
    if C.lod == 2:
        with tint(mb, CW_STEEL): plank(mb, R, (x, y, z-L/2), (.13 if kind == 3 else .07, .02, L))
        return
    cp_loop(mb, (x, y, z-.03), .028, .04, .008, CW_IRON, k=4, plane='xz')
    if kind == 3:                                                                                 # sega: dorso dritto, denti a destra
        teeth = [(-.06, -.20), (.055, -.20)]; n = L3(10, 6, 4); s = (L-.24)/n
        for i in range(n): teeth += [(.06+.04*(1-i/n)+.035, -.20-s*(i+.8)), (.06+.04*(1-i/n)-.012, -.20-s*(i+1))]
        cc_plate(mb, R, teeth+[(-.02, -L), (-.065, -L+.03)], x, y, z, CW_STEEL, .012)
        with tint(mb, CW_WOOD): plank(mb, R, (x, y, z-.14), (.15, .05, .15), long=2, bev=.025)
        return
    g = .17 if L > .4 else .13
    with sr_coarse(): cc_beam(mb, R, (x, y, z-.06), (x, y, z-.06-g), .028, R.choice(CW_HANDLE), seg=1)
    z0 = -.06-g; l = L+z0; w = (.045, .026, .065)[kind]
    pts = [(-w, z0), (w, z0), (w*1.05, z0-l*.7), (0, z0-l), (-w*.75, z0-l*.86)] if kind == 0 else [(-w, z0), (w, z0), (w*.55, z0-l), (-w*.55, z0-l)] if kind == 1 else [(-.02, z0), (.02, z0), (.02, z0-l*.62), (w, z0-l*.68), (w*.8, z0-l), (-w*.8, z0-l*.92), (-w, z0-l*.7), (-.02, z0-l*.62)]
    cc_plate(mb, R, pts, x, y, z, (CW_STEEL, '#6E747C', '#7C848C')[kind], .016)
def cw_axe(mb, R, x, y, z, L, a=0.):
    """Scure piantata o appoggiata: manico dal ferro in su, inclinato di a gradi nel piano XZ."""
    with put(mb, x, y, z, 0, 0, a):
        root(mb, R, [(0, 0, -.02), (.02, 0, L*.35), (-.015, 0, L*.7), (.02, 0, L)], .034, .038, R.choice(CW_HANDLE), .1)
        cc_plate(mb, R, [(-.06, -.04), (.07, -.04), (.07, .07), (-.06, .07), (-.17, .15), (-.22, .03), (-.19, -.11), (-.06, -.02)], 0, 0, .05, CW_IRON, .06)
        cc_plate(mb, R, [(-.17, .15), (-.22, .03), (-.19, -.11), (-.245, -.11), (-.285, .03), (-.23, .15)], 0, 0, .05, CW_STEEL, .022)
def cw_tub(mb, R, x, y, z, r, h, water=False):
    """Barile: doghe e due cerchi; acqua in cima se richiesto."""
    with put(mb, x, y, z):
        n = L3(11, 8, 6)
        with tint(mb, R.choice(('#8E4A26', '#7C3E22', '#98522A'))): lathe(mb, [(0, 0, .5), (r*.84, 0, .6), (r, h*.28, .95), (r*1.04, h*.52, 1.05), (r*.95, h*.82, 1.), (r*.88, h, .9), (r*.74, h, 1.15), (r*.72, h*.86, .45)], W_PAINT[1], n=n, rep=4)
        with tint(mb, CW_IRON):
            for q, k in ((.2, .97), (.78, .975)) if C.lod < 2 else (): lathe(mb, [(r*k, h*q-.028, .8), (r*k+.018, h*q, 1.3), (r*k, h*q+.028, .9)], PLASTER, n=n)
        with tint(mb, '#4E8C9A' if water else '#3A2416'): lathe(mb, [(r*.74, h*.87, .9), (r*.4, h*.875, 1.25), (0, h*.875, 1.1)], PLASTER, n=n)
def cw_crate(mb, R, x, y, z, w, d, h, rz=0.):
    """Cassa aperta di pietre da affilare."""
    with put(mb, x, y, z, rz), sr_coarse():
        if C.lod == 2:
            with tint(mb, '#8A4C26'): plank(mb, R, (0, 0, h/2), (w, d, h))
            with tint(mb, CW_WHET): plank(mb, R, (0, 0, h+.03), (w*.7, d*.7, .07))
            return
        with tint(mb, '#8A4C26'):
            for k in (.27, .75):
                for sg in (-1, 1): plank(mb, R, (0, sg*d/2, h*k), (w, .035, h*.44)); plank(mb, R, (sg*w/2, 0, h*k), (.035, d-.04, h*.44), long=1)
        with tint(mb, CW_DARK):
            for sx in (-1, 1):
                for sy in (-1, 1): plank(mb, R, (sx*w/2, sy*d/2, h/2), (.065, .065, h+.03), long=2)
            plank(mb, R, (0, 0, .03), (w, d, .05))
        for i in range(3):
            with tint(mb, R.choice((CW_WHET, '#7E8274', '#9A9886'))): plank(mb, R, ((i-1)*w*.27, R.uniform(-.03, .03), h+.015), (w*.19, d*.78, .11), Matrix.Rotation(R.uniform(-.12, .12), 4, 'Z') @ Matrix.Rotation(R.uniform(.22, .42), 4, 'X'), long=1, bev=.022)
def cw_grindstone(mb, R, x, y, zt):
    """Mola a ruota su due cavalletti, con manovella e vasca d'acqua; zt = piano del banco."""
    r, t, zc = .37, .17, zt+.43
    with put(mb, x, y, 0, 14):
        with put(mb, 0, 0, zc, 0, 90):
            with tint(mb, CW_GRIT): lathe(mb, [(0, -t*.4, .8), (r*.26, -t*.4, .65), (r*.3, -t*.5, 1.1), (r*.92, -t*.5, .95), (r, -t*.34, 1.15), (r, t*.34, .8), (r*.92, t*.5, .9), (0, t*.5, .8)], PLASTER, n=L3(24, 14, 9))
            if C.lod < 2:
                with tint(mb, '#66625E'): lathe(mb, [(r*.66, -t*.5-.002, .9), (r*.62, -t*.5-.004, .75), (r*.58, -t*.5-.002, .9)], PLASTER, n=L3(24, 14, 9))
        with tint(mb, CW_IRON):
            log(mb, R, (0, -.26, zc), (0, .24, zc), .035, wob=0, seg=1)
            for sy in (-1, 1):
                with put(mb, 0, sy*t*.5, zc, 0, 90 if sy < 0 else -90): lathe(mb, [(.095, 0, .9), (.085, .03, 1.2), (0, .04, 1.)], PLASTER, n=L3(10, 7, 5))
        for sy in (-.17, .17):                                                                     # cavalletti a capra
            for sx in (-1, 1): cc_beam(mb, R, (sx*.30, sy, zt-.02), (sx*.045, sy, zc+.06), .045, '#9C5428', seg=1)
            cc_beam(mb, R, (-.20, sy, zt+.19), (.20, sy, zt+.19), .032, CW_DARK, seg=1)
            with tint(mb, '#9C5428'): plank(mb, R, (0, sy, zc), (.16, .085, .14), bev=.025)
        cc_beam(mb, R, (0, -.25, zc), (-.14, -.26, zc-.14), .024, CW_IRON, seg=1); cc_beam(mb, R, (-.14, -.24, zc-.14), (-.14, -.40, zc-.14), .030, CW_PALE, seg=1)
    # vasca di raccolta sotto la ruota, davanti
    with put(mb, x+.08, y-.08, zt, 4):
        with tint(mb, '#76746E'):
            plank(mb, R, (0, 0, .02), (.82, .46, .04))
            for sg in (-1, 1): plank(mb, R, (0, sg*.23, .065), (.86, .055, .13), bev=.018); plank(mb, R, (sg*.41, 0, .065), (.055, .42, .13), long=1, bev=.018)
        with tint(mb, '#4E8C9A'): mb.add([Vector((-.39, -.21, .085)), Vector((.39, -.21, .085)), Vector((.39, .21, .085)), Vector((-.39, .21, .085))], [(0, 1, 2, 3)], [uv(PLASTER, *q) for q in ((.3, .3), (.7, .3), (.7, .7), (.3, .7))], [1.25, 1.1, .8, .95], smooth=False)
def cc_stone_lite(mb, R, *a, **k):
    with sr_coarse(): cc_stone(mb, R, *a, **k)
def cw_cart(mb, R, x, y, rz):
    """Mola piccola su un carretto a due ruote: telaio con le stanghe (+Y), vasca e manovella."""
    with put(mb, x, y, 0, rz), sr_coarse():
        if C.lod == 2:
            for sx in (-1, 1):
                with put(mb, sx*.29, -.08, .23, 0, 0, 90), tint(mb, '#7A4626'): lathe(mb, [(0, -.03, .8), (.23, -.03, 1.), (.23, .03, .9), (0, .03, .8)], PLASTER, n=6)
                cc_beam(mb, R, (sx*.20, -.42, .34), (sx*.24, .72, .50), .035, CW_WOOD, seg=1)
            with put(mb, 0, -.08, .66, 0, 90), tint(mb, CW_GRIT): lathe(mb, [(0, -.07, .8), (.245, -.05, 1.1), (.245, .05, .9), (0, .07, .8)], PLASTER, n=8)
            with tint(mb, '#9C5428'): plank(mb, R, (0, -.08, .50), (.30, .30, .30))
            return
        for sx in (-1, 1):
            with put(mb, sx*.29, -.08, .23, 90):
                with tint(mb, '#7A4626'): wheel(mb, R, .19, .06)
            cc_beam(mb, R, (sx*.20, -.42, .34), (sx*.20, .36, .34), .035, CW_WOOD, seg=1)
            cc_beam(mb, R, (sx*.20, .34, .34), (sx*.24, .72, .50), .028, CW_PALE, seg=1)
            cc_beam(mb, R, (sx*.19, .26, .34), (sx*.22, .32, -.02), .032, CW_DARK, seg=1)
            if C.lod < 2:
                for sy in (-1, 1): cc_beam(mb, R, (sx*.13, -.08+sy*.20, .34), (sx*.11, -.08, .66), .030, '#9C5428', seg=1)
        cc_beam(mb, R, (-.30, -.08, .23), (.30, -.08, .23), .025, CW_IRON, seg=1)
        for sy in (-.40, .30):
            with tint(mb, CW_DARK): plank(mb, R, (0, sy, .34), (.44, .07, .06))
        with put(mb, 0, -.08, .66, 0, 90):
                with tint(mb, CW_GRIT): lathe(mb, [(0, -.06, .8), (.21, -.075, .9), (.245, -.04, 1.15), (.245, .04, .85), (.21, .075, .9), (0, .06, .8)], PLASTER, n=L3(18, 12, 8))
        cc_beam(mb, R, (-.17, -.08, .66), (.17, -.08, .66), .028, CW_IRON, seg=1)
        cc_beam(mb, R, (.17, -.08, .66), (.19, .03, .56), .020, CW_IRON, seg=1); cc_beam(mb, R, (.19, .03, .56), (.30, .03, .56), .024, CW_PALE, seg=1)
        with tint(mb, '#76746E'): plank(mb, R, (0, -.08, .39), (.24, .50, .05))
        with tint(mb, '#4E8C9A'): plank(mb, R, (0, -.08, .418), (.19, .45, .012), bev=0)
def cw_extras(mb, R, XL, XR):
    """Rastrelliera di scuri e lame sul fianco sinistro, catasta di legna sul destro, corde."""
    with sr_coarse():
        for z in (1.86, .62): cc_beam(mb, R, (XL-.15, -.20, z), (XL-.15, .84, z), .045, CW_WOOD, seg=1)
        for y in (-.18, .80): cc_beam(mb, R, (XL-.16, y, -.05), (XL-.16, y, 2.02), .045, CW_DARK, seg=1)
        for i, (y, L) in enumerate(((.02, .80), (.34, .70), (.64, .62))):
            with put(mb, XL-.22, y, 0, -90):
                if C.lod < 2: cc_axe_hung(mb, R, 0, 0, 1.80, L, i < 2)
                else: cc_plate(mb, R, [(-.2, 1.9), (.05, 1.85), (.05, 1.73), (-.2, 1.68)], 0, 0, 0, CW_IRON, .05); cc_beam(mb, R, (0, 0, 1.8), (0, 0, 1.8-L), .032, CW_WOOD, seg=1)
            if C.lod < 2:
                with put(mb, XL-.21, y+.16, 0, -90): cw_blade(mb, R, 0, 0, .66, .50, i % 2)
        for row, (n_, z) in enumerate(((5, .21), (4, .335), (3, .46))):                             # legna spaccata
            for i in range(n_ if C.lod < 2 else 1):
                y = -.05+.16*i+.08*row if C.lod < 2 else .32
                cc_beam(mb, R, (XR+.07, y, z), (XR+.46+R.uniform(-.03, .03), y, z), .078 if C.lod < 2 else .16, R.choice(('#C08A50', '#A8642E', '#D9A060')), seg=1)
        for x, y, z, plane, rx, rz_ in ((XR+.02, YF_W-.12, 1.36, 'xz', .11, .21), (-1.40, -1.40, .15, 'xy', .17, .15)):
            for k in range(L3(3, 2, 1)): cp_loop(mb, (x, y-.01*k, z+(.035*k if plane == 'xy' else .02*k)), rx-.012*k, rz_-.014*k, .016, CC_ROPE, k=L3(12, 8, 6), plane=plane)
YF_W = -.30
def forest_whet_shop(R):
    """Officina dell'affilatore: stanzino con la porta socchiusa, parete degli attrezzi, banco con la mola, rastrelliere sporgenti, ceppo e barili."""
    mb = MB(); F = .13; XL, XP, XR = -1.45, -.64, 1.32; YF, YB = -.30, .86
    ye0, ye1, ze0, ze1 = -.70, 1.14, 2.60, 3.28
    zf = lambda y: lerp(ze0, ze1, (y-ye0)/(ye1-ye0))
    # pianale di assi e bordo di lastre
    with sr_coarse(): deck(mb, R, XL-.12, XR+.20, -1.18, YB+.08, F-.035, along='y')
    for y in (-1.20, YB+.08): cc_beam(mb, R, (XL-.18, y, .06), (XR+.26, y, .06), .065, CW_DARK, seg=2)
    x = -1.62
    if C.lod == 2: cc_stone_lite(mb, R, (0, -1.34, .045), (3.3, .24, .13), 0); x = 2.
    while x < 1.55:
        w = R.uniform(.34, .54); w = min(w, 1.68-x); cc_stone_lite(mb, R, (x+w/2, -1.34+R.uniform(-.02, .02), .045), (w-.03, .24, .13), R.uniform(-4, 4), col=R.choice(('#8A8078', '#9A9086', '#7A726C'))); x += w
    for y in (-1.02, -.64, -.26, .12, .50) if C.lod < 2 else ():
        cc_stone_lite(mb, R, (XR+.34, y, .045), (.22, .36, .12), R.uniform(-5, 5), col=R.choice(('#8A8078', '#7A726C')))
    # montanti, architravi, saette
    for x, y in ((XL, YF), (XP, YF), (XR, YF), (XL, YB), (XP, YB), (XR, YB)):
        cc_beam(mb, R, (x, y, F-.08), (x, y, zf(y)-.07), .095 if x != XP else .08, CW_WOOD, seg=2)
    for y in (YF, YB): cc_beam(mb, R, (XL-.22, y, zf(y)-.14), (XR+.22, y, zf(y)-.14), .09, CW_DARK)
    for x in (XL, XP, XR) if C.lod < 2 else ():
        cc_beam(mb, R, (x, ye0+.14, zf(ye0+.14)-.10), (x, ye1-.06, zf(ye1-.06)-.10), .065, CW_DARK)
    for x, sg in ((XL, 1), (XP, 1), (XR, -1)): cc_beam(mb, R, (x, YF-.02, 1.95), (x+sg*.34, YF-.02, zf(YF)-.18), .042, CW_DARK, seg=1)
    wrap(mb, XL, YF, 2.20, .11, 2); wrap(mb, XR, YF, 2.22, .11, 2)
    # pareti: fondo, fianco sinistro, tramezzo, fianco destro
    with sr_coarse():
        cc_boards(mb, R, XL, XR, YB, F, zf(YB)-.14, col=('#7A4022', '#8A4A28', '#6E3820'), w=.30)
        cc_boards(mb, R, YF, YB, XL, F, lambda y: zf(y)-.12, along='y', w=.30)
        cc_boards(mb, R, YF+.04, YB, XP, F, lambda y: zf(y)-.12, along='y', w=.31, col=('#9A5630', '#8A4A28'))
        cc_boards(mb, R, .30, YB, XR, F, lambda y: zf(y)-.12, along='y', w=.30)
    # facciata dello stanzino: stipiti, travatura e porta aperta verso fuori
    hd = F+1.86
    cc_boards(mb, R, XL, XL+.09, YF, F, hd); cc_boards(mb, R, XP-.09, XP, YF, F, hd); cc_boards(mb, R, XL, XP, YF, hd, zf(YF)-.14, w=.2)
    cc_beam(mb, R, (XL, YF-.05, hd+.02), (XP, YF-.05, hd+.02), .06, CW_WOOD, seg=1)
    with put(mb, XL+.10, YF-.05, F+.02, -34):
        for i in range(4):
            with tint(mb, R.choice(('#9C5830', '#8A4A28'))): plank(mb, R, (.078+.155*i, 0, .90), (.150, .055, 1.78), long=2, bev=.014)
        with tint(mb, CW_DARK):
            for z in (.28, 1.48): plank(mb, R, (.31, -.04, z), (.60, .035, .11))
            plank(mb, R, (.31, -.038, .88), (.11, .03, 1.28), Matrix.Rotation(.40, 4, 'Y'), long=2)
        with tint(mb, CW_IRON):
            for z in (.28, 1.48): plank(mb, R, (.15, -.062, z), (.30, .012, .045))
            cp_loop(mb, (.53, -.065, .95), .035, .05, .011, CW_IRON, k=L3(10, 7, 5), plane='xz')
    # tetto a una falda
    X0, X1 = -1.76, 1.52
    f = lambda u, v: Vector((lerp(X0, X1, u), lerp(ye0, ye1, v), lerp(ze0, ze1, v)-.04*math.sin(math.pi*v)))
    f0 = len(mb.f); cc_shingles(mb, R, f, .27, .30); f1 = len(mb.f)-L3(6, 4, 2)*2                 # senza la fodera
    ax = sr_slope(f(.5, 0), f(.5, 1))
    sr_skin(mb, f0, f1, "cedar_shakes", None, 1.3, ax, keep=lambda c: not (c.x < -.55 and c.y < .45))
    sr_skin(mb, f0, f1, "cedar_shakes", "muschio", 1.3, ax, keep=lambda c: c.x < -.55 and c.y < .45)
    cc_beam(mb, R, f(0, 0)+Vector((-.03, .02, -.07)), f(1, 0)+Vector((.03, .02, -.07)), .055, CW_DARK)
    for u in (0, 1): cc_beam(mb, R, f(u, -.01)+Vector((0, 0, .02)), f(u, 1)+Vector((0, 0, .02)), .075, '#A0602E')
    cc_beam(mb, R, (X0-.12, ye1, ze1+.05), (X1+.12, ye1, ze1+.05), .095, '#B06A32')
    for x in (X0+.03, X1-.03):                                                                     # travetti di testa che sporgono
        with tint(mb, CW_DARK): plank(mb, R, (x, ye1-.02, ze1-.13), (.17, .20, .24), long=1, bev=.035)
    for _ in range(L3(7, 4, 0)):
        u, v = R.random(), R.random(); p = f(u, v); cushion(mb, R, p+Vector((0, 0, .03)), R.uniform(.05, .10), R.choice(('#5F6E2E', '#6E7C34')))
    for u, v in ((.80, .30),):                                                                     # una scandola sostituita con una lamiera
        a, b, c, d = f(u, v)+Vector((0, 0, .095)), f(u+.085, v)+Vector((0, 0, .095)), f(u+.085, v+.3)+Vector((0, 0, .06)), f(u, v+.3)+Vector((0, 0, .06))
        with tint(mb, '#7E828A'): mb.add([a, b, c, d], [(0, 1, 2, 3)], [uv(PLASTER, *q) for q in ((.3, .3), (.6, .3), (.6, .7), (.3, .7))], [1.1, 1., .85, .9], smooth=False)
    # parete degli attrezzi
    yw = YB-.10
    cc_beam(mb, R, (XP+.05, yw, 2.08), (XR-.05, yw, 2.08), .04, CW_DARK, seg=1)
    for x, L, k in ((.34, .62, 3), (.54, .52, 1), (.70, .66, 0), (.87, .72, 3), (1.05, .55, 2), (1.19, .46, 1)): cw_blade(mb, R, x, yw-.04, 2.08, L, k)
    for x, k in ((-.52, 1), (-.40, 0)): cw_blade(mb, R, x, yw-.04, 2.08, .44, k)
    cw_chain(mb, (-.34, yw-.03, 2.06), (-.12, yw-.03, 1.72)); cw_chain(mb, (.16, yw-.03, 2.06), (-.12, yw-.03, 1.72))
    with tint(mb, '#9C5A2E'): plank(mb, R, (-.04, YB-.17, 1.34), (1.06, .26, .055))
    for x in (-.46, .40): cc_beam(mb, R, (x, YB-.06, 1.13), (x, YB-.27, 1.31), .028, CW_DARK, seg=1)
    cw_tub(mb, R, .33, YB-.18, 1.37, .12, .28)
    for _ in range(L3(12, 6, 3)):
        with tint(mb, R.choice(('#E2AE6A', '#C9884C'))): plank(mb, R, (R.uniform(-.52, .12), YB-.17+R.uniform(-.09, .09), 1.38+R.uniform(0, .05)), (R.uniform(.05, .11), .03, .018), Matrix.Rotation(R.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(R.gauss(0, .4), 4, 'X'), bev=.003)
    # lanterna davanti alla parete, appesa all'architrave
    lantern(mb, R, .22, .12, 1.90); HANG.pop(); cw_chain(mb, (.22, .12, 2.06), (.22, .12, zf(.12)-.12), .008)
    for x, z in ((-.50, 1.78), (-.36, 1.94)):
        cw_chain(mb, (x, YF-.06, zf(YF)-.20), (x, YF-.06, z))
        with tint(mb, CW_IRON), put(mb, x, YF-.06, z-.09): lathe(mb, [(0, 0, .7), (.05, .02, 1.), (.062, .06, 1.15), (.035, .11, .9), (0, .12, .8)], PLASTER, n=L3(9, 6, 4))
    # rastrelliera sinistra: lime e raschietti
    yr = YF-.16
    cc_beam(mb, R, (-2.20, yr, 1.98), (XL+.12, yr, 2.02), .062, CW_WOOD)
    for x in (-2.15, XL-.08):
        with tint(mb, CW_IRON): plank(mb, R, (x, yr, 1.985 if x < -2 else 2.01), (.045, .14, .14), bev=.012)
    for x, L, k in ((-2.06, .52, 1), (-1.91, .68, 0), (-1.76, .74, 1), (-1.61, .46, 2)): cw_blade(mb, R, x, yr-.075, 1.96, L, k)
    # rastrelliera destra: scuri, lime lunghe e sega grande
    cc_beam(mb, R, (XR-.12, yr, 2.06), (2.20, yr, 1.96), .068, CW_WOOD)
    for x in (XR+.06, 2.14):
        with tint(mb, CW_IRON): plank(mb, R, (x, yr, 2.05 if x < 2 else 1.965), (.045, .15, .15), bev=.012)
    for i, (x, L) in enumerate(((1.66, .80), (1.88, .74))): cc_axe_hung(mb, R, x, yr-.12, 2.10-.012*i, L)
    for x, L, k in ((2.00, .62, 1),): cw_blade(mb, R, x, yr-.08, 2.02, L, k)
    cw_blade(mb, R, 2.13, yr-.085, 2.00, 1.02, 3)
    # grembiule di cuoio appeso al montante
    ya = YF-.135
    cc_plate(mb, R, [(-.09, 1.52), (.09, 1.52), (.11, 1.22), (.20, 1.10), (.23, .50), (.08, .43), (-.10, .47), (-.22, .52), (-.19, 1.10), (-.11, 1.22)], XL-.03, ya, 0, CW_LEATHER, .035)
    cc_plate(mb, R, [(-.12, .93), (.11, .94), (.10, .70), (-.11, .69)], XL-.03, ya-.022, 0, '#83492C', .018)
    for sg in (-1, 1): cord(mb, [Vector((XL-.03+sg*.08, ya, 1.50)), Vector((XL-.03+sg*.05, ya+.01, 1.66)), Vector((XL-.03, YF-.11, 1.74))], .014, '#4A2818')
    cord(mb, [Vector((XL-.22, ya-.02, 1.07)), Vector((XL-.03, ya-.04, 1.03)), Vector((XL+.17, ya-.02, 1.07))], .016, CC_ROPE)
    # banco
    bx0, bx1, by0, by1, zt = -.66, 1.50, -1.04, -.34, .93
    with tint(mb, '#A0602C'):
        for i in range(4): plank(mb, R, ((bx0+bx1)/2+R.uniform(-.01, .01), lerp(by0, by1, (i+.5)/4), zt-.05), (bx1-bx0+R.uniform(-.02, .03), (by1-by0)/4-.008, .10), bev=.016)
    with tint(mb, CW_DARK):
        for x in (bx0+.09, .30, bx1-.09):
            for y in (by0+.08, by1-.08): plank(mb, R, (x, y, (F+zt-.1)/2), (.12, .12, zt-.1-F), long=2, bev=.02)
        for y in (by0+.07, by1-.07): plank(mb, R, ((bx0+bx1)/2, y, zt-.16), (bx1-bx0-.06, .07, .11))
        plank(mb, R, ((.30+bx1)/2, (by0+by1)/2, .48), (bx1-.30-.06, by1-by0-.06, .055))
    cw_grindstone(mb, R, -.22, -.62, zt)
    cw_extras(mb, R, XL, XR)
    cw_cart(mb, R, 2.56, -.12, -8)
    for x, y, rx, ry, h in ((-1.62, -1.24, .44, .28, .07), (-.05, -1.30, .36, .18, .04), (1.90, -1.12, .30, .22, .05), (2.55, -.55, .34, .30, .03)): sr_shred(mb, R, x, y, rx, ry, h)
    # attrezzi sul banco
    for x, y, a, L in ((.55, -.82, 12, .46), (.86, -.55, -24, .40), (1.14, -.86, 68, .36), (.60, -.50, 82, .34)) if C.lod < 2 else ():
        with put(mb, x, y, zt+.02, a):
            cc_beam(mb, R, (-L/2, 0, 0), (-L*.08, 0, 0), .024, R.choice(CW_HANDLE), seg=1)
            with tint(mb, R.choice((CW_STEEL, '#6E747C'))): plank(mb, R, (L*.21, 0, -.004), (L*.58, .05, .018), bev=.006)
    with put(mb, .98, -.70, zt+.012, 160, 90): cc_plate(mb, R, [(-.26, -.03), (.20, -.05), (.20, .04), (-.26, .01)], 0, 0, 0, CW_STEEL, .012)
    if C.lod < 2:
        for i in range(9):                                                                          # denti del saracco appoggiato
            with tint(mb, CW_STEEL): plank(mb, R, (.80+.046*i, -.63-.016*i, zt+.014), (.022, .022, .01), Matrix.Rotation(.45, 4, 'Z'), bev=0)
    with put(mb, 1.20, -.66, zt+.04, -20):
        cc_beam(mb, R, (-.24, 0, 0), (.04, 0, 0), .026, '#9C5A30', seg=1)
        with tint(mb, CW_IRON): plank(mb, R, (.08, 0, .005), (.09, .17, .075), long=1, bev=.016)
    with tint(mb, CW_GRIT), put(mb, 1.30, -.44, zt): lathe(mb, [(0, 0, .6), (.075, 0, .8), (.085, .10, 1.), (.07, .13, .9), (0, .12, .5)], PLASTER, n=L3(10, 7, 5))
    with tint(mb, '#7A8A3A'), put(mb, .32, -.44, zt): lathe(mb, [(0, 0, .6), (.045, 0, .8), (.05, .11, 1.1), (.018, .15, .9), (.018, .19, 1.), (0, .19, .7)], PLASTER, n=L3(9, 6, 4))
    with tint(mb, CW_WHET): plank(mb, R, (.80, -.93, zt+.03), (.26, .09, .06), Matrix.Rotation(-.12, 4, 'Z'), bev=.016)
    # sotto il banco: barile d'acqua, casse di pietre, rotella
    cw_tub(mb, R, -.36, -.90, F, .24, .52, True)
    cw_crate(mb, R, .25, -1.07, F, .50, .34, .24, 6)
    cw_crate(mb, R, .96, -.80, .51, .66, .42, .18, -4)
    cw_crate(mb, R, .98, -.74, F, .46, .34, .19, 3)
    with put(mb, .62, -1.29, F+.02):
        with tint(mb, CW_IRON), put(mb, 0, 0, .075, 0, 90): lathe(mb, [(0, -.03, .7), (.075, -.03, 1.), (.085, 0, 1.2), (.075, .03, .9), (0, .03, .7)], PLASTER, n=L3(12, 8, 6))
    # barile di legnetti a destra
    cw_tub(mb, R, 1.90, -.80, 0, .25, .56)
    for i in range(L3(11, 8, 5)):
        a = R.uniform(0, 6.28); q = R.uniform(0, .15); p = Vector((1.90+math.cos(a)*q, -.80+math.sin(a)*q, .44)); e = p+Vector((math.cos(a)*.09+R.uniform(-.05, .05), math.sin(a)*.09, R.uniform(.20, .34)))
        cc_beam(mb, R, p, e, R.uniform(.035, .055), R.choice(('#C08A50', '#A8642E', '#D9A060')), seg=1)
    # tinozza con la scure e ceppo con la scure piantata
    cw_tub(mb, R, -1.98, -.38, 0, .24, .42)
    cw_axe(mb, R, -2.00, -.40, .47, .50, 34)
    cc_beam(mb, R, (-1.86, -.30, .30), (-1.62, -.28, .72), .028, '#A8642E', seg=1)
    with tint(mb, '#7A4626'): log(mb, R, (-1.82, -1.10, -.03), (-1.82, -1.10, .36), .24, .20, wob=.16, seg=2)
    for a in (20, 140, 255, 320):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); root(mb, R, [Vector((-1.82, -1.10, .10))+d*.16, Vector((-1.82, -1.10, .03))+d*.29, Vector((-1.82, -1.10, -.05))+d*.37], .07, .02, '#7A4626', .4)
    cw_axe(mb, R, -1.84, -1.10, .43, .46, 42)
    chips(mb, R, -1.80, -1.22, .40, 7)
    chips(mb, R, -.1, -1.22, .35, 3, F)
    # erba, felci e muschio ai piedi
    for x, y, r_ in () if C.lod == 2 else ((-1.62, .95, .12), (1.66, .98, .14), (-1.55, -1.30, .10), (1.58, -1.30, .13), (1.55, -.20, .09), (-1.62, .20, .11)): cushion(mb, R, Vector((x, y, .02)), r_, R.choice(('#5F6E2E', '#6E7C34', '#56682C')))
    for x, y in ((-1.80, 1.0), (1.72, -1.30)): fern(mb, R, x, y, 0, .34, 5)
    for x, y in ((-1.62, .9), (-1.66, .2), (-1.5, -1.42), (-.8, -1.46), (.2, -1.48), (1.0, -1.45), (1.6, -1.28), (2.02, -.55), (1.70, .2), (1.66, .95), (-.6, 1.34), (.7, 1.34), (-2.12, -.62), (-2.05, -1.25)):
        for _ in range(L3(6, 3, 2)): blade(mb, R, (x+R.gauss(0, .08), y+R.gauss(0, .05), -.02), R.uniform(.07, .19), L3(.022, .045, .1), R.uniform(.3, .8), R.uniform(0, 6.28), R.choice((0, 1, 3)), .65)
    Z = 2.3
    b = [((XL-.14, -1.45, -.2), (XR+.42, YB+.1, F)),
         ((XL-.09, YB-.06, F), (XR+.09, YB+.09, Z)), ((XL-.09, YF, F), (XL+.08, YB, Z)), ((XL, YF-.09, F), (XP, YF+.08, Z)), ((XL+.10, -.74, F), (XP-.18, YF-.09, 1.95)),
         ((XP-.08, YF, F), (XP+.08, YB, Z)), ((XR-.08, .30, F), (XR+.08, YB, Z)), ((XR-.10, YF-.10, F), (XR+.10, YF+.10, Z)),
         ((bx0, by0, F), (bx1, by1, zt)), ((-.55, -.84, zt), (.18, -.40, zt+.80)), ((-.60, -1.14, F), (.52, by0, .65)),
         ((1.65, -1.05, 0), (2.15, -.55, .58)), ((2.24, -.58, 0), (2.88, .34, .92)), ((XL-.30, -.22, 0), (XL-.09, .86, 2.0)), ((XR+.07, -.14, F), (XR+.48, .84, .55)), ((-2.22, -.62, 0), (-1.74, -.14, .45)), ((-2.06, -1.34, 0), (-1.58, -.86, .38))]
    return mb, b
BARE.add('forest_whet_shop')                                                                       # l'erba ai piedi e' gia' messa a mano
SHOP_WHET = {'forest_whet_shop': sr_slim(forest_whet_shop)}
