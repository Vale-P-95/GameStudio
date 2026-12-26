# Interni della casa alta di Cedar Deep, piano terra: la sala dei boscaioli (tavole cedar-deep-interni-concept.jpg e 02-cedar-boscaioli.jpg, zero crediti).
# Fissa lo stile comune della casa alta e delle case tonde: tronchi di cedro dorato fuori dal rosso della segheria, ferro brunito, verde bosco e rosso mattone nei tessuti.
C50_LOGS = ('#A8703C', '#B47C44', '#966232', '#BC884E', '#9E6A38')
C50_WOOD, C50_DARK = '#7E5230', '#5E3C26'
C50_PAINT = ('#6E7C58', '#647250', '#788662', '#5C6A4A')                                             # assi dipinte di verde bosco, scolorite: le due testate
C50_FLOOR = ('#8E5E38', '#9C6A40', '#7E5232', '#A87446', '#865834')
C50_STONE = ('#8E8C98', '#A09CA2', '#7C7A88', '#AAA49E')
C50_CLOTH = dict(green='#46603A', brick='#A8432F', cream='#E2D2B0', ochre='#C9923E', teal='#3E6E72')


def c50_ribbon(mb, x, y, z, col, L=.20):
    """Nastro annodato a un manico: due code che cadono e il nodo."""
    soft(mb, (x, y, z-.014), (.050, .040, .030), col, 2.2, .06, 10, 6)
    for s in (-1, 1):
        f = lambda u, v, s=s: Vector((x+s*(.006+.030*v)+.018*(u-.5), y-.016-.010*math.sin(5*v+s), z-L*v*(1 if s < 0 else .78)))
        for flip in (False, True):
            sheet(mb, f, 2, 8, PLASTER, lambda u, v: tuple(q*(1.05-.25*v) for q in hx(col)), lambda u, v: (.3+.1*u, .3+.3*v), flip=flip)


def c50_mug_down(mb, x, y, z, col):
    """Tazza capovolta: il posto di chi non torna."""
    turn(mb, [(.047, 0, .7), (.050, .006, 1), (.047, .012, .9), (.045, .050, 1), (.041, .094, .95), (.036, .102, 1.05), (0, .104, 1.05)], col, (x, y, z), PLASTER, 20, sm=1)
    tube(mb, [(x+.040, y-.012, z+.026), (x+.076, y-.024, z+.036), (x+.076, y-.024, z+.068), (x+.038, y-.012, z+.080)], .0075, col=col, n=8, reg=PLASTER)


def c50_axe(mb, x, z, L, a, col, y):
    """Ascia appesa per la testa: ferro brunito con lo smusso e il filo lucidi, facce rivolte a chi guarda (axe_hung le ha al rovescio)."""
    P = [(-.055, -.030), (-.055, .036), (.05, .036), (.112, .070), (.128, .010), (.112, -.064), (.05, -.034)]
    E = [(.112, .070), (.135, .088), (.158, .012), (.135, -.082), (.112, -.064), (.128, .010)]
    n = len(P)
    half = lambda p: .026 if p < .06 else .009 if p < .13 else .003
    with put(mb, x, y, z, 0, 0, a):
        tube(mb, [(0, 0, .03), (.012, 0, -L*.4), (-.012, 0, -L*.78), (.018, 0, -L)], .018, .021, col, 9, W_PAINT[1], 4)
        for poly, tone, sh in ((P, '#6E767C', (.8, .85, 1.0, 1.15, 1.1, 1.05, .9)), (E, '#C4CAC8', (.95, 1.15, 1.2, 1.1, .95, .95))):
            m = len(poly)
            for s in (-1, 1):
                ring = tuple(range(m))[::-1] if s < 0 else tuple(range(m))
                with tint(mb, tone):
                    mb.add([(p, s*half(p), q) for p, q in poly], [ring], [uv(PLASTER, .5+p, .5+q) for p, q in poly], list(sh), smooth=False)
        with tint(mb, '#7A8288'):
            for i in range(n):
                (p0, q0), (p1, q1) = P[i], P[(i+1) % n]
                for flip in (1, -1):
                    quad(mb, [(p0, -half(p0), q0), (p0, half(p0), q0), (p1, half(p1), q1), (p1, -half(p1), q1)][::flip], PLASTER, 1.)


def p_c50_eleven(R, w=3.3):
    """Le undici asce riportate dal bosco, una per ogni uomo che non e' tornato; sotto, le loro tazze capovolte. Il dodicesimo piolo e' vuoto."""
    mb = MB()
    box(mb, R, (0, -.030, 1.98), (w, .060, .15), C50_WOOD, 0, bev=.018)
    with tint(mb, '#8E3A2A'):                                                                     # panno rosso dietro le asce
        sheet(mb, lambda u, v: Vector(((u-.5)*(w-.10), -.012-.010*math.sin(38*u)*(1-v), lerp(1.02, 1.93, v))), 60, 4, PLASTER, lambda u, v: .80+.18*math.sin(38*u)*(1-v)+.10*v, lambda u, v: (.2+.6*tri_wave(u*3), .2+.5*v))
    box(mb, R, (0, -.120, .98), (w, .240, .050), C50_WOOD, 0, bev=.014)
    for s in (-1, -.33, .33, 1):
        curve_seg(mb, R, (s*(w/2-.14), -.02, .70), (s*(w/2-.14), -.06, .88), (s*(w/2-.14), -.20, .955), (.05, .05), C50_DARK)
    hafts = (HONEYC, '#8E5E34', '#B8844A', '#7E4E2C')
    ties = [C50_CLOTH[k] for k in ('brick', 'green', 'cream', 'ochre', 'teal')]
    mugs = ('#4A4644', '#7E4A34', '#6E7E4E', '#8A6A48', '#4E6A72')
    for i in range(12):
        x = lerp(-w/2+.16, w/2-.16, i/11)
        rod(mb, (x, -.02, 1.98), (x, -.14, 2.005), .012, IRONC)
        if i == 11:
            c50_ribbon(mb, x, -.125, 1.985, C50_CLOTH['brick'], .24)
            continue
        c50_axe(mb, x-.035, 1.985, R.uniform(.80, .92), R.uniform(-2, 2), hafts[i % 4], -.105)
        c50_ribbon(mb, x-.035, -.130, 1.60, ties[(i*3) % 5], R.uniform(.15, .22))
        c50_mug_down(mb, x, -.125, 1.005, mugs[(i*2) % 5])
    return mb


def p_c50_inglenook(R, h, w=2.9, d=.98):
    """Il grande focolare della sala: spalle di sasso con una panca per lato, architrave di cedro intero, cappa di assi annerite."""
    mb = MB()
    ow, oh = 1.50, 1.22
    pw = (w-ow)/2
    for s in (-1, 1):
        cx = s*(ow/2+pw/2)
        box(mb, R, (cx, -d/2+.03, oh/2), (pw-.06, d-.08, oh), '#77706A', 2, bev=.02)
        x0 = cx-pw/2
        for x, y, rz, L in ((x0, -d, 0, pw), (x0+pw, -d, 90, d), (x0, 0, -90, d)):
            with put(mb, x, y, 0, rz), tint(mb, '#928F9A'):
                stone_field(mb, R, 0, L, -.02, oh+.04, .11, row=(.18, .30), wd=(.24, .48))
        box(mb, R, (cx, -d-.22, .43), (pw+.04, .46, .075), '#96643A', 0, bev=.020)
        for q in (-1, 1):
            soft(mb, (cx+q*(pw/2-.12), -d-.22, -.02), (.26, .36, .44), R.choice(C50_STONE), 3.6, .08, 13, 9)
    box(mb, R, (0, -.10, oh/2), (ow, .16, oh+.1), '#3E3230', 2, bev=.01)
    box(mb, R, (0, -d/2-.10, .055), (ow+.06, d+.24, .13), '#6E6A72', 0, bev=.03)
    for i in range(6):
        soft(mb, (lerp(-ow/2+.08, ow/2-.08, i/5), -d-.24, -.01), (.30, .22, .18), R.choice(C50_STONE), 3.4, .10, 11, 8)
    d42_log(mb, R, -w/2-.16, w/2+.16, -d+.12, oh+.17, .185, '#7E4E32')
    z0, z1 = oh+.32, h-.02
    prof = lambda v: (lerp(w/2-.10, .62, v**.8), lerp(d-.12, .52, v**.8))
    n = 9
    for j in range(n):
        (a, da), (b, db) = prof(j/n), prof((j+1)/n)
        za, zb = lerp(z0, z1, j/n), lerp(z0, z1, (j+1)/n)
        c = tuple_hex('#8A6242', .92+.12*(j % 2))
        for V in ([(-a, -da, za), (a, -da, za), (b, -db, zb), (-b, -db, zb)], [(a, -da, za), (a, 0, za), (b, 0, zb), (b, -db, zb)], [(-a, 0, za), (-a, -da, za), (-b, -db, zb), (-b, 0, zb)]):
            with tint(mb, c):
                quad(mb, V, W_PAINT[1], .95, [(.05, .1), (.95, .1), (.95, .8), (.05, .8)])
        box(mb, R, (0, -da-.012, za+.012), (2*a+.05, .030, .030), C50_DARK, 0, bev=.008)
    for v in (.26, .70):
        a, q = prof(v)
        z = lerp(z0, z1, v)
        box(mb, R, (0, -q-.022, z), (2*a+.05, .022, .055), IRONC, 0, bev=.004)
        for i in range(5):
            soft(mb, (lerp(-a+.10, a-.10, i/4), -q-.040, z-.016), (.032, .022, .032), '#6A6462', 2, 0, 8, 6)
    with put(mb, 0, -.56, .13):
        embers(mb, R, .84, .44, 46, .070, .7)
        for y, z in ((-.12, 0), (.10, 0), (0, .10)):
            pole(mb, R, (-.38, y, .07+z), (.38, y+.05, .08+z), .062, '#5A4030')
    with put(mb, 0, -.56, .22):
        flame(mb, R, .58, .58, 4)
    rod(mb, (-ow/2-.05, -.56, oh-.06), (ow/2+.05, -.56, oh-.06), .018, IRONC)
    for x, s, c in ((-.40, .92, '#3E3A3A'), (.36, 1.14, '#46403C')):
        for i in range(3):
            ring_rod(mb, (x, -.56, oh-.10-.045*i), .024, .006, IRONC, 10, 'y' if i % 2 else 'x')
        z = oh-.62-.10*s
        tube(mb, [(x-.15*s, -.56, z+.27*s), (x, -.56, oh-.22), (x+.15*s, -.56, z+.27*s)], .009, col=IRONC, n=6, reg=PLASTER)
        turn(mb, [(0, 0, .5), (.12*s, .01, .7), (.185*s, .10*s, 1), (.180*s, .20*s, 1), (.155*s, .245*s, .9), (.175*s, .265*s, 1.1), (.155*s, .27*s, .9), (.14*s, .22*s, .4), (0, .21*s, .4)], c, (x, -.56, z), PLASTER, 26, sm=1)
    a, q = prof(.46)
    with put(mb, 0, -q-.105, lerp(z0, z1, .46), 0, -12):                                              # il segone grande dei vecchi, a riposo sulla cappa
        saw_hung(mb, R, 0, 0, 1.45, 0, .19, 0)
    mossy(mb, R, [(-w/2+.08, -d-.06, 1.10), (w/2-.10, -d-.06, .78), (w/2-.05, -.35, 1.24), (-w/2+.10, -.30, 1.25), (-ow/2-.05, -d-.24, .13)], 1.0)
    return mb


def p_c50_slab_table(R, L=3.3, w=1.02, h=.78):
    """La tavola della squadra: una sola tavola tagliata da un cedro caduto, orlo vivo, due farfalle di noce sulla crepa, tre ceppi per gambe."""
    mb = MB()
    n = 44
    edge = lambda t, s: s*(w/2+.026*math.sin(5.1*t+s)+.014*math.sin(13*t+2.3*s)+.008*math.sin(29*t))
    grain = lambda q, x: (lambda k: tuple(c*(.94+.10*k) for c in d42_mix(hx('#8E5630'), hx('#B07A46'), min(1, abs(q)**1.6))))(math.sin(26*q+3.5*math.sin(1.7*x+q)+1.2*x))
    top = lambda u, v: (lambda x: Vector((x, lerp(edge(u*2.2, -1), edge(u*2.2, 1), v), h)))((u-.5)*L*(1+.012*math.sin(9*v)))
    sheet(mb, top, 70, 34, PLASTER, lambda u, v: grain(2*v-1, (u-.5)*L), lambda u, v: (.2+.6*tri_wave(u*3), .2+.6*v))
    sheet(mb, lambda u, v: top(u, v)-Vector((0, 0, .105)), 24, 6, W_PAINT[1], .55, None, flip=True)
    for v, fl in ((0, True), (1, False)):                                                        # orlo vivo: la corteccia resta
        s = 2*v-1
        sheet(mb, lambda u, q, v=v, s=s: top(u, v)+Vector((0, s*.030*math.sin(math.pi*q), -.105*q)), 70, 5, W_PAINT[1], lambda u, q: tuple(c*(.72+.5*n3((u*46, q*3, v), 1.)) for c in hx('#7E4E34')), lambda u, q: (tri_wave(u*4), q), flip=fl)
    for u, fl in ((0, False), (1, True)):
        sheet(mb, lambda v, q, u=u: top(u, v)-Vector((0, 0, .105*q)), 24, 3, PLASTER, lambda v, q, u=u: tuple(c*(.90-.15*q) for c in grain(2*v-1, u)), None, flip=fl)
    crack = [(-L/2+.02, .06), (-L*.40, .045), (-L*.30, .075), (-L*.20, .05), (-L*.12, .06)]
    for (x0, y0), (x1, y1) in zip(crack, crack[1:]):
        seg(mb, R, (x0, y0, h+.0005), (x1, y1, h+.0005), (.012, .003), '#3A221C', .001)
    for x, y in ((-L*.36, .058), (-L*.24, .062)):
        for s in (-1, 1):
            with tint(mb, '#5E3826'):
                V = [(x-.026, y, h+.002), (x+.026, y, h+.002), (x+.052, y+s*.085, h+.002), (x-.052, y+s*.085, h+.002)]
                quad(mb, V if s > 0 else V[::-1], W_PAINT[1], 1.)
    for x in (-L*.36, 0, L*.36):
        turn(mb, [(.265, 0, .7), (.250, .05, .9), (.225, .20, 1), (.220, .45, 1), (.235, h-.12, .9)], '#7A4C34', (x, 0, 0), W_PAINT[1], 26, wob=.05)
    return mb


def p_c50_log_lamp(R, L=2.3, drop=.52, k=3):
    """Il lampadario della sala: un tronco scortecciato appeso a due catene, tre lanterne ai ganci."""
    mb = MB()
    mb.hung = True
    d42_log(mb, R, -L/2, L/2, 0, -drop, .085, '#9A6A40')
    for s in (-1, 1):
        x = s*L*.36
        for i in range(max(2, round((drop-.08)/.050))):
            ring_rod(mb, (x, 0, -.03-.050*i), .026, .006, IRONC, 10, 'y' if i % 2 else 'x')
        ring_rod(mb, (x, 0, -drop), .096, .010, IRONC, 20, 'x')
    for i in range(k):
        x = lerp(-L/2+.24, L/2-.24, i/(k-1))
        merge(mb, p_ship_lantern(R, .06, **RUSTL), x, 0, -drop-.07)
    return mb


def c50_register(m, Q):
    """Il registro del cantiere: grosso, unto, aperto su undici righe barrate di rosso."""
    box(m, Q, (0, 0, .014), (.50, .34, .028), '#5A3226', 0, bev=.006)
    for s in (-1, 1):
        f = lambda u, v, s=s: Vector((s*(.006+.228*u), .155*(2*v-1), .030+.030*math.sin(math.pi*min(1, u*1.15))**.7*(1-.35*u)))
        sheet(m, f, 12, 6, PLASTER, lambda u, v: tuple(c*(.80+.24*min(1, u*4)) for c in hx('#EADCB8')), lambda u, v: (.2+.4*u, .2+.5*v), flip=s < 0)
        for i in range(6 if s < 0 else 5):
            y = .115-.042*i
            z = .064
            box(m, Q, (s*.120, y, z), (.155, .0055, .0012), '#4A3A30', 0, bev=.0003)
            box(m, Q, (s*.120, y+.001, z+.0012), (.180, .0040, .0012), '#A8342A', 0, bev=.0003)
    tube(m, [(.02, .15, .055), (.035, -.10, .068), (.05, -.185, .030), (.06, -.215, .004)], .0045, col='#A8432F', n=5, reg=PLASTER)


def p_c50_wardrobe(R, w=1.7):
    """La parete di chi esce al taglio: mantelli cerati, corni di richiamo, caschi di cuoio sulla mensola, scarponi chiodati sotto."""
    mb = MB()
    box(mb, R, (0, -.030, 1.66), (w, .055, .12), C50_WOOD, 0, bev=.014)
    box(mb, R, (0, -.140, 1.95), (w, .28, .040), C50_WOOD, 0, bev=.012)
    for s in (-1, 1):
        curve_seg(mb, R, (s*(w/2-.10), -.02, 1.72), (s*(w/2-.10), -.05, 1.86), (s*(w/2-.10), -.22, 1.93), (.045, .045), C50_DARK)
    for i, (c, hem, L) in enumerate((('#46603A', '#C9923E', 1.06), ('#7E3E24', '#D9C08A', .98), ('#3E5E62', '#C9923E', 1.02))):
        x = lerp(-w/2+.26, w/2-.62, i/2)
        rod(mb, (x, -.03, 1.66), (x, -.15, 1.70), .014, HONEYC, reg=W_PAINT[1])
        cloak(mb, R, x, 1.72, 1.0, L, c, -.13, hem)
    x = w/2-.22
    rod(mb, (x, -.03, 1.66), (x, -.13, 1.69), .012, IRONC)
    tube(mb, [(x-.16, -.10, 1.32), (x-.05, -.10, 1.18), (x+.09, -.10, 1.22), (x+.16, -.10, 1.40)], .018, .052, '#D8BE8E', 14, PLASTER, 6)
    tube(mb, [(x-.15, -.10, 1.33), (x-.04, -.12, 1.55), (x, -.13, 1.70), (x+.06, -.12, 1.56), (x+.14, -.10, 1.37)], .006, col='#6E4430', n=5, reg=PLASTER)
    for i, x in enumerate((-.56, -.08, .42)):
        turn(mb, [(.150, 0, .8), (.156, .006, 1), (.118, .022, .9), (.114, .060, 1), (.098, .125, 1), (.058, .158, 1.05), (0, .165, 1.05)], ('#7A4E32', '#8E5E3C', '#5E4030')[i], (x, -.150, 1.970), PLASTER, 24, sm=1)
        turn(mb, [(.117, .024, .8), (.121, .034, 1), (.117, .046, .8)], IRONC, (x, -.150, 1.970), PLASTER, 24)
    return mb


def cd_great_hall(R):
    """La sala dei boscaioli, piano terra della casa alta. Qui la squadra si raduna prima del taglio, mangia, e tiene il conto di chi manca: undici asce, undici tazze, undici righe nel registro."""
    rm = Room('cd_great_hall')
    X, Y, h = 4.95, 3.75, 3.15
    D, xs, xf = X+2.55, 1.95, X+1.85
    F = port_room(rm, R, X, Y, h, [('WallFront', D, '#46603A', C50_WOOD, 'outside')],
                  [('WallFront', 1.75, 1.0, 1.15, 1.15, C50_WOOD), ('WallFront', 4.60, 1.0, 1.15, 1.15, C50_WOOD), ('WallLeft', 1.60, 1.05, 1.05, 1.10, C50_WOOD), ('WallLeft', 4.40, 1.05, 1.05, 1.10, C50_WOOD)],
                  {'*': ('tronchi', C50_LOGS), 'WallRight': ('assi', C50_PAINT), 'WallLeft': ('assi', C50_PAINT)}, pane=wood_pane, paint={'tronchi': log_wall}, wood=C50_WOOD, dado=0, floor='x', fcol=C50_FLOOR, ext='#7E7C86', planks=('#7E5636', '#8A6040', '#704A2E'), n=4)
    on_wall(rm, F, 'WallBack', p_stairs(R, 3.25, h, 1.0, '#8A5A36'), xs, out=.06)                    # la scala per la stanza del registro
    rm.col.pop()
    rm.info['stair'] = [[-X+xs+1.65, Y-.56, 0], [-X+xs-1.55, Y-.56, h], .96]
    m = MB()                                                                                         # il vano nel solaio: cornice di assi e buio sopra
    with tint(m, '#1E1410'):
        quad(m, [(-.95, -.52, .012), (-.95, .52, .012), (.95, .52, .012), (.95, -.52, .012)], PLASTER, .5)
    for s in (-1, 1):
        box(m, R, (0, s*.55, -.02), (2.06, .08, .14), C50_WOOD, 0, bev=.014)
        box(m, R, (s*.99, 0, -.02), (.08, 1.02, .14), C50_WOOD, 1, bev=.014)
    rm.put(m, -X+xs-.72, Y-.56, 0, h-.16, 'Ceiling', False)
    on_wall(rm, F, 'WallBack', p_c50_inglenook(R, h), xf, out=.02, solid=False)
    fx = -X+xf
    for s in (-1, 1):
        rm.box((fx+s*1.10-.38, Y-1.46, 0), (fx+s*1.10+.38, Y, 1.5))
    rm.box((fx-1.5, Y-1.22, 0), (fx+1.5, Y, 1.5))
    rm.light('omni', (fx, Y-1.55, .95), '#FF8A3A', 2.3, 7.2, True)
    on_wall(rm, F, 'WallBack', p_logs(R, .95, 5), 2*X-.62, out=.06)
    on_wall(rm, F, 'WallRight', p_c50_eleven(R), 4.05, out=.05, z=0)
    rm.col.pop()
    on_wall(rm, F, 'WallRight', p_bench(R, 2.6, .36, .45, '#96643A'), 4.05, out=.07)
    on_wall(rm, F, 'WallLeft', p_shelf(R, 1.05, 3, .28, .42, C50_WOOD, fill_pots(('#8A5A3A', '#6E7E4E', '#C9A878', '#4E6A72'))), 3.0, 1.02, .06, False)
    m = p_table(R, 1.75, .62, .84, '#A8743E')                                                        # il banco della cucina, sotto le finestre a sinistra
    bowl(m, -.52, .02, .84, .17, '#8A5A36', '#C9803A')
    loaf(m, R, .12, .08, .84, .32, 12)
    loaf(m, R, .40, -.08, .84, .26, 70, True)
    jar(m, .70, .12, .84, '#6E7E4E', .24, .085)
    prop(m, 'knife', 'c50_pane', lambda o, Q: knife(o, Q, 0, 0, 0), .10, -.20, .84, 14)
    on_wall(rm, F, 'WallLeft', m, 3.0, out=.42)
    on_wall(rm, F, 'WallLeft', p_barrel(R, .33, .78), 5.65, out=.44)
    tx, ty = -.35, -.55
    rm.put(p_rug_oval(R, 2.55, 1.45, ('#A8432F', '#A8432F', '#E2D2B0', '#46603A', '#46603A', '#C9923E', '#A8432F')), tx, ty, 0, .004, solid=False)
    m = p_c50_slab_table(R)
    jug(m, R, .10, .20, .78, '#4E6A3E', .26, 30)
    candle(m, R, -.22, -.02, .78)
    candle(m, R, .62, .10, .78)
    for i, (x, y, c) in enumerate(((-1.25, .28, '#7E4A34'), (-.52, -.32, '#4A4644'), (1.32, .28, '#6E7E4E'))):
        clay_mug(m, R, x, y, .78, c, 60*i)
    plate(m, R, -.88, -.24, .78)
    plate(m, R, .30, -.28, .78)
    prop(m, 'chart', 'c50_registro', c50_register, 1.02, -.12, .782, 8)
    rm.put(m, tx, ty, 0)
    for y in (-.92, .92):
        rm.put(p_bench(R, 2.7, .36, .45, '#96643A'), tx, ty+y, 0)
    x, y, rz, _ = F['WallFront']
    on_wall(rm, F, 'WallFront', p_c50_wardrobe(R), 2*X-.98, out=.05, solid=False)
    m = MB()
    for i, (px, c, a) in enumerate(((-.52, '#5E3E2A', 5), (-.16, '#6E4430', -8), (.24, '#4E3A32', 3))):
        prop(m, 'boots', f'c50_{i}', lambda o, Q, c=c: boots(o, Q, 0, 0, 0, c), -X+.98+px, -Y+.36, .004, 180+a)
    prop(m, 'keepsake', 'c50_cuneo', lambda o, Q: (box(o, Q, (0, 0, .024), (.20, .07, .048), '#D99A6A', 0, bev=.010), box(o, Q, (.02, 0, .049), (.10, .006, .003), '#5E3424', 0, bev=.0005)), X-.24, .58, .456, 80)
    prop(m, 'folded', 'c50_panni', lambda o, Q: folded(o, Q, 0, 0, 0), X-.26, -1.25, .456, 92)
    rm.put(m, 0, 0, solid=False)
    rm.put(p_axe_stump(R), X-.62, 2.25, 200)
    rm.put(p_split_basket(R, .33, .38), fx-1.92, Y-.52)
    rm.put(p_c50_log_lamp(R), tx, ty, 0, h-.16, 'Ceiling', False)
    for i in (-1, 0, 1):
        rm.light('omni', (tx+.91*i, ty, h-1.28), '#FFB45E', .72, 6.4)
    for px, py in ((3.55, -1.55), (-3.75, 1.35)):
        rm.put(p_ship_lantern(R, .22, **RUSTL), px, py, 15, h-.12, 'Ceiling', False)
        rm.light('omni', (px, py, h-.80), '#FFB45E', 1.5, 5.0)
    rm.exits += [dict(to='cd_great_loft', at=[-X+xs-1.55, h, -(Y-.56)], arrivo=[-.75, .05, -(Y-1.05)])]
    rm.info.update(size=[2*X, 2*Y, h])
    rm.ampia = True
    return rm


ROOMS.update(cd_great_hall=cd_great_hall)
THEME_OF['cd_great_hall'] = 'd42_inn'
FEW['cd_great_hall'] = 16
