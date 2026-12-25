# Quarta revisione delle stanze, gruppo G (eseguito da hollow_plains_interiors.py): cabina nello scafo, camera sopra il tamburaio, casa del sale, bottega delle conchiglie.
# Queste quattro stanze non passano da grow(): le misure sono quelle finali. I pezzi nuovi stanno su pareti, soffitto e angoli.
def star_chip(mb, x, y, z, r, col, k=5, q=.42):
    """Stella ricamata, piatta verso -Y."""
    P = [(x+(r if i % 2 == 0 else r*q)*math.sin(math.pi*i/k), y, z+(r if i % 2 == 0 else r*q)*math.cos(math.pi*i/k)) for i in range(2*k)]
    with tint(mb, col): mb.add([(x, y-.004, z)]+P, [(0, 1+(i+1) % (2*k), 1+i) for i in range(2*k)], [uv(PLASTER, .5, .5)]*(2*k+1), [1.05]+[.94]*(2*k), smooth=False)
# ---------- cabina nello scafo
def p_helm_keepsake(R, r=.46):
    """La ruota del timone salvata dalla barca, appesa alla paratia con due staffe; su una caviglia la sciarpa di chi la teneva."""
    mb = MB(); W = '#8E4E30'; y = -.17; box(mb, R, (0, -.035, 0), (.15, .06, 1.02), '#5E4030', 2, bev=.014); [box(mb, R, (0, -.075, z), (.20, .030, .045), IRONC, 0, bev=.006) for z in (-.44, .44)]; rod(mb, (0, -.03, 0), (0, y-.06, 0), .036, IRONC, n=14)
    k = 24; [curve_seg(mb, R, *[(q*math.sin(a+d), y, q*math.cos(a+d)) for d, q in ((0, r*.72), (math.pi/k, r*.726), (2*math.pi/k, r*.72))], (.075, .060), (W, tuple_hex(W, 1.12))[i % 6 > 2], 1) for i, a in enumerate(2*math.pi*i/k for i in range(k))]
    [ring_rod(mb, (0, y-.036, 0), q, .0065, BRASS, 44, 'y') for q in (r*.66, r*.78)]
    for i in range(8):
        a = math.pi/4*i; D = Vector((math.sin(a), 0, math.cos(a))); at = lambda q: Vector((0, y, 0))+D*r*q; rod(mb, at(.16), at(.40), .017, '#A8683E', .024, 10, W_PAINT[1]); rod(mb, at(.40), at(.66), .024, '#A8683E', .016, 10, W_PAINT[1]); ring_rod(mb, at(.40), .026, .005, BRASS, 10, 'y') if i % 2 else None
        rod(mb, at(.80), at(.92), .014, W, .026, 10, W_PAINT[1]); rod(mb, at(.92), at(1.12), .026, W, .015, 10, W_PAINT[1]); soft(mb, tuple(at(1.115)-Vector((0, 0, .017))), (.034, .034, .034), BRASS if i == 0 else W, 2, 0, 9, 6, reg=PLASTER)
        soft(mb, (r*.72*math.sin(a+.39), y-.045, r*.72*math.cos(a+.39)-.010), (.022, .016, .022), BRASS, 2, 0, 8, 5, reg=PLASTER)
    turn_y_at(mb, (0, y+.055, 0), r*.19, .115, W); turn_y_at(mb, (0, y-.058, 0), r*.12, .022, BRASS); star_chip(mb, 0, y-.090, 0, .042, '#8A5A28', 8, .45)
    with put(mb, r*.71, y-.030, r*.80): drape(mb, .15, .56, '#D8694A', d=.0, folds=2, amp=.022, seed=2); soft(mb, (0, -.005, -.035), (.15, .10, .075), '#C85A3E', 2.4, .08, 14, 9); [rod(mb, (-.058+.0195*i, -.030, -.555), (-.060+.0205*i, -.030, -.61), .004, '#EADFC6', n=4) for i in range(7)]
    return mb
def p_bulkhead_heater(R, L=2.3):
    """Stufetta di rame da cabina imbullonata alla paratia: lastra di ferro dietro, griglia con le braci, ringhierina col bollitore, tubo che esce dal fasciame."""
    mb = MB(); w, d, h = .32, .25, .42; y = -.05-d/2; box(mb, R, (0, -.018, .30), (.56, .030, 1.04), '#54525A', 2, bev=.008); [soft(mb, (sx*.245, -.038, z), (.026, .016, .026), BRASS, 2, 0, 8, 5, reg=PLASTER) for sx in (-1, 1) for z in (-.17, .13, .45, .76)]
    [seg(mb, R, (sx*.11, -.03, -.17), (sx*.11, y-.06, -.035), (.028, .028), '#54525A', .005) for sx in (-1, 1)]; box(mb, R, (0, y, -.018), (w+.08, d+.07, .032), '#54525A', 0, bev=.010); box(mb, R, (0, y, h/2), (w, d, h), COPPER, 2, bev=.030); box(mb, R, (0, y, h+.014), (w+.06, d+.05, .030), '#54525A', 0, bev=.010)
    f = y-d/2; box(mb, R, (0, f-.008, .17), (.235, .020, .235), BRASS, 0, bev=.008)
    with glow(mb, '#FF7A28'): box(mb, R, (0, f-.014, .17), (.185, .012, .185), '#FF7A28', 0, bev=.002)
    with put(mb, 0, f-.030, .095): flame(mb, R, .13, .10, 3)
    [rod(mb, (x, f-.036, .075), (x, f-.036, .265), .0065, IRONC, n=7) for x in (-.066, -.022, .022, .066)]; [box(mb, R, (0, f-.034, z), (.20, .014, .016), IRONC, 0, bev=.003) for z in (.075, .265)]; soft(mb, (.13, f-.022, .155), (.028, .028, .028), IRONC, 2, 0, 9, 6, reg=PLASTER)
    [box(mb, R, (-.075+.05*i, f-.006, .345), (.026, .012, .050), '#3A2E2A', 2, bev=.003) for i in range(4)]; box(mb, R, (0, f-.045, .012), (.22, .075, .022), BRASS, 0, bev=.006)
    zt = h+.03; tube(mb, [(-w/2, y+.10, zt+.055), (-w/2-.01, f+.01, zt+.055), (w/2+.01, f+.01, zt+.055), (w/2, y+.10, zt+.055)], .006, col=BRASS, n=6, reg=PLASTER, k=2); [rod(mb, (x, q, zt), (x, q, zt+.058), .005, BRASS, n=6) for x, q in ((-w/2-.005, f+.015), (w/2+.005, f+.015), (0, f+.004), (-w/2, y+.095), (w/2, y+.095))]
    turn(mb, [(0, 0, .6), (.066, .004, .7), (.082, .035, 1), (.072, .085, 1), (.040, .108, .95), (.030, .112, .8), (.032, .120, 1), (0, .130, 1)], '#4C8A9A', (-.065, y-.02, zt), reg=PLASTER, n=20, sm=1); soft(mb, (-.065, y-.02, zt+.125), (.022, .022, .022), BRASS, 2, 0, 8, 5, reg=PLASTER); tube(mb, [(-.13, y-.03, zt+.045), (-.172, y-.04, zt+.065), (-.182, y-.042, zt+.10)], .011, .008, '#4C8A9A', 8, PLASTER); tube(mb, [(-.13, y-.02, zt+.075), (-.12, y-.02, zt+.17), (-.01, y-.02, zt+.17), (0, y-.02, zt+.075)], .006, col=IRONC, n=6, reg=PLASTER)
    px, py = .085, y+.045; rod(mb, (px, py, h+.02), (px, py, L), .043, '#54525A', n=16); [ring_rod(mb, (px, py, z), .046, .009, '#77757C', 18) for z in (h+.045, h+.62, h+1.20)]; rod(mb, (px, py, .70), (px, -.02, .70), .010, IRONC, n=6)
    rod(mb, (.30, -.045, .10), (.30, -.060, -.30), .006, IRONC, n=6); ring_rod(mb, (.30, -.045, .125), .022, .005, IRONC, 12, 'y'); rod(mb, (.30, -.02, .10), (.30, -.07, .13), .005, BRASS, n=6); return mb
def p_bell_knots(R, w=.98, h=.70):
    """La tavola dei nodi: sei nodi veri di corda su assi verde petrolio, e sotto la campana di bordo col suo battaglio intrecciato."""
    mb = MB(); [box(mb, R, (0, -.022, -h/2+h*(i+.5)/4), (w-.05, .030, h/4-.005), ('#2F6468', '#356C6E', '#2B5C62')[i % 3], 0, bev=.005) for i in range(4)]; F_ = '#A8784C'
    for s_ in (-1, 1): box(mb, R, (0, -.034, s_*h/2), (w+.03, .058, .062), F_, 0, bev=.014); box(mb, R, (s_*w/2, -.034, 0), (.062, .054, h), tuple_hex(F_, .92), 2, bev=.014); [soft(mb, (s_*w/2, -.066, q*h/2-.012), (.030, .018, .030), BRASS, 2, 0, 9, 6, reg=PLASTER) for q in (-1, 1)]
    T = [6.2832*i/40 for i in range(41)]; y = -.062; K = (lambda t: (.62*(math.sin(t)+2*math.sin(2*t))/2.6, .62*(math.cos(t)-2*math.cos(2*t))/2.6, math.sin(3*t)), lambda t: ((2+math.cos(2*t))*math.cos(3*t)/3.6, (2+math.cos(2*t))*math.sin(3*t)/3.6, math.sin(4*t)), lambda t: (.92*math.sin(2*t), .72*math.sin(3*t+.6), math.cos(5*t)), lambda t: (.90*math.cos(t)*(1+.12*math.cos(8*t)), .90*math.sin(t)*(1+.12*math.cos(8*t)), .8*math.sin(8*t)), lambda t: (.95*math.sin(t), .62*math.sin(2*t), math.cos(3*t)), lambda t: (.86*math.sin(3*t), .86*math.cos(2*t), math.sin(5*t)))
    for i, g in enumerate(K):
        x, z = (-.31, 0, .31)[i % 3], (.165, -.165)[i//3]; c = (ROPE, '#EADFC6', '#D8694A', '#EADFC6', ROPE, '#8FC4BC')[i]; P = [(x+.112*a, y-.013*b_, z+.112*b) for a, b, b_ in map(g, T)]; tube(mb, P, .0125, col=c, n=7, reg=PLASTER, k=2)
        if i in (0, 4): tube(mb, [P[0], (x-.02, y-.02, P[0][2]-.05), (x+.02, y-.01, z-.145)], .0125, .010, c, 7, PLASTER, 4)
        soft(mb, (x, -.050, z+.128), (.016, .022, .016), BRASS, 2, 0, 8, 5, reg=PLASTER)
    zb = -h/2-.05; seg(mb, R, (0, -.02, zb-.02), (0, -.175, zb+.004), (.030, .034), IRONC, .006); o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, -.150, zb-.225))
    ring_rod(mb, (0, 0, .205), .020, .006, IRONC, 12, 'x'); turn(mb, [(.094, .0, .75), (.102, .004, 1), (.098, .018, 1.02), (.078, .050, .95), (.062, .105, 1), (.052, .150, 1), (.030, .176, 1.02), (0, .184, 1)], BRASS, reg=PLASTER, n=28, sm=1); turn(mb, [(0, .150, .3), (.046, .145, .35), (.056, .10, .4), (.072, .045, .5), (.092, .0, .6)], '#8A6A2E', reg=PLASTER, n=22); ring_rod(mb, (0, 0, .052), .080, .005, '#A9793C', 26); soft(mb, (0, 0, -.022), (.034, .034, .036), IRONC, 2, 0, 9, 6, reg=PLASTER); rod(mb, (0, 0, .01), (0, 0, .15), .006, IRONC, n=6)
    for q in (0, math.pi): tube(mb, [(.011*math.cos(q+j*1.2), .011*math.sin(q+j*1.2), -.025-.0125*j) for j in range(17)], .0085, col=('#EADFC6', '#D8694A')[q > 1], n=6, reg=PLASTER, k=1)
    soft(mb, (0, 0, -.270), (.044, .044, .044), '#EADFC6', 2, .04, 12, 8); [rod(mb, (.008*math.cos(a), .008*math.sin(a), -.262), (.018*math.cos(a), .018*math.sin(a), -.325), .0045, ('#D8694A', '#EADFC6')[i % 2], n=4) for i, a in enumerate(.7854*i for i in range(8))]; mb.M = o; return mb
def p_rope_mat(R, w=.98, d=.62):
    """Stuoia da marinaio: tre capi di corda che corrono insieme in un solo intreccio piatto."""
    mb = MB(); n = 150; f = lambda t: Vector((w/2*.93*math.sin(3*t+math.pi/2), d/2*.90*math.sin(4*t), 0))
    for k, c in ((-1, '#C9A66A'), (0, SEAG), (1, '#C9A66A')):
        P = []
        for i in range(n+1):
            t = 6.2832*i/n; a = f(t); v = (f(t+.01)-f(t-.01)).normalized(); P.append(a+Vector((-v.y, v.x, 0))*.026*k+Vector((0, 0, .016+.007*math.sin(12*t+.8))))
        tube(mb, P, .0135, col=c, n=6, reg=PLASTER, k=1)
    return mb
def p_rod_sling(R, L=3.0, H=.34):
    """Canne da pesca riposte sotto la chiglia in due anse di corda: impugnature di sughero, mulinelli d'ottone, esche piumate. Origine alla chiglia."""
    mb = MB()
    for s_ in (-1, 1): tube(mb, [(s_*L*.30, -.02, .06), (s_*L*.30, -.085, -H*.6), (s_*L*.30, 0, -H-.045), (s_*L*.30, .085, -H*.6), (s_*L*.30, .02, .06)], .009, col=ROPE, n=6, reg=PLASTER, k=4); lash(mb, (s_*L*.30, 0, -.02), .030, (0, 0, 1), 4, .008)
    for i, (y, z, sg, c) in enumerate(((-.045, 0, 1, '#C98A4A'), (.008, -.012, -1, '#7E4A2E'), (.050, .004, 1, '#B87A3E'))):
        z -= H; e = L/2-.12*i; rod(mb, (-sg*e, y, z), (-sg*(e-.34), y, z), .017, '#D9B07A', .015, 12); [ring_rod(mb, (-sg*(e-q), y, z), .018, .005, BRASS, 12, 'x') for q in (.01, .35)]; rod(mb, (-sg*(e-.34), y, z), (sg*e, y, z), .012, c, .004, 9, W_PAINT[1]); [ring_rod(mb, (sg*(e-q), y, z-.016), .012, .003, BRASS, 10, 'x') for q in (.10, .55, 1.05, 1.6)]
        turn_y_at(mb, (-sg*(e-.46), y+.022, z-.050), .038, .044, BRASS); rod(mb, (-sg*(e-.46), y-.03, z-.050), (-sg*(e-.50), y-.034, z-.080), .004, IRONC, n=6); p = (sg*(e-.55), y, z-.03); tube(mb, [p, (p[0], y, z-.10)], .002, col='#EADFC6', n=4, reg=PLASTER, k=1); soft(mb, (p[0], y, z-.135), (.022, .022, .038), ('#D8694A', SEAG, '#D9A23A')[i], 2, 0, 9, 7); [rod(mb, (p[0], y, z-.13), (p[0]+.016*math.cos(a), y+.016*math.sin(a), z-.185), .004, ('#F4E6CC', '#8FC4BC', '#D8694A')[i], .001, 5) for a in (0, 1.57, 3.14, 4.71)]
    return mb
# ---------- camera sopra la casa del tamburaio
def p_star_cloth(R, w=2.0, h=.86):
    """Il cielo dei pescatori ricamato sul telo del timpano: la luna, le stelle della Barca unite dal filo, le onde in fondo."""
    mb = MB(); bz = lambda x: -h*(1-.0)+.10*(2*x/w)**2; f = lambda u, v: (lambda x: Vector((x, -.050-.016*(1-v)*math.sin(u*25)-.010*math.sin(u*11+1), lerp(bz(x), -.03, v))))(w*(u-.5)); o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for a, b, c in ((0, .13, '#E9D9B0'), (.13, .30, '#4C9A9A'), (.30, .55, '#3E6E90'), (.55, .80, '#34547E'), (.80, 1, '#2E4068')):
        with tint(mb, c): both_sheet(mb, lambda u, v, a=a, b=b: f(u, lerp(a, b, v)), 44, 3)
    mb.cls = o; rod(mb, (-w/2-.10, -.045, 0), (w/2+.10, -.045, 0), .024, '#8A6240', .021, 12, W_PAINT[1]); [soft(mb, (s_*(w/2+.12), -.045, -.030), (.060, .060, .060), '#D9A23A', 2, 0, 12, 8) for s_ in (-1, 1)]; [lash(mb, (lerp(-w/2+.05, w/2-.05, i/10), -.045, 0), .029, (1, 0, 0), 2, .008, '#E9D9B0') for i in range(11)]
    for s_ in (-1, 1): box(mb, R, (s_*w*.34, -.02, .015), (.05, .05, .12), '#6E5844', 2, bev=.010)
    y = -.088; Y = lambda x: y; S = {'a': (-.02, -.50), 'b': (.16, -.56), 'c': (.38, -.54), 'd': (.52, -.42), 'e': (.22, -.36), 'f': (.20, -.13), 'g': (.42, -.34)}; [tube(mb, [(S[p][0], y, S[p][1]), (S[q][0], y, S[q][1])], .0035, col='#F2DDA0', n=5, reg=PLASTER, k=1) for p, q in ('ab', 'bc', 'cd', 'da', 'be', 'ef', 'fg', 'ge')]; [star_chip(mb, x, y-.006, z, r, '#FFE9B0') for (x, z), r in zip(S.values(), (.034, .026, .026, .034, .026, .046, .026))]
    for _ in range(26):
        x, z = R.uniform(-w*.46, w*.46), R.uniform(-h*.62, -.09)
        if abs(x-.25) < .36 or (x+.56)**2+(z+.27)**2 < .045: continue
        star_chip(mb, x, y+.006, z, R.uniform(.010, .020), R.choice(('#FFF2CC', '#F2DDA0', '#CFE4E8')), 4, .32)
    n = 18; A = [(math.sin(t)*.15, math.cos(t)*.15) for t in (math.pi*(.12+1.76*i/n) for i in range(n+1))]; B_ = [(.055+math.sin(t)*.108, math.cos(t)*.122) for t in (math.pi*(.20+1.60*i/n) for i in range(n+1))]
    with put(mb, -.56, y, -.27, 0, 0, 24):                                                              # falce di luna: due archi uniti
        with tint(mb, '#F6DFA0'): mb.add([(-x+.02 if False else x*(-1), 0, z) for x, z in [(-a, b) for a, b in A]]+[(x*(-1), 0, z) for x, z in [(-a, b) for a, b in B_]], [g for i in range(n) for g in ((i, n+1+i, n+2+i, i+1), (i+1, n+2+i, n+1+i, i))], [uv(PLASTER, .5, .5)]*(2*n+2), [1.04]*(2*n+2), smooth=False)
    wave_band(mb, R, -w*.46, w*.46, -h*.76, .22, '#EFE6D2', y=y); [rod(mb, (x, -.055, bz(x)+.01), (x+.004, -.058, bz(x)-.065), .005, ('#D8694A', '#E9D9B0')[i % 2], n=4) for i, x in enumerate(lerp(-w*.485, w*.485, i/36) for i in range(37))]; return mb
def p_rattle_rail(R, w=1.24):
    """L'asse degli strumenti piccoli: tamburello coi sonagli, flauto di canne, due sonagli di zucca, una collana di conchiglie che suona."""
    mb = MB(); box(mb, R, (0, -.022, 0), (w, .044, .105), '#8A6240', 0, bev=.012); X = (-.44, -.13, .13, .30, .49); [rod(mb, (x, -.03, 0), (x, -.115, .022), .012, '#C99A5E', reg=W_PAINT[1]) for x in X]; [soft(mb, (x, -.120, .010), (.030, .024, .030), '#D9A23A', 2, 0, 9, 6) for x in X]
    r = .155; z = -r-.02; tube(mb, [(X[0]-.05, -.075, z+r*.95), (X[0], -.095, .022), (X[0]+.05, -.075, z+r*.95)], .006, col='#D8694A', n=6, reg=PLASTER); turn_y_at(mb, (X[0], -.028, z), r, .060, '#D8694A'); turn_y_at(mb, (X[0], -.082, z), r*.97, .010, '#EADDBE'); ring_rod(mb, (X[0], -.090, z), r*.98, .008, BRASS, 34, 'y')
    for i in range(8): a = .7854*i+.39; [soft(mb, (X[0]+(r+.004)*math.sin(a), y, z+(r+.004)*math.cos(a)-.017), (.034, .008, .034), BRASS, 2, 0, 9, 5, reg=PLASTER) for y in (-.050, -.064)]
    with put(mb, X[0], -.098, z): wave_band(mb, R, -.105, .105, -.02, .105, SEAG, y=0.)
    for i in range(7): L = .30-.030*i; x = X[1]-.075+.025*i; rod(mb, (x, -.075, -.045), (x, -.075, -.045-L), .0125, ('#C9A25A', '#B88E46')[i % 2], n=10); rod(mb, (x, -.075, -.0445), (x, -.075, -.0435), .008, '#4E3A26', n=8)
    for z_ in (-.075, -.125): box(mb, R, (X[1], -.090, z_), (.185, .010, .022), '#A8432F', 0, bev=.003)
    tube(mb, [(X[1]-.06, -.075, -.05), (X[1], -.10, .028), (X[1]+.06, -.075, -.05)], .005, col=ROPE, n=5, reg=PLASTER)
    for x, c, q in ((X[2], '#D9A23A', 5), (X[3], '#5E9A94', -5)):
        with put(mb, x, -.085, 0, 0, 0, q): rod(mb, (0, 0, .055), (0, 0, -.19), .011, '#8A5E38', .013, 9, W_PAINT[1]); soft(mb, (0, 0, -.325), (.115, .105, .150), c, 2, .02, 16, 11); ring_rod(mb, (0, 0, -.250), .054, .006, '#EADFC6', 18); ring_rod(mb, (0, 0, -.280), .053, .005, '#A8432F', 18); [soft(mb, (.055*math.cos(a), .050*math.sin(a), -.222), (.014, .014, .014), '#FFF2D8', 2, 0, 6, 4) for a in (.628*i for i in range(10))]; tube(mb, [(-.010, .005, .02), (0, -.004, .06), (.010, .005, .02)], .004, col=ROPE, n=5, reg=PLASTER)
    P = [(X[4]+.095*math.sin(t), -.085, -.18+.20*math.cos(t)) for t in (6.2832*i/24 for i in range(25))]; tube(mb, P, .0045, col=ROPE, n=5, reg=PLASTER, k=1)
    for i in range(4, 21, 2):
        with put(mb, P[i][0], -.092, P[i][2], 0, 0, math.degrees(math.atan2(P[i][0]-X[4], P[i][2]+.18))): scallop(mb, R, .052, ('#F0DCC8', '#E3A898', '#EBC8B4')[i % 3])
    return mb
def p_box_kite(R, L=.86, a=.36, drop=.22, cols=('#D8694A', '#EADFC6')):
    """Aquilone a cassetta: quattro stecche, due celle di tela a facce alterne, briglia e coda di fiocchi; appeso alla catena del tetto."""
    mb = MB(); q = a/math.sqrt(2); z0 = -drop-q; C_ = [(0, q), (q, 0), (0, -q), (-q, 0)]; [rod(mb, (-L/2, y, z0+z), (L/2, y, z0+z), .0075, '#D2AE7A', n=8, reg=W_PAINT[1]) for y, z in C_]; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for s_ in (-1, 1):
        x0, x1 = s_*L*.47, s_*L*.19
        for i in range(4):
            A, B_ = C_[i], C_[(i+1) % 4]
            for v0, v1, c in ((0, .13, '#D9A23A'), (.13, .87, cols[(i+(s_ > 0)) % 2]), (.87, 1, '#D9A23A')):
                with tint(mb, c): both_sheet(mb, lambda u, v, v0=v0, v1=v1: (lambda k, x: Vector((x, lerp(A[0], B_[0], u)*(1-.05*math.sin(math.pi*u)), z0+lerp(A[1], B_[1], u)*(1-.05*math.sin(math.pi*u)))))(0, lerp(x0, x1, lerp(v0, v1, v))), 6, 3, .002)
    mb.cls = o; [rod(mb, (x, *[p, z0][:1], z0-q), (x, 0, z0+q), .0055, '#B08650', n=6) for x in (-L*.40, -L*.24, L*.24, L*.40) for p in (0,)]; [rod(mb, (x, -q, z0), (x, q, z0), .0055, '#B08650', n=6) for x in (-L*.40, -L*.24, L*.24, L*.40)]
    [rod(mb, (x, 0, z0+q), (x*.9, 0, .06), .0055, ROPE, n=5) for x in (-L*.33, L*.33)]; T = [(-L/2, 0, z0-q), (-L/2-.05, .02, z0-q-.12), (-L/2+.04, .0, z0-q-.26), (-L/2-.02, .02, z0-q-.42), (-L/2+.05, 0, z0-q-.56)]; tube(mb, T, .0045, col='#EADFC6', n=5, reg=PLASTER, k=5)
    for i, p in enumerate(T[1:]): [soft(mb, (p[0]+s_*.030, p[1], p[2]-.018), (.058, .014, .036), ('#D8694A', SEAG, '#D9A23A', '#7A5E8A')[i], 2.2, .05, 9, 6) for s_ in (-1, 1)]
    return mb
def p_play_harbor(R):
    """Il porto dei bambini, nell'angolo sotto la finestra: mare di stoffa, molo di assicelle, case di ceppi, il faro a righe e tre barche."""
    mb = MB(); W, D = 1.12, .78; o = getattr(mb, 'cls', None); mb.cls = CLOTH_
    for a, b, c in ((0, .42, '#3E8E98'), (.42, .78, '#4FA0A4'), (.78, 1, '#8FC4BC')):
        with tint(mb, c): both_sheet(mb, lambda u, v, a=a, b=b: (lambda y: Vector((W*(u-.5)*(1+.03*math.sin(y*19)), y+.015*math.sin(u*17), .014+.007*math.sin(u*31+y*13)+.004*math.sin(y*37))))(D*(lerp(a, b, v)-.5)), 26, 5, .002)
    mb.cls = o; box(mb, R, (.02, D/2-.10, .035), (W-.10, .19, .055), '#C9A874', 0, bev=.014)
    [box(mb, R, (-.10, D/2-.225-.034*i, .070), (.13, .029, .010), ('#A8835A', '#96724E')[i % 2], 0, bev=.002) for i in range(9)]; [rod(mb, (-.10+s_*.055, y, .012), (-.10+s_*.055, y, .095), .008, '#7E5A3E', n=8, reg=W_PAINT[1]) for s_ in (-1, 1) for y in (.14, .05, -.05, -.11)]
    for x, w, h, c, k in ((-.40, .15, .12, '#E8C6B4', '#A8503A'), (-.22, .12, .17, '#A9CBC2', '#7A5E8A'), (-.04, .15, .11, '#EAD6B4', '#4C8A84'), (.14, .12, .15, '#D9968C', '#C98A3A')):
        y = D/2-.10; z = .062; box(mb, R, (x, y, z+h/2), (w, .12, h), c, 2, bev=.006); box(mb, R, (x, y-.062, z+.035), (.034, .006, .065), '#6E5040', 2, bev=.002); box(mb, R, (x+w*.28, y-.062, z+h*.66), (.026, .006, .028), '#FFE2A0', 2, bev=.002); e = .072; q = w/2+.014
        V = [(x-q, y-e, z+h), (x+q, y-e, z+h), (x+q, y+e, z+h), (x-q, y+e, z+h), (x-q, y, z+h+.075), (x+q, y, z+h+.075)]
        with tint(mb, k): mb.add(V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)], [uv(W_PAINT[1], .3+p[0]*.4, .3+p[2]) for p in V], [1.]*6, smooth=False)
    fx, fy = .42, D/2-.11; [turn(mb, [(lerp(.072, .044, i/5), .055+.062*i, .92), (lerp(.072, .044, (i+1)/5), .055+.062*(i+1), 1)], ('#D8694A', '#F2E8D6')[i % 2], (fx, fy, 0), reg=W_PAINT[1], n=20) for i in range(5)]; turn(mb, [(0, .360, .8), (.062, .362, 1), (.062, .376, 1), (0, .377, 1)], '#7E5A3E', (fx, fy, 0), n=18)
    turn(mb, [(.034, .376, .9), (.036, .430, 1), (0, .431, 1)], '#FFD87A', (fx, fy, 0), reg=PLASTER, n=16); [rod(mb, (fx+.040*math.cos(a), fy+.040*math.sin(a), .374), (fx+.040*math.cos(a), fy+.040*math.sin(a), .436), .004, '#6E5040', n=5) for a in (1.047*i for i in range(6))]; turn(mb, [(.056, .434, .8), (.050, .448, 1), (0, .500, 1)], SEAG, (fx, fy, 0), reg=W_PAINT[1], n=18); soft(mb, (fx, fy, .492), (.022, .022, .022), BRASS, 2, 0, 8, 5, reg=PLASTER)
    for x, y, a, s, c, v in ((.18, -.06, 24, 1., '#A8503A', '#EADFC6'), (-.36, -.10, -30, .85, '#3E6E9A', '#D9A23A'), (.36, -.26, 70, .72, '#7E5A3E', '#D8694A')):
        with put(mb, x, y, .016, a, s=s):
            for lo, hi, z0, z1, k in ((.55, 1., 0, .050, c), (1., 1.04, .050, .058, '#EADFC6')):
                P = lambda q, z: [(q*.115*math.cos(t)*(1 if math.cos(t) < 0 else 1.18), q*.050*math.sin(t)*(1-.25*max(0, math.cos(t))), z) for t in (6.2832*i/20 for i in range(20))]; V = P(lo, z0)+P(hi, z1)
                with tint(mb, k): mb.add(V, [(i, (i+1) % 20, 20+(i+1) % 20, 20+i) for i in range(20)], [uv(W_PAINT[1], .4+p[0], .4+p[2]) for p in V], [.85]*20+[1.]*20)
            box(mb, R, (.0, 0, .046), (.17, .070, .008), '#C9A06A', 0, bev=.003); rod(mb, (.015, 0, .045), (.015, 0, .245), .005, '#8A6240', n=7, reg=W_PAINT[1])
            with tint(mb, v): both_sheet(mb, lambda u, w_: Vector((.006-.115*u*(1-w_), .022*math.sin(math.pi*u)*(1-w_), lerp(.075, .235, w_))), 6, 6, .002)
    box(mb, R, (-.30, -.29, .034), (.055, .055, .055), '#D9A23A', 0, Matrix.Rotation(.5, 4, 'Z'), .006); box(mb, R, (-.215, -.31, .032), (.050, .050, .050), '#D8694A', 0, Matrix.Rotation(-.3, 4, 'Z'), .006); return mb
# ---------- casa del sale
def p_brine_stand(R, w=.84, d=.50):
    """Lo scolasale: due coni di vimini colmi di sale umido che gocciolano la salamoia nel truogolo, con le stalattiti sulle punte."""
    mb = MB(); W = '#7E6A54'; H = 1.40
    for s_ in (-1, 1): [seg(mb, R, (s_*w/2, q*d/2, .01), (s_*(w/2-.03), q*.03, H), (.060, .055), W, .012) for q in (-1, 1)]; box(mb, R, (s_*(w/2-.012), 0, .40), (.050, d*.72, .060), W, 1, bev=.010)
    rod(mb, (-w/2-.09, 0, H+.02), (w/2+.09, 0, H+.02), .034, '#94806A', .031, 12, W_PAINT[1]); [lash(mb, (s_*(w/2-.03), 0, H+.005), .055, (1, 0, 0), 4, .010) for s_ in (-1, 1)]; box(mb, R, (0, 0, .815), (w-.02, .045, .050), W, 0, bev=.010) if False else None
    for x, k in ((-.20, 0), (.20, 1)):
        zt, h, r = 1.06-.03*k, .52, .165; f = lambda t: .022+(r-.022)*t**.85; turn(mb, [(0, zt-h, .5)]+[(f(t), zt-h+h*t, .75+.2*t) for t in (0, .2, .4, .6, .8, 1)]+[(f(1)-.016, zt-.004, .7)], '#B8905A', (x, 0, 0), reg=PLASTER, n=22)
        for j in range(15): t = (j+.5)/15; ring_rod(mb, (x, 0, zt-h+h*t), f(t)+.003, .0125, ('#CBA56A', '#A47C4A')[j % 2], 20)
        [tube(mb, [(x+(f(t)+.012)*math.cos(a), (f(t)+.012)*math.sin(a), zt-h+h*t) for t in (.06, .5, 1.)], .006, col='#8E6A3A', n=5, reg=PLASTER, k=2) for a in (.785*i for i in range(8))]; ring_rod(mb, (x, 0, zt), r+.004, .016, '#9A7444', 22)
        soft(mb, (x, 0, zt-.09), (2*r-.03, 2*r-.03, .21), '#F4F0E8', 2.2, .10, 20, 11, dark=.86); soft(mb, (x+.04, -.05, zt+.02), (.13, .12, .10), '#FFFBF4', 2.2, .16, 12, 8, dark=.9)
        for a in (.5, 2.6, 4.7): tube(mb, [(x+r*math.cos(a), r*math.sin(a), zt), (x+.4*r*math.cos(a), .4*r*math.sin(a), (zt+H)/2+.10), (x, 0, H+.03)], .009, col=ROPE, n=6, reg=PLASTER, k=2)
        lash(mb, (x, 0, H+.02), .040, (1, 0, 0), 4, .010); [rod(mb, (x+dx, dy, zt-h+.02+q*.4), (x+dx, dy, zt-h-q), .013*s, '#F8F4EC', .002, 7) for dx, dy, q, s in ((0, 0, .11, 1.), (.017, .008, .06, .7), (-.014, -.010, .075, .8))]
    b = .25; L = w-.14; sec = [(-.17, .27), (-.12, .02), (.12, .02), (.17, .27)]                          # truogolo a doghe con la salamoia
    box(mb, R, (0, 0, .055), (L, .22, .040), '#8E785C', 0, bev=.010); [seg(mb, R, (-L/2, s_*.115, .165), (L/2, s_*.115, .165), (.036, .235), ('#9A8264', '#86705A')[s_ > 0], .010) if False else box(mb, R, (0, s_*.125, .165), (L, .034, .23), ('#9A8264', '#86705A')[s_ > 0], 0, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (s_*(L/2-.02), 0, .165), (.036, .25, .25), '#7E6A54', 1, bev=.010) for s_ in (-1, 1)]; [box(mb, R, (s_*L*.30, 0, .020), (.07, .30, .038), '#6E5A48', 1, bev=.008) for s_ in (-1, 1)]
    mb_quad(mb, [(-L/2+.03, -.11, .215), (L/2-.03, -.11, .215), (L/2-.03, .11, .215), (-L/2+.03, .11, .215)], '#A9CFCB', 1.05); [ring_rod(mb, (x, 0, .218), q, .003, '#E6F4EE', 20) for x in (-.20, .20) for q in (.030, .058)]; [soft(mb, (R.uniform(-L/2+.05, L/2-.05), s_*.108+R.uniform(-.004, .004), .272), (R.uniform(.03, .07), .030, .022), '#F8F4EC', 2.4, .15, 9, 6, dark=.9) for s_ in (-1, 1) for _ in range(5)]
    soft(mb, (-.02, -d/2-.02, 0), (.34, .20, .030), '#F2EEE6', 2.2, .18, 16, 5, dark=.85); return mb
def p_salt_rakes(R, s=1.):
    """Gli attrezzi della salina incrociati sul muro: rastrello, pala di legno sbiancata, e in mezzo il grande setaccio tondo."""
    mb = MB(); W = '#A98E68'
    with put(mb, 0, -.060, 0, 0, 0, 30):                                                                # rastrello a denti lunghi
        rod(mb, (0, 0, -.62*s), (0, 0, .56*s), .018, W, .016, 10, W_PAINT[1]); box(mb, R, (0, 0, .57*s), (.40, .046, .055), '#8E7452', 0, bev=.010); [rod(mb, (-.17+.0425*i, 0, .60*s), (-.17+.0425*i, -.012, .70*s), .0095, '#C9AE84', .005, 7, W_PAINT[1]) for i in range(9)]; [seg(mb, R, (0, 0, .36*s), (sg*.13, 0, .55*s), (.018, .018), W, .004) for sg in (-1, 1)]; lash(mb, (0, 0, .36*s), .021, k=4, t=.008)
    with put(mb, 0, -.100, 0, 0, 0, -30):                                                               # pala
        rod(mb, (0, 0, -.62*s), (0, 0, .34*s), .018, '#9A7E58', .018, 10, W_PAINT[1]); rod(mb, (-.055, 0, -.63*s), (.055, 0, -.63*s), .017, '#8E7452', n=9, reg=W_PAINT[1]); f = lambda u, v: Vector(((u-.5)*.25*(1-.35*max(0, .22-v)/.22-.25*max(0, v-.75)/.25), -.055*(1-(2*u-1)**2)+.030, lerp(.30, .72, v)*s))
        with tint(mb, '#C2A67C'): both_sheet(mb, f, 10, 10, .009)
        [soft(mb, (x, -.030, z), (.05, .020, .035), '#F6F2EA', 2.2, .2, 9, 6, dark=.9) for x, z in ((-.03, .66*s), (.04, .62*s), (.0, .575*s))]
    y = -.155; r = .215; o = mb.M.copy(); mb.M = o @ Matrix.Translation((0, y+.045, -.06)) @ Matrix.Rotation(math.pi/2, 4, 'X'); turn(mb, [(r-.012, .0, .7), (r, 0, .8), (r, .085, 1), (r-.012, .085, 1), (r-.012, 0, .6)], '#C29A62', reg=W_PAINT[1], n=36); turn(mb, [(r+.004, .050, 1), (r+.004, .078, 1)], '#A8794A', reg=W_PAINT[1], n=36); mb.M = o
    for i in range(-8, 9): e = math.sqrt(max(0, (r-.012)**2-(i*.0235)**2)); rod(mb, (i*.0235, y+.030, -.06-e), (i*.0235, y+.030, -.06+e), .0032, '#D9C08E', n=4); rod(mb, (-e, y+.034, -.06+i*.0235), (e, y+.034, -.06+i*.0235), .0032, '#C9AE78', n=4)
    [soft(mb, (r*.72*math.sin(a), y+.020, -.06+r*.72*math.cos(a)-.01), (.028, .014, .020), '#FBF7F0', 2.2, .2, 7, 5, dark=.9) for a in (2.6, 3.0, 3.3, 3.7, 4.1)]; [rod(mb, (x, 0, z), (x, -.13, z+.02), .011, IRONC, n=7) for x, z in ((0, .155), (.20, .27), (-.20, .27))]; return mb
def p_kelp_lines(R, L=1.5, H=.36, n=10):
    """Alghe messe ad asciugare sulla pertica sotto le travi: nastri arricciati verdi, olivastri e bruni. Origine al soffitto."""
    mb = MB(); pole(mb, R, (-L/2-.08, 0, -H), (L/2+.08, 0, -H), .023, '#94806A', .07); [(rod(mb, (s_*L*.42, 0, .05), (s_*L*.42, 0, -H), .008, ROPE, n=6), lash(mb, (s_*L*.42, 0, -H), .032, (1, 0, 0), 4, .009)) for s_ in (-1, 1)]; o = getattr(mb, 'cls', None)
    for i in range(n):
        x = lerp(-L/2+.10, L/2-.10, i/(n-1)); c = ('#6E8E42', '#8A7436', '#4E7A4A', '#9A8E3E', '#7A5A34')[(i*2) % 5]; w = R.uniform(.070, .105); ph = R.uniform(0, 6)
        for s_, l in ((-1, R.uniform(.34, .52)), (1, R.uniform(.26, .44))):
            f = lambda u, v, s_=s_, l=l, w=w, x=x, ph=ph: Vector((x+(u-.5)*w*(1-.75*v**3)+.022*math.sin(v*6+ph), s_*(.026+.016*math.sin(v*5+ph))+.014*math.sin(v*27+ph)*abs(2*u-1)*(1 if u > .5 else -1), -H+.026-l*v))
            mb.cls = CLOTH_
            with tint(mb, c if s_ < 0 else tuple_hex(c, .86)): both_sheet(mb, f, 4, 18, .002)
            mb.cls = o; tube(mb, [f(.5, q/6)+Vector((0, s_*.006, 0)) for q in range(7)], .0035, .001, tuple_hex(c, 1.25), 4, PLASTER, 2)
        if i % 3 == 1: [soft(mb, (x+.03*k-.02, -.040-.01*k, -H-.10-.09*k), (.026, .026, .034), '#A89A4A', 2, .03, 9, 7) for k in range(3)]
    return mb
def p_tide_dial(R, r=.37):
    """Il quadrante delle maree: le fasi della luna sul giro, l'onda alta e bassa in mezzo, la lancetta d'ottone spostata a mano ogni mattina."""
    mb = MB(); n = 6
    for i in range(n): x0, x1 = -r+2*r*i/n, -r+2*r*(i+1)/n; xm = (x0+x1)/2; e = math.sqrt(max(.01, r*r-xm*xm)); box(mb, R, (xm, -.022, 0), (2*r/n-.003, .036, 2*e-.02), ('#EAD9B4', '#E2CFA6')[i % 2], 2, bev=.004)
    disc_fan(mb, -.043, r*.985, '#2F5E72', 48); disc_fan(mb, -.049, r*.70, '#F0E2C2', 44); ring_rod(mb, (0, -.034, 0), r, .021, '#8E5E3A', 44, 'y', W_PAINT[1]); ring_rod(mb, (0, -.050, 0), r*.70, .007, BRASS, 40, 'y')
    for i in range(8):                                                                                  # otto fasi: disco chiaro coperto dal disco scuro
        a = math.pi/4*i; x, z = r*.845*math.sin(a), r*.845*math.cos(a); q = r*.105; k = i/8.
        with put(mb, x, 0, z):
            disc_fan(mb, -.048, q*1.12, '#23465A', 20); disc_fan(mb, -.053, q, '#F6E6B4' if i else '#3E6E80', 20)
            if i not in (0, 4):
                sg = 1 if i < 4 else -1; m_ = {1: -.45, 2: 0., 3: .45, 5: .45, 6: 0., 7: -.45}[i]; P = [(sg*(-q*math.sin(t)), q*math.cos(t)) for t in (math.pi*j/12 for j in range(13))]+[(sg*(-m_*q*math.sin(t)), q*math.cos(t)) for t in (math.pi*j/12 for j in range(12, -1, -1))]; V = [(px, -.057, pz) for px, pz in P]
                with tint(mb, '#2F5E72'): mb.add(V, [g for j in range(12) for g in ((j, j+1, 24-j, 25-j), (25-j, 24-j, j+1, j))], [uv(PLASTER, .5, .5)]*26, [1.]*26, smooth=False)
        b_ = a+math.pi/8; rod(mb, (r*.77*math.sin(b_), -.052, r*.77*math.cos(b_)), (r*.93*math.sin(b_), -.052, r*.93*math.cos(b_)), .004, '#E2B24A', n=5)
    N = 30
    for z0, am, c in ((.02, .050, '#8FC4BC'), (-.055, .040, '#4C9A92'), (-.125, .030, '#2F6E7E')):         # mare a tre onde, tagliato dal cerchio
        q = r*.675; T = lambda x: z0+am*math.sin(x*22+z0*40); X_ = [lerp(-q*.995, q*.995, j/N) for j in range(N+1)]; lo = lambda x: -math.sqrt(max(0, q*q-x*x)); y = -.052-.003*(.02-z0)/.07; V = [(x, y, lo(x)) for x in X_]+[(x, y, min(math.sqrt(max(0, q*q-x*x)), max(lo(x), T(x)))) for x in X_]
        with tint(mb, c): mb.add(V, [(j, j+1, N+2+j, N+1+j) for j in range(N)], [uv(PLASTER, .5, .5)]*len(V), [.92]*(N+1)+[1.05]*(N+1), smooth=False)
    a = math.radians(52); D = Vector((math.sin(a), 0, math.cos(a))); rod(mb, Vector((0, -.078, 0))-D*r*.22, Vector((0, -.078, 0))+D*r*.62, .010, BRASS, .004, 8); soft(mb, tuple(Vector((0, -.078, -.016))-D*r*.24), (.040, .016, .040), BRASS, 2, 0, 12, 6, reg=PLASTER); soft(mb, (0, -.080, -.024), (.050, .040, .050), BRASS, 2, 0, 14, 8, reg=PLASTER)
    tube(mb, [(-.10, -.020, r*.97), (0, -.010, r+.16), (.10, -.020, r*.97)], .008, col=ROPE, n=6, reg=PLASTER); soft(mb, (0, -.030, r+.135), (.030, .050, .030), IRONC, 2, 0, 9, 6, reg=PLASTER); return mb
# ---------- bottega delle conchiglie
def p_shell_sunburst(R, r=.44):
    """Rosone di ventagli murato nell'intonaco: tre giri, perline fra una valva e l'altra, la madreperla al centro."""
    mb = MB(); disc_fan(mb, -.028, r*1.10, '#3E7F7C', 48); ring_rod(mb, (0, -.030, 0), r*1.10, .013, ROPE, 48, 'y'); C3 = (('#F6E8D8', '#E08E78'), ('#D8765E', '#F6E8D8'), ('#EBC8B4', '#8FBFB8'))
    for n, q, s, y, cs, ph in ((16, r*.66, .155, -.034, C3[0], 0), (12, r*.38, .135, -.056, C3[1], .5), (7, r*.13, .105, -.080, C3[2], 0)):
        for i in range(n): a = 6.2832*(i+ph)/n; mb_ = put(mb, q*math.sin(a), y, q*math.cos(a), 0, 0, math.degrees(a)); mb_.__enter__(); scallop(mb, R, s, cs[i % 2]); mb_.__exit__(None, None, None)
    for n, q, y, c, k in ((16, r*1.02, -.030, '#FFF6EA', .026), (12, r*.665, -.075, '#F3DACB', .022)):
        for i in range(n): a = 6.2832*(i+.5)/n; soft(mb, (q*math.sin(a), y, q*math.cos(a)-k/2), (k, k, k), c, 2, 0, 9, 6, dark=.8)
    turn_y_at(mb, (0, -.095, 0), .062, .016, '#C9B0A2'); soft(mb, (0, -.115, -.048), (.096, .060, .096), '#FFF2E4', 2, .02, 18, 10, dark=.85); return mb
def p_necklace_board(R, w=.74, h=.74):
    """Pannello di velluto coi fili di conchiglie, perle e corallo infilati dalla padrona: ogni filo un disegno diverso."""
    mb = MB(); box(mb, R, (0, -.018, 0), (w, .030, h), '#3E6E72', 0, bev=.006); W = '#C2A07A'
    for s_ in (-1, 1): box(mb, R, (0, -.030, s_*h/2), (w+.05, .050, .050), W, 0, bev=.012); box(mb, R, (s_*w/2, -.030, 0), (.050, .046, h), W, 2, bev=.012)
    K = ((-.235, .49, .030, ('#FFF4E6', '#F3DACB'), 0), (0, .36, .026, ('#D8694A', '#E88A6A', '#F0E2CC'), 1), (.235, .52, .028, ('#8FC4BC', '#FFF4E6', '#4C9A92'), 2))
    for x, L, k, cs, kind in K:
        zt = h/2-.09; [(rod(mb, (x+s_*.070, -.025, zt), (x+s_*.070, -.085, zt+.012), .008, BRASS, n=8)) for s_ in (-1, 1)]; n = round(2.1*L/k); f = lambda t: Vector((x+.092*math.sin(math.pi*2*t-math.pi)*(-1), -.062, zt-L*math.sin(math.pi*t)**.62)); P = [f(i/60) for i in range(61)]; tube(mb, P, .0028, col='#E9D9B0', n=4, reg=PLASTER, k=1); acc = 0; j = 0; nxt = k*.7
        for a, b in zip(P, P[1:]):
            acc += (b-a).length
            if acc >= nxt: q = k*(1.18 if j % 5 == 2 else .86); soft(mb, (b.x, b.y-.004, b.z-q/2), (q, q, q), cs[j % len(cs)], 2, .02, 8, 6, dark=.78); nxt = acc+k*.98; j += 1
        e = f(.5)
        if kind == 1: soft(mb, (x, -.070, e.z-.095), (.052, .034, .085), '#FFF2E0', 2, .02, 14, 9, dark=.8); ring_rod(mb, (x, -.068, e.z-.012), .010, .004, BRASS, 10, 'y')
        else:
            with put(mb, x, -.066, e.z-.012, 0, 0, 180): scallop(mb, R, .085 if kind == 0 else .070, '#EBC0AE' if kind == 0 else '#F0DCC8')
    [soft(mb, (s_*w/2, -.058, q*h/2-.012), (.030, .018, .030), BRASS, 2, 0, 9, 6, reg=PLASTER) for s_ in (-1, 1) for q in (-1, 1)]; return mb
def p_pearl_clam(R):
    """La conchiglia gigante della bottega, aperta su un ceppo di deriva: mantello verde d'acqua, tre perle che trattengono la luce."""
    mb = MB(); H = .52; turn(mb, [(0, 0, .5), (.285, 0, .6), (.250, .05, .85), (.215, .18, .95), (.205, .34, 1), (.225, .46, 1), (.235, H, 1)], '#A08C74', reg=W_PAINT[1], n=22, sm=1, wob=.07, seed=4); turn(mb, [(.235, H, .9), (.16, H+.004, 1), (0, H+.004, 1)], '#C2AC8C', reg=PLASTER, n=22); [ring_rod(mb, (0, 0, H+.006), q, .0035, '#9A8262', 22) for q in (.07, .13, .19)]
    [seg(mb, R, (.18*math.cos(a), .18*math.sin(a), .16), (.34*math.cos(a), .34*math.sin(a), .008), (.075, .060), '#8E7A64', .020) for a in (.5, 1.9, 3.4, 4.5, 5.7)]
    A, B_ = .34, .25; rim_ = lambda t: 1+.085*math.cos(9*t); zz = lambda t, v: .15*v**2.2+.050*v**4*math.cos(9*t); f = lambda u, v: (lambda t: Vector((A*v*math.cos(t)*(1+(rim_(t)-1)*v), B_*v*math.sin(t)*(1+(rim_(t)-1)*v), zz(t, v))))(6.2832*u)
    def half(M):
        o = mb.M.copy(); mb.M = o @ M
        with tint(mb, '#CDB2A0'): sheet(mb, lambda u, v: f(u, v)+Vector((0, 0, -.022*(1-.6*v))), 72, 12, PLASTER, lambda u, v: (.70+.30*v)*(.86 if int(v*12) % 2 else 1.), lambda u, v: (.3+.3*u, .3+.3*v))
        with tint(mb, '#F8E2D8'): sheet(mb, f, 72, 10, PLASTER, lambda u, v: .82+.20*v, lambda u, v: (.3+.3*u, .3+.3*v), flip=True)
        with tint(mb, '#FFF0E4'): sheet(mb, lambda u, v: f(u, 1)+Vector((0, 0, -.0088*(1-v))), 72, 1, PLASTER, 1., lambda u, v: (.3, .3))
        mb.M = o
    z0 = H+.035; half(Matrix.Translation((0, -.02, z0))); half(Matrix.Translation((0, B_*.80, z0+.125)) @ Matrix.Rotation(math.radians(-62), 4, 'X') @ Matrix.Translation((0, -B_*.92, .15)) @ Matrix.Rotation(math.pi, 4, 'Y'))
    P = [(A*.80*math.cos(t)*(1+.05*math.cos(9*t)), -.02+B_*.80*math.sin(t)*(1+.05*math.cos(9*t)), z0+.105+.022*math.cos(9*t)) for t in (6.2832*i/72 for i in range(73))]; tube(mb, P, .024, col='#5EA8A0', n=8, reg=PLASTER, k=1); tube(mb, [(x*.86, -.02+(y+.02)*.86, z-.022) for x, y, z in P], .020, col='#8FCDC2', n=7, reg=PLASTER, k=1); soft(mb, (0, -.02, z0+.005), (A*1.36, B_*1.36, .095), '#F2C8BC', 2.4, .04, 24, 8, dark=.8)
    for x, y, q in ((-.075, -.05, .100), (.055, -.075, .078), (.035, .030, .064)):
        soft(mb, (x, y, z0+.085), (q, q, q), '#FFF6EC', 2, 0, 18, 12, dark=.74); soft(mb, (x-q*.16, y-q*.30, z0+.085+q*.66), (q*.26, q*.16, q*.20), '#FFFFFF', 2, 0, 8, 5, dark=1.)
    soft(mb, (0, B_*.90, z0+.055), (.30, .085, .13), '#CDB2A0', 2.6, .05, 14, 9); return mb
def p_capiz_lamp(R, drop=.10):
    """Lampada di dischi di madreperla: tre giri d'ottone, i dischi sottili a cascata, una fiammella nascosta in mezzo."""
    mb = MB(); rod(mb, (0, 0, .03), (0, 0, -drop), .006, BRASS, n=6); turn(mb, [(.028, -.004, .8), (.030, .012, 1), (.010, .030, 1), (0, .031, 1)], BRASS, (0, 0, -.02), reg=PLASTER, n=16); z0 = -drop
    for q, z, n, k, c in ((.205, z0-.030, 17, 3, '#FFE3BC'), (.140, z0-.085, 12, 4, '#FFD6B0'), (.075, z0-.150, 7, 4, '#FFEFD6')):
        ring_rod(mb, (0, 0, z), q, .0065, BRASS, 34); [rod(mb, (q*math.cos(a), q*math.sin(a), z), (0, 0, z0+.004), .0035, BRASS, n=5) for a in (1.571*i+.3 for i in range(4))]
        for i in range(n):
            a = 6.2832*i/n
            with put(mb, q*math.cos(a), q*math.sin(a), z, math.degrees(a)+90):
                rod(mb, (0, 0, 0), (0, 0, -.052*k), .0015, BRASS, n=3)
                for j in range(k):
                    soft(mb, (0, .004*math.sin(i*2.3+j), -.064-.050*j), (.060, .007, .060), tuple_hex(c, 1-.09*((i+j) % 3)), 2, 0, 11, 4, dark=.9)
    with glow(mb, '#E8944A'): soft(mb, (0, 0, z0-.31), (.095, .095, .20), '#E8944A', 2.2, 0, 14, 10, dark=.8)
    turn(mb, [(0, 0, .8), (.040, .004, .9), (.045, .016, 1), (0, .016, 1)], BRASS, (0, 0, z0-.345), reg=PLASTER, n=16); rod(mb, (0, 0, z0), (0, 0, z0-.345), .004, BRASS, n=5); soft(mb, (0, 0, z0-.372), (.024, .024, .028), BRASS, 2, 0, 8, 6, reg=PLASTER); mb.hung = True; return mb
# ---------- posa
@enrich('nr_hull_cabin')
def _(rm, R, F):                                                                                        # chi ci vive navigava su questo scafo: ha tenuto la ruota, la campana e i suoi nodi
    relight(rm, 1.12); on_wall(rm, F, 'WallLeft', p_bulkhead_heater(R, 2.30), 3.30, .92, .070, False); rm.light('omni', (-2.95, .72, 1.12), '#FF8A3A', 1.7, 3.6, True)
    on_wall(rm, F, 'WallLeft', p_helm_keepsake(R), 2.16, 1.66, .070, False); on_wall(rm, F, 'WallRight', p_bell_knots(R), 2.86, 1.72, .115, False); rm.put(p_rope_mat(R), -.95, -1.36, 0, .004, solid=False)
    rm.put(p_rod_sling(R), .10, .30, 0, 3.18, 'Ceiling', False); rm.light('omni', (2.7, -.75, 1.9), '#FFD2A0', .9, 2.8)
@enrich('nr_drum_up')
def _(rm, R, F):                                                                                        # i due figli del tamburaio: il porto costruito sul pavimento, l'aquilone per l'estate, il cielo del padre sul timpano
    relight(rm, 1.12); on_wall(rm, F, 'WallBack', p_star_cloth(R), 3.10, 3.40, .15, False); rm.light('omni', (.1, 1.75, 2.95), '#FFE0B4', 1.3, 3.0); on_wall(rm, F, 'WallBack', p_rattle_rail(R), 2.33, 1.80, .06, False)
    rm.put(p_box_kite(R), -2.32, 1.87, 0, 2.27, 'Ceiling', False); rm.put(p_play_harbor(R), -1.42, -2.32, 180)
@enrich('nr_salt_house')
def _(rm, R, F):                                                                                        # la giornata del salatore: il sale scola nei coni, le alghe asciugano, la lancetta segna la marea buona per uscire
    relight(rm, 1.10); rm.put(p_brine_stand(R), -.62, -2.42, 180); on_wall(rm, F, 'WallBack', p_salt_rakes(R), 5.55, 1.80, .05, False); rm.put(p_kelp_lines(R), 1.62, .98, 8, 2.70, 'Ceiling', False); on_wall(rm, F, 'WallFront', p_tide_dial(R), 1.10, 1.62, .05, False)
    rm.light('omni', (1.9, 1.2, 1.7), '#FFD2A0', 1.1, 3.2); rm.light('omni', (1.4, -1.9, 1.9), '#FFD2A0', .9, 2.8)
@enrich('nr_shell_shop')
def _(rm, R, F):                                                                                        # la padrona infila collane dietro il banco; la conchiglia gigante e' il tesoro che non vende
    relight(rm, 1.08); on_wall(rm, F, 'WallBack', p_shell_sunburst(R), 5.42, 1.62, .05, False); on_wall(rm, F, 'WallBack', p_necklace_board(R), 2.88, 1.55, .075, False); rm.put(p_pearl_clam(R), 2.62, .94, -64); rm.light('omni', (2.25, .82, 1.05), '#FFE6D2', .7, 2.0)
    rm.put(p_capiz_lamp(R), .45, -.75, 0, 2.68, 'Ceiling', False); rm.light('omni', (.45, -.75, 2.05), '#FFDDB4', 1.4, 3.6); rm.light('omni', (2.0, 1.55, 1.9), '#FFD8B8', .9, 2.8)
