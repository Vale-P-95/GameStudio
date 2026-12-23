# Interni della segheria di Cedar Deep (concept cedar-deep-interni-concept.jpg, tavola 36): casa lunga dei taglialegna, capanna tra le radici, capanna a A, casa su pali, sala delle ruote.
# Le stanze nascono gia' alle misure finali (docs/REGOLE.md 3.11). Tinte comuni: tronchi rossi di cedro, miele, muschio, verde bosco, ferro brunito.
CEDR = ('#A04E2C', '#8E4426', '#B05A34', '#7E3E24', '#A6522E'); HONEYC, MOSSC, FORG, RUSTL = '#A8743E', ('#66783A', '#566A34', '#78864A', '#4A5C30'), '#46603A', dict(metal='#5E4A3C', base='#4A3A32')
CDFL = ('#A8703E', '#B87E48', '#966236', '#AC7642', '#8A5A32'); QCED = ('#46603A', '#D9C49A', '#A04E2C', '#6E8A4A', '#C98A4A', '#7E3E24')
# ---------- il bosco oltre i vetri, i tronchi, il muschio
def wood_col(u, v, s=0.):
    """Colore del dipinto del bosco: nebbia verde, tronchi di sequoia a tre distanze, felci in basso, raggi di sole."""
    mix = lambda a, b, t: tuple(lerp(p, q, max(0., min(1., t))) for p, q in zip(a, b)); c = mix(hx('#A9C48C'), hx('#E6EFC2'), v*1.1+.25*n3((u*3, v*3, s), 1.))
    for d, (w, k, a, b) in enumerate(((.050, 7., '#8FA880', '#A3B488'), (.085, 4.3, '#7A7A56', '#8E7C58'), (.150, 2.3, '#6E3E2A', '#A85C3A'))):
        q = u*k+s*3.7+d*1.9; i = math.floor(q); x = (q-i-.5-.24*n3((i*5.3, d, s), 1.))/k; W = w*(1+.5*n3((i*3.1, d, s+2), 1.))*(1+.35*max(0, .25-v)*4)/2
        if abs(x) < W: t = x/W; c = mix(hx(a), hx(b), .5-.5*t+.5*n3((x*90, v*5, i), 1.)); c = tuple(z_*(1-.28*t*t) for z_ in c)
    g = .20+.07*n3((u*9, 1, s), 1.)+.05*n3((u*27, 2, s), 1.)
    if v < g: c = mix(hx('#2F5A2A'), hx('#7FA844'), v/g*.8+.5*n3((u*46, v*40, s), 1.))
    if n3((u*11+v*2, v*13, s+5), 1.) > .16 and v > .72: c = mix(hx('#4C7A34'), hx('#86AC4A'), .5+n3((u*40, v*40, s), 1.))
    r_ = max(0., math.sin((u*1.4+v*.8+s)*11))**6; return mix(c, hx('#FFF6CC'), .34*r_*v)
def wood_pane(mb, w, h, seed=0, lit=1.):
    WINDOWS.append((mb.M.copy(), w, h)); o = getattr(mb, 'sky', False); mb.sky = True; nx, ny = max(12, round(w/.020)), max(12, round(h/.022)); s = (seed*.37) % 1
    try:
        with glow(mb, '#FFFFFF'): mb.t = None; mb.add([(-w/2+w*i/nx, 0, h*j/ny) for j in range(ny+1) for i in range(nx+1)], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], [uv(PLASTER, .4, .4)]*((nx+1)*(ny+1)), [wood_col(i/nx, j/ny, s) for j in range(ny+1) for i in range(nx+1)], smooth=False)
    finally: mb.sky = o
def log_wall(mb, R, w, h, cols, z0=0.):
    """Parete di tronchi rossi squadrati a mano: corsi bombati, fughe scure, nodi e filo di muschio."""
    with tint(mb, '#3A221C'): quad(mb, [(0, .025, z0), (w, .025, z0), (w, .025, z0+h), (0, .025, z0+h)], PLASTER, .8)
    n = max(1, round(h/.205)); k = h/n
    for j in range(n):
        z = z0+k*(j+.5); x = 0.
        while x < w-.02:
            L = min(w-x, R.uniform(1.6, 3.2)); L = w-x if w-x-L < .5 else L; c = R.choice(cols)
            box(mb, R, (x+L/2, .0, z), (L-.006, .078, k-.018), c, 0, bev=.030); x += L
        if R.random() < .30: q = R.uniform(.1, max(.11, w-.1)); [soft(mb, (q+R.gauss(0, .10), -.030, z-k/2-.01), (.09*R.uniform(.6, 1.3), .030, .030), R.choice(MOSSC), 2, .2, 7, 5) for _ in range(5)]
def mossy(mb, R, P, s=1.):
    for x, y, z in P: [soft(mb, (x+R.gauss(0, .07)*s, y+R.gauss(0, .03)*s, z+R.uniform(-.01, .012)), (.12*s*R.uniform(.6, 1.2), .10*s, .045*s), R.choice(MOSSC), 2, .2, 8, 5) for _ in range(6)]
def cedar_room(rm, R, X, Y, h, doors, wins=(), walls=None, **k): return port_room(rm, R, X, Y, h, doors, wins, walls or {'*': ('tronchi', CEDR)}, pane=wood_pane, paint={'tronchi': log_wall}, **{**dict(wood=HONEYC, dado=0, floor='x', fcol=CDFL, ext='#7E7C86', planks=('#96683E', '#A87848', '#875A34')), **k})
def cedar_lights(rm, R, Q, k=1.): port_lights(rm, R, Q, k, **RUSTL)
# ---------- focolare, attrezzi, letti
def p_logger_hearth(R, h=2.5, w=1.75, d=.78):
    """Focolare del concept: spalle di sasso muschiate, mensola di trave, cappa rastremata con la pelle appesa, paiolo sul fuoco."""
    mb = MB(); ow, oh = .96, .98; t = w-.42; ST = ('#8E8C98', '#A09CA2', '#7C7A88', '#AAA49E')
    for x, y, rz, L, hole in ((-w/2, -d, 0, w, (w/2-ow/2, w/2+ow/2, -1, oh)), (w/2, -d, 90, d, None), (-w/2, 0, -90, d, None)):
        with put(mb, x, y, 0, rz), tint(mb, '#928F9A'): stone_field(mb, R, 0, L, -.02, 1.42, .13, row=(.17, .30), wd=(.22, .46), hole=hole)
    with tint(mb, '#3E3230'): quad(mb, [(-ow/2-.06, -.22, 0), (ow/2+.06, -.22, 0), (ow/2+.06, -.22, oh+.1), (-ow/2-.06, -.22, oh+.1)], PLASTER, .55); [quad(mb, V, PLASTER, .6) for V in ([(-ow/2, -d+.02, 0), (-ow/2, -.22, 0), (-ow/2, -.22, oh), (-ow/2, -d+.02, oh)], [(ow/2, -.22, 0), (ow/2, -d+.02, 0), (ow/2, -d+.02, oh), (ow/2, -.22, oh)], [(-ow/2, -d+.02, oh), (-ow/2, -.22, oh), (ow/2, -.22, oh), (ow/2, -d+.02, oh)])]
    MORT = '#77706A'; pw = (w-ow)/2-.015                                                            # nucleo di malta: niente vuoti fra i sassi
    [box(mb, R, (s_*(ow/2+pw/2), -d/2+.03, .71), (pw, d-.05, 1.42), MORT, 2, bev=.02) for s_ in (-1, 1)]; box(mb, R, (0, -d/2+.03, (oh+1.44)/2), (ow+.1, d-.05, 1.44-oh), MORT, 0, bev=.02); box(mb, R, (0, -d/2-.02, .06), (ow+.1, d, .13), '#4A4240', 0, bev=.01)
    [soft(mb, (s_*(ow/2+pw*(.28+.5*(i % 2))), -d-.02, .13+.115*i), (pw*1.0, .15, .17), R.choice(ST), 3.2, .10, 11, 8) for s_ in (-1, 1) for i in range(7)]
    for i in range(9): a = math.pi*(i+.5)/9; soft(mb, ((ow/2+.03)*math.cos(a), -d-.05, .46+(oh-.40)*math.sin(a)-.10), (.21, .20, .21), R.choice(ST), 3.2, .10, 11, 8)
    box(mb, R, (0, -d-.20, .055), (w+.34, .62, .13), '#8A8894', 0, bev=.03); [soft(mb, (lerp(-w/2-.1, w/2+.1, (i+.5)/6), -d-.46, .0), (.36, .22, .17), R.choice(ST), 3.4, .10, 11, 8) for i in range(6)]
    box(mb, R, (0, -d/2-.06, 1.50), (w+.30, d+.20, .17), '#86592F', 0, bev=.035); [box(mb, R, (s_*(w/2-.10), -d-.02, 1.36), (.15, .22, .16), '#754B28', 2, bev=.02) for s_ in (-1, 1)]
    z0 = 1.58; n = 3; hh = (h-z0)                                                                    # cappa rastremata a tre fasce
    for j in range(n):
        a = lerp(t, t-.40, j/n); dd = lerp(d-.10, d-.26, j/n); za, zb = z0+hh*j/n-.02, z0+hh*(j+1)/n
        box(mb, R, (0, -dd/2+.03, (za+zb)/2), (a-.08, dd-.05, zb-za+.02), MORT, 2, bev=.02)
        for x, y, rz, L in ((-a/2, -dd, 0, a), (a/2, -dd, 90, dd), (-a/2, 0, -90, dd)):
            with put(mb, x, y, 0, rz), tint(mb, '#96929C'): stone_field(mb, R, 0, L, za, zb, .11, row=(.15, .26), wd=(.20, .40))
    with put(mb, .06, -d+.02, min(h-.08, 2.42)): hide_scrap_wall(mb, R, .62, .74)
    with put(mb, 0, -.52, .13): embers(mb, R, .52, .36, 34, .065, .7); [pole(mb, R, (-.26, y, .06+z), (.26, y+.05, .07+z), .050, '#5A4030') for y, z in ((-.09, 0), (.08, 0), (0, .08))]
    with put(mb, 0, -.52, .20): flame(mb, R, .48, .40, 3)
    rod(mb, (-ow/2-.02, -.52, oh-.10), (ow/2+.02, -.52, oh-.10), .014, IRONC); [ring_rod(mb, (0, -.52, oh-.13-.045*i), .024, .006, IRONC, 10, 'y' if i % 2 else 'x') for i in range(4)]; tube(mb, [(-.15, -.52, .66), (0, -.52, .80), (.15, -.52, .66)], .009, col=IRONC, n=6, reg=PLASTER); turn(mb, [(0, .42, .5), (.12, .43, .7), (.185, .52, 1), (.180, .62, 1), (.155, .665, .9), (.175, .685, 1.1), (.155, .69, .9), (.14, .64, .4), (0, .63, .4)], '#3E3A3A', (0, -.52, 0), n=26, sm=1, reg=PLASTER)
    mossy(mb, R, [(-w/2+.05, -d-.05, 1.30), (w/2-.08, -d-.06, .62), (-w/2+.02, -d-.08, .16), (w/2+.05, -d-.40, .14), (-.45, -d+.02, 1.62), (.62, -.3, 1.62), (-t/2+.05, -d+.08, 2.05)], 1.1); [leaf(mb, R, Vector((-.55+R.gauss(0, .12), -d-.03+R.gauss(0, .05), 1.61+R.uniform(0, .05))), R.uniform(.05, .10), MOSSC) for _ in range(18)]
    jar(mb, w/2-.20, -d+.02, 1.585, '#6E4A34', .22, .085); jar(mb, w/2-.02, -d+.05, 1.585, '#4E6A4A', .17, .07); stub(mb, R, -.05, -d-.02, 1.585); return mb
def hide_edge(a):
    """Contorno di una pelle tesa: quattro zampe, collo largo, fianchi rientranti, orlo irregolare."""
    k = .80-.06*math.cos(math.radians(2*a))
    for c, h, w in ((52, .38, 13), (128, .36, 12), (232, .40, 12), (309, .37, 14), (92, .20, 17), (270, .12, 9)): k += h*math.exp(-((((a-c+180) % 360)-180)/w)**2)
    return k+.025*math.sin(math.radians(11*a))+.018*math.sin(math.radians(23*a+40))
def hide_scrap_wall(mb, R, w, h, cols=('#A8452E', '#D9C2A0')):
    """Pelle pezzata appesa per l'orlo alto, contorno irregolare."""
    n = 30; f = lambda u, v: (lambda a, k: Vector((w/2*k*v*math.cos(a), -.075-.02*math.sin(3*a)*v-.012*math.sin(9*u*v), -h/2+h/2*k*v*math.sin(a))))(6.2832*u, hide_edge(360*u))
    pat = lambda u, v: hx(cols[0]) if n3((math.cos(6.2832*u)*v*2.1, math.sin(6.2832*u)*v*2.1, 3.3), 1.) > -.03 else hx(cols[1])
    [sheet(mb, f, n*2, 14, PLASTER, lambda u, v: tuple(q*(1 if v < .93 else .72) for q in pat(u, v)), lambda u, v: (.2+.6*abs(u*2-1), .8*v), flip=q) for q in (True,)]; [soft(mb, (x, -.09, -.05), (.03, .03, .03), IRONC, 2, 0, 7, 5) for x in (-.16, .16)]
def saw_hung(mb, R, x, z, L=1.25, a=90, w=.17, y=-.05):
    """Segone a due mani appeso: lama coi denti, manici di legno."""
    with put(mb, x, y, z, 0, 0, a):
        k = round(L/.05); P = []
        for i in range(k): q = -L/2+L*i/k; P += [(q, -w*.5-.02*math.sin(math.pi*i/k)), (q+L/k*.5, -w*.5-.045-.02*math.sin(math.pi*i/k))]
        P += [(L/2, -w*.5), (L/2, w*.28), (0, w*.42), (-L/2, w*.28)]; n = len(P)
        for s_ in (-1, 1): 
            V = [(p, s_*.005, q) for p, q in P]
            with tint(mb, '#6A747C'): mb.add(V+[(0, s_*.005, 0)], [((n, i, (i+1) % n) if s_ < 0 else (n, (i+1) % n, i)) for i in range(n)], [uv(PLASTER, .5+p*.3, .5+q) for p, q in P]+[uv(PLASTER, .5, .5)], [.86 if i % 2 else 1.05 for i in range(n)]+[.95], smooth=False)
        [(rod(mb, (s_*(L/2+.01), -.012, -w*.75), (s_*(L/2+.01), -.012, w*.95), .019, HONEYC, reg=W_PAINT[1]), box(mb, R, (s_*(L/2-.02), -.008, 0), (.06, .022, w*.5), IRONC, 2, bev=.004)) for s_ in (-1, 1)]
def axe_hung(mb, R, x, z, L=.78, a=0, col='#A8743E', y=-.055):
    """Ascia appesa per la testa: manico curvo, ferro con filo chiaro."""
    with put(mb, x, y, z, 0, 0, a):
        tube(mb, [(0, 0, .03), (.012, 0, -L*.4), (-.012, 0, -L*.78), (.018, 0, -L)], .018, .021, col, 9, W_PAINT[1], 4)
        P = [(-.055, -.030), (-.055, .036), (.05, .036), (.135, .088), (.158, .012), (.135, -.082), (.05, -.034)]; n = len(P)
        for s_ in (-1, 1):
            with tint(mb, '#6E767C'): mb.add([(p, s_*(.026 if p < .06 else .004), q) for p, q in P], [tuple(range(n)) if s_ < 0 else tuple(range(n))[::-1]], [uv(PLASTER, .5+p, .5+q) for p, q in P], [.7, .8, .9, 1.25, 1.3, 1.2, .85], smooth=False)
        with tint(mb, '#5A6268'): [quad(mb, [(P[i][0], -.026 if P[i][0] < .06 else -.004, P[i][1]), (P[i][0], .026 if P[i][0] < .06 else .004, P[i][1]), (P[(i+1) % n][0], .026 if P[(i+1) % n][0] < .06 else .004, P[(i+1) % n][1]), (P[(i+1) % n][0], -.026 if P[(i+1) % n][0] < .06 else -.004, P[(i+1) % n][1])], PLASTER, 1.) for i in range(n)]
def p_tool_wall(R, w=2.3, saws=3, axes=5):
    """Parete degli attrezzi (concept): asce in fila su una stecca, segoni in piedi, martelli e tenaglie."""
    mb = MB(); box(mb, R, (0, -.03, 1.02), (w, .055, .10), '#7E5230', 0, bev=.014); k = axes; x0 = -w/2+.14
    for i in range(k): x = x0+.20*i; rod(mb, (x, 0, 1.02), (x, -.11, 1.035), .011, IRONC); axe_hung(mb, R, x, 1.03, R.uniform(.66, .86), 0, R.choice((HONEYC, '#8E5E34', '#B8844A')), -.085)
    for i in range(saws): x = x0+.20*k+.18+.29*i; rod(mb, (x, 0, 1.02), (x, -.10, 1.035), .011, IRONC); saw_hung(mb, R, x, .38+.03*(i % 2), 1.10-.06*i, 90, .17, -.07)
    return mb
def p_split_basket(R, r=.30, h=.36):
    """Cesta di ciocchi rossi spaccati."""
    mb = MB(); merge(mb, basket(R, r, h))
    for i in range(20): a = 2.4*i; q = r*.72*((i % 10)/10)**.5; box(mb, R, (q*math.cos(a), q*math.sin(a), h*(.78+.13*(i//10))+R.uniform(0, .05)), (.24, .075, .06), R.choice(('#B8583A', '#A8462E', '#D99A6A', '#C96A46')), 0, Matrix.Rotation(R.uniform(0, 3.1), 4, 'Z') @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'Y'), .010)
    return mb
def p_axe_stump(R): mb = MB(); stump(mb, R, .27, .46, '#5E4030'); tube(mb, [(.02, 0, .50), (.16, 0, .82), (.30, .01, 1.08)], .019, .021, HONEYC, 9, W_PAINT[1], 4); box(mb, R, (.0, 0, .49), (.16, .035, .11), '#6E767C', 0, Matrix.Rotation(-1.1, 4, 'Y'), .010); [box(mb, R, (.42*math.cos(a), .42*math.sin(a), .035), (.26, .08, .065), R.choice(('#B8583A', '#D99A6A')), 0, Matrix.Rotation(a+1, 4, 'Z'), .010) for a in (.6, 2.4, 4.4)]; return mb
def p_loft_bunk(R, L=2.0, w=1.0, z=1.42, top=2.4):
    """Letto alto del concept: ritti di tronco, sponda, coperta verde e pelle, lanterna, scala a pioli; sotto, baule e posto per gli attrezzi. Lungo la parete."""
    mb = MB(); [log(mb, R, (sx*(L/2-.06), y, 0), (sx*(L/2-.06), y, z+.52), .072, .062, wob=.08) for sx in (-1, 1) for y in (-.08, -w+.06)]; [(log(mb, R, (-L/2-.04, y, z-.05), (L/2+.04, y, z-.05), .070, wob=.06), log(mb, R, (-L/2-.04, y, z+.40), (L/2+.04, y, z+.40), .045, wob=.08)) for y in (-.08, -w+.06)]
    [box(mb, R, (lerp(-L/2+.1, L/2-.1, (i+.5)/9), -w/2, z), (L/9-.02, w-.08, .035), R.choice(CDFL), 1, bev=.008) for i in range(9)]; soft(mb, (0, -w/2, z+.02), (L-.14, w-.16, .20), '#E2D2B0', 5, .03, 26, 8)
    with put(mb, .18, -w/2, z-.32, -90): quilt(mb, w-.20, 1.45, .535, QCED, (6, 8), .16, .10)
    [cushion(mb, (-L/2+.32, y, z+.30), .40, c, -48, -90, .15) for y, c in ((-.32, FORG), (-.66, '#5E7E46'))]; x = L/2-.32; [log(mb, R, (x+s_*.19, -w-.42, 0), (x+s_*.17, -w+.02, z+.46), .036, wob=.06) for s_ in (-1, 1)]
    for i in range(5): q = (i+.8)/6.2; log(mb, R, (x-.21, -w-.42+.42*q, (z+.46)*q), (x+.21, -w-.42+.42*q, (z+.46)*q), .026, wob=.05, seg=1)
    return mb
def p_log_bed(R, w=1.0, L=1.95, cols=QCED): return p_port_bed(R, w, L, cols, '#8E5A34', FORG)
def p_board_stack(R, L=2.2, w=.92, n=5, col=('#D9A866', '#C99654', '#E2B678')):
    """Pila di tavole appena segate, distanziate da listelli, col muschio sui bordi."""
    mb = MB(); z = 0.
    for j in range(n):
        for s_ in (-1, 0, 1): box(mb, R, (s_*L*.36, -w/2, z+.025), (.07, w+.06, .05), '#8E6238', 1, bev=.006)
        z += .05
        for i in range(4): box(mb, R, (R.uniform(-.06, .06), -w*(i+.5)/4, z+.033), (L*R.uniform(.93, 1.02), w/4-.010, .062), R.choice(col), 0, Matrix.Rotation(R.gauss(0, .006), 4, 'Z'), .008)
        z += .065
    mossy(mb, R, [(R.uniform(-L/2, L/2)*.9, -w-.0, R.uniform(.05, z)) for _ in range(5)]+[(R.uniform(-L/2, L/2)*.9, -w*R.random(), z) for _ in range(3)], .7); return mb
def p_mill_train(R):
    """Ruotismo della segheria: tre ruote dentate su alberi grossi, supporti rossi, catena di denti che ingrana davvero."""
    mb = MB(); W = ((-1.35, 1.35, .92, 26), (-.02, 1.02, .52, 15), (1.10, 1.52, .72, 20))
    for i, (x, z, r, n) in enumerate(W):
        with put(mb, x, -.50, z, 0, 0, (0, 9, 4)[i]): wheel_gear(mb, R, r, .17, n, ('#8E5232', '#A86A3C', '#7E4830')[i])
        with put(mb, x, 0, z): turn_y_at(mb, (0, 0, 0), .11, .95, '#6E4A32'); [ring_rod(mb, (0, y, 0), .118, .014, IRONC, 24, 'y') for y in (-.12, -.88)]
        [box(mb, R, (x, y, z/2-.06), (.26, .20, z-.12), CEDR[i], 2, bev=.022) for y in (-.12, -.84)]; box(mb, R, (x, -.48, .09), (.42, 1.05, .18), '#6E4030', 1, bev=.025)
    for x, z, r, n, y in ((-.62, 2.42, .50, 15, -.26), (.42, 2.36, .66, 19, -.30)):                        # seconda fila in alto, dietro
        with put(mb, x, y, z, 0, 0, 5): wheel_gear(mb, R, r, .13, n, '#8C3E28' if r > .6 else '#9A6238')
        with put(mb, x, 0, z): turn_y_at(mb, (0, -.02, 0), .075, .56, '#5E4030')
    box(mb, R, (-.1, -.44, 2.90), (3.7, .15, .17), CEDR[1], 0, bev=.022); [box(mb, R, (x, -.44, 1.45), (.17, .15, 2.90), CEDR[0], 2, bev=.022) for x in (-1.93, 1.86)]
    rod(mb, (-1.35, -.98, 1.35), (-1.35, -1.10, 1.35), .13, '#4A4442', n=14); box(mb, R, (-.1, -.96, .10), (3.6, .16, .20), CEDR[3], 0, bev=.025); return mb
def wheel_gear(mb, R, r, t, n, col):
    """Ruota dentata nel piano XZ: corona a segmenti, razze, mozzo, denti squadrati."""
    k = max(8, n//2); [box(mb, R, ((r-.10)*math.cos(a), 0, (r-.10)*math.sin(a)), (.19, t, 6.2832*(r-.10)/k+.012), tuple_hex(col, R.uniform(.88, 1.08)), 2, Matrix.Rotation(-a, 4, 'Y'), .012) for a in (6.2832*(i+.5)/k for i in range(k))]
    [box(mb, R, ((r+.045)*math.cos(a), 0, (r+.045)*math.sin(a)), (.12, t*.72, 6.2832*r/n*.46), '#B8854E', 0, Matrix.Rotation(-a, 4, 'Y'), .014) for a in (6.2832*i/n for i in range(n))]
    q = 6 if r > .6 else 4; [seg(mb, R, (.08*math.cos(a), 0, .08*math.sin(a)), ((r-.14)*math.cos(a), 0, (r-.14)*math.sin(a)), (.11, t*.6), tuple_hex(col, .92), .014) for a in (6.2832*i/q+.2 for i in range(q))]
    turn_y_at(mb, (0, t*.62, 0), .17, t*1.24, tuple_hex(col, .8)); [soft(mb, ((r-.10)*math.cos(a), -t/2-.012, (r-.10)*math.sin(a)-.018), (.036, .024, .036), IRONC, 2, 0, 7, 5) for a in (6.2832*i/k for i in range(k))]; ring_rod(mb, (0, -t*.63, 0), .15, .014, IRONC, 22, 'y')
def p_saw_line(R, L=5.4):
    """La sega sul binario: rotaie, carrello coi rulli, tronco rosso in taglio, telaio con la lama dentata."""
    mb = MB(); [box(mb, R, (lerp(-L/2+.15, L/2-.15, i/9), 0, .04), (.16, 1.12, .08), '#6E4A30', 1, bev=.014) for i in range(10)]; [(box(mb, R, (0, y, .125), (L, .11, .10), '#7E5232', 0, bev=.014), box(mb, R, (0, y, .195), (L, .045, .045), '#6E7276', 0, bev=.008)) for y in (-.40, .40)]
    c = .75
    for x in (c-.95, c, c+.95): [(turn_y_at(mb, (x, y+.05, .30), .105, .10, '#5E5A58'), turn_y_at(mb, (x, y+.02, .30), .05, .15, '#8E8A86')) for y in (-.40, .40)]; box(mb, R, (x, 0, .40), (.18, .98, .11), '#7E3E24', 1, bev=.018); [box(mb, R, (x, s_*.36, .52), (.11, .09, .18), '#6E4A30', 2, Matrix.Rotation(-s_*.35, 4, 'X'), .014) for s_ in (-1, 1)]
    trunk_red(mb, R, c-1.45, c+1.45, .74, .30)
    x = -.95                                                                                            # telaio
    for s_ in (-1, 1): box(mb, R, (x, s_*.72, .98), (.20, .17, 1.96), '#8E4426', 2, bev=.022); box(mb, R, (x-.36, s_*.72, .42), (.12, .12, 1.0), '#7E3E24', 2, Matrix.Rotation(.72, 4, 'Y'), .016); box(mb, R, (x, s_*.72, .08), (1.1, .20, .16), '#6E4030', 0, bev=.02)
    box(mb, R, (x, 0, 1.98), (.24, 1.80, .19), '#8E4426', 1, bev=.025); [box(mb, R, (x, 0, z), (.13, 1.22, .12), '#A86A3C', 1, bev=.016) for z in (1.22, 1.70)]; [box(mb, R, (x, s_*.55, 1.46), (.12, .09, .58), '#A86A3C', 2, bev=.014) for s_ in (-1, 1)]
    with put(mb, x-.03, 0, 1.08, 90): saw_hung(mb, R, 0, 0, 1.12, 0, .26, 0)
    [rod(mb, (x, y, 1.22), (x, y, 1.05), .014, IRONC) for y in (-.45, .45)]; [soft(mb, (x-.11, s_*.72, z), (.05, .06, .06), IRONC, 2, 0, 8, 6) for s_ in (-1, 1) for z in (.4, 1.2, 1.8)]
    heap = [(x+.25+R.gauss(0, .30), R.gauss(0, .26)) for _ in range(12)]; [soft(mb, (a, b, 0), (.42, .36, .10*R.uniform(.5, 1.3)), R.choice(('#D9A55C', '#E2B26E', '#CC9750')), 2, .18, 12, 5) for a, b in heap]; return mb
def trunk_red(mb, R, x0, x1, z, r):
    """Tronco di cedro rosso: corteccia a solchi, teste chiare con gli anelli."""
    n = 34; f = lambda u, v: (lambda a, q: Vector((lerp(x0, x1, v), q*math.cos(a), z+q*math.sin(a))))(6.2832*u, r*(1+.05*n3((math.cos(6.2832*u)*2, math.sin(6.2832*u)*2, v*3), 1.)+(.045 if int(u*n+.5) % 2 else -.02)))
    sheet(mb, f, n, 22, W_PAINT[1], lambda u, v: tuple(q*(.62 if int(u*n+.5) % 2 == 0 else 1.05)*(1+.3*n3((u*20, v*8, 1), 1.)) for q in hx('#A4452F')), lambda u, v: (tri_wave(v*3), .1+.8*abs(2*u-1)), flip=False)
    for x, s_ in ((x0, 90), (x1, -90)):
        with put(mb, x, 0, z, -90 if x == x0 else 90): [turn_y_at(mb, (0, -.004*i+.03, 0), r*q, .034, c) for i, (q, c) in enumerate(((.97, '#C98E5A'), (.86, '#E2B27C'), (.66, '#CF9A64'), (.50, '#E6BA86'), (.30, '#CB935C'), (.16, '#B87A48')))]
def dustfloor(rm, R, P):
    """Segatura sul pavimento: mucchietti bassi a granuli, piu' fitti al centro, coi trucioli sopra."""
    m = rm.g['Base']; C_ = ('#B8894C', '#A97A40', '#C79A5C', '#9C6E38')
    for x, y, rx, ry in P:
        n = 26; sheet(m, lambda u, v: (lambda a, q: Vector((x+rx*q*math.cos(a), y+ry*q*math.sin(a), .004+.040*(1-v)**1.6+.010*n3((x+q*math.cos(a)*7, y+q*math.sin(a)*7, 1), 1.)*(1-v))))(6.2832*u, v*(1+.22*math.sin(3*6.2832*u+x)+.10*math.sin(7*6.2832*u+y))), n*2, 12, PLASTER, lambda u, v: tuple(c*(.80+.35*n3((u*60, v*22, x), 1.)+.12*(1-v)) for c in hx(C_[0])), lambda u, v: (.2+.6*abs(2*u-1), .8*v), flip=True)
        for _ in range(170): a, q = R.uniform(0, 6.2832), abs(R.gauss(0, .55)); box(m, R, (x+rx*q*math.cos(a), y+ry*q*math.sin(a), .010+.03*max(0, 1-q)), (R.uniform(.012, .034), R.uniform(.008, .016), .006), R.choice(C_), 0, Matrix.Rotation(a*3, 4, 'Z'), 0)
        wood_curls(m, R, x, y, rx, ry, 18)
def p_big_roots(R, L=2.2):
    """Radice di cedro che corre sotto il soffitto, con rami, barbe sottili e muschio."""
    mb = MB(); P = [Vector((-L/2+L*i/6, R.uniform(-.13, .13), -.05-.05*math.sin(i*1.3))) for i in range(7)]; P[0].z = P[-1].z = .06; tube(mb, P, .085, .050, '#6E4632', 12, W_PAINT[1], 5, .12)
    for i in range(1, 6):
        q = P[i]; s_ = 1 if i % 2 else -1; T = [q, q+Vector((.10, s_*.16, .0)), q+Vector((.20, s_*.34, -.02)), q+Vector((.26, s_*.52, .07))]; tube(mb, T, .042, .018, '#7E543A', 9, W_PAINT[1], 5, .12)
        for _ in range(4): b = q+Vector((R.uniform(-.14, .14), R.uniform(-.05, .05), -.05)); l_ = R.uniform(.10, .30); tube(mb, [b, b+Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), -l_*.5)), b+Vector((R.uniform(-.07, .07), R.uniform(-.05, .05), -l_))], .009, .003, '#8A6444', 5, W_PAINT[1], 3)
    mossy(mb, R, [tuple(P[i]+Vector((0, .03, -.055))) for i in (1, 3, 5)], .8); return mb
def p_mill_shelf(R, w=1.9):
    """Mensola della segheria: barattoli, pialle, scalpelli infilati, cunei; sotto, matasse di corda e tenaglie."""
    mb = MB(); [box(mb, R, (0, -.13, z), (w, .24, .045), '#8E5E34', 0, bev=.012) for z in (0, .40)]; [box(mb, R, (s_*(w/2-.04), -.12, .18), (.05, .22, .50), '#7E4A2C', 2, bev=.012) for s_ in (-1, 1)]
    for i in range(6): jar(mb, -w/2+.18+.15*i, -.14, .423, ('#5E4A3C', '#4E6A4A', '#8A5A3A', '#6E6A66', '#A8703E', '#4A4644')[i], R.uniform(.13, .22), R.uniform(.05, .065))
    for i in range(3): x = .22+.26*i; box(mb, R, (x, -.13, .455), (.22, .075, .065), ('#A8703E', '#8E5A34', '#B8844A')[i], 0, bev=.014); box(mb, R, (x+.02, -.13, .51), (.025, .05, .07), IRONC, 2, Matrix.Rotation(.4, 4, 'Y'), .004); soft(mb, (x-.08, -.13, .48), (.028, .022, .05), '#6E4A30', 2.2, 0, 8, 6)
    for i in range(9): x = -w/2+.16+.105*i; rod(mb, (x, -.22, .10), (x, -.22, .22), .014, ('#A8703E', '#8E4426')[i % 2], reg=W_PAINT[1]); box(mb, R, (x, -.22, .045), (.022, .010, .12), '#8E979C', 2, bev=.002)
    box(mb, R, (-.35, -.22, .105), (1.05, .035, .03), '#7E5230', 0, bev=.006)
    for i in range(5): box(mb, R, (.45+.09*i, -.13, .055+.012*(i % 2)), (.07, .16, .07), R.choice(('#D9A866', '#C99654')), 1, bev=.008)
    for i, x in enumerate((-.62, -.18, .30, .68)):
        rod(mb, (x, 0, -.09), (x, -.10, -.075), .010, IRONC)
        if i % 2 == 0: [tube(mb, [(x+(.10+.012*j)*math.sin(6.2832*q/22), -.05-.022*j, -.25-(.17+.012*j)*math.cos(6.2832*q/22)) for q in range(23)], .013, col=ROPE, n=6, reg=PLASTER, k=1) for j in range(3)]
        else: [curve_seg(mb, R, (x, -.06, -.08), (x+s_*.07, -.06, -.20), (x+s_*.02, -.06, -.42), (.022, .018), IRONC) for s_ in (-1, 1)]
    return mb
def p_mushrooms(R, w=1.1):
    """Mensola con funghi secchi infilati, radici e barattoli del sottobosco."""
    mb = MB(); box(mb, R, (0, -.13, 0), (w, .25, .04), HONEYC, 0, bev=.012); [curve_seg(mb, R, (s_*(w/2-.12), -.02, -.24), (s_*(w/2-.12), -.03, -.04), (s_*(w/2-.12), -.22, -.02), (.04, .045), '#7E5230') for s_ in (-1, 1)]
    for i in range(4): jar(mb, -w/2+.14+.17*i, -.13, .02, ('#6E4A34', '#4E6A4A', '#A8703E', '#7E8A5A')[i], (.22, .17, .25, .19)[i], .068)
    for i in range(5): x, h_ = w/2-.42+.085*i, .05+.035*(i*3 % 4); tube(mb, [(x, -.14, .02), (x+.008, -.145, .02+h_)], .014, .010, '#EADBB8', 7, PLASTER); turn(mb, [(.040, -.012, .7), (.046, 0, 1), (.030, .026, 1), (0, .034, 1)], ('#B8452E', '#C98A4A')[i % 2], (x+.008, -.145, .02+h_), n=14, sm=1)
    for i in range(3):
        x = -.32+.3*i; P = [(x, -.20, -.03), (x+.01, -.215, -.18), (x-.01, -.21, -.36)]; tube(mb, P, .004, col=ROPE, n=4, reg=PLASTER)
        for j in range(5): turn(mb, [(.030, -.008, .7), (.036, 0, 1), (.022, .018, 1), (0, .023, 1)], ('#C9A26A', '#A8703E')[(i+j) % 2], (x, -.21, -.08-.065*j), n=10)
    return mb
def p_snowshoes(R):
    """Due racchette da neve incrociate, intreccio di budello."""
    mb = MB()
    for a, dy in ((-20, 0), (20, -.03)):
        with put(mb, 0, -.04+dy, 0, 0, 0, a):
            f = lambda t: (.16*math.sin(t)*(1-.30*math.cos(t)), 0, .40*math.cos(t)-.05); tube(mb, [f(6.2832*i/30) for i in range(31)], .014, col='#B07C46', n=7, reg=W_PAINT[1], k=1); rod(mb, (0, 0, -.44), (0, 0, -.62), .014, '#B07C46'); [box(mb, R, (0, 0, z), (.24, .018, .026), '#8E5E34', 0, bev=.005) for z in (-.16, .16)]
            for i in range(9): z = -.38+.085*i; q = .16*math.sin(math.acos(max(-1, min(1, (z+.05)/.40)))); [rod(mb, (-q*.94, 0, z), (q*.94, 0, z+s_*.09), .0035, '#E2D0A6', n=4) for s_ in (-1, 1)]
    return mb
# ---------- stanze
def p_runner_short(R): mb = MB(); weave(mb, R, .88+.50, .50, flat(0, .01, .81, 1.5), FORG, slab(-.44, .44, -1.05, 1.05, .69, .76), None, 48, 28, lambda u, v: '#C9A050' if min(v, 1-v) < .16 and min(v, 1-v) > .07 else None); return mb
def cd_long_house(R):
    """Casa lunga dei taglialegna (riquadro sinistro del concept): tronchi rossi, focolare di sasso, tavola lunga, letti alti."""
    rm = Room('cd_long_house'); X, Y, h, zr = 3.9, 3.1, 2.60, 4.35; D = X+1.25
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#A03A28', '#8E5E34', 'outside')], [('WallFront', 1.2, 1.0, .95, .95, HONEYC), ('WallLeft', 1.35, 1.05, .9, 1.0, HONEYC), ('WallLeft', 4.75, 1.05, .9, 1.0, HONEYC)], n=4, top='x', zr=zr)
    on_wall(rm, F, 'WallBack', p_logger_hearth(R, h), 2.35, out=.03); rm.light('omni', (-X+2.35, Y-1.60, .80), '#FF8A3A', 1.7, 6., True); on_wall(rm, F, 'WallBack', p_tool_wall(R, 2.35), 4.75, 1.0, .06, False); on_wall(rm, F, 'WallBack', p_pan_rack(R, .8), .75, 1.75, .06, False); on_wall(rm, F, 'WallBack', p_logs(R, .95, 4), .72, out=.42)
    on_wall(rm, F, 'WallBack', p_split_basket(R), 3.80, out=.42); on_wall(rm, F, 'WallBack', p_carved_chest(R, 1.25), 5.0, out=.08)
    on_wall(rm, F, 'WallRight', p_loft_bunk(R), 1.15, out=.06); on_wall(rm, F, 'WallRight', p_log_bed(R), 4.95, out=.06); on_wall(rm, F, 'WallRight', p_antler_hooks(R), 2.95, 1.75, .06, False); on_wall(rm, F, 'WallRight', p_boot_rack(R), 3.0, out=.10); m = MB(); axe_hung(m, R, -.28, .1); saw_hung(m, R, .28, -.18, .9, 90, .15); on_wall(rm, F, 'WallRight', m, 4.95, 1.65, .06, False)
    rm.put(p_rug_oval(R, 2.0, 1.25, ('#A04A2C', '#A04A2C', '#46603A', '#46603A', '#C2A070', '#A04A2C', '#46603A')), -.35, -.55, 0, .004, solid=False)
    m = p_table(R, 2.1, .88, .76, '#B8854E'); loaf(m, R, -.62, .12, .76, .30, 15); loaf(m, R, -.38, -.18, .76, .22, 60, True); jug(m, R, .55, .14, .76, '#4E6A3E', .24, 30); clay_mug(m, R, -.82, -.15, .76, '#4A4644', 20); clay_mug(m, R, .78, -.22, .76, '#7E4A34', 200); candle(m, R, .30, .08, .785); plate(m, R, .28, -.20, .785); rm.put(m, -.35, -.50, 0); rm.put(p_runner_short(R), -.05, -.50, 90, 0, 'Base', False)
    [rm.put(p_bench(R, 1.7, .34, .44, '#A87440'), -.35, y, 0) for y in (-1.12, .52)]
    on_wall(rm, F, 'WallLeft', p_axe_stump(R), 2.55, out=.62); on_wall(rm, F, 'WallLeft', p_split_basket(R, .27, .32), 1.35, out=.42); on_wall(rm, F, 'WallLeft', p_carved_chest(R, 1.1, .5, .5), 4.05, out=.08); on_wall(rm, F, 'WallLeft', p_split_basket(R, .26, .30), 4.95, out=.42)
    on_wall(rm, F, 'WallFront', p_shelf(R, 1.2, 2, .26, .36, '#8E5A34', fill_tavern), 7.05, 1.15, .06, False); on_wall(rm, F, 'WallFront', p_barrel(R, .30, .70), 7.2, out=.44)
    dustfloor(rm, R, ((-2.7, -.6, .5, .4),)); cedar_lights(rm, R, ((-.35, -.5, h+.02, .10), (2.3, .5, h+.02, .10), (-2.8, .6, h+.02, .10)), 1.05); return rm
def cd_root_hut(R):
    """Capanna sotto il cedro: pietra muschiata, radici che scendono dal tetto, letto ad armadio, erbe e funghi."""
    rm = Room('cd_root_hut'); X, Y, h = 3.2, 2.9, 2.70; D = X; ST = ('#8A8890', '#7A7A80', '#9A968E', '#6E7078')
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#A03A28', '#8E5E34', 'outside')], [('WallFront', 1.35, 1.10, .85, .85, HONEYC), ('WallFront', 5.05, 1.10, .85, .85, HONEYC)], {'*': ('sasso', ST), 'WallRight': ('tronchi', CEDR)}, wood='#6E4A30', n=3, floor='slab', fcol=('#8E8A88', '#7E7C80', '#9A948C', '#76747A'), planks=('#7E5636', '#8E6440', '#6E4A2E'))
    on_wall(rm, F, 'WallBack', p_box_bed(R), 4.95, out=.05); on_wall(rm, F, 'WallBack', p_mushrooms(R, 1.2), 1.0, 1.45, .10, False); on_wall(rm, F, 'WallBack', p_table(R, 1.3, .6, .78, '#8E5E38'), 1.0, out=.42)
    m = MB(); mortar(m, R, -.35, 0, .78); herb_pile(m, R, .05, .02, .78); leaves_dry(m, R, .40, -.05, .78); bottle(m, .52, .14, .78, '#6E8A4A'); stub(m, R, -.10, .16, .78); on_wall(rm, F, 'WallBack', m, 1.0, 0, .42, False)
    rm.put(p_round_stove_small(R, h), -.35, Y-.55, 0); rm.light('omni', (-.35, Y-1.2, .6), '#FF8A3A', 2.2, 4.8, True); on_wall(rm, F, 'WallBack', p_split_basket(R, .26, .30), 2.10, out=.40)
    m = MB()                                                                                            # radici grosse che abbracciano gli angoli
    for x, y, d in ((-X+.12, Y-.12, 1), (X-.12, Y-.15, -1), (-X+.12, -Y+.15, 1), (X-.12, -Y+.2, -1)): P = [(x+d*.9, y*.93, h+.05), (x+d*.45, y*.95, h-.20), (x+d*.10, y*.97, h-.75), (x+d*.05, y*.96, 1.0), (x+d*.12, y*.93, .35), (x+d*.42, y*.90, -.02)]; tube(m, P, .125, .070, '#6E4632', 12, W_PAINT[1], 5, .12); tube(m, [Vector(P[1]), Vector(P[2])+Vector((d*.12, -.05*math.copysign(1, y), 0)), Vector(P[3])+Vector((d*.22, 0, 0)), Vector(P[4])+Vector((d*.35, 0, -.35))], .060, .030, '#7E543A', 9, W_PAINT[1], 5, .12); mossy(m, R, [Vector(P[q])+Vector((d*.08, -.08*math.copysign(1, y), .05)) for q in (1, 2, 4)], 1.)
    rm.put(m, 0, 0, 0, 0, 'Base', False); [rm.put(p_big_roots(R, L_), x, y, a, h-.02, 'Ceiling', False) for x, y, a, L_ in ((-1.7, .5, 12, 2.3), (1.5, -.9, 96, 2.0), (.1, -2.0, 172, 2.2))]
    on_wall(rm, F, 'WallRight', p_tool_wall(R, 1.7, 2, 3), 2.45, 1.0, .06, False); on_wall(rm, F, 'WallRight', p_carved_chest(R, 1.2), 2.45, out=.08); on_wall(rm, F, 'WallRight', p_barrel(R, .30, .70), 4.55, out=.44)
    on_wall(rm, F, 'WallLeft', p_drying_rail(R, 1.8, ('herb', 'pepper', 'herb', 'herb', 'pepper')), 2.9, 2.25, .10, False); on_wall(rm, F, 'WallLeft', p_shelf(R, 1.5, 3, .30, .40, '#7E5230', fill_pots(('#6E4A34', '#4E6A4A', '#8E5A40'))), 2.7, .55, .08); on_wall(rm, F, 'WallLeft', p_axe_stump(R), 4.2, out=.60); on_wall(rm, F, 'WallLeft', p_split_basket(R, .27, .32), 1.1, out=.44)
    rm.put(p_rug_round(R, 1.15, ('#46603A', '#CDB48A', '#8A4228', '#7A8450')), .10, -.65, 0, .008, solid=False); m = p_round_table(R, .46, .70, '#8E5E38'); clay_mug(m, R, -.18, .12, .70, '#4E6A4A'); plate(m, R, .14, -.14, .70); candle(m, R, .10, .16, .70); rm.put(m, .10, -.60, 0, solid=.8); [rm.put(p_stool(R, .19, .44, '#B8583A'), .10+.80*math.cos(math.radians(a)), -.60+.80*math.sin(math.radians(a)), a) for a in (10, 165)]
    cedar_lights(rm, R, ((.10, -.6, h-.12, .22), (-2.0, 1.2, h-.12, .24), (1.9, -1.4, h-.12, .24)), 1.1); return rm
def cd_a_frame(R):
    """Capanna a A del guardaboschi: tetto ripido, letto sotto la falda, mappa dei sentieri, stufa di ghisa."""
    rm = Room('cd_a_frame'); X, Y, h, zr = 3.0, 3.1, 2.25, 5.60; D = X
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#A03A28', '#8E5E34', 'outside')], [('WallBack', 3.0, 1.15, .95, 1.10, HONEYC), ('WallLeft', 2.0, .95, .85, .85, HONEYC)], {'*': ('assi', ('#A8683C', '#96582F', '#B87846', '#8A502C')), 'WallBack': ('tronchi', CEDR), 'WallFront': ('tronchi', CEDR)}, wood='#8E5E34', n=3, top='y', zr=zr, planks=('#A8683C', '#96582F', '#B87846'))
    on_wall(rm, F, 'WallLeft', p_log_bed(R, 1.0, 1.95, ('#A04E2C', '#E2D2B0', '#C98A4A', '#EADFC6', '#6E3428', '#D9B47C')), 5.0, out=.06); on_wall(rm, F, 'WallLeft', p_carved_chest(R, 1.0, .5, .5), 3.3, out=.08)
    m = p_table(R, 1.5, .70, .76, '#B07C46'); ship_lantern(m, R, -.55, .15, .76, 1.05, **RUSTL); sheets(m, R, .05, 0, .76, 4); quill(m, R, .32, .14, .76); clay_mug(m, R, .55, -.12, .76, '#4E6A4A'); knife(m, R, .30, -.20, .76, 30); on_wall(rm, F, 'WallBack', m, 3.0, out=.48); rm.light('omni', (-.55, Y-.6, 1.25), '#FFB45E', 1.0, 3.2); rm.put(p_stool(R, .19, .45, '#B8583A'), .10, Y-1.25, 10)
    on_wall(rm, F, 'WallRight', p_cast_stove(R, h+.5), 1.2, out=.10); rm.light('omni', (X-1.3, Y-1.2, .6), '#FF8A3A', 2.3, 5., True); on_wall(rm, F, 'WallRight', p_logs(R, .8, 4), 2.25, out=.40); on_wall(rm, F, 'WallRight', p_tool_wall(R, 1.75, 2, 3), 4.2, .95, .06, False); on_wall(rm, F, 'WallRight', p_bench(R, 1.5, .34, .44, '#A87440'), 4.2, out=.08)
    on_wall(rm, F, 'WallBack', p_snowshoes(R), 5.1, 1.55, .05, False); on_wall(rm, F, 'WallBack', p_antler_hooks(R), .95, 1.75, .06, False); on_wall(rm, F, 'WallBack', p_split_basket(R, .27, .32), 5.45, out=.44)
    rm.put(p_fur_hide(R, 1.25), .1, -.35, 25, .004, solid=False); rm.put(p_fur_stump(R), -.65, -.55, 0); m = MB(); stump(m, R, .34, .40, '#6E4632'); candle(m, R, .08, .10, .405); clay_mug(m, R, -.12, -.06, .405, '#7E4A34'); rm.put(m, .25, -.20, 0, solid=.8)
    on_wall(rm, F, 'WallFront', p_boot_rack(R), 1.0, out=.10); on_wall(rm, F, 'WallFront', p_barrel(R, .28, .66), 5.45, out=.42); m = MB(); saw_hung(m, R, 0, 0, 1.6, 0, .20); on_wall(rm, F, 'WallBack', m, 3.0, 2.62, .16, False); on_wall(rm, F, 'WallLeft', p_split_basket(R, .26, .30), 1.05, out=.44)
    cedar_lights(rm, R, ((.1, -.3, h+.05, .15), (-1.4, 1.5, h+.05, .12)), 1.15); return rm
def cd_stilt_hut(R):
    """Casa su pali: il cacciatore di pellicce e pescatore del torrente, pannelli chiari e legno di miele."""
    rm = Room('cd_stilt_hut'); X, Y, h, zr = 3.2, 2.85, 2.35, 3.90; D = X+.60
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#A03A28', '#8E5E34', 'outside')], [('WallFront', 1.35, 1.0, .9, .95, '#A04E2C'), ('WallRight', 3.9, 1.0, .9, .95, '#A04E2C')], {'*': ('intonaco', '#E2CC9E'), 'WallBack': ('tronchi', ('#B8783F', '#A86A36', '#C2864A', '#965C30'))}, wood='#8E5A32', n=4, floor='y', fcol=('#B8844C', '#A87440', '#C49058', '#986838'), top='x', zr=zr)
    on_wall(rm, F, 'WallBack', p_logger_hearth(R, h, 1.55, .70), 1.35, out=.03); rm.light('omni', (-X+1.35, Y-1.50, .80), '#FF8A3A', 1.5, 5.6, True)
    on_wall(rm, F, 'WallBack', p_furs_wall(R), 3.35, 1.0, .05, False); on_wall(rm, F, 'WallBack', p_carved_chest(R, 1.3), 3.35, out=.08); on_wall(rm, F, 'WallBack', p_snowshoes(R), 4.75, 1.55, .06, False); on_wall(rm, F, 'WallBack', p_barrel(R, .30, .70), 4.75, out=.44)
    on_wall(rm, F, 'WallRight', p_log_bed(R, 1.0, 1.95, ('#C98A4A', '#EADFC6', '#6E8A4A', '#E2D2B0', '#A04E2C', '#D9C49A')), 1.25, out=.06); on_wall(rm, F, 'WallRight', p_work_bench(R, 1.7), 3.95, out=.08); on_wall(rm, F, 'WallRight', p_antler_hooks(R), 2.7, 1.75, .05, False)
    on_wall(rm, F, 'WallLeft', p_rods(R), 1.9, out=.10); on_wall(rm, F, 'WallLeft', p_shelf(R, 1.2, 2, .28, .38, '#8E5A32', fill_store_), 3.35, 1.1, .06, False); on_wall(rm, F, 'WallLeft', p_split_basket(R), 3.3, out=.45); m = MB(); fish_rail(m, R, (-.7, -.20, 0), (.7, -.20, .02), 5, ('#B8784A', '#A8683E', '#C98A56'), .36); on_wall(rm, F, 'WallLeft', m, 1.2, 2.1, .02, False); on_wall(rm, F, 'WallLeft', p_fish_basket(R, .8), .75, out=.42)
    rm.put(p_fur_hide(R, 1.35, ('#8E4A2E', '#7A3C26', '#A8603C', '#5E3020')), .0, -.45, 160, .004, solid=False); m = p_table(R, 1.25, .80, .74, '#B07C46'); plate(m, R, -.30, .08, .74); jug(m, R, .30, .16, .74, '#4E6A3E', .22, 20); clay_mug(m, R, .05, -.18, .74, '#7E4A34'); loaf(m, R, .32, -.14, .74, .24, 40); rm.put(m, .10, -.35, 0); [rm.put(p_stool(R, .19, .45, '#B8583A'), x, y, a) for x, y, a in ((-.85, -.35, 0), (.25, .32, 40), (1.05, -.30, 90))]
    on_wall(rm, F, 'WallFront', p_bench(R, 1.2, .34, .44, '#A87440'), 1.35, out=.08); on_wall(rm, F, 'WallFront', p_sea_chest(R, .9, cloth=False), 5.55, out=.08)
    cedar_lights(rm, R, ((.1, -.35, h+.05, .10), (-1.9, -1.2, h+.05, .10)), 1.1); return rm
fill_store_ = fill_pots(('#6E4A34', '#4E6A4A', '#A8703E'))
def p_furs_wall(R):
    """Tre pelli tese su telai di rami."""
    mb = MB()
    for i, (x, c, w, h) in enumerate(((-.62, ('#A8603C', '#E2CDA8'), .52, .74), (.02, ('#6E4A34', '#8E6A4A'), .56, .86), (.66, ('#C98A56', '#EAD9B8'), .50, .70))):
        z = .92; [pole(mb, R, (x+s_*(w/2+.05), -.045, z-h/2-.12), (x+s_*(w/2+.05), -.045, z+h/2+.12), .018, '#8E6440', .05) for s_ in (-1, 1)]; [pole(mb, R, (x-w/2-.11, -.045, z+s_*(h/2+.05)), (x+w/2+.11, -.045, z+s_*(h/2+.05)), .018, '#8E6440', .05) for s_ in (-1, 1)]; [lash(mb, (x+a*(w/2+.05), -.045, z+b*(h/2+.05)), .026, (1, 0, 0), 3, .005) for a in (-1, 1) for b in (-1, 1)]
        with put(mb, x, .02, z+h/2): hide_scrap_wall(mb, R, w*1.12, h*1.06, c)
        [rod(mb, (x+.40*w*math.cos(a), -.06, z+.44*h*math.sin(a)), (x+(w/2+.05)*max(-1, min(1, 1.35*math.cos(a))), -.05, z+(h/2+.05)*max(-1, min(1, 1.35*math.sin(a)))), .004, '#D9C49A', n=4) for a in (.7854*j+.39 for j in range(8))]
    return mb
def cd_saw_hall(R):
    """Sala delle ruote della segheria (riquadro destro del concept): ruotismo, sega sul binario, tavole fresche, banco degli attrezzi."""
    rm = Room('cd_saw_hall'); X, Y, h = 4.8, 3.9, 3.30; D = X-2.9
    F = cedar_room(rm, R, X, Y, h, [('WallFront', D, '#8E5A34', '#8E5E34', 'outside')], [('WallBack', 7.2, 1.15, 1.3, 1.25, HONEYC), ('WallLeft', 2.6, 1.15, 1.2, 1.15, HONEYC), ('WallRight', 5.4, 1.15, 1.1, 1.1, HONEYC)], wood='#8E5E34', n=4, fcol=('#8E6238', '#A07040', '#7E5430', '#96683C'))
    on_wall(rm, F, 'WallBack', p_mill_train(R), 2.75, out=.06); on_wall(rm, F, 'WallBack', p_mill_shelf(R, 1.9), 8.15, 1.35, .05, False); on_wall(rm, F, 'WallLeft', p_mill_shelf(R, 1.6), 6.35, 1.45, .05, False); on_wall(rm, F, 'WallFront', p_mill_shelf(R, 1.9), 6.9, 1.55, .05, False); on_wall(rm, F, 'WallBack', p_board_stack(R, 2.2), 5.75, out=.10); on_wall(rm, F, 'WallBack', p_board_stack(R, 1.9, .85, 3), 8.2, out=.10)
    rm.put(p_saw_line(R), -1.45, -1.35, 0)
    on_wall(rm, F, 'WallRight', p_work_bench(R, 2.3), 3.0, out=.08); on_wall(rm, F, 'WallRight', p_tool_wall(R, 2.4, 3, 5), 3.0, 1.15, .06, False); m = MB(); ship_lantern(m, R, 0, 0, .86, 1.1, **RUSTL); on_wall(rm, F, 'WallRight', m, 3.95, 0, .28, False); rm.light('omni', (X-.7, Y-3.95, 1.4), '#FFB45E', 1.1, 3.6); on_wall(rm, F, 'WallRight', p_crate(R, .55, .34, None), 1.25, out=.45); on_wall(rm, F, 'WallRight', p_split_basket(R), 4.75, out=.46)
    on_wall(rm, F, 'WallLeft', p_barrel(R, .32, .76), 1.0, out=.48); on_wall(rm, F, 'WallLeft', p_board_stack(R, 1.8, .7, 2, ('#B8583A', '#A8462E', '#C96A46')), 5.9, out=.10); on_wall(rm, F, 'WallLeft', p_tool_wall(R, 1.7, 2, 3), 4.6, 1.1, .06, False)
    rm.put(p_rope_coil(R, .30, 6), 1.55, .55, 40); rm.put(p_rope_coil(R, .25, 6), 2.05, .20, 160); rm.put(p_axe_stump(R), 2.9, 1.3, 20); on_wall(rm, F, 'WallFront', p_barrel(R, .30, .72), .75, out=.46); on_wall(rm, F, 'WallFront', p_logs(R, 1.2, 4), 6.8, out=.45); on_wall(rm, F, 'WallFront', p_split_basket(R, .28, .34), 5.75, out=.45)
    rm.put(p_block_tackle(R), -.3, -1.35, 0, h-.12, 'Ceiling', False); dustfloor(rm, R, ((-2.2, -2.3, 1.2, .5), (-2.4, -.35, 1.1, .4), (.6, -2.2, .9, .5), (1.8, 1.6, .8, .5), (3.2, -.6, .5, .7)))
    cedar_lights(rm, R, ((-2.4, .5, h-.12, .30), (.8, .9, h-.12, .30), (2.9, -1.6, h-.12, .30), (-2.6, -2.9, h-.12, .30)), 1.25); return rm
ROOMS.update({f.__name__: f for f in (cd_long_house, cd_root_hut, cd_a_frame, cd_stilt_hut, cd_saw_hall)})
THEME_OF.update(cd_long_house='inn', cd_root_hut='herbs', cd_a_frame='bed', cd_stilt_hut='bed', cd_saw_hall='store')
