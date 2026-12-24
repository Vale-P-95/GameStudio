"""Oggetti di storia dalle tavole 209-221 (scelta del 24/12/2026: solo quelli che nel gioco non ci sono).
Quota 0 = suolo, fronte verso -Y, metri. Un prefisso per terra, come il resto del kit (`field_` = Hollow Plains)."""

LEATHER, PAPERC, BRASSC, IRONC = '#6E4A32', '#EFE3C4', '#E3B75C', '#4A4A52'
CORAL, TEAL, LACQUER, AMBER, REDCORD = '#D2674A', '#2F7F86', '#B8402E', '#D9962E', '#A63A2C'


def sp_box(x, y, w, d, h):
    return ((x-w/2, y-d/2, -.05), (x+w/2, y+d/2, h))


def sp_round(mb, col, prof, c=(0, 0, 0), n=None, reg=None):
    """Solido di rivoluzione tinto: prof = [(raggio, z, ombra)]."""
    with tint(mb, col): lathe(mb, prof, reg or CLEAN, c=c, n=n or L3(18, 11, 7))


def sp_post(mb, R, a, b, r0, r1=None, col=WOODM, wob=.10):
    with tint(mb, col): log(mb, R, a, b, r0, r1 or r0*.9, wob=wob)


def sp_rope(mb, pts, r=.012, col=ROPE):
    cord(mb, [Vector(p) for p in pts], r, col)


def sp_hull(mb, L, W, H, col, x=0, y=0, z=0, rz=0):
    """Scafo a spigolo con le punte rialzate e l'interno scuro, lungo X."""
    m = L3(14, 9, 6); rows = [[], [], []]
    for i in range(m+1):
        t = i/m*2-1; w = W*(1-abs(t)**2.2); lift = H*.55*abs(t)**3
        rows[0].append((t*L/2*.86, 0, lift))
        rows[1].append((t*L/2, -w, H*.75+lift))
        rows[2].append((t*L/2, w, H*.75+lift))
    k = m+1; vs = rows[0]+rows[1]+rows[2]; us = [uv(WOODS[1], p[0]/L+.5, p[1]+p[2]) for p in vs]
    fs = []; inner = []
    for i in range(m):
        fs += [(i, i+1, k+i+1, k+i), (i+1, i, 2*k+i, 2*k+i+1)]
        inner.append((k+i, k+i+1, 2*k+i+1, 2*k+i))
    with put(mb, x, y, z, rz):
        with tint(mb, col):
            mb.add(vs, fs, us, [(.95, .95, .95)]*len(vs), 0, False)
            mb.add([(p[0]*.96, p[1]*.9, p[2]-.012) for p in vs], inner, us, [(.45, .42, .40)]*len(vs), 0, False)
        for row in (rows[1], rows[2]): sp_rope(mb, row, H*.09, '#7A5A38')


def sp_paper(mb, R, x, y, z, s):
    """Foglio appallottolato: poche facce spigolose color carta."""
    n = L3(7, 6, 5); vs = [(x, y, z-s)]+[(x+s*R.uniform(.6, 1.15)*math.cos(6.283*i/n), y+s*R.uniform(.6, 1.15)*math.sin(6.283*i/n), z+s*R.uniform(-.45, .45)) for i in range(n)]+[(x+s*R.uniform(-.3, .3), y, z+s*R.uniform(.6, 1.0))]
    fs = [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(n+1, 1+i, 1+(i+1) % n) for i in range(n)]
    with tint(mb, PAPERC): mb.add(vs, fs, [uv(CLEAN, (p[0]-x)/s*.4+.5, (p[2]-z)/s*.4+.5) for p in vs], [(R.uniform(.8, 1.08),)*3 for _ in vs], 0, False)


def marsh_fog_horn(R):
    """Corno da nebbia di corteccia arrotolata su un palo a forcella, 1,9 m (tav. 209)."""
    mb = MB()
    sp_post(mb, R, (0, .05, -.3), (0, 0, 1.12), .085, .065)
    for sg in (-1, 1): sp_post(mb, R, (0, 0, 1.08), (sg*.17, 0, 1.46), .050, .032)
    for a in (.6, 2.6, 4.6): sp_post(mb, R, (.34*math.cos(a), .34*math.sin(a), -.1), (0, .03, .46), .035)
    path = [(-.78, 0, 1.30), (-.45, 0, 1.27), (-.05, 0, 1.28), (.35, 0, 1.40), (.66, 0, 1.66)]
    with tint(mb, '#8A6A42'): limb(mb, R, path, lambda t: lerp(.035, .17, t*t*.6+t*.4), '#8A6A42', L3(14, 9, 6), .14, .12, 1.6, 7, None, False)
    with put(mb, .66, 0, 1.66, 0, 0, 42):
        sp_round(mb, '#7C5C38', [(.17, -.02, .8), (.21, .10, 1.0), (.29, .18, 1.1), (.27, .20, .9)])
        sp_round(mb, '#2E2218', [(.27, .20, .6), (.17, .12, .35), (.01, .02, .2)])
    with put(mb, -.80, 0, 1.30, 0, 0, -88): sp_round(mb, BRASSC, [(.030, 0, .8), (.040, .05, 1.0), (.055, .09, 1.1), (.020, .09, .5)])
    for x, r in ((-.50, .075), (-.10, .095), (.30, .125)):
        with put(mb, x, 0, 1.28+(.08 if x > .2 else 0), 0, 0, 90): sp_round(mb, '#4A3826', [(r, -.03, .7), (r+.012, 0, 1.0), (r, .03, .7)])
    wrap(mb, 0, 0, 1.10, .085, 5); sp_rope(mb, sag((-.45, 0, 1.22), (0, -.07, 1.02), .10), .014)
    for k in range(L3(6, 4, 3)): a = 6.28*k/6; rock(mb, R, .22*math.cos(a), .22*math.sin(a), -.08, .2, .18, .18, 0)
    ring_reeds(mb, R, .5, .45, 6, .6)
    return mb, [sp_box(0, 0, .3, .3, 1.5)]


def marsh_toy_boats(R):
    """Quattro barchette giocattolo di canne unite da uno spago (tav. 209)."""
    mb = MB(); pos = [(-.42, -.05, 12), (-.05, .26, -8), (.10, -.24, 24), (.50, .06, -18)]
    for i, (x, y, a) in enumerate(pos):
        sp_hull(mb, .36, .075, .085, R.choice(('#B59A58', '#9E8A4E', '#C0A866')), x, y, .005, a)
        sp_post(mb, R, (x, y, .03), (x, y, .27), .008, .006, '#7A5A38', .02)
        col = ('#8E9A62', '#C9BF9C', '#B98A4A', '#D8CFAE')[i]
        with tint(mb, col):
            mb.add([(x, y, .27), (x+.11, y+.02, .13), (x, y, .09)], [(0, 1, 2), (2, 1, 0)], [uv(CLEAN, .2, .9), uv(CLEAN, .8, .5), uv(CLEAN, .2, .1)], [(1, 1, 1)]*3, 0, False)
    for (x0, y0, _), (x1, y1, _) in zip(pos, pos[1:]):
        sp_rope(mb, [(x0+.15, y0, .07), ((x0+x1)/2, (y0+y1)/2-.08, .012), (x1-.15, y1, .07)], .006)
    with tint(mb, '#8A6A46'): log(mb, R, (.78, -.16, .02), (.82, .06, .02), .024, wob=.06)
    sp_rope(mb, [(.65, .06, .07), (.74, -.04, .012), (.80, -.05, .03)], .006)
    return mb, [sp_box(0, 0, 1.3, .7, .12)]


def forest_tally_board(R):
    """La bacheca dei pioli accanto alla porta: chi e' uscito ha il piolo girato all'ingiu' (tav. 211)."""
    mb = MB()
    for sg in (-1, 1): sp_post(mb, R, (sg*.66, .04, -.35), (sg*.66, .04, 2.0), .075, .065, '#6E3E28'); wrap(mb, sg*.66, .04, 1.66, .08, 3)
    for i in range(6): board(mb, R, (-.475+i*.19, 0, 1.12), (.183, .07, 1.05+R.uniform(-.02, .02)), R.choice(('#8E4A30', '#9A5436', '#7E4029')))
    for z in (.62, 1.62): board(mb, R, (0, -.05, z), (1.30, .05, .09), '#5E3524')
    down = {(1, 0), (4, 0), (2, 1), (0, 2), (5, 2), (3, 3), (4, 3)}
    for c in range(6):
        for r in range(4):
            x, z = -.475+c*.19, 1.42-r*.20
            with put(mb, x, -.036, z, 0, 90): sp_round(mb, '#24160E', [(.036, 0, .7), (.001, .002, .5)], n=8)
            if (c, r) in down: sp_post(mb, R, (x, -.05, z), (x+R.uniform(-.015, .015), -.085, z-.10), .019, .016, '#D9B98C', .04)
            else: sp_post(mb, R, (x, -.03, z), (x, -.135, z+.012), .021, .024, '#C9A06A', .04)
    for sg in (-1, 1): board(mb, R, (0, sg*.17, 2.06), (1.62, .40, .05), '#5A3A2A', rx=-sg*.45)
    sp_post(mb, R, (-.82, 0, 2.16), (.82, 0, 2.16), .045, .045, '#6E3E28')
    for k in range(L3(14, 8, 3)): rock(mb, R, R.uniform(-.7, .7), R.uniform(-.18, .18), 2.12+R.uniform(-.03, .02), .14, .10, .05, 3)
    sp_rope(mb, [(.66, -.04, 1.62), (.80, -.06, 1.20)], .010)
    sp_post(mb, R, (.80, -.06, 1.20), (.81, -.06, .94), .022, .02, '#8A5A36'); sp_post(mb, R, (.74, -.06, .94), (.90, -.06, .92), .055, .055, '#7E4029')
    return mb, [sp_box(0, 0, 1.45, .25, 2.2)]


def forest_boot_bench(R):
    """La panca degli scarponi di chi non e' tornato dai grandi cedri (tav. 211)."""
    mb = MB()
    for i, y in enumerate((-.10, .10)): board(mb, R, (0, y, .44), (2.10, .19, .085), ('#8E4A30', '#7E4029')[i], rz=R.uniform(-.008, .008))
    for x in (-.82, .82):
        for sg in (-1, 1): sp_post(mb, R, (x+sg*.05, sg*.19, -.08), (x, sg*.09, .41), .055, .048, '#5E3524')
        sp_post(mb, R, (x, -.17, .18), (x, .17, .18), .032, .03, '#5E3524')
    for i, x in enumerate((-.80, -.40, 0, .40, .80)):
        with put(mb, 0, 0, .482): boots(mb, R, x, -.02, ('#4F3E34', '#6A4A34', '#3E342E', '#7A5238', '#4A4030')[i])
    for x, col in ((-.60, '#3F4A2E'), (.60, '#5A3A2A')):
        sp_round(mb, col, [(.155, 0, .7), (.15, .012, 1.0), (.078, .03, .8), (.072, .10, 1.05), (.045, .125, 1.1), (.001, .13, .9)], c=(x, .07, .483))
        sp_round(mb, '#2A1E14', [(.077, .032, .9), (.079, .052, .9)], c=(x, .07, .483))
    sp_rope(mb, [(-1.02, -.20, .44), (-.6, -.22, .36), (0, -.21, .42), (.6, -.22, .35), (1.02, -.20, .44)], .014, REDCORD)
    for k in range(L3(9, 6, 2)): rock(mb, R, R.uniform(-1.1, 1.1), R.uniform(-.28, .28), -.05, .18, .14, .10, 3)
    return mb, [sp_box(0, 0, 2.1, .45, .70)]


def forest_resin_tap(R):
    """Ceppo inciso a V con la pentola che raccoglie la resina (tav. 211)."""
    mb = MB()
    with tint(mb, '#7A4A30'): limb(mb, R, [(0, .1, -.3), (0, .1, .35), (.02, .11, .9), (-.02, .12, 1.45)], lambda t: lerp(.36, .25, min(1, t*1.6)), '#7A4A30', L3(20, 12, 8), .16, .22, .3, 11)
    for a in (.4, 1.7, 3.5, 4.7, 5.8):
        with tint(mb, '#6E3E28'): limb(mb, R, [(.22*math.cos(a), .1+.22*math.sin(a), .32), (.45*math.cos(a), .1+.45*math.sin(a), .03), (.68*math.cos(a), .1+.68*math.sin(a), -.10)], lambda t: lerp(.11, .025, t), '#6E3E28', 8, .15, .1, .3, 4)
    for sg in (-1, 1): board(mb, R, (sg*.10, -.165, 1.02), (.055, .05, .40), '#E2B878', ry=sg*.56)
    board(mb, R, (0, -.19, .84), (.10, .12, .025), '#C9A06A', rx=.31)
    with tint(mb, AMBER):
        for x, z0, z1 in ((0, .84, .66), (-.035, .92, .86), (.05, .97, .90)): cord(mb, [Vector((x, -.20, z0)), Vector((x*.6, -.235, (z0+z1)/2)), Vector((x*.4, -.235, z1))], .012, AMBER)
    sp_round(mb, IRONC, [(.02, 0, .5), (.12, .01, .7), (.165, .09, .95), (.155, .17, 1.05), (.13, .20, .9), (.15, .225, 1.1), (.125, .225, .5)], c=(0, -.27, .44), reg=IRON)
    sp_round(mb, AMBER, [(.128, 0, 1.0), (.07, .012, 1.15), (.001, .016, 1.25)], c=(0, -.27, .645))
    sp_rope(mb, [(-.14, -.27, .665), (-.07, -.27, .80), (0, -.20, .85), (.07, -.27, .80), (.14, -.27, .665)], .009, IRONC)
    for k in range(L3(10, 6, 2)): rock(mb, R, R.uniform(-.25, .25), .1+R.uniform(-.2, .2), 1.42+R.uniform(-.03, .03), .14, .12, .07, 3)
    return mb, [sp_box(0, .05, .66, .70, 1.45)]


def sp_cone(mb, R, x, y, z, r, h, col, tilt=0):
    """Pigna: tre o quattro corone di scaglie una sull'altra."""
    with put(mb, x, y, z, R.uniform(0, 360), tilt):
        k = L3(5, 3, 2); prof = []
        for i in range(k):
            t = i/k; w = r*(1-.62*t)*(.75+.5*math.sin(math.pi*(t*.7+.25)))
            prof += [(w*.62, h*t, .6), (w, h*(t+.30/k), 1.12)]
        sp_round(mb, col, prof+[(.004, h, .9)], n=L3(11, 8, 6))


def forest_cone_shrine(R):
    """Altarino di pigne impilate e corda rossa intrecciata sopra una radice (tav. 211)."""
    mb = MB()
    for p in ([(-.75, .05, -.12), (-.35, .0, .10), (.1, .03, .16), (.45, -.05, .04), (.78, -.1, -.12)], [(-.1, .4, -.12), (0, .2, .08), (.1, .0, .14), (.2, -.3, -.05), (.3, -.5, -.14)]):
        with tint(mb, '#6E3E28'): limb(mb, R, p, lambda t: .05+.08*math.sin(math.pi*t), '#6E3E28', 9, .15, .16, .5, 5)
    z = .14
    for k, (n, rr) in enumerate(((7, .24), (5, .17), (3, .09), (1, 0))):
        for i in range(n):
            a = 6.283*i/n+k*.5; sp_cone(mb, R, rr*math.cos(a), rr*math.sin(a), z, .095-.006*k, .19, R.choice(('#8A5A34', '#7A4E2E', '#9A6A3E')), R.uniform(-12, 12))
        z += .135
    sp_cone(mb, R, 0, 0, z-.01, .075, .20, '#9A6A3E')
    for z_, r_ in ((.22, .34), (.36, .26), (.50, .165)):
        for ph in (0, 1):
            m = L3(40, 24, 12)
            sp_rope(mb, [((r_+.012*math.sin(a*11+ph*3.14))*math.cos(a), (r_+.012*math.sin(a*11+ph*3.14))*math.sin(a), z_+.014*math.cos(a*11+ph*3.14)) for a in (6.283*i/m for i in range(m+1))], .013, REDCORD)
    for sg in (-1, 1): tatters(mb, R, sg*.15, -.26, .36, 3, .26)
    for k in range(L3(12, 8, 3)): a = R.uniform(0, 6.28); rock(mb, R, R.uniform(.38, .6)*math.cos(a), R.uniform(.3, .5)*math.sin(a), -.04, .13, .11, .09, 3)
    return mb, [sp_box(0, 0, .66, .66, .75)]


def field_abandoned_table(R):
    """La tavola lasciata a meta' pasto: due ciotole, la brocca, lo sgabello rovesciato, il grano sparso (tav. 213)."""
    mb = MB()
    for i, y in enumerate((-.24, -.08, .08, .24)): board(mb, R, (0, y, .76), (1.45, .15, .05), ('#B39A74', '#A68C68', '#BCA47E', '#9E8462')[i], rz=R.uniform(-.012, .012))
    for x in (-.60, .60):
        for sg in (-1, 1): sp_post(mb, R, (x+(.06 if x > 0 else -.06), sg*.30, -.06), (x, sg*.20, .74), .048, .044, '#8C7458')
        board(mb, R, (x, 0, .70), (.09, .56, .08), '#8C7458')
    board(mb, R, (0, 0, .30), (1.22, .08, .07), '#8C7458')
    with put(mb, .28, -.05, .80, 4):
        with tint(mb, '#D9B45E'): cloth(mb, R, .40, .001, '#D9B45E', .004)
        for i in range(4): board(mb, R, (0, -.24+i*.008, -.05-i*.07), (.42, .012, .075), ('#D9B45E', '#C9783E')[i % 2], rx=-.10)
        board(mb, R, (0, .0, -.002), (.42, .50, .008), '#D9B45E')
    for x, y in ((-.42, -.14), (.36, .12)):
        sp_round(mb, '#B5683A', [(.05, 0, .7), (.085, .02, .85), (.115, .075, 1.05), (.105, .085, 1.1), (.075, .045, .6), (.001, .035, .45)], c=(x, y, .79))
    sp_round(mb, '#A85A34', [(.04, 0, .7), (.095, .05, .9), (.10, .12, 1.05), (.045, .20, .9), (.04, .26, 1.0), (.056, .285, 1.1), (.03, .28, .4)], c=(-.05, .16, .787))
    sp_rope(mb, [(.0, .16, 1.04), (.11, .16, .98), (.05, .16, .90)], .012, '#A85A34')
    sp_post(mb, R, (-.20, -.14, .80), (-.05, -.21, .795), .009, .007, '#8C7458')
    with put(mb, -.92, -.22, .19, 25, 0, 96):
        sp_round(mb, '#9E8462', [(.001, -.03, .8), (.19, -.025, 1.0), (.19, .025, 1.05), (.001, .03, .9)])
        for a in (0, 2.1, 4.2): sp_post(mb, R, (.12*math.cos(a), .12*math.sin(a), 0), (.17*math.cos(a), .17*math.sin(a), -.40), .026, .022, '#8C7458')
    for dx, dy, r, h in ((0, 0, .17, .06), (.15, .07, .11, .035), (-.13, -.06, .09, .03), (.05, -.14, .08, .025)):
        sp_round(mb, '#D8B35A', [(r, 0, .8), (r*.55, h*.7, 1.0), (.001, h, 1.15)], c=(.55+dx, -.42+dy, -.004), n=L3(9, 7, 5))
    for k in range(L3(150, 60, 0)):
        x, y, z = (R.gauss(.55, .26), R.gauss(-.44, .14), .006) if k % 3 else (R.gauss(-.36, .10), R.gauss(-.18, .06), .791)
        with tint(mb, R.choice(('#E2BE62', '#C9A24A', '#EFD27E'))):
            a = R.uniform(0, 3.14); dx, dy = .016*math.cos(a), .016*math.sin(a)
            mb.add([(x-dx, y-dy, z), (x+dy*.35, y-dx*.35, z+.006), (x+dx, y+dy, z), (x-dy*.35, y+dx*.35, z+.006)], [(0, 1, 2, 3)], [uv(CLEAN, .2, .2), uv(CLEAN, .5, .8), uv(CLEAN, .8, .5), uv(CLEAN, .5, .2)], [(1, 1, 1)]*4, 0, False)
    return mb, [sp_box(0, 0, 1.45, .65, .80), sp_box(-.92, -.22, .42, .42, .40)]


def mountain_lot_drum(R):
    """Il tamburo del sorteggio: lacca vermiglia, cerchi di bronzo e otto gettoni, uno per valle (tav. 215)."""
    mb = MB()
    for x in (-.62, .62):
        for sg in (-1, 1): sp_post(mb, R, (x, sg*.48, -.05), (x, sg*.05, .98), .055, .048, '#7A4A32')
        board(mb, R, (x, 0, .34), (.09, .66, .09), LACQUER)
        with put(mb, x, 0, .98, 0, 0, 90): sp_round(mb, BRASSC, [(.001, -.07, .7), (.09, -.06, .9), (.09, .06, 1.1), (.001, .07, .8)])
    board(mb, R, (0, 0, .34), (1.34, .09, .09), LACQUER)
    with put(mb, 0, 0, .98, 0, -38):                                     # asse lungo -Y inclinato: la bocca guarda in alto verso chi arriva
        with put(mb, 0, 0, 0, 0, 90):                                    # z locale = verso la bocca
            sp_round(mb, LACQUER, [(.001, -.36, .5), (.36, -.36, .7), (.46, -.20, .95), (.49, 0, 1.08), (.46, .20, 1.0), (.39, .34, .85)], n=L3(28, 16, 9))
            for z, r in ((-.31, .40), (-.13, .482), (.13, .482), (.31, .418)):
                sp_round(mb, BRASSC, [(r, z-.028, .75), (r+.022, z, 1.15), (r, z+.028, .8)], n=L3(28, 16, 9))
            sp_round(mb, BRASSC, [(.39, .33, .8), (.42, .37, 1.15), (.36, .38, .9)], n=L3(28, 16, 9))
            sp_round(mb, '#4A2418', [(.36, .37, .6), (.34, .24, .45), (.001, .24, .5)], n=L3(28, 16, 9))
            for i in range(8):                                           # otto, contati: sette in cerchio e uno al centro
                a = 6.283*i/7; x, y = (0, 0) if i == 7 else (.215*math.cos(a), .215*math.sin(a))
                sp_round(mb, '#E8CD96', [(.082, .0, .7), (.088, .03, 1.0), (.062, .055, 1.15), (.001, .06, 1.2)], c=(x, y, .25), n=L3(14, 10, 8))
                sp_round(mb, LACQUER, [(.022, 0, .9), (.001, .006, 1.0)], c=(x, y, .311), n=8)
    sp_rope(mb, [(.69, 0, .98), (.84, 0, .98), (.84, 0, 1.22)], .022, IRONC)
    sp_post(mb, R, (.80, 0, 1.22), (1.02, 0, 1.22), .030, .030, '#7A4A32')
    for x in (-.62, .62): tatters(mb, R, x, -.14, .84, 3, .36)
    return mb, [sp_box(0, 0, 1.45, 1.05, 1.40)]


def sp_prow(mb, R, x, col, trim):
    """Prua ornamentale ricurva a ricciolo su un basamento di sassi."""
    path = [(x-.55, 0, .34), (x-.15, 0, .38), (x+.18, 0, .62), (x+.28, 0, 1.05), (x+.18, 0, 1.45), (x-.08, 0, 1.62), (x-.30, 0, 1.50), (x-.28, 0, 1.28), (x-.13, 0, 1.26)]
    with tint(mb, col): limb(mb, R, path, lambda t: lerp(.17, .035, t**.8), col, L3(14, 9, 6), .12, .10, 0, 3)
    for dy in (-.13, .13): sp_rope(mb, [(p[0]+.03, dy*(1-i/9), p[2]) for i, p in enumerate(path)], .024, trim)
    for i, (z, w) in enumerate(((.16, .50), (.30, .62), (.44, .72))):
        for sg in (-1, 1): board(mb, R, (x-.34-.02*i, sg*(.10+.055*i), z), (w, .045, .135), col if i != 1 else trim, rx=sg*.42, ry=-.12)
    for y in (-.16, .16): sp_post(mb, R, (x-.62, y, .02), (x-.62, y, .50), .032, .028, '#8C7B65')
    wrap(mb, x+.24, 0, .82, .15, 4)
    for k in range(L3(7, 5, 3)): a = 6.28*k/7; rock(mb, R, x-.25+.34*math.cos(a), .24*math.sin(a), -.08, .3, .24, .20, 0)


def coast_shore_prows(R):
    """Le due prue gemelle, corallo e verde mare: una per riva (tav. 217)."""
    mb = MB()
    sp_prow(mb, R, -.95, CORAL, '#E8D9B0'); sp_prow(mb, R, .95, TEAL, '#E8D9B0')
    return mb, [sp_box(-1.2, 0, 1.0, .55, 1.6), sp_box(.7, 0, 1.0, .55, 1.6)]


def coast_salt_trough(R):
    """Vasca di legno colma di sale col rastrello appoggiato (tav. 217)."""
    mb = MB()
    for y in (-.20, 0, .20): board(mb, R, (0, y, .36), (1.70, .19, .045), '#8C7B65')
    for sg in (-1, 1):
        board(mb, R, (0, sg*.33, .47), (1.78, .055, .22), '#9A8970', rx=sg*-.16)
        board(mb, R, (sg*.86, 0, .47), (.055, .66, .22), '#7E6E58', ry=sg*.16)
        for y in (-.30, .30): sp_post(mb, R, (sg*.72, y*1.15, -.06), (sg*.70, y, .42), .055, .05, '#7E6E58'); wrap(mb, sg*.71, y, .38, .062, 3)
    sp_round(mb, '#F2F0EA', [(.29, 0, .85), (.23, .10, 1.0), (.10, .20, 1.1), (.001, .23, 1.2)], c=(-.45, 0, .385))
    sp_round(mb, '#EDEBE6', [(.30, 0, .85), (.20, .07, 1.0), (.001, .13, 1.15)], c=(.30, 0, .385))
    for k in range(L3(130, 45, 0)):
        x = R.uniform(-.78, .78); y = R.uniform(-.27, .27); s = R.uniform(.012, .030)
        z = .39+max(0, .22*(1-math.hypot(x+.45, y)/.33), .12*(1-math.hypot(x-.30, y)/.34))
        with tint(mb, R.choice(('#FFFFFF', '#E6EEF2', '#F4EDE4'))):
            mb.add([(x-s, y, z), (x, y-s, z+.004), (x+s, y, z), (x, y+s, z+.004), (x, y, z+s*1.3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(CLEAN, .2, .3), uv(CLEAN, .8, .3), uv(CLEAN, .8, .8), uv(CLEAN, .2, .8), uv(CLEAN, .5, .5)], [(1.05, 1.05, 1.05)]*5, 0, False)
    sp_post(mb, R, (1.18, -.52, .06), (.58, -.02, .66), .024, .022, '#B08A58')
    board(mb, R, (1.20, -.54, .09), (.09, .42, .07), '#8C7B65', rz=-.70)
    for i in range(6):
        t = -.17+i*.068; px, py = 1.20+t*.64, -.54+t*.77
        sp_post(mb, R, (px, py, .07), (px+.015, py-.015, -.01), .014, .009, '#7E6E58', .02)
    return mb, [sp_box(0, 0, 1.80, .72, .60)]


def floe_story_box(R):
    """L'astuccio delle storie: rotoli legati col filo rosso, su un trespolo di legno di deriva (tav. 219)."""
    mb = MB()
    for x in (-.30, .30):
        for sg in (-1, 1): sp_post(mb, R, (x, sg*.24, -.05), (x, -sg*.10, .46), .030, .026, '#B9AE9A')
        wrap(mb, x, .06, .24, .048, 4)
    board(mb, R, (0, 0, .46), (.78, .36, .04), '#A89C86')
    for sg in (-1, 1):
        board(mb, R, (0, sg*.155, .56), (.70, .035, .17), LEATHER)
        board(mb, R, (sg*.335, 0, .56), (.035, .30, .17), LEATHER)
    board(mb, R, (0, .235, .755), (.70, .025, .28), LEATHER, rx=-.42)
    board(mb, R, (0, .215, .752), (.64, .012, .23), '#8A6A4C', rx=-.42)
    for sg in (-1, 1):
        sp_rope(mb, [(sg*.22, -.18, .48), (sg*.22, -.18, .655), (sg*.22, -.12, .66)], .013, '#3E2A1C')
        with put(mb, sg*.22, -.176, .60, 0, 90): sp_round(mb, BRASSC, [(.028, 0, .8), (.001, .014, 1.2)], n=8)
    for i, (x, y, z) in enumerate(((-.22, -.06, .545), (-.07, -.06, .545), (.08, -.06, .545), (.23, -.06, .545), (-.14, .05, .575), (.01, .05, .575), (.16, .05, .575))):
        with tint(mb, R.choice((PAPERC, '#E2D2AA'))): log(mb, R, (x, y-.09, z), (x+R.uniform(-.015, .015), y+.09, z+.045), .050, .050, wob=.02)
        with put(mb, x, y, z+.022, 0, 90): sp_round(mb, REDCORD, [(.052, -.012, .9), (.056, 0, 1.1), (.052, .012, .9)], n=L3(12, 8, 6))
        if i < 4: sp_rope(mb, [(x, y-.04, z+.05), (x+.025, -.19, z+.02), (x+.02, -.20, z-.07)], .005, REDCORD)
    for k in range(2):
        with tint(mb, PAPERC): log(mb, R, (.46+k*.09, -.24, .035), (.40+k*.13, -.02, .035), .034, .034, wob=.02)
    return mb, [sp_box(0, 0, .80, .50, .70)]


def floe_ice_fishing(R):
    """Sgabello, buco nel ghiaccio, canna corta, tavoletta della lenza e due pesci (tav. 219)."""
    mb = MB()
    sp_round(mb, '#12303E', [(.27, .012, 1.0), (.14, .016, .8), (.001, .018, .6)], n=L3(20, 12, 8))
    for k in range(L3(14, 9, 6)):
        a = 6.283*k/L3(14, 9, 6); r = R.uniform(.30, .36); s = R.uniform(.07, .12)
        sp_round(mb, R.choice(('#CFE7F2', '#BFE1EE', '#E4F2F8')), [(s, -.02, .8), (s*.9, s*.45, 1.0), (s*.4, s*.8, 1.15), (.001, s*.85, 1.2)], c=(r*math.cos(a), r*math.sin(a), 0), n=L3(7, 6, 5))
    with put(mb, -.72, .08, 0):
        sp_round(mb, '#8A6A4C', [(.001, .38, .8), (.21, .385, 1.0), (.22, .42, 1.1), (.001, .44, 1.0)])
        sp_round(mb, '#D8D2C4', [(.20, .42, .9), (.17, .47, 1.05), (.08, .50, 1.1), (.001, .505, 1.1)])
        for a in (.5, 2.6, 4.7): sp_post(mb, R, (.19*math.cos(a), .19*math.sin(a), -.03), (.11*math.cos(a), .11*math.sin(a), .39), .028, .026, '#B9AE9A')
    for x in (.42, .58): sp_post(mb, R, (x, -.20, -.03), (.50, -.20, .24), .018, .016, '#B9AE9A')
    sp_post(mb, R, (.80, -.30, .05), (.05, -.04, .46), .016, .007, '#7A5A38', .02)
    sp_rope(mb, [(.05, -.04, .46), (.02, -.01, .20), (0, 0, .02)], .004, '#D9D2C0')
    board(mb, R, (.48, .32, .025), (.28, .12, .035), '#7A5A38', rz=.5)
    for i in range(5): sp_rope(mb, [(.40+i*.04, .26+i*.022, .048), (.35+i*.04, .35+i*.022, .048)], .005, '#D9D2C0')
    for dx, dy, a in ((.30, -.52, .3), (.55, -.60, -.2)):
        d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((dx, dy, .045))
        with tint(mb, '#8FA8B4'): limb(mb, R, [c-d*.17, c-d*.05, c+d*.07, c+d*.15], lambda t: .012+.042*math.sin(math.pi*min(1, t*.9)), '#8FA8B4', 8, .1, .02, 0, 2)
        side = Vector((-d.y, d.x, 0))
        with tint(mb, '#5F7C8C'):
            mb.add([c+d*.14, c+d*.24+side*.06+Vector((0, 0, .004)), c+d*.21, c+d*.24-side*.06+Vector((0, 0, .004))], [(0, 1, 2, 3), (3, 2, 1, 0)], [uv(CLEAN, .2, .5), uv(CLEAN, .8, .9), uv(CLEAN, .6, .5), uv(CLEAN, .8, .1)], [(1, 1, 1)]*4, 0, False)
    return mb, [sp_box(-.72, .08, .45, .45, .50)]


def hold_message_post(R):
    """Colonnina dei messaggi: tubo d'ottone, cassetta a sportello e capsula (tav. 221)."""
    mb = MB()
    sp_round(mb, '#8E8C86', [(.34, -.05, .7), (.34, .08, 1.0), (.27, .10, 1.05), (.25, .24, .9), (.20, .27, 1.1), (.001, .27, .8)], reg=PLASTER, n=8)
    sp_round(mb, '#2E3A5A', [(.10, .27, .8), (.085, .36, 1.0), (.075, 1.20, 1.0)], reg=IRON)
    sp_round(mb, BRASSC, [(.070, 1.20, .9), (.070, 1.86, 1.1), (.055, 1.90, .9), (.055, 2.10, 1.0), (.085, 2.12, 1.15), (.075, 2.17, .9), (.02, 2.26, 1.2), (.001, 2.30, 1.0)])
    for z, r in ((.36, .105), (.80, .095), (1.20, .10), (1.70, .085)):
        sp_round(mb, BRASSC, [(r*.85, z-.035, .7), (r, z, 1.2), (r*.85, z+.035, .8)])
    sp_rope(mb, [(.05, 0, 1.55), (.20, -.02, 1.56), (.23, -.08, 1.42), (.22, -.12, 1.22)], .034, BRASSC)
    sp_round(mb, BRASSC, [(.001, .93, .5), (.115, .95, .8), (.12, 1.20, 1.1), (.135, 1.22, 1.15), (.10, 1.22, .5), (.095, 1.05, .35), (.001, 1.05, .3)], c=(.22, -.14, 0))
    with put(mb, .22, -.02, 1.23, 0, -62): sp_round(mb, BRASSC, [(.001, 0, .8), (.13, .005, 1.0), (.12, .03, 1.15), (.001, .045, 1.0)], c=(0, -.12, 0))
    with put(mb, .20, -.17, 1.02, 0, 16):
        sp_round(mb, BRASSC, [(.001, 0, .7), (.040, .02, .9), (.040, .22, 1.1), (.001, .245, .9)])
        sp_round(mb, REDCORD, [(.044, .10, .9), (.047, .12, 1.1), (.044, .14, .9)])
    with put(mb, 0, -.10, .68, 0, 90): sp_round(mb, REDCORD, [(.055, 0, .8), (.048, .018, 1.1), (.022, .022, .8), (.001, .024, 1.0)])
    sp_rope(mb, [(.22, -.25, 1.00), (.27, -.24, .80), (.14, -.16, .72), (.07, -.07, .80)], .007, BRASSC)
    with put(mb, -.075, 0, 1.55, 0, 0, -90):
        sp_round(mb, '#E8E0C8', [(.001, .0, .9), (.075, .005, 1.0), (.070, .02, 1.1), (.001, .025, 1.15)], n=L3(16, 10, 7))
        sp_round(mb, BRASSC, [(.075, 0, .7), (.088, .014, 1.2), (.072, .028, .8)], n=L3(16, 10, 7))
    return mb, [sp_box(0, 0, .62, .62, 2.3)]


def hold_page_bin(R):
    """La cassa delle pagine scartate: fogli appallottolati e strisce di carta (tav. 221)."""
    mb = MB()
    for i, z in enumerate((.11, .28, .45)):
        for sg in (-1, 1):
            board(mb, R, (0, sg*(.29+.012*i), z), (.84+.02*i, .04, .155), ('#5A4030', '#66483A', '#503A2C')[i])
            board(mb, R, (sg*(.40+.012*i), 0, z), (.04, .58+.02*i, .155), ('#66483A', '#503A2C', '#5A4030')[i])
    board(mb, R, (0, 0, .05), (.80, .56, .03), '#3E2E22')
    for x in (-.42, .42):
        for y in (-.31, .31): sp_post(mb, R, (x, y, -.02), (x*1.05, y*1.05, .56), .035, .032, '#3A2A20', .03)
    for y in (-.335, .335):
        for x in (-.28, .28): board(mb, R, (x, y, .30), (.05, .014, .48), IRONC)
    for k in range(L3(46, 24, 10)):
        x, y = R.uniform(-.30, .30), R.uniform(-.20, .20)
        sp_paper(mb, R, x, y, .50+R.uniform(-.04, .05)+.14*max(0, 1-math.hypot(x, y)/.34), R.uniform(.065, .11))
    for k in range(L3(7, 5, 2)):
        a = R.uniform(0, 6.28); sp_paper(mb, R, R.uniform(.5, .72)*math.cos(a), R.uniform(.42, .56)*math.sin(a), .06, R.uniform(.05, .085))
    for k in range(L3(12, 7, 3)):
        x = R.uniform(-.34, .34); sg = R.choice((-1, 1)); drop = R.uniform(.20, .50)
        ribbon(mb, R, [(x, sg*.22, .60), (x+R.uniform(-.03, .03), sg*.34, .56), (x+R.uniform(-.08, .08), sg*.36, .56-drop)], R.uniform(.028, .045), PAPERC)
    return mb, [sp_box(0, 0, .92, .70, .65)]


def hold_sickbed(R):
    """La barella lasciata davanti a un'imposta chiusa, col bollitore di erbe sul braciere (tav. 221)."""
    mb = MB()
    for y in (-.36, .36):
        sp_post(mb, R, (-1.18, y, .40), (1.18, y, .40), .032, .032, '#6A4A34', .03)
        for x in (-.82, .82): sp_post(mb, R, (x, y, -.03), (x, y, .40), .038, .034, '#5A4030')
    for x in (-.82, .82): sp_post(mb, R, (x, -.36, .24), (x, .36, .24), .024, .024, '#5A4030')
    with tint(mb, '#D8CFAE'):
        sheet(mb, lambda u, v: Vector((-.96+1.92*u, -.355+.71*v, .425-.035*math.sin(math.pi*u)*math.sin(math.pi*v))), L3(12, 6, 3), L3(5, 3, 2), CLEAN)
    with tint(mb, '#3E4E7A'):
        sheet(mb, lambda u, v: Vector((-.30+1.24*u, -.40+.80*v, .44+.075*math.sin(math.pi*v)**.5*(1+.22*math.sin(u*13+v*5))-(.13 if v in (0, 1) else 0))), L3(14, 8, 4), L3(8, 5, 3), CLEAN)
    board(mb, R, (-.30, 0, .535), (.11, .70, .022), '#D8CFAE')
    with tint(mb, '#EFE6D0'):
        for z0, s in ((.0, 1.0), (.028, .8)):
            sheet(mb, lambda u, v: Vector((-.94+.38*u, -.24+.48*v, .435+z0+.075*s*(math.sin(math.pi*u)*math.sin(math.pi*v))**.4)), L3(8, 5, 3), L3(8, 5, 3), CLEAN)
    with put(mb, 1.02, -.72, 0):
        for a in (.3, 2.4, 4.5): sp_post(mb, R, (.17*math.cos(a), .17*math.sin(a), -.02), (.09*math.cos(a), .09*math.sin(a), .20), .016, .016, IRONC, .02)
        sp_round(mb, IRONC, [(.02, .16, .5), (.15, .19, .8), (.17, .26, 1.0), (.14, .27, .4), (.001, .25, .3)], reg=IRON)
        heap(mb, R, 0, 0, .27, .20, .20, '#E86A2A', 8, .05)
        sp_round(mb, '#3A3A42', [(.02, .30, .5), (.12, .31, .8), (.165, .39, 1.0), (.14, .48, 1.15), (.07, .52, 1.0), (.065, .545, 1.1), (.02, .57, 1.2), (.001, .575, .9)], reg=IRON)
        sp_rope(mb, [(.14, 0, .40), (.22, 0, .45), (.27, 0, .53)], .022, '#3A3A42')
        sp_rope(mb, [(-.11, 0, .50), (-.08, 0, .66), (.08, 0, .66), (.11, 0, .50)], .012, IRONC)
    sp_round(mb, '#8C8474', [(.06, 0, .7), (.085, .02, .9), (.095, .09, 1.05), (.075, .09, .5), (.001, .06, .4)], c=(.55, -.60, 0))
    return mb, [sp_box(0, 0, 2.36, .80, .60)]


def sp_seeded(f):
    """Godot vuole la superficie dell'erba per prima (vedi surface_maps): dove non c'e' erba ne resta un filo sepolto."""
    def g(R):
        mb, boxes = f(R)
        if 1 not in mb.m: mb.add([(-.004, 0, -.3), (.004, 0, -.3), (0, 0, -.29)], [(0, 1, 2)], [uv(CLEAN, .4, .4), uv(CLEAN, .6, .4), uv(CLEAN, .5, .6)], [(1, 1, 1)]*3, 1, False)
        return mb, boxes
    return g


STORY = {f.__name__: sp_seeded(f) for f in (marsh_fog_horn, marsh_toy_boats, forest_tally_board, forest_boot_bench, forest_resin_tap, forest_cone_shrine,
                                 field_abandoned_table, mountain_lot_drum, coast_shore_prows, coast_salt_trough, floe_story_box, floe_ice_fishing,
                                 hold_message_post, hold_page_bin, hold_sickbed)}
BARE = {k for k in STORY if k.startswith(('floe_', 'hold_'))}   # neve e selciato: niente erba ai piedi
