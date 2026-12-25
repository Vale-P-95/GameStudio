"""Luoghi d'insieme di Stillmere (tavole 96-99): il capanno del torbaiolo, le capanne tonde e il campanile nella palude."""

PL_STRAW = ('#8A7A48', '#766A40', '#958452', '#66603A')
PL_STONE = ('#7E8274', '#8C8F7E', '#727766', '#999A88')
PL_PEAT = ('#4A3526', '#3E2C20', '#57402C', '#46311F')
PL_MOSS = ('#5F7A34', '#4F6B3A', '#6E8A3C')


def pl_disc(mb, R, r, z, col, n):
    with tint(mb, col): lathe(mb, [(.004, z-.02, .7), (r, z-.01, 1.0), (r*.96, z+.02, .9), (.004, z+.03, .8)], CLEAN, n=n)


def pl_door(mb, R, w, h, arch=False):
    """Porta chiusa di assi: niente stanza dietro, quindi niente anta separata."""
    n = 5
    for i in range(n):
        x = -w/2 + (i+.5)*w/n; top = h - (.26*(2*x/w)**2 if arch else 0.)
        board(mb, R, (x, -.02, top/2), (w/n-.008, .06, top), R.choice(('#5F4630', '#6B5038', '#54402C')))
    for z in (.30, h*.68): board(mb, R, (0, -.065, z), (w*.96, .03, .09), '#3C2F22')
    for sg in (-1, 1): log(mb, R, (sg*(w/2+.06), -.04, 0), (sg*(w/2+.06), -.04, h-(.24 if arch else 0)), .065, wob=.08, seg=2)
    if arch:
        pts = [(math.cos(t)*(w/2+.06), h-.24+math.sin(t)*.32) for t in (math.pi*k/8 for k in range(9))]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]): log(mb, R, (x0, -.04, z0), (x1, -.04, z1), .065, wob=.05, seg=1, ends=(0, 0))
    else:
        log(mb, R, (-w/2-.12, -.04, h+.04), (w/2+.12, -.04, h+.04), .07, wob=.08)
    ring_cord(mb, w*.28, -.09, h*.48, .03, .014)


def marsh_peat_stack(R):
    """Catasta di torba tagliata a mattoni, messa ad asciugare (tav. 96)."""
    mb = MB()
    for row, (nx, ny) in enumerate(((5, 3), (4, 3), (4, 2), (3, 2), (2, 1))):
        for i in range(nx):
            for j in range(ny):
                if C.lod == 2 and (i + j) % 2 and row < 2: continue
                x = (i-(nx-1)/2)*.34 + R.uniform(-.02, .02); y = (j-(ny-1)/2)*.40 + R.uniform(-.03, .03)
                worn(mb, R, (x, y, .09+row*.165), (.31, .37, .16), rz=R.uniform(-.09, .09), col=R.choice(PL_PEAT))
    for k in range(3): worn(mb, R, (R.uniform(.85, 1.1), -.35+k*.33, .08), (.30, .34, .15), rz=R.uniform(-.7, .7), col=R.choice(PL_PEAT))
    log(mb, R, (-.95, .50, 0), (-.72, .14, 1.30), .030, wob=.08)
    board(mb, R, (-.985, .555, .10), (.20, .04, .30), '#5B5E66', rz=.55)
    tufts(mb, R, [(-1.0, -.55), (.95, .6), (.2, -.75)], .7)
    return mb, [((-.90, -.62, -.1), (.90, .62, .80))]


def marsh_peat_hut(R):
    """Capanno del torbaiolo su una pedana di assi, con la lanterna accesa (tav. 96 e 99)."""
    mb = MB()
    for i in range(20):
        x = -2.85 + i*.30
        board(mb, R, (x, -.55, .26+R.uniform(-.012, .012)), (.285, 4.9, .09), R.choice(('#8A6A46', '#7C5E3E', '#96764F', '#6E5338')), rz=R.uniform(-.012, .012))
    for x in (-2.7, -.9, .9, 2.7):
        for y in (-2.8, -.6, 1.7): log(mb, R, (x, y, -.9), (x, y, .24), .10, wob=.1, seg=2)
    g = globals(); old = g['STRAW']; g['STRAW'] = '#9A8650'                                   # paglia vecchia, bruna
    with put(mb, 0, .30, .0): cabin(mb, R, 1.75, 1.35, .30, 2.05, 1.45, front='eave', over=.75, wins=((0, 2.55, 1.0), (1, 1.35, 1.0)))
    g['STRAW'] = old
    with put(mb, -.70, -1.11, .30): pl_door(mb, R, .92, 1.85)
    for x in (-1.9, 1.9): log(mb, R, (x, -2.25, .2), (x, -2.25, 2.10), .075, wob=.1); wrap(mb, x, -2.25, 1.95, .09, 3)
    for i in range(15): board(mb, R, (-2.1+i*.30, -1.72, 2.26), (.28, 1.30, .05), R.choice(PL_STRAW), rx=.26)
    log(mb, R, (-2.15, -2.28, 2.09), (2.15, -2.28, 2.09), .05, wob=.08)
    cord(mb, [Vector((-1.35, -2.28, 2.05)), Vector((-1.35, -2.28, 1.72))], .010)
    glow(mb, R, -1.35, -2.29, 1.56, .17, .26, False)
    with tint(mb, '#3A2E22'): lathe(mb, [(.004, 1.72, .5), (.13, 1.69, .8), (.10, 1.71, .9), (.004, 1.76, .6)], CLEAN, n=L3(10, 7, 5))
    with put(mb, 2.35, -1.75, .30): barrel(mb, R, .28, .72)
    for k in range(9 if C.lod < 2 else 4):
        worn(mb, R, (-2.45+(k % 3)*.34, -1.85, .39+(k//3)*.16), (.31, .38, .15), rz=R.uniform(-.1, .1), col=R.choice(PL_PEAT))
    tufts(mb, R, [(-3.0, -2.9), (3.0, -2.7), (3.1, 1.9), (-3.05, 1.8), (.4, 2.2)], 1.1)
    return mb, [((-1.8, -1.10, .0), (1.8, 1.70, 3.2)), ((-3.0, -3.0, -.3), (3.0, 1.9, .30))]


def marsh_round_hut(R):
    """Capanna tonda di canne e fango, tetto di paglia a gradoni e finestre rotonde (tav. 97)."""
    mb = MB(); n = L3(28, 18, 10); r = 2.05
    with tint(mb, '#B39A70'): lathe(mb, [(r*1.02, -.1, .55), (r, .25, .85), (r*.985, 1.75, 1.0), (r*.95, 2.0, .8), (.004, 2.0, .4)], PLASTER, n=n)
    for i in range(L3(40, 20, 10)):
        a = 2*math.pi*(i+.5)/L3(40, 20, 10); c, s = math.cos(a), math.sin(a)
        if s < -.90: continue
        log(mb, R, ((r+.02)*c, (r+.02)*s, -.1), ((r-.01)*c, (r-.01)*s, R.uniform(.62, .86)), .040, .032, wob=.08, seg=1, ends=(0, 1))
    for i in range(L3(56, 28, 0)):
        a = 2*math.pi*(i+.5)/L3(56, 28, 1) + R.uniform(-.02, .02); c, s = math.cos(a), math.sin(a)
        if s < -.90: continue
        with tint(mb, R.choice(('#6E5530', '#8A6C3C', '#564226', '#A58750'))):
            log(mb, R, ((r+.04)*c, (r+.04)*s, R.uniform(.45, .8)), ((r+.005)*c, (r+.005)*s, R.uniform(1.75, 1.98)), .048, .034, wob=.03, seg=1, ends=(0, 0))
    for z in (.45, .98, 1.40, 1.82):
        ring_cord(mb, 0, 0, z, r+.085, .045 if z in (.45, 1.82) else .032)
    for i in range(8):
        a = 2*math.pi*(i+.5)/8
        log(mb, R, ((r+.04)*math.cos(a), (r+.04)*math.sin(a), -.2), ((r+.02)*math.cos(a), (r+.02)*math.sin(a), 2.05), .075, wob=.1, seg=3)
    with put(mb, 0, -r-.02, .02):
        pl_door(mb, R, .95, 1.72, arch=True)
    for deg in (-48., 48.):
        a = math.radians(-90+deg)
        with put(mb, (r+.02)*math.cos(a), (r+.02)*math.sin(a), 1.20, deg):
            glow(mb, R, 0, -.03, 0, .44, .44, False)
            with tint(mb, '#5F4630'):
                pts = [(.27*math.cos(t), .27*math.sin(t)) for t in (2*math.pi*k/10 for k in range(11))]
                for (x0, z0), (x1, z1) in zip(pts, pts[1:]): log(mb, R, (x0, -.07, z0), (x1, -.07, z1), .045, wob=.02, seg=1, ends=(0, 0))
                log(mb, R, (-.25, -.08, 0), (.25, -.08, 0), .018, wob=.02, seg=1); log(mb, R, (0, -.08, -.25), (0, -.08, .25), .018, wob=.02, seg=1)
    for k, (r0, z0, r1, z1) in enumerate(((2.75, 1.80, 1.85, 2.85), (2.10, 2.55, 1.15, 3.55), (1.35, 3.30, .42, 4.15))):
        with tint(mb, PL_STRAW[k], False): lathe(mb, [(.004, z0+.45, .4), (r0*.9, z0, .45), (r0, z0+.10, .85), ((r0+r1)/2+.05, (z0+z1)/2+.08, 1.05), (r1, z1, .8), (.004, z1+.1, .6)], PLASTER, n=n)
        for i in range(L3(64, 30, 0)):
            a = 2*math.pi*i/L3(64, 30, 1) + R.uniform(-.03, .03); c, s = math.cos(a), math.sin(a)
            with tint(mb, R.choice(PL_STRAW)):
                log(mb, R, ((r0-.22)*c, (r0-.22)*s, z0+.34), ((r0+R.uniform(.02, .13))*c, (r0+.06)*s, z0+R.uniform(-.10, .02)), .030, .006, wob=.02, seg=1, ends=(0, 0))
        for i in range(L3(120, 40, 0)):                                                   # ciocche di paglia che pendono dalla gronda e coprono il gradone
            a = R.uniform(0, 2*math.pi); c, s = math.cos(a), math.sin(a); u = R.random()*.8; rr = r0+(r1-r0)*u+R.uniform(.0, .06); zz = z0+.10+(z1-z0-.10)*u
            with tint(mb, R.choice(PL_STRAW + ('#B9A15E', '#493E24', '#8C6E38'))):
                log(mb, R, ((rr-.10)*c, (rr-.10)*s, zz+.16), ((rr+R.uniform(.05, .14))*c, (rr+.08)*s, zz-R.uniform(.10, .38)), .055, .008, wob=.03, seg=1, ends=(0, 0))
        ring_cord(mb, 0, 0, (z0+z1)/2+.12, (r0+r1)/2+.06, .030)
    with tint(mb, '#6E5338'): lathe(mb, [(.42, 4.10, .8), (.20, 4.34, 1.0), (.09, 4.40, .7), (.17, 4.56, 1.0), (.004, 4.70, .8)], CLEAN, n=L3(14, 9, 6))
    for k in range(3): worn(mb, R, (R.uniform(-.1, .1), -r-.55-k*.52, .02), (.85-k*.08, .46, .09), rz=R.uniform(-.2, .2), col=R.choice(PL_STONE))
    tufts(mb, R, [(-2.3, -1.0), (2.35, -.6), (1.3, 2.1), (-1.6, 1.8), (.9, -2.3)], 1.0)
    return mb, [((-1.9, -1.9, -.1), (1.9, 1.9, 2.6))]


def marsh_bell_tower(R):
    """Il campanile rimasto in piedi nella palude: fusto di pietra muschiata, cella di legno e campana (tav. 98)."""
    mb = MB()
    z = -1.0; k = 0                                                                          # pietrame a corsi diseguali, con conci d'angolo sporgenti
    while z < 7.20-.05:
        hz = min(R.uniform(.36, .66), 7.20-z)
        if 7.20-z-hz < .25: hz = 7.20-z
        h = 1.66 - .34*(z+1.0)/8.2; zc = z+hz/2
        for side in range(4):
            with put(mb, 0, 0, 0, side*90):
                x = -h
                while x < h-.05:
                    w = min(R.uniform(.34, .80) if C.lod < 2 else 1.6, h-x)
                    if h-x-w < .22: w = h-x
                    door = side == 0 and .2 < zc+.0 < 2.45 and abs(x+w/2) < .55
                    slit = side in (0, 2) and 4.8 < zc < 5.55 and abs(x+w/2) < .34
                    if not (door or slit):
                        col = R.choice(PL_MOSS) if R.random() < (.30 if z < 1.6 else .07) else R.choice(PL_STONE + ('#A39C86', '#6B6A5C'))
                        worn(mb, R, (x+w/2, -h+.22+R.uniform(-.09, .06), zc+R.uniform(-.03, .03)), (w-R.uniform(.02, .07), .46, hz-R.uniform(.01, .06)), rz=R.uniform(-.05, .05), col=col, rough=.075)
                    x += w
                if C.lod < 2: worn(mb, R, (h-.06, -h+.08, zc), (.44 if k % 2 else .30, .44 if not k % 2 else .30, hz-.05), rz=R.uniform(-.05, .05), col=R.choice(PL_STONE), rough=.06)
        z += hz; k += 1
    for side in range(4):                                                                    # sassi e zolle al piede, dove la torre entra nell'acqua
        with put(mb, 0, 0, 0, side*90):
            for x in (-1.5, -.9, .85, 1.55):
                worn(mb, R, (x+R.uniform(-.15, .15), -1.80, R.uniform(-.25, .05)), (R.uniform(.45, .8), .5, R.uniform(.35, .7)), rz=R.uniform(-.5, .5), col=R.choice(PL_STONE + PL_MOSS[:1]), rough=.09)
    for side, x0, top_z, n in ((0, -1.05, 6.2, 520), (1, .55, 4.4, 360), (3, -.2, 7.1, 420), (2, .9, 3.2, 220)):    # l'edera risale il fusto a lingue
        with put(mb, 0, 0, 0, side*90):
            def face(u, v, x0=x0, top_z=top_z):
                zz = v*v*top_z; h = 1.66 - .34*(zz+1.0)/8.2
                xx = max(-h, min(h, x0 + .35*math.sin(zz*1.7) + (u-.5)*(1.25-.95*zz/top_z)))
                return Vector((xx, -h-.04, zz)), Vector((0, -1, 0))
            ivy(mb, R, face, n, s=.13)
    board(mb, R, (0, -1.20, 1.50), (1.02, .10, 1.55), '#221D18')
    glow(mb, R, 0, -1.36, 5.15, .30, .55, False)
    top = 7.20
    for y in (-1.22, -.41, .41, 1.22): board(mb, R, (0, y, top+.06), (2.85, .80, .14), '#7C5E3E')
    for x in (-1.05, 1.05):
        for y in (-1.05, 1.05): log(mb, R, (x, y, top), (x*.90, y*.90, top+2.35), .12, wob=.08, seg=3)
    for y in (-.98, .98): log(mb, R, (-1.2, y, top+2.28), (1.2, y, top+2.28), .10, wob=.08)
    log(mb, R, (0, -1.1, top+2.05), (0, 1.1, top+2.05), .085, wob=.05)
    for side in range(4):
        with put(mb, 0, 0, 0, side*90):
            log(mb, R, (-1.05, -1.10, top+.90), (1.05, -1.10, top+.90), .055, wob=.08)
            for x in (-.5, .1, .55): log(mb, R, (x, -1.10, top+.1), (x+R.uniform(-.05, .05), -1.10, top+.90), .040, wob=.1, seg=1)
    with tint(mb, '#7E6A34'):
        lathe(mb, [(.004, top+.95, .3), (.50, top+.93, .9), (.46, top+1.02, 1.1), (.34, top+1.22, .9), (.27, top+1.55, 1.0), (.17, top+1.72, .8), (.004, top+1.76, .6)], CLEAN, n=L3(20, 12, 8))
    cord(mb, [Vector((0, 0, top+2.0)), Vector((0, 0, top+1.72))], .045, '#4A3A28')
    cord(mb, [Vector((.05, 0, top+1.0)), Vector((.12, -.3, top+.15))], .018)
    for level, (r0, z0, r1, z1) in enumerate(((1.95, top+2.30, 1.20, top+3.05), (1.40, top+2.95, .62, top+3.75), (.78, top+3.65, .05, top+4.55))):
        for side in range(4):
            with put(mb, 0, 0, 0, side*90):
                run = math.hypot(r0-r1, z1-z0); pitch = math.atan2(z1-z0, r0-r1); nb = L3(9, 6, 3)
                for i in range(nb):
                    u = (i+.5)/nb*2-1; mid = (r0+r1)/2
                    board(mb, R, (u*mid, -mid, (z0+z1)/2+R.uniform(-.02, .02)), (2*mid/nb+.02, run+R.uniform(.0, .12), .05), R.choice(('#4F6B4A', '#5C7A50', '#46604A', '#6B7F4C', '#55604F')), rx=pitch)
    log(mb, R, (0, 0, top+4.45), (0, 0, top+5.25), .045, wob=.03)
    log(mb, R, (-.28, 0, top+5.0), (.28, 0, top+5.0), .028, wob=.03)
    for i in range(L3(16, 9, 5)):
        a = 2*math.pi*i/L3(16, 9, 5); d = R.uniform(1.8, 2.5)
        worn(mb, R, (d*math.cos(a), d*math.sin(a), R.uniform(-.15, .2)), (R.uniform(.5, 1.1), R.uniform(.5, 1.0), R.uniform(.35, .7)), rz=R.uniform(0, 3.1), tilt=(R.uniform(-.2, .2), R.uniform(-.2, .2)), col=R.choice(PL_STONE+PL_MOSS[:2]))
    reeds(mb, R, [(2.3*math.cos(a), 2.3*math.sin(a)) for a in (.4, 1.5, 2.6, 3.7, 4.4, 5.6)], 1.5)
    tufts(mb, R, [(1.9, -1.9), (-2.0, -1.6), (-1.7, 2.0), (2.0, 1.7)], 1.2)
    return mb, [((-1.7, -1.7, -1.2), (1.7, 1.7, 7.3))]


PLACES = {f.__name__: f for f in (marsh_peat_stack, marsh_peat_hut, marsh_round_hut, marsh_bell_tower)}
