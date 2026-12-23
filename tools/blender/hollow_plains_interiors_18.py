# Eight Vales, seconda parte: la torretta del ponte coperto e il padiglione ottagonale (tavola 10, misure finali delle case).
PINEG, SLATEW = '#3A7A56', '#8FA3AE'
EIGHTC = ('#A8342E', '#3E7A4E', '#4E6A8E', '#D8B26A', '#8A4A6E', '#5E8E8A', '#C9593A', '#E2D2A8')
def paper_lamp(mb, R, x, y, z, s=1., col='#D24A34', lit=False):
    """Lanterna di carta a spicchi, cerchi di bambu', coperchi neri e nappa. z = centro."""
    n = 24; pr = [(.10, -.17), (.155, -.13), (.195, -.06), (.205, 0), (.195, .06), (.155, .13), (.10, .17)]; f = lambda u, v: (lambda q, i, a: Vector((x+s*lerp(pr[i][0], pr[i+1][0], q-i)*(1-.035*abs(math.sin(a*6)))*math.cos(a), y+s*lerp(pr[i][0], pr[i+1][0], q-i)*(1-.035*abs(math.sin(a*6)))*math.sin(a), z+s*lerp(pr[i][1], pr[i+1][1], q-i))))(v*5.9999, min(5, int(v*5.9999)), 6.2832*u)
    if lit:
        with glow(mb, '#EE8420'): sheet(mb, f, n*2, 12, PLASTER, lambda u, v: 1., lambda u, v: (.2+.6*u, .1+.8*v), flip=False)
    else:
        sheet(mb, f, n*2, 12, PLASTER, lambda u, v: tuple(c*(.82+.25*math.sin(3.1416*v)) for c in hx(col)), lambda u, v: (.2+.6*u, .1+.8*v), flip=False)
    [ring_rod(mb, (x, y, z+s*q), s*(r_+.004), .0035*s, '#6E4426', 24, 'z') for r_, q in pr[1:-1]]; [turn(mb, [(0, -.018*s, .7), (.105*s, -.018*s, .8), (.105*s, .018*s, 1), (0, .018*s, 1)], '#2E2622', (x, y, z+k*.18*s), n=20) for k in (-1, 1)]
    rod(mb, (x, y, z-.20*s), (x, y, z-.26*s), .005*s, '#C9A050'); soft(mb, (x, y, z-.275*s), (.035*s, .035*s, .04*s), '#C9A050', 2, 0, 8, 6); [tube(mb, [(x+.010*s*math.cos(a), y+.010*s*math.sin(a), z-.28*s), (x+.02*s*math.cos(a), y+.02*s*math.sin(a), z-.44*s)], .006*s, .004*s, '#B23A2A', 5, PLASTER, 1) for a in (1.05*i for i in range(6))]
def bronze_disc(mb):
    """Disco del gong: bordo ripiegato, piatto martellato, borchia lucida al centro."""
    with put(mb, 0, -.27, 1.02), tint(mb, '#B4863E'):
        pr = ((0, .062, 1.25), (.05, .060, 1.2), (.095, .044, 1.05), (.115, .026, .62), (.14, .026, .9), (.24, .030, 1.02), (.33, .032, .96), (.365, .022, .7), (.385, .0, .85), (.38, -.05, .6)); m = 56; n = len(pr)
        V = [(q*math.cos(6.2832*i/m), -y, q*math.sin(6.2832*i/m)) for q, y, _c in pr for i in range(m)]; cl = [c*(1+.10*n3((q*math.cos(6.2832*i/m)*16, q*math.sin(6.2832*i/m)*16, 2), 1.)+.10*math.sin(2*6.2832*i/m+.8)) for q, y, c in pr for i in range(m)]
        mb.add(V, [(j*m+i, (j+1)*m+i, (j+1)*m+(i+1) % m, j*m+(i+1) % m) for j in range(n-1) for i in range(m)], [uv(PLASTER, .5+.6*x, .5+.6*z) for x, y, z in V], cl)
def p_gong(R):
    """Gong del ponte: telaio rosso con le punte rialzate, disco di bronzo battuto, mazzuolo, base di pietra."""
    mb = MB(); [box(mb, R, (0, s_*.0+y, .07), (1.34, .16, .14), '#6E6A72', 0, bev=.03) for s_, y in ((0, -.30),)]; [(box(mb, R, (sx*.56, -.30, .92), (.11, .11, 1.62), VERMV, 2, bev=.018), box(mb, R, (sx*.56, -.30, .20), (.16, .52, .12), VERMV, 1, bev=.02), ring_rod(mb, (sx*.56, -.30, 1.60), .066, .010, BRASS, 16, 'z')) for sx in (-1, 1)]
    tube(mb, [(-.86, -.30, 1.86), (-.62, -.30, 1.76), (0, -.30, 1.73), (.62, -.30, 1.76), (.86, -.30, 1.86)], .058, .058, VERMV, 12, W_PAINT[1], 6); box(mb, R, (0, -.30, 1.55), (1.0, .07, .08), '#8A3A2A', 0, bev=.014); [soft(mb, (sx*.87, -.30, 1.87), (.07, .07, .07), BRASS, 2, 0, 10, 7) for sx in (-1, 1)]
    c = (0, -.31, 1.02); bronze_disc(mb); ring_rod(mb, (0, -.335, 1.02), .372, .016, '#D2A858', 40, 'y'); [ring_rod(mb, (0, -.338, 1.02), q, .004, '#7A5628', 36, 'y') for q in (.17, .22, .27)]
    for i in range(54): a, q = 2.4*i, .30*((i+.5)/54)**.5; soft(mb, (q*math.cos(a), -.334, 1.02+q*math.sin(a)-.008), (.026, .006, .022), R.choice(('#C2944A', '#96692E', '#AE8240')), 2, 0, 7, 4) if q > .12 else None
    [tube(mb, [(sx*.14, -.30, 1.37), (sx*.16, -.30, 1.46), (sx*.18, -.30, 1.52)], .010, col=ROPE, n=6, reg=PLASTER) for sx in (-1, 1)]; rod(mb, (.70, -.34, .70), (.66, -.34, 1.24), .017, '#8E6238', reg=W_PAINT[1]); soft(mb, (.703, -.34, .58), (.11, .11, .14), '#C9402E', 2.4, .02, 14, 9); ring_rod(mb, (.70, -.34, .68), .035, .010, '#C9A050', 12, 'z'); return mb
def p_lantern_bench(R, w=1.9):
    """Banco dove si riparano le lanterne del ponte: telai di bambu', carta rossa, colla, forbici, una lanterna finita accesa."""
    mb = p_table(R, w, .66, .76, '#8A5A34'); h = .76
    paper_lamp(mb, R, -w/2+.32, .06, h+.21, 1., lit=True); paper_lamp(mb, R, -w/2+.76, .12, h+.19, .9)
    x = .18                                                                                             # telaio nudo in lavorazione
    [tube(mb, [(x+.10*math.cos(a), .02+.10*math.sin(a), h+.02), (x+.19*math.cos(a), .02+.19*math.sin(a), h+.12), (x+.195*math.cos(a), .02+.195*math.sin(a), h+.20), (x+.10*math.cos(a), .02+.10*math.sin(a), h+.34)], .005, col='#C79C56', n=5, reg=PLASTER) for a in (.7854*i for i in range(8))]; [ring_rod(mb, (x, .02, h+z), r_, .006, '#A87E40', 24, 'z') for z, r_ in ((.02, .10), (.12, .19), (.20, .195), (.34, .10))]
    for i in range(4): box(mb, R, (w/2-.42+.012*i, -.02+.01*i, h+.006+.006*i), (.44, .32, .004), ('#D24A34', '#C23E2C', '#DE5A40', '#EADBB8')[i], 0, Matrix.Rotation(.09*i-.1, 4, 'Z'), 0)
    [rod(mb, (w/2-.62+.03*i, -.22, h+.012+.012*(i % 2)), (w/2-.16+.03*i, -.25, h+.012+.012*(i % 2)), .007, '#C79C56') for i in range(6)]; turn(mb, [(0, 0, .6), (.055, 0, .8), (.075, .05, 1), (.070, .052, .9), (0, .040, .9)], '#4E6A5E', (.50, .18, h), n=18); rod(mb, (.50, .18, h+.04), (.57, .24, h+.19), .007, '#8E6238')
    for s_ in (-1, 1): rod(mb, (-.12, -.20, h+.014), (-.12+.16, -.20+s_*.045, h+.014), .008, '#6E767C'); ring_rod(mb, (-.12-.045, -.20+s_*.028, h+.014), .026, .006, '#2E2622', 14, 'z')
    return mb
def p_straw_capes(R):
    """Pioli con due mantelli di paglia, cappello conico e bastone da viandante."""
    mb = MB(); box(mb, R, (0, -.025, 0), (1.35, .045, .10), '#6E4426', 0, bev=.014); [rod(mb, (x, 0, 0), (x, -.11, .03), .013, '#8E5E34', reg=W_PAINT[1]) for x in (-.5, -.05, .42)]
    for x, L, w in ((-.48, .98, .54), (.0, .86, .48)):
        for j in range(4):
            z0 = -.02-L*.22*j; n = 46
            for i in range(n): q = (i+.5)/n-.5; ww = w*(.62+.13*j); tube(mb, [(x+q*ww*.72, -.055-.05*math.cos(q*3)-.012*j, z0), (x+q*ww*.95+R.uniform(-.01, .01), -.075-.06*math.cos(q*3)-.012*j, z0-L*.17), (x+q*ww*1.08+R.uniform(-.02, .02), -.07-.055*math.cos(q*3)-.012*j, z0-L*.34+R.uniform(-.03, .02))], .017, .007, R.choice(('#C9A862', '#B8944E', '#D9BC7A', '#A8843E')), 5, PLASTER, 2)
        tube(mb, [(x-w*.26, -.10, -.03), (x, -.135, -.05), (x+w*.26, -.10, -.03)], .016, col='#A8342E', n=7, reg=PLASTER)
    with put(mb, .44, -.10, -.10, 0, 78): turn(mb, [(.27, 0, .7), (.275, .012, 1), (.14, .10, 1), (0, .19, 1)], '#CDA85E', n=30, sm=1); [ring_rod(mb, (0, 0, .012+.18*(1-q)), .272*q, .004, '#A07E3E', 28, 'z') for q in (.92, .72, .5, .3)]
    return mb
def p_ledger_desk(R, w=1.25):
    """Scrittoio di chi conta i passaggi: registro aperto, pallottoliere, pennelli, timbro rosso, campanella."""
    mb = MB(); h = .74; box(mb, R, (0, 0, h-.03), (w, .62, .06), '#7A3E2A', 0, bev=.014); [box(mb, R, (sx*(w/2-.17), 0, h/2-.05), (.30, .56, h-.12), '#6A3424', 2, bev=.014) for sx in (-1, 1)]
    [(box(mb, R, (sx*(w/2-.17), -.285, z), (.25, .02, .17), '#8A4A32', 0, bev=.008), soft(mb, (sx*(w/2-.17), -.302, z-.01), (.03, .02, .022), BRASS, 2, 0, 8, 6)) for sx in (-1, 1) for z in (.16, .36, .56)]
    [box(mb, R, (sx*.105-.06, -.06, h+.014), (.20, .29, .022), '#F0E6CC', 1, Matrix.Rotation(-sx*.07, 4, 'Y'), .004) for sx in (-1, 1)]; [box(mb, R, (sx*.105-.06, .05-.032*i, h+.030), (.14*R.uniform(.6, 1), .006, .002), '#4A3A34', 0, bev=0) for sx in (-1, 1) for i in range(7)]
    with put(mb, .37, -.02, h+.02, 12):                                                                  # pallottoliere
        [box(mb, R, (0, s_*.10, 0), (.34, .018, .035), '#4E2E20', 0, bev=.004) for s_ in (-1, 1)]; [box(mb, R, (s_*.165, 0, 0), (.018, .20, .035), '#4E2E20', 1, bev=.004) for s_ in (-1, 1)]; [rod(mb, (-.135+.045*i, -.095, 0), (-.135+.045*i, .095, 0), .003, '#C9A050', n=4) for i in range(7)]; [soft(mb, (-.135+.045*i, -.07+.028*j+(.03 if j > (i*3) % 4 else 0), -.012), (.036, .022, .026), ('#A8342E', '#8A5A34')[j % 2], 2, 0, 8, 5) for i in range(7) for j in range(5)]
    turn(mb, [(0, 0, .6), (.045, 0, .8), (.050, .11, 1), (.042, .112, .8), (.038, .03, .5), (0, .03, .5)], '#4E6A8E', (-.46, .16, h), n=18); [rod(mb, (-.46+.02*math.cos(a), .16+.02*math.sin(a), h+.03), (-.46+.06*math.cos(a), .16+.06*math.sin(a), h+.25), .006, ('#C79C56', '#6E4426')[i % 2]) for i, a in enumerate((.4, 1.9, 3.3, 4.9))]
    box(mb, R, (-.44, -.14, h+.03), (.05, .05, .06), '#A8342E', 2, bev=.008); candle(mb, R, .14, .19, h); return mb
def p_ribbon_ring(R, r=.62):
    """Cerchio di bambu' con otto nastri lunghi, uno per valle, e una campanella per nastro."""
    mb = MB(); ring_rod(mb, (0, 0, -.42), r, .018, '#C79C56', 48, 'z'); [rod(mb, (r*math.cos(a), r*math.sin(a), -.42), (0, 0, 0), .004, ROPE, n=4) for a in (.7854*i for i in range(8))]
    for i, c in enumerate(EIGHTC):
        a = .7854*i+.39; L = .62+.10*((i*3) % 4); p = Vector((r*math.cos(a), r*math.sin(a), -.42)); t = Vector((-math.sin(a), math.cos(a), 0)); W_ = .055
        sheet(mb, lambda u, v: p+t*((u-.5)*W_*2)+Vector((.035*math.sin(v*6+i)*math.cos(a), .035*math.sin(v*6+i)*math.sin(a), -L*v)), 3, 16, PLASTER, lambda u, v: tuple(k*(1-.18*abs(math.sin(v*6+i))) for k in hx(c)), lambda u, v: (.3+.3*u, .1+.8*v), flip=True)
        soft(mb, tuple(p+Vector((0, 0, -.02))), (.05, .05, .05), c, 2, 0, 8, 6); turn(mb, [(.030, -.03, .8), (.024, .005, 1), (.010, .022, 1), (0, .025, 1)], BRASS, tuple(p+Vector((0, 0, -L-.01))), n=12)
    return mb
def p_stone_game(R, r=.52, h=.40):
    """Tavolo basso a otto lati con la scacchiera incisa, pietre chiare e scure, due ciotole."""
    mb = MB(); B = ngon(r, 8, .5); tile(mb, R, B, '#8A5A34', W_PAINT, h, .018, .06, wood=True); tile(mb, R, ngon(r*.88, 8, .5), '#6E4426', W_PAINT, h-.06, .014, .05, wood=True)
    [box(mb, R, (r*.62*math.cos(a), r*.62*math.sin(a), (h-.08)/2), (.08, .08, h-.08), '#6A3E26', 2, Matrix.Rotation(a, 4, 'Z'), .014) for a in (.7854+1.5708*i for i in range(4))]; g = .235; box(mb, R, (0, 0, h+.012), (g*2.2, g*2.2, .022), '#D2A860', 0, bev=.006); z = h+.0245
    [(box(mb, R, (0, -g+2*g*i/8, z), (2*g, .0035, .002), '#3A2A22', 0, bev=0), box(mb, R, (-g+2*g*i/8, 0, z), (.0035, 2*g, .002), '#3A2A22', 1, bev=0)) for i in range(9)]; C_ = [(i, j) for i in range(9) for j in range(9)]; R.shuffle(C_)
    [soft(mb, (-g+2*g*i/8, -g+2*g*j/8, z), (.046, .046, .016), ('#EFE8D8', '#2E2A2E')[k % 2], 2, 0, 10, 5) for k, (i, j) in enumerate(C_[:26])]
    for s_, c in ((-1, '#2E2A2E'), (1, '#EFE8D8')): turn(mb, [(0, 0, .6), (.055, 0, .8), (.080, .045, 1), (.072, .048, .9), (0, .036, .6)], '#7A3E2A', (s_*.36, s_*.10, h+.002), n=20); [soft(mb, (s_*.36+R.gauss(0, .025), s_*.10+R.gauss(0, .025), h+.040), (.036, .036, .014), c, 2, 0, 8, 5) for _ in range(9)]
    return mb
def p_long_zither(R):
    """Cetra lunga su due cavalletti: cassa bombata, dodici corde coi ponticelli, fiocchi rossi."""
    mb = MB(); L = 1.65; f = lambda u, v: Vector((lerp(-L/2, L/2, v), -.17+.34*u, .52+.075*math.sin(3.1416*u)+.012*math.cos(v*6.2832))); sheet(mb, f, 14, 30, W_PAINT[1], lambda u, v: tuple(c*(.9+.15*n3((u*4, v*30, 1), 1.)) for c in hx('#9A5A34')), lambda u, v: (tri_wave(v*2), .1+.8*u), flip=True)
    box(mb, R, (0, 0, .49), (L, .33, .07), '#5E3422', 0, bev=.014); [box(mb, R, (s_*(L/2+.01), 0, .535), (.04, .36, .12), '#3E261C', 1, bev=.012) for s_ in (-1, 1)]
    for i in range(12): y = -.125+.25*i/11; u = (y+.17)/.34; zt = .605+.075*math.sin(3.1416*u); xb = -.42+.075*i; rod(mb, (-L/2+.03, y, zt-.025), (xb, y, zt+.022), .0022, '#EFE2BE', n=4); rod(mb, (xb, y, zt+.022), (L/2-.03, y, zt-.025), .0022, '#EFE2BE', n=4); box(mb, R, (xb, y, zt-.012), (.016, .012, .062), '#EFE2C8', 2, bev=.002)
    for sx in (-1, 1): [seg(mb, R, (sx*.55, s_*.20, .02), (sx*.55, -s_*.13, .47), (.05, .045), '#6A3E26', .010) for s_ in (-1, 1)]; [tube(mb, [(sx*(L/2+.03), y, .50), (sx*(L/2+.05), y, .38), (sx*(L/2+.035), y+.01, .27)], .010, .006, '#A8342E', 6, PLASTER, 3) for y in (-.09, 0, .09)]
    return mb
def p_window_bench(R, w=2.0, col='#3E7A4E'):
    """Panca sotto la finestra: fronte a pannelli traforati, cuscino imbottito e due guanciali."""
    mb = MB(); d = .52; h = .40; box(mb, R, (0, -d/2, h-.03), (w, d, .06), '#4C7A5C', 0, bev=.014); box(mb, R, (0, -d+.05, h/2-.03), (w-.06, .05, h-.08), PINEG, 0, bev=.012); k = 3
    for i in range(k): x = -w/2+w*(i+.5)/k; box(mb, R, (x, -d+.018, h/2-.03), (w/k-.12, .02, h-.18), '#C9A862', 0, bev=.006); [box(mb, R, (x+s_*.09, -d+.005, h/2-.03), (.016, .016, h-.19), '#2E5E44', 2, bev=.003) for s_ in (-1, 0, 1)]; box(mb, R, (x, -d+.005, h/2-.03), (w/k-.13, .016, .016), '#2E5E44', 0, bev=.003)
    pad(mb, R, 0, -d/2, h, w-.06, d-.05, col, 0, None, .10); cushion(mb, (-w/2+.27, -.17, h+.27), .40, '#C9593A', -70, 8, .13); cushion(mb, (w/2-.27, -.17, h+.27), .38, '#D8B26A', -70, -10, .13); return mb
def bent_valley(mb, R, r0, z0, H, arc=156.):
    """La valle dipinta piegata ad arco dietro i tre lati aperti: una veduta sola, senza giunte fra una finestra e l'altra."""
    k, n, w = len(mb.v), len(WINDOWS), 6.6
    panorama(mb, R, w, H, 5); del WINDOWS[n:]                                                            # la luce la contano le tre finestre
    for i in range(k, len(mb.v)):
        x, y, z = mb.v[i]; a = math.radians(90-arc*x/(w*(1+y*.62))); q = r0+.9*max(0, y); mb.v[i] = type(mb.v[i])((q*math.cos(a), q*math.sin(a), z*(1+.42*min(1.7, max(0, y-1.45)) if z > 0 and y < 3.2 else 1)+z0))      # le cime si alzano: neve visibile dalle panche
# ---------- stanze
def ev_gate_room(R):
    """Torretta del ponte coperto: chi fa la guardia conta i passaggi, ripara le lanterne e suona il gong."""
    rm = Room('ev_gate_room'); X, Y, h, zr = 3.1, 2.8, 2.6, 4.20; D = X
    F = vale_room(rm, R, X, Y, h, [('WallFront', D, VERMV, '#7A3E2A', 'outside')], [('WallLeft', 2.8, 1.10, .85, 1.10, VERMV), ('WallRight', 2.8, 1.10, .85, 1.10, VERMV)], '#6E4630', {'*': '#DCCFB2', 'WallBack': '#9FB0B4'}, fcol=('#98969E', '#8A8A94', '#A8A29C', '#7E808C'), top='y', zr=zr, n=3)
    on_wall(rm, F, 'WallBack', p_gong(R), X, out=.02); on_wall(rm, F, 'WallBack', p_square_stove(R, h+.3), .85, out=.12); rm.light('omni', (-X+.95, Y-1.25, .70), '#FF8A3A', 2.3, 5.0, True); on_wall(rm, F, 'WallBack', p_logs(R, .65, 3), 1.72, out=.12)
    on_wall(rm, F, 'WallBack', p_scroll(R, .52, 1.05, 2), 4.55, 2.25, .03, False); on_wall(rm, F, 'WallBack', p_big_jar(R, .62, .24, '#4E6A8E'), 4.40, out=.36)
    on_wall(rm, F, 'WallRight', p_lantern_bench(R), 2.75, out=.40); on_wall(rm, F, 'WallRight', p_woven_stool(R), 2.75, out=1.10); rm.light('omni', (X-.75, Y-2.10, 1.35), '#FFA24E', 1.3, 3.6)
    on_wall(rm, F, 'WallRight', p_futon_chest(R, 1.35), .90, out=.05); on_wall(rm, F, 'WallRight', p_jar_shelves(R, 1.2, 2, .28, .38), 4.75, 1.1, .05, False); on_wall(rm, F, 'WallRight', p_basket(R, .27, .34), 4.85, out=.42)
    on_wall(rm, F, 'WallLeft', p_ledger_desk(R), 1.5, out=.40); on_wall(rm, F, 'WallLeft', p_woven_stool(R), 1.5, out=1.08); on_wall(rm, F, 'WallLeft', p_straw_capes(R), 3.25, 1.78, .05, False); on_wall(rm, F, 'WallLeft', p_boot_rack(R), 4.45, out=.10); on_wall(rm, F, 'WallLeft', p_charm(R, .85), 5.3, 2.05, .06, False)
    m = MB(); [paper_lamp(m, R, x, -.24, z, s_, c) for x, z, s_, c in ((-.55, -.42, 1., '#D24A34'), (0, -.50, 1.12, '#C23E2C'), (.55, -.40, .95, '#DE8A3A'))]; [rod(m, (x, -.24, 0), (x, -.24, z+.19), .004, ROPE, n=4) for x, z in ((-.55, -.42), (0, -.50), (.55, -.40))]; pole(m, R, (-.85, -.24, .02), (.85, -.24, .02), .022, '#C79C56', .04); [rod(m, (x, 0, .02), (x, -.26, .02), .014, '#6E4426') for x in (-.75, .75)]; on_wall(rm, F, 'WallFront', m, 1.35, 2.35, .04, False)
    on_wall(rm, F, 'WallFront', p_stick_barrel(R), .62, out=.46); on_wall(rm, F, 'WallFront', p_crate(R, .55, .34, None), 5.40, out=.44); on_wall(rm, F, 'WallBack', p_jar_shelves(R, 1.0, 3, .28, .38), 5.45, .95, .05, False); on_wall(rm, F, 'WallBack', p_rice_basket(R), 5.45, out=.40); on_wall(rm, F, 'WallFront', p_drying_rail(R, 1.3, ('kaki', 'herb', 'kaki', 'pepper')), 5.0, 2.25, .06, False)
    rm.put(p_rug_round(R, 1.05, ('#8A3A30', '#D9C49A', '#4E6A8E', '#C9A25A')), 0, -.35, 0, .004, solid=False); ridge_lights(rm, R, ((0, -.35, h+.05, .15), (-1.5, 1.0, h+.05, .12), (1.6, -1.6, h+.05, .15))); return rm
def ev_pavilion_room(R):
    """Padiglione ottagonale: finestre su tutti i lati, panche verdi, cetra, scacchiera di pietre, otto nastri per otto valli."""
    rm = Room('ev_pavilion_room'); r, h = 3.05, 2.55; C = r/math.cos(math.pi/8); B = ngon(C, 8, .5); b = rm.g['Base']; at = ringer(rm, r); L = 2*r*math.tan(math.pi/8); poly_box(rm, B, h); rim(rm, R, B, None, '#8E8A90', .24)
    n = 9                                                                                               # pavimento a otto spicchi, assi a cornice
    for i in range(8):
        a0, a1 = (6.2832*(i+k+.5-1)/8 for k in (0, 1)); P = lambda q, a: (C*q*math.cos(a), C*q*math.sin(a))
        for j in range(n): q0, q1 = (j/n if j else .001), (j+1)/n; tile(b, R, [P(q0, a0), P(q1, a0), P(q1, a1), P(q0, a1)] if j else [(0, 0), P(q1, a0), P(q1, a1)], (('#B07E50', '#9C6C42') if (i+j) % 2 else ('#8E5E3A', '#A87448'))[i % 2] if j not in (4, 7) else '#5E7E5C', W_PAINT, .0, .006, .03, .004, wood=True)
    under(b, B, '#4E4640', -.04)
    for i in range(8):
        d = 45*i; m = rm.g[side(d)]; view = d in (45, 90, 135)
        with on_in(m, r, d), put(m, -L/2):
            if view:                                                                                    # tre lati aperti sulla valle
                z0, H, w = .74, 1.42, L-.34
                with tint(m, '#C9D2B4'): plaster_wall(m, R, L, z0, 0, foot=.80, st=.22)
                box(m, R, (L/2, -.02, (z0+H+h)/2), (L, .08, h-z0-H), PINEG, 0, bev=.014)
                with put(m, L/2, .10, z0): WINDOWS.append((m.M.copy(), w, H))
                [box(m, R, (x, -.03, z0+H/2), (.15, .16, H), PINEG, 2, bev=.018) for x in (.10, L-.10)]; box(m, R, (L/2, -.08, z0-.02), (L-.06, .28, .07), '#4C8A66', 0, bev=.018); box(m, R, (L/2, -.05, z0+H-.02), (L-.06, .18, .11), PINEG, 0, bev=.018)
                [box(m, R, (L/2+s_*w/6, -.0, z0+H/2), (.045, .05, H), '#4C8A66', 2, bev=.008) for s_ in (-1, 1)]; box(m, R, (L/2, .0, z0+H-.30), (w, .05, .04), '#4C8A66', 0, bev=.008)
                for k in range(9): x = .17+w*(k+.5)/9; box(m, R, (x, .0, z0+H-.18), (.022, .035, .24), '#4C8A66', 2, bev=.003)
            else:
                with tint(m, '#C9D2B4'): plaster_wall(m, R, L, h, 0, foot=.80, st=.22)
                if d == 270: door_in(m, R, L/2, 1.12, 2.10, VERMV, False, PINEG)
                else: lattice_window(m, R, L/2, .98, 1.12, 1.08, PINEG, (3, 3))
                [box(m, R, (L/2, -.04, z), (L-.1, .09, .13), PINEG, 0, bev=.018) for z in ((.62,) if d != 270 else ())]
            box(m, R, (L/2, -.05, h-.10), (L, .16, .22), PINEG, 0, bev=.025); box(m, R, (L/2, -.05, .08), (L if d != 270 else .01, .10, .16), '#2E5E44', 0, bev=.015)
    bent_valley(rm.g['WallBack'], R, C+.08, .74, 1.42)
    for i in range(8):                                                                                  # pilastri d'angolo con le mensole
        a = 45*(i+.5); m = rm.g[side(a)]; c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = (C-.06)*c, (C-.06)*s_
        turn(m, [(.12, 0, .7), (.13, .06, 1), (.10, .12, 1), (.095, h-.10, 1), (.12, h-.02, 1), (.12, h+.10, .9)], VERMV, (x, y, 0), n=18, reg=W_PAINT[1]); ring_rod(m, (x, y, .20), .105, .012, BRASS, 20, 'z'); ring_rod(m, (x, y, h-.34), .102, .012, BRASS, 20, 'z'); [curve_seg(m, R, (x*(1-.02), y*(1-.02), h-.55), (x*.95, y*.95, h-.18), (x*.80, y*.80, h+.06), (.08, .09), PINEG)]
    top = 1.75; an = math.atan2(top, r-.42); Ls = math.hypot(top, r-.42); k = 13; tz = math.tan(math.pi/8)
    for i in range(8):                                                                                  # tetto a spicchi: tavole, costoloni rossi, lanternino
        d = 45*i; m = rm.g['WallBack' if 0 < d < 180 else 'Ceiling']
        for j in range(k):
            q = (j+.5)/k; rr = lerp(r+.10, .42, q)
            with put(m, 0, 0, 0, d): box(m, R, (rr, 0, h+.14+top*q), (Ls/k+.012, 2*rr*tz+.03, .035), R.choice(('#7E9A7A', '#6E8C6E', '#8AA684', '#76926E')), 1, Matrix.Rotation(an, 4, 'Y'), .006)
        a = math.radians(d+22.5); m = rm.g['WallBack' if 0 < d+22 < 180 else 'Ceiling']; cc, ss = math.cos(a), math.sin(a); f_ = 1/math.cos(math.pi/8); seg(m, R, ((r+.06)*f_*cc, (r+.06)*f_*ss, h+.06), (.40*f_*cc, .40*f_*ss, h+.06+top), (.12, .15), VERMV, .025)
        with put(m, 0, 0, 0, d): box(m, R, (r-.02, 0, h+.15), (.05, 2*r*tz+.02, .34), PINEG, 1, None, .012)  # cornice: chiude la fessura fra parete e falda
        for q in (.34, .68): ra = lerp(r, .42, q)*f_; a2 = a+.7854; seg(m, R, (ra*cc, ra*ss, h+.05+top*q), (ra*math.cos(a2), ra*math.sin(a2), h+.05+top*q), (.075, .085), PINEG, .014)
    m = rm.g['WallBack']; turn(m, [(.44, h+top-.02, .7), (.46, h+top+.16, 1), (.40, h+top+.20, .9), (.38, h+top+.04, .6)], PINEG, n=8, reg=W_PAINT[1]); turn(m, [(.44, h+top+.18, .5), (0, h+top+.52, .4)], '#4A5E4C', n=8, reg=W_PAINT[1]); soft(m, (0, 0, h+top-.05), (.16, .16, .20), BRASS, 2, 0, 16, 10)
    rm.put(p_ribbon_ring(R), 0, .35, 0, h+top-.45, 'Ceiling', False)
    for d, c in ((45, '#3E7A4E'), (90, '#4E6A8E'), (135, '#3E7A4E')): at(p_window_bench(R, L-.62, c), d, .08)
    rm.put(p_rug_round(R, 1.45, ('#3E7A4E', '#E2D2A8', '#A8342E', '#D8B26A')), 0, .10, 0, .012, solid=False); rm.put(p_stone_game(R), 0, .10, 22.5, solid=.85); cushions(rm, R, 0, .10, .92, .92, (0, 90, 180, 270), ('#A8342E', '#4E6A8E', '#D8B26A', '#5E8E8A'))
    at(p_long_zither(R), 180, .34, rz=0); at(p_futon_chest(R, 1.45), 0, .06); at(p_round_stove_small(R, h+.95), 225, .55); rm.light('omni', (-1.35, -1.35, .60), '#FF8A3A', 1.7, 4.2, True)
    m = p_low_table_ev(R, .95, .56, .36, '#6E4026'); kettle(m, R, -.24, .02, .36); [turn(m, [(0, 0, .6), (.030, 0, .8), (.042, .055, 1), (.036, .056, .8), (0, .045, .7)], c, (x, y, .36), n=16) for x, y, c in ((.05, .08, '#4E6A8E'), (.20, -.06, '#A8342E'), (.32, .10, '#E2D2A8'))]; at(m, 315, .52, rz=0)
    rm.put(p_big_jar(R, .62, .24, '#7A3E4A'), 1.05, -r+.48, 0); m = MB(); plant(m, R, 0, 0, 0, 1.25, '#4E6A8E', 1.5); rm.put(m, -1.05, -r+.42, 0)
    ridge_lights(rm, R, ((0, .35, h+.60, .62), (1.75, -.75, h+.30, .18), (-1.75, .75, h+.30, .18), (.6, -1.8, h+.28, .16)))
    rm.exits += [dict(to='outside', at=[0, 0, r-.14])]; rm.info = dict(size=[2*r, 2*r, h+top], spawn=[0, .05, r-.62], cam='corner', sky=1.9); rm.ampia = True; return rm
ROOMS.update(ev_gate_room=ev_gate_room, ev_pavilion_room=ev_pavilion_room); THEME_OF.update(ev_gate_room='store', ev_pavilion_room='inn')
