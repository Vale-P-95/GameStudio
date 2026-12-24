# ---------- The Floe: accampamento della sorgente calda (tavole estensione 3 e 5): grande riparo sotto la neve, stendino dell'attrezzatura, slitta da viaggio,
# focolare con le panche, segnavia con lanterna e crosta sottile. Conca, paravento, panca e costola con lanterna stanno in floe_views.py.
CS_FUR, CS_RUG = ('#8E6A4A', '#6B4C38', '#D8D0C0', '#A08A70'), ('#6E2E34', '#7E3A38', '#5A2838', '#8A4A3A')


def cs_quad(mb, pts, cols, mat=2):
    """Faccia piana a tinta piena, senza atlante."""
    o = getattr(mb, 't', None); mb.t = None
    mb.add([Vector(p) for p in pts], [tuple(range(len(pts)))], [uv(PLASTER, .5, .5)]*len(pts), cols, mat=mat, smooth=False); mb.t = o


def cs_coil(mb, R, x, y, z, rx, rz_, col, k=4, r=.022):
    """Matassa di corda appesa: anelli ovali un poco sfalsati, appesi per la cima in (x, y, z)."""
    for i in range(L3(k, max(2, k//2), 1)):
        a_, b_, dx, dy = rx*R.uniform(.82, 1.12), rz_*R.uniform(.85, 1.1), R.uniform(-.03, .03), R.uniform(-.05, .05); n = L3(18, 11, 7)
        cord(mb, [Vector((x+dx+a_*math.sin(6.2832*j/n), y+dy, z-b_+b_*math.cos(6.2832*j/n))) for j in range(n+1)], r*L3(1, 1.2, 1.8), col)


def cs_split_logs(mb, R, x, y, rows=3, k=5, L=.8, rz=0):
    """Catasta di ciocchi lunghi L lungo Y locale, con le teste chiare."""
    with put(mb, x, y, 0, rz):
        for row in range(rows):
            for i in range(k-row):
                px, z = (i-(k-row-1)/2)*.19, .09+row*.16
                with tint(mb, R.choice(('#8A6A46', '#6E5236', '#9A7A52'))): log(mb, R, (px, -L/2+R.uniform(-.06, .06), z), (px+R.uniform(-.02, .02), L/2+R.uniform(-.06, .06), z), .09, .085, wob=.1, seg=1, ends=(1, 1))


def cs_crate(mb, R, x, y, z, w, d, h, rz=0, col='#8A6440'):
    """Cassa di assi con gli spigoli in vista."""
    with put(mb, x, y, z, rz):
        with tint(mb, col): plank(mb, R, (0, 0, h/2), (w, d, h), long=0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                with tint(mb, '#5A3E2A'): plank(mb, R, (sx*w/2, sy*d/2, h/2), (.07, .07, h+.03), long=2)
        with tint(mb, '#A07A50'):
            for i in range(3): plank(mb, R, ((i-1)*w/3.1, 0, h+.015), (w/3.3, d+.03, .035), long=1)


def cs_shelter_h(x):
    """Quota della gronda del riparo: piana sopra i vani, poi giu' fino alla neve."""
    a = max(0., (abs(x)-3.3)/1.8)
    return 2.72*max(0., 1-a**1.6)+.10*math.cos(x*.9)


def floe_camp_shelter(R):
    """Riparo dei cacciatori sotto la neve, 10 x 6 m, alto 4,3 con le zanne: telaio di tronchi e ossa, tre vani aperti verso -Y, giacigli di pelli e lanterne."""
    mb = MB(); sd = R.uniform(0, 90)
    def roof(u, v):
        x = lerp(-5.1, 5.1, u); y = lerp(-2.05, 3.5, v); e = cs_shelter_h(x)
        g = 1+.24*math.sin(math.pi*min(1., v/.62)) if v < .42 else (1+.24*math.sin(math.pi*.42/.62))*max(0., 1-((v-.42)/.58)**1.8)
        return Vector((x, y, e*g+.06*n3((x*.8, y*.8, sd), 1.)*min(1., e)))
    nu, nv = L3(40, 24, 14), L3(16, 10, 6)
    with tint(mb, FSNOW): sheet(mb, lambda u, v: roof(u, v)+Vector((0, 0, .20)), nu, nv, PLASTER, lambda u, v: .92+.14*n3((u*9, v*6, sd), 1.))
    with tint(mb, '#6E5038'): sheet(mb, roof, nu, nv, PLASTER, lambda u, v: .62+.25*n3((u*24, v*3, 5), 1.), flip=True)
    with tint(mb, FSNOW): sheet(mb, lambda u, v: roof(u, 0)+Vector((0, -.10*math.sin(math.pi*v), .20*v)), nu, 3, PLASTER, lambda u, v: .72+.28*v)
    def wall(a, b, col, out, top, nu_=14):
        a, b, o = Vector(a), Vector(b), Vector(out)
        def f(u, v):
            p = a.lerp(b, u); return Vector((p.x, p.y, lerp(-.1, top(u), v)))+o*(.07*math.sin(u*23+sd)*math.sin(math.pi*v))
        two_faced(mb, f, L3(nu_, 9, 5), L3(5, 3, 2), col, lambda u, v: .62+.30*v+.22*n3((u*11, v*3, sd), 1.), .05)
    for x0, x1, c in ((-3.25, -1.2, '#7A5238'), (-1.2, 1.2, '#8E6A4A'), (1.2, 3.25, '#6B4C38')):
        wall((x0, 2.0, 0), (x1, 2.0, 0), c, (0, -1, 0), lambda u, x0=x0, x1=x1: roof((lerp(x0, x1, u)+5.1)/10.2, .73).z-.02, 8)
    for sg in (-1, 1):
        vy = lambda y: (y+2.05)/5.55
        wall((sg*3.3, -1.85, 0), (sg*3.3, 2.0, 0), '#8A6244', (-sg, 0, 0), lambda u, sg=sg: roof((sg*3.3+5.1)/10.2, vy(lerp(-1.85, 2.0, u))).z-.02)
        wall((sg*3.3, -1.95, 0), (sg*4.95, -1.95, 0), '#6B4C38', (0, -1, 0), lambda u, sg=sg: cs_shelter_h(sg*lerp(3.3, 4.95, u)))
        for k in range(3): woody(mb, R, [(sg*(5.2-.35*k), -2.1-.06*k, -.1), (sg*(4.1-.45*k), -2.05, 1.3+.2*k), (sg*(3.15-.5*k), -2.0, 2.6+.05*k)], .11, .07, DEAD, n=9, frost=.5, tip=False)
    # telaio
    for x, lean in ((-3.2, .05), (-1.15, -.04), (1.45, .05), (3.2, -.05)):
        woody(mb, R, [(x-lean, -1.9, -.15), (x, -1.92, 1.3), (x+lean, -1.9, 2.66)], .17, .13, '#8E7660', n=11, tip=False)
        fl_lash(mb, (x+lean, -1.9, 2.52), (0, 0, 1), .18, 5, .032)
        woody(mb, R, [(x, -2.35, 2.62), (x, -.4, 3.22), (x, 1.2, 2.75)], .10, .08, DEAD_D, n=8, frost=.3, tip=False)
    woody(mb, R, [(-3.9, -2.0, 2.52), (-1.5, -2.03, 2.74), (1.2, -2.03, 2.70), (3.9, -2.0, 2.50)], .17, .15, '#7A6450', n=12, frost=.35, tip=False)
    for x in (-3.2, 3.2): painted(mb, M_BONE, lambda x=x: bone(mb, R, [(x*1.04, -2.08, -.1), (x*1.06, -2.12, 1.4), (x*1.02, -2.14, 2.5), (x*.94, -2.2, 3.05)], (.15, .11, .10, .04), TUSK, seg=4))
    # zanne e palchi sul tetto
    for sg in (-1, 1):
        P_ = [(sg*4.1, -1.2, 2.0), (sg*3.0, -1.1, 3.45), (sg*1.6, -1.0, 3.98), (sg*.2, -.95, 4.05), (-sg*.7, -.9, 3.75)]
        painted(mb, M_BONE, lambda P_=P_: bone(mb, R, [(x, y-.12*sg, z) for x, y, z in P_], (.24, .21, .16, .10, .03), TUSK, seg=5))
        fl_lash(mb, (sg*3.0, -1.1-.12*sg, 3.45), (-sg, 0, .7), .21, 5, .03)
    for x, y, s in ((-3.4, -1.75, .9), (-2.0, -1.0, .8), (.1, -1.9, .7), (2.1, -1.1, .85), (3.6, -1.7, .9), (-.9, .3, .7), (1.3, .5, .65)):
        p = roof((x+5.1)/10.2, (y+2.05)/5.55); antler(mb, R, (x, y, p.z+.17), 1 if x < 0 else -1, s, R.uniform(-40, 40)); antler(mb, R, (x+.12, y+.05, p.z+.17), -1 if x < 0 else 1, s*.7, R.uniform(-40, 40))
    for x in (-2.2, .15, 2.35): antler(mb, R, (x-.08, -2.18, 2.66), -1, .55); antler(mb, R, (x+.08, -2.18, 2.66), 1, .55); painted(mb, M_BONE, lambda x=x: bone(mb, R, [(x, -2.17, 2.78), (x, -2.21, 2.64), (x, -2.22, 2.44)], (.07, .11, .035), TUSK, seg=3, flat=.7))
    # pelli sull'orlo: strette, i vani restano liberi
    for a, b, d, c in ((-3.05, -2.25, 1.75, FV_PELT[2]), (-1.75, -1.25, 1.35, FV_PELT[0]), (-.95, -.45, .75, FV_PELT[1]), (.75, 1.35, .95, FV_PELT[0]), (2.65, 3.10, 1.6, FV_PELT[1]), (3.5, 4.2, 1.55, FV_PELT[2]), (-4.2, -3.55, 1.35, FV_PELT[1])):
        fv_hide(mb, R, (a, -2.20, 2.55), (b, -2.20, 2.55), d, c)
    for x, z in ((-2.0, 1.95), (1.8, 2.0), (-3.55, 1.75), (3.55, 1.75)):
        y = -2.28 if abs(x) > 3 else -1.6; cord(mb, [Vector((x, y, 2.6)), Vector((x, y, z+.16))], .014); lantern(mb, R, x, y, z)
    for x, z in ((-1.3, 1.75), (1.6, 1.8), (-1.3, 2.05)): fur_charm(mb, R, (x+.2, -2.1, z), .8)
    # dentro: assito di pellicce, giacigli, casse, braciere sul fondo
    pelt(mb, R, lambda u, v: Vector((lerp(-3.0, 3.0, u), lerp(-1.3, 1.85, v), .035)), '#7A5A44', k=16, h=.04)
    for x, y, sx, sy, c in ((.3, 1.3, 1.3, .9, CS_RUG[0]), (1.7, 1.2, 1.4, 1.1, CS_RUG[1]), (2.45, .45, 1.0, 1.2, CS_RUG[2]), (1.0, .75, 1.2, .8, CS_RUG[3]), (-.5, 1.55, .9, .6, CS_FUR[2])):
        fl_cushion(mb, R, (x, y, .10), sx, sy, .20, c, 0, R.uniform(-20, 20))
    for x, c in ((.4, CS_FUR[2]), (1.55, CS_FUR[3]), (2.6, CS_FUR[0])): hide_roll(mb, R, (x, 1.75, .16), .75, .19, c, R.uniform(-8, 8))
    cs_crate(mb, R, -2.75, 1.45, 0, .70, .65, .60, 6); cs_crate(mb, R, -2.70, 1.45, .63, .55, .50, .40, -10); cs_crate(mb, R, -2.0, 1.6, 0, .55, .50, .45, -4)
    for x, y, s in ((-2.9, .5, .24), (-1.3, 1.65, .20)): hide_roll(mb, R, (x, y, 0), s*2.6, s, R.choice(CS_FUR), R.uniform(60, 120))
    with tint(mb, IRON_K): lathe(mb, [(.05, 0, .6), (.30, .12, 1.), (.34, .24, 1.2), (.27, .23, .5), (0, .2, .4)], PLASTER, (-.7, 1.55, .55), n=L3(14, 10, 6))
    with tint(mb, '#6E5236'):
        for i in range(3): a = 6.2832*i/3; log(mb, R, (-.7+math.cos(a)*.3, 1.55+math.sin(a)*.3, 0), (-.7, 1.55, .66), .04, .035, seg=1)
    fl_flame(mb, R, -.7, 1.55, .78, .45)
    for x, y, s in ((-5.0, -1.6, .9), (5.0, -1.5, 1.0), (-4.3, 1.6, .7), (4.4, 1.5, .8), (0, 3.45, .8)): fv_rock(mb, R, x, y, s, s*.8, s*.65, R.uniform(0, 180))
    snow_strip(mb, R, lambda t: Vector((lerp(3.4, 5.3, t), -2.2, -.04)), 6, (.2, .36), .16); snow_strip(mb, R, lambda t: Vector((lerp(-5.3, -3.4, t), -2.2, -.04)), 6, (.2, .36), .16)
    [dead_grass(mb, R, x, -2.35, 8) for x in (-4.4, 4.5)]
    boxes = [((-3.3, 1.9, -.1), (3.3, 2.6, 2.6)), ((-3.45, -1.85, -.1), (-3.2, 1.9, 2.4)), ((3.2, -1.85, -.1), (3.45, 1.9, 2.4)), ((-5.0, -2.1, -.1), (-3.35, 1.6, 1.3)), ((3.35, -2.1, -.1), (5.0, 1.6, 1.3)),
             ((-3.1, 1.1, -.1), (-1.7, 1.9, 1.0))]+[((x-.17, -2.08, -.1), (x+.17, -1.74, 2.6)) for x in (-3.2, -1.15, 1.45, 3.2)]
    return mb, [(*q, 'rot', 0) for q in boxes]


def floe_gear_rack(R):
    """Stendino dell'attrezzatura, 4,2 m lungo X e alto 2,6: corde, pelli e panni ad asciugare, catasta di legna, cassa e lanterna."""
    mb = MB()
    for sg in (-1, 1):
        x = sg*1.85
        woody(mb, R, [(x+sg*.12, .05, -.15), (x+sg*.03, 0, 1.3), (x-sg*.02, 0, 2.62)], .12, .085, '#7A6048', n=10, tip=False)
        woody(mb, R, [(x+sg*.55, .55, -.1), (x, .03, 1.55)], .07, .055, DEAD_D, n=8, tip=False); woody(mb, R, [(x+sg*.45, -.50, -.1), (x, -.03, 1.35)], .065, .05, DEAD, n=8, tip=False)
        fl_lash(mb, (x, 0, 2.30), (0, 0, 1), .11, 5, .028); antler(mb, R, (x, 0, 2.55), sg, .5)
        fv_rock(mb, R, x+sg*.25, .05, .55, .48, .30, R.uniform(0, 180))
    woody(mb, R, [(-2.3, -.02, 2.30), (0, 0, 2.36), (2.3, -.02, 2.28)], .085, .08, '#8E7660', n=10, frost=.4, tip=False)
    for x, c, rz_ in ((-1.60, '#5A2E28', .62), (-1.30, '#6E4A30', .50), (1.38, '#5A3A28', .60), (1.68, '#B9A27C', .45)):
        cord(mb, [Vector((x, -.09, 2.40)), Vector((x, -.09, 2.22))], .02, c); cs_coil(mb, R, x, -.11, 2.26, .17, rz_, c, 4)
    fv_hide(mb, R, (-.98, -.10, 2.28), (-.30, -.10, 2.29), 1.30, CS_FUR[0]); fv_hide(mb, R, (-.18, -.11, 2.30), (.30, -.11, 2.30), .95, '#2C3E60'); fv_hide(mb, R, (.45, -.09, 2.29), (1.10, -.09, 2.28), 1.45, CS_FUR[3])
    cs_split_logs(mb, R, -.35, .25, 3, 5, .75); cs_crate(mb, R, -1.35, -.25, 0, .60, .45, .36, 8)
    hide_roll(mb, R, (.9, -.3, 0), .8, .18, CS_FUR[1], 12)
    cord(mb, [Vector((2.25, -.02, 2.30)), Vector((2.25, -.02, 1.98))], .014); lantern(mb, R, 2.25, -.02, 1.80)
    snow_strip(mb, R, lambda t: Vector((lerp(-2.0, 2.0, t), .55, -.04)), 7, (.18, .30), .09)
    return mb, [(*q, 'rot', 0) for q in (((-2.15, -.3, -.1), (-1.7, .3, 2.5)), ((1.7, -.3, -.1), (2.15, .3, 2.5)), ((-.9, -.15, -.1), (.2, .65, .55)), ((-1.68, -.5, -.1), (-1.02, 0, .4)))]


def floe_travel_sled(R):
    """Slitta da viaggio (viaggio rapido), 4,6 m con il palo d'attacco, muso verso +X: pianale a doghe, maniglione ad arco, rotolo da notte, lanterna e tiranti."""
    mb = MB(); wood = ('#A87A4C', '#96683E', '#B88A58')
    for sg in (-1, 1):
        y = sg*.48
        woody(mb, R, [(-1.75, y, .06), (-1.0, y, .045), (.3, y, .045), (1.05, y, .10), (1.45, y*.9, .32), (1.55, y*.78, .62), (1.32, y*.70, .80), (1.10, y*.70, .70)], .055, .040, wood[1], n=9, groove=.1, tip=False)
        for x in (-1.15, -.45, .3, .9):
            with tint(mb, FWOOD): log(mb, R, (x, y, .05), (x, y*.90, .37), .034, .03, wob=.1, seg=1)
            fl_lash(mb, (x, y*.90, .36), (1, 0, 0), .05, 3, .012)
        woody(mb, R, [(-1.45, y*.90, .36), (0, y*.91, .38), (1.25, y*.82, .40), (1.45, y*.75, .60)], .042, .036, wood[0], n=8, groove=.1, tip=False)
        woody(mb, R, [(-1.55, y*.94, .06), (-1.50, y*.94, .70), (-1.38, y*.92, 1.05)], .048, .042, wood[2], n=9, groove=.1, tip=False)
        woody(mb, R, [(-1.46, y*.93, .86), (-.55, y*.93, .66), (.35, y*.90, .39)], .034, .03, wood[1], n=8, groove=.1, tip=False)
    woody(mb, R, [(-1.38, -.44, 1.04), (-1.40, -.32, 1.28), (-1.40, 0, 1.38), (-1.40, .32, 1.28), (-1.38, .44, 1.04)], .045, .042, wood[2], n=10, groove=.1, tip=False)
    for sg in (-1, 1): fl_lash(mb, (-1.39, sg*.43, 1.06), (0, -sg*.3, 1), .06, 4, .016, '#8A3A30')
    for i in range(6):
        y = lerp(-.38, .38, i/5)
        with tint(mb, R.choice(wood)): plank(mb, R, (-.05+R.uniform(-.05, .05), y, .40), (2.55, .13, .035), long=0)
    with tint(mb, '#C08A52'): plank(mb, R, (1.34, 0, .60), (.06, .74, .07), long=1)
    hide_roll(mb, R, (-.85, 0, .42), .80, .19, '#2E2A30', 90); hide_roll(mb, R, (-.35, .05, .42), .62, .14, CS_FUR[1], 82)
    pelt(mb, R, lambda u, v: Vector((lerp(0, .95, u), lerp(-.36, .36, v), .445+.20*math.sin(math.pi*u)*math.sin(math.pi*v))), '#A8A29A', k=8, h=.12)
    cs_crate(mb, R, .95, .08, .42, .30, .40, .24, 6)
    for x in (-.5, .45): cord(mb, [Vector((x-.1, -.46, .38)), Vector((x, -.2, .76 if x < 0 else .68)), Vector((x, .2, .76 if x < 0 else .68)), Vector((x+.1, .46, .38))], .016, '#8A3A30')
    cord(mb, [Vector((1.40, .34, .62)), Vector((1.40, .34, .50))], .012); lantern(mb, R, 1.55, .40, .42)
    # tiranti e palo d'attacco
    for sg in (-1, 1): cord(mb, [Vector((1.46, sg*.34, .35)), Vector((1.95, sg*.30, .08)), Vector((2.35, sg*.05, .14)), Vector((2.66, 0, .62))], .022, '#B9A27C')
    woody(mb, R, [(2.72, 0, -.15), (2.70, 0, .45), (2.72, 0, .95)], .11, .09, '#7A6048', n=10, tip=False); woody(mb, R, [(2.46, -.02, .86), (2.98, .02, .90)], .045, .04, DEAD, n=8, tip=False)
    fl_lash(mb, (2.71, 0, .66), (0, 0, 1), .11, 6, .024, '#B9A27C')
    for k in range(3): cord(mb, [Vector((2.45+math.cos(6.2832*j/16)*(.30-.04*k), -.55+math.sin(6.2832*j/16)*(.24-.035*k), .025+.022*k)) for j in range(17)], .022, '#B9A27C')
    snow_heap(mb, R, 2.75, .12, .30, .24, .12, 20); snow_strip(mb, R, lambda t: Vector((lerp(-1.6, 1.2, t), R.choice((-.56, .56)), -.04)), 8, (.10, .22), .06)
    return mb, [((-1.75, -.55, -.1), (1.6, .55, .9), 'rot', 0), ((2.55, -.18, -.1), (2.9, .18, 1.0), 'rot', 0)]


def floe_camp_hearth(R):
    """Angolo del cibo, 5 x 3,4 m: fuoco nel cerchio di sassi, paiolo appeso alla forca, pesce affumicato, due panche di tronco, ceppi, legna e provviste."""
    mb = MB()
    for row, (rr, n, z) in enumerate(((.66, 13, .06), (.62, 11, .16))):
        for j in range(n):
            a = 6.2832*(j+.5*row+R.uniform(-.1, .1))/n; stone_(mb, R, (math.cos(a)*rr, math.sin(a)*rr, z), (.30, .22, .15), math.degrees(a)+90, R.choice(SLATE_C))
            if row and j % 2 and C.lod < 2: snow_heap(mb, R, math.cos(a)*.76, math.sin(a)*.76, .12, .09, .06, math.degrees(a)+90, .12)
    with tint(mb, '#241A16'): lathe(mb, [(.54, .03, .6), (0, .07, 1.)], PLASTER, n=L3(18, 12, 8))
    for i in range(5):
        a = 6.2832*i/5+.4; d = Vector((math.cos(a), math.sin(a), 0)); woody(mb, R, [d*.48+Vector((0, 0, .09)), d*.05+Vector((0, 0, .24))], .06, .045, '#4A3226' if i % 2 else '#6E4A30', n=8, tip=False)
    for i in range(L3(12, 8, 4)): a, q = R.uniform(0, 6.28), R.uniform(0, .36); stone_(mb, R, (math.cos(a)*q, math.sin(a)*q, .10), (.11, .09, .06), R.uniform(0, 180), R.choice(('#E0782A', '#C8501C', '#F0A030')))
    for x, y in ((0, 0), (-.18, .10), (.17, -.08)): fl_flame(mb, R, x, y, .12, .55)
    for sg in (-1, 1):
        x = sg*.98
        woody(mb, R, [(x+sg*.05, 0, -.15), (x, 0, 1.0), (x-sg*.02, 0, 2.08)], .085, .065, '#7A5C40', n=10, tip=False)
        for dy in (-.45, .45): woody(mb, R, [(x+sg*.22, dy, -.08), (x, dy*.08, 1.05)], .05, .038, DEAD_D, n=7, tip=False)
        fl_lash(mb, (x, 0, 1.90), (0, 0, 1), .08, 5, .024)
    woody(mb, R, [(-1.3, 0, 1.92), (0, .01, 1.95), (1.3, 0, 1.91)], .06, .055, '#8E7660', n=10, frost=.3, tip=False)
    for i in range(6): z = 1.89-.062*i; cord(mb, [Vector((math.cos(6.2832*j/8)*.040*(i % 2 == 0), math.cos(6.2832*j/8)*.040*(i % 2 == 1), z-math.sin(6.2832*j/8)*.042)) for j in range(9)], .012, IRON_K)
    cord(mb, [Vector((math.cos(a)*.33, 0, 1.18+math.sin(a)*.36)) for a in (math.pi*i/L3(12, 8, 5) for i in range(L3(13, 9, 6)))], .022, IRON_K)
    cauldron(mb, R, .72, .34)
    for i, x in enumerate((-.72, -.55, .60, .76)):
        cord(mb, [Vector((x, 0, 1.92)), Vector((x, 0, 1.78))], .008); dried_fish(mb, R, x, 0, 1.79, .38+.04*(i % 2), '#B8804A', R.uniform(-20, 20))
    for sg, rz in ((-1, 80), (1, 104)):                                                              # panche di mezzo tronco con la pelliccia
        with put(mb, sg*1.85, -.1, 0, rz):
            for x in (-.55, .55):
                with tint(mb, '#6E5236'): log(mb, R, (x, -.02, -.06), (x, -.02, .28), .11, .10, wob=.1, seg=1, ends=(0, 1))
            with tint(mb, '#9A744C'): log(mb, R, (-.85, 0, .34), (.85, 0, .34), .17, .16, wob=.08, ends=(1, 1))
            pelt(mb, R, lambda u, v: Vector((lerp(-.5, .35, u), lerp(-.24, .24, v), .515-.10*abs(2*v-1)**2)), CS_FUR[0 if sg < 0 else 2], k=8, h=.12)
    for x, y in ((-.95, -1.15), (1.05, -1.05)):
        with tint(mb, '#7A5C40'): log(mb, R, (x, y, -.05), (x, y, .34), .20, .18, wob=.1, seg=1, ends=(0, 1))
    bowl(mb, R, 1.05, -1.05, .34, .13, fill=BROTH); cs_split_logs(mb, R, -1.6, 1.25, 3, 4, .7, 25)
    cs_crate(mb, R, 1.35, 1.2, 0, .65, .50, .40, -15)
    for i in range(4): dried_fish(mb, R, 1.18+.12*i, 1.2, .83, .34, '#8A9AB0', 90) if C.lod < 2 and i < 2 else None
    berries(mb, R, 1.45, 1.2, .45, .16, 24)
    with tint(mb, '#8A6844'): lathe(mb, [(0, 0, .7), (.22, .02, .9), (.27, .25, 1.1), (.22, .50, .9), (0, .50, .7)], PLASTER, (.55, 1.35, 0), n=L3(14, 10, 6))
    for z in (.10, .38): wrap(mb, .55, 1.35, z, .25, 2)
    woody(mb, R, [(.35, -1.25, .03), (.75, -1.40, .035)], .022, .018, '#8A6A46', n=6, tip=False); bowl(mb, R, .31, -1.23, 0, .08)
    return mb, [(*q, 'rot', 0) for q in (((-.78, -.78, -.1), (.78, .78, .7)), ((-1.12, -.2, -.1), (-.86, .2, 2.0)), ((.86, -.2, -.1), (1.12, .2, 2.0)), ((-2.12, -.95, -.1), (-1.62, .75, .5)), ((1.62, -.95, -.1), (2.12, .75, .5)), ((-2.05, .9, -.1), (-1.15, 1.6, .5)), ((.3, 1.0, -.1), (1.7, 1.6, .5)))]


def floe_camp_beacon(R):
    """Segnavia dell'accampamento, 2,9 m: ometto di pietre piatte, palo scolpito con mantello di pelo, lanterna sul braccio e freccia legata."""
    mb = MB(); z = 0
    for i, (r, n) in enumerate(((.72, 9), (.58, 8), (.46, 6), (.34, 5))):
        for j in range(n):
            a = 6.2832*(j+.5*(i % 2)+R.uniform(-.15, .15))/n; stone_(mb, R, (math.cos(a)*r*.72, math.sin(a)*r*.72, z+.11), (r*.90, r*.62, .19), math.degrees(a)+90, R.choice(('#B0A494', '#988C80', '#C0B4A0')))
            if j % 3 == 0 and C.lod < 2: snow_heap(mb, R, math.cos(a)*r*.85, math.sin(a)*r*.85, r*.24, r*.18, .07, math.degrees(a)+90, z+.17)
        z += .19
    woody(mb, R, [(0, 0, .5), (.02, 0, 1.5), (-.04, 0, 2.2)], .17, .12, '#9A8468', n=12, tip=False)
    painted(mb, M_BONE, lambda: bone(mb, R, [(-.04, 0, 2.15), (-.08, 0, 2.55), (-.02, 0, 2.92)], (.13, .09, .012), TUSK, seg=4))
    fl_lash(mb, (-.04, 0, 2.18), (0, 0, 1), .15, 7, .03, '#B9A27C')
    for a in (-2.4, -1.57, -.75):
        d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0)); c = d*.17+Vector((0, 0, 2.02)); fv_hide(mb, R, c-s_*.13, c+s_*.13, R.uniform(.8, 1.05), '#D8D0C0', d)
    fur_ring(mb, R, (0, 0, 2.02), .17, 80, .12, '#C8C0B4')
    woody(mb, R, [(0, 0, 1.80), (.35, -.02, 1.95), (.62, -.03, 2.02)], .055, .035, DEAD, n=8, tip=False)
    cord(mb, [Vector((.60, -.03, 2.0)), Vector((.60, -.03, 1.74))], .014); lantern(mb, R, .60, -.03, 1.56)
    a, b = Vector((-.62, -.62, .52)), Vector((.72, -.55, 1.02)); d = (b-a).normalized()
    woody(mb, R, [a, b], .028, .026, '#A8845A', n=7, tip=False); fl_lash(mb, a.lerp(b, .55), d, .045, 6, .014, '#8A7450')
    cs_quad(mb, [b+d*.22, b+Vector((0, 0, .09)), b+Vector((0, 0, -.09))], [hx('#8A92A0')]*3); cs_quad(mb, [b+d*.22, b+Vector((0, 0, -.09)), b+Vector((0, 0, .09))], [hx('#6A7282')]*3)
    for k in (-1, 1):
        for t in (0, .09): p = a+d*t; cs_quad(mb, [p, p-d*.16+Vector((0, 0, k*.11)), p-d*.02+Vector((0, 0, k*.11)), p+d*.10], [hx('#D8D0C0')]*4)
    snow_strip(mb, R, lambda t: Vector((.78*math.cos(6.28*t), .72*math.sin(6.28*t), -.04)), 9, (.14, .26), .10); dead_grass(mb, R, .7, -.4, 7)
    return mb, [((-.65, -.65, -.1), (.65, .65, 2.2), 'rot', 0)]


def floe_thin_crust(R):
    """Crosta sottile (pericolo), 5 x 4 m a filo di neve: ghiaccio scuro sull'acqua calda, lastre con fessure chiare, buchi aperti e orlo di neve. Senza collisioni."""
    mb = MB(); n = L3(16, 12, 9); sd = R.uniform(0, 90); K = (0, .30, .62, 1.0)
    A = [6.2832*(i+R.uniform(-.25, .25))/n for i in range(n)]
    def node(j, i):
        i %= n
        if j == 0: return Vector((.15, -.1, .012))
        a = A[i]+.12*n3((i*1.7, j*2.3, sd), 1.); k = K[j]*(1+.20*n3((math.cos(a)*1.8, math.sin(a)*1.8, sd+j), 1.))
        return Vector((math.cos(a)*2.5*k, math.sin(a)*2.0*k, .012))
    COL = ('#0E3650', '#1C5A78', '#5A9CB8')
    for j in range(1, 4):
        for i in range(n):
            P_ = [node(j-1, i), node(j, i), node(j, i+1), node(j-1, i+1)] if j > 1 else [node(0, 0), node(1, i), node(1, i+1)]
            c = sum(P_, Vector((0, 0, 0)))/len(P_); q = R.uniform(.85, 1.18)
            cols = [tuple(min(1.6, z*q) for z in hx(COL[min(2, j-1 if v < 2 and j > 1 else (j-1 if j < 3 else 2))])) for v in range(len(P_))]
            cs_quad(mb, P_, cols)
    def line(a, b, w, col, z=.018):
        d = b-a
        if d.length < 1e-4: return
        s_ = Vector((-d.y, d.x, 0)).normalized()*w; up = Vector((0, 0, z-.012)); m = a.lerp(b, .5)+Vector((R.uniform(-.08, .08), R.uniform(-.08, .08), 0))
        for p, q, w0, w1 in ((a, m, .35, 1.), (m, b, 1., .35)): cs_quad(mb, [p-s_*w0+up, q-s_*w1+up, q+s_*w1+up, p+s_*w0+up], [hx(col)]*4)
    for i in range(n):
        for j in range(3):
            if j < 2 or i % 2: line(node(j, i), node(j+1, i), .016, '#E4F6FC')
            if j and (j < 2 or i % 3): line(node(j, i), node(j, i+1), .013, '#C4E8F4')
    for x, y, L_, w, a in ((-.55, .35, 1.25, .26, .5), (.80, -.45, .95, .18, -.9), (.45, .85, .60, .11, 2.0)):   # squarci aperti, lunghi e spezzati
        m = L3(12, 10, 6); d = Vector((math.cos(a), math.sin(a), 0)); e = Vector((-d.y, d.x, 0))
        P_ = [Vector((x, y, .022))+d*math.cos(6.2832*i/m)*L_*.5*R.uniform(.85, 1.15)+e*math.sin(6.2832*i/m)*w*R.uniform(.4, 1.5) for i in range(m)]
        cs_quad(mb, P_, [hx('#04141E')]*m)
        for i in range(m): line(P_[i], P_[(i+1) % m], .018, '#8FD8E4', .026)
        for q in (P_[0], P_[m//2]): line(q, q+(q-Vector((x, y, q.z))).normalized()*R.uniform(.4, .7), .012, '#E4F6FC', .024)
    for i in range(17):
        a = 6.2832*(i+R.uniform(-.3, .3))/17; snow_heap(mb, R, math.cos(a)*2.6, math.sin(a)*2.1, R.uniform(.25, .50), R.uniform(.16, .28), R.uniform(.03, .08), math.degrees(a)+90, -.015)
    [dead_grass(mb, R, x, y, 8) for x, y in ((-2.5, .9), (2.3, -1.3))]
    return mb, []


FLOE_CAMP_SPRING = {n_: no_skirt(f_) for n_, f_ in (("floe_camp_shelter", floe_camp_shelter), ("floe_gear_rack", floe_gear_rack), ("floe_travel_sled", floe_travel_sled), ("floe_camp_hearth", floe_camp_hearth), ("floe_camp_beacon", floe_camp_beacon), ("floe_thin_crust", floe_thin_crust))}
