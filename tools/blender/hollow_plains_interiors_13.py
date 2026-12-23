# Interni di Stillmere, seconda tornata: guaritrice, salamoia, famiglia numerosa, fischietti, candele, richiami, lavanderia, trapunte. Eseguito da hollow_plains_interiors.py.
def doghe(m, R, w, cols, h=.92, cap=None, step=.17):
    """Zoccolo di doghe dipinte con la cimasa."""
    n = max(2, round(w/step)); [box(m, R, (w*(i+.5)/n, -.058, h/2+.02), (w/n-.006, .034, h), R.choice(cols), 2, bev=.008) for i in range(n)]; box(m, R, (w/2, -.074, h+.03), (w, .062, .055), cap or tuple_hex(cols[0], .72), 0, bev=.014); box(m, R, (w/2, -.070, .06), (w, .050, .12), cap or tuple_hex(cols[0], .72), 0, bev=.012)
def sprig_band(m, R, w, z, leaf='#5E7E56', dot='#C9683E', step=.17):
    """Fregio dipinto: tralcio ondulato con foglie alterne e bacche."""
    n = max(6, round(w/step)); f = lambda x: z+.022*math.sin(x*math.pi/step); tube(m, [(w*i/(n*3), -.058, f(w*i/(n*3))) for i in range(n*3+1)], .0055, col=leaf, n=5, reg=PLASTER, k=1)
    for i in range(n):
        x = w*(i+.5)/n; s_ = 1 if i % 2 else -1; P = [(x+.075*t+.0*s_, f(x)+s_*(.012+.075*t)+q*.024*math.sin(math.pi*t)) for t, q in [(k/6, -1) for k in range(7)]+[(1-k/6, 1) for k in range(1, 6)]]; flat_poly(m, P, leaf if i % 3 else tuple_hex(leaf, 1.25), -.059)
        flat_poly(m, [(x-.035+.013*math.cos(a), f(x)-s_*.045+.013*math.sin(a)) for a in (6.283*k/9 for k in range(9))], dot, -.060)
def cuke(mb, R, x, y, z, a=0, L=.15, r=.021, col=None):
    """Cetriolo: corpo curvo, punta chiara, bitorzoli e picciolo."""
    c = col or R.choice(('#4E7A36', '#5E8A3E', '#466E32', '#6E9A48')); q = math.radians(a); u = Vector((math.cos(q), math.sin(q), 0)); s = Vector((-u.y, u.x, 0)); P = [Vector((x, y, z+r))+u*(L*(t-.5))+s*(.018*math.sin(math.pi*t)) for t in (0, .2, .4, .6, .8, 1)]
    tube(mb, P, r, r*.72, c, 10, PLASTER, 2, .05); soft(mb, tuple(P[-1]-Vector((0, 0, r*.7))), (r*1.5, r*1.5, r*1.4), '#A8B870', 2, 0, 8, 6); soft(mb, tuple(P[0]-Vector((0, 0, r))), (r*2, r*2, r*2), c, 2, 0, 8, 6); rod(mb, tuple(P[0]), tuple(P[0]-u*.025+Vector((0, 0, .008))), .005, '#7E8A4A', n=5, reg=PLASTER)
    [soft(mb, tuple(P[k]+Vector((R.uniform(-1, 1)*r*.5, R.uniform(-1, 1)*r*.5, r*.72))), (.006, .006, .006), '#8EAA5E', 2, 0, 5, 4) for k in (1, 2, 3, 4)]
def cuke_heap(mb, R, x, y, z, k=16, r=.20):
    for i in range(k): q = r*math.sqrt(R.random())*(1-i/k*.6); t = R.uniform(0, 6.28); cuke(mb, R, x+q*math.cos(t), y+q*math.sin(t), z+.030*(i*5//k), R.uniform(0, 360))
def roll(mb, x, y, z, r=.05, L=.09, col='#EFE6D2'):
    """Rotolo di benda visto di taglio, con la spirale e il capo che pende."""
    turn_y_at(mb, (x, y, z), r, L, col); [ring_rod(mb, (x, y-L/2-.002, z), r*q, .0028, tuple_hex(col, .74), 16, 'y') for q in (.78, .52, .26)]
# ---------- casa della guaritrice
def p_leech_shelf(R, w=1.35):
    """Scansia dei vasi da sanguisughe: vetro panciuto, coperchi forati, erbe a mazzi sotto."""
    mb = MB(); c = '#8A6A44'; H = 2.0; [box(mb, R, (s_*w/2, -.16, H/2), (.055, .32, H), c, 2, bev=.012) for s_ in (-1, 1)]; box(mb, R, (0, -.015, H/2), (w, .028, H-.04), '#6E5236', 2); [box(mb, R, (0, -.16, z), (w-.04, .32, .040), R.choice((c, '#96744C')), 0, bev=.010) for z in (.14, .62, 1.06, 1.46)]; box(mb, R, (0, -.17, H), (w+.12, .38, .06), c, 0, bev=.018)
    curve_seg(mb, R, (-w/2, -.30, H-.03), (0, -.30, H+.24), (w/2, -.30, H-.03), (.045, .08), '#7E5E3C')
    for i, gl in enumerate(('#8EB4A8', '#A8C4B0', '#7EA8A4', '#9CBCA4')):
        x = -w/2+.20+(w-.40)*i/3; z = 1.08; turn(mb, [(0, 0, .6), (.075, .004, .7), (.105, .06, .9), (.110, .13, 1), (.080, .20, 1.05), (.070, .235, 1.1), (.082, .245, 1.1), (.060, .25, .9)], gl, (x, -.17, z), PLASTER, 26); turn(mb, [(.080, .246, .8), (.086, .262, 1), (.050, .290, 1), (.016, .294, .9), (.020, .318, 1), (0, .324, 1)], '#C9803E', (x, -.17, z), PLASTER, 22); [soft(mb, (x+.03*math.cos(a), -.17+.03*math.sin(a), z+.279), (.010, .010, .006), '#4A2E1E', 2, 0, 6, 4) for a in (0, 1.26, 2.5, 3.8, 5.0)]
        for k in range(4): a = -1.57+(k-1.5)*.55; zz = z+.05+.035*((k*2+i) % 4); q = .110; tube(mb, [(x+q*math.cos(a), -.17+q*math.sin(a), zz), (x+(q+.004)*math.cos(a+.14), -.17+(q+.004)*math.sin(a+.14), zz+.028), (x+q*math.cos(a+.24), -.17+q*math.sin(a+.24), zz+.010)], .008, .004, '#3E2E28', 7, PLASTER, 4)
    with put(mb, 0, -.17, 1.48): fill_bottles(mb, R, w-.16, 0)
    for i in range(6): x = -w/2+.14+(w-.28)*i/5; [roll(mb, x+.0*j, -.18, .695+.095*j, .046, .20, R.choice(('#EFE6D2', '#E6D8BC', '#F2ECDC'))) for j in range(3 if i % 2 else 2)]
    [reed_basket(mb, R, k_, x, -.17, .16, q) for k_, x, q in (('hand', -.38, 1.25), ('bowl', .05, 1.35), ('hive', .44, 1.15))]; [herb_pile(mb, R, x, -.17, .28, 7) for x in (.02, .10)]; return mb
def p_bandage_rack(R, w=1.15, H=1.85):
    """Cavalletto delle bende: strisce di lino messe ad asciugare su tre pioli, rotoli pronti nel vassoio."""
    mb = MB(); c = '#A8804E'; [(seg(mb, R, (s_*w/2, -.40, 0), (s_*w/2, -.17, H), (.050, .050), c, .010), seg(mb, R, (s_*w/2, .02, 0), (s_*w/2, -.14, H*.97), (.044, .044), '#8E6A40', .010)) for s_ in (-1, 1)]
    for j, z in enumerate((H-.06, H-.52, H-.98)):
        y = -.17-.23*(1-z/H); rod(mb, (-w/2-.06, y, z), (w/2+.06, y, z), .017, c, reg=W_PAINT[1])
        for i in range(6):
            x = -w/2+.12+(w-.24)*i/5; L = R.uniform(.26, .42); col = R.choice(('#F2ECDC', '#E9DFC8', '#EFE6D2', '#DCCBA0')); s_ = R.uniform(0, 6); f = lambda u, v, x=x, y=y, z=z, L=L, s_=s_: Vector((x+.055*(2*u-1)+.012*math.sin(v*4+s_)*v, y-(.022 if v > .04 else .0)-.014*math.sin(v*5+s_)*v, z+.020-L*v))
            tn = tint(mb, col); tn.__enter__(); both_sheet(mb, f, 4, 14, .0025); tn.__exit__(None, None, None)
    box(mb, R, (0, -.22, .30), (w-.04, .34, .03), '#8E6A40', 0, bev=.008); box(mb, R, (0, -.385, .345), (w-.04, .022, .07), c, 0, bev=.006); [roll(mb, -w/2+.12+.105*i, -.26, .366, .046, .12) for i in range(9)]; return mb
def p_sickbed(R, L=1.95, w=.86):
    """Letto dell'ammalato: spalliera alzata, lenzuolo bianco, coperta ocra a onde, vassoio sulle gambe."""
    mb = MB(); c = '#9A7444'; [turn(mb, [(.036, 0, .7), (.044, .05, 1), (.034, .30, .9), (.042, .52, 1), (.026, .58, 1), (0, .60, 1)], c, (sx*(L/2-.05), y, 0), W_PAINT[1], 14) for sx in (-1, 1) for y in (-.06, -w+.06)]; [box(mb, R, (0, y, .30), (L-.10, .045, .13), c, 0, bev=.012) for y in (-.05, -w+.05)]; [box(mb, R, (sx*(L/2-.05), -w/2, z), (.035, w-.12, .11), '#8A6438', 1, bev=.010) for sx in (-1, 1) for z in (.30, .48)]
    soft(mb, (0, -w/2, .30), (L-.14, w-.10, .20), '#EDE6D6', 7, .02, 30, 10); base = MB(); box(base, R, (0, -w/2, .40), (L-.16, w-.12, .20), None)
    q = MB(); soft(q, (0, 0, -.06), (.62, w-.16, .13), '#F2ECDC', 5, .02, 22, 9); o = mb.M.copy(); mb.M = o @ Matrix.Translation((-L/2+.32, -w/2, .62)) @ Matrix.Rotation(.62, 4, 'Y'); merge(mb, q); cushion(mb, (-.02, 0, .13), .44, '#E9DCC0', 88, 0, .13); mb.M = o
    soft(mb, (.30, -w/2, .46), (1.18, w-.02, .085), '#C9973E', 5, .05, 34, 12); [tube(mb, [(-.20+.21*k, -w+.04+(w-.08)*t+0, .545+.006*math.sin(k+t*9)) for t in (i/12 for i in range(13))], .010, col=q_, n=6, reg=PLASTER, k=2) for k, q_ in enumerate(('#EFE4C4', '#7E9A6E', '#EFE4C4', '#7E9A6E', '#EFE4C4'))]
    box(mb, R, (-.10, -w/2, .585), (.30, .44, .022), '#8A5E3A', 1, bev=.008); bowl(mb, -.12, -w/2-.08, .596, .075, '#7E9A6E', '#D9B26A'); clay_mug(mb, R, -.08, -w/2+.12, .596, '#C9803E', 30); return mb
def p_herb_canopy(R, w=1.7, d=1.05):
    """Graticcio di canne appeso alle travi, coperto di mazzi d'erbe a testa in giu'."""
    mb = MB(); z = -.42; [tube(mb, [(sx*w*.44, sy*d*.42, 0), (sx*w*.44, sy*d*.42, z)], .008, col=ROPE, n=5, reg=PLASTER, k=1) for sx in (-1, 1) for sy in (-1, 1)]; [rod(mb, (-w/2, y, z), (w/2, y, z+R.uniform(-.01, .01)), .017, R.choice(('#B8945A', '#A8804A', '#C4A268')), reg=W_PAINT[1]) for y in (-d/2+.06, -d/6, d/6, d/2-.06)]; [rod(mb, (x, -d/2, z+.03), (x, d/2, z+.03), .015, '#A8804A', reg=W_PAINT[1]) for x in (-w*.42, -w*.14, w*.14, w*.42)]
    for y in (-d/2+.06, -d/6, d/6, d/2-.06):
        for i in range(8):
            x = -w/2+.10+(w-.20)*i/7+R.uniform(-.03, .03); L = R.uniform(.24, .40); col, fl = R.choice((('#7E9A5A', '#94AC68'), ('#8A9A4A', '#D9B23E'), ('#6E8A5E', '#9A86B8'), ('#94A078', '#EFE6D2'), ('#5E7E4A', '#C9683E')))
            for k in range(10):
                a = 6.283*k/10; s_ = R.uniform(.03, .085); p = Vector((x, y, z-.03)); e = Vector((x+s_*math.cos(a), y+s_*math.sin(a), z-L*R.uniform(.8, 1))); rod(mb, tuple(p), tuple(e), .003, '#8A8A54', .0015, 4, PLASTER); [leaf_to(mb, R, p.lerp(e, t), p.lerp(e, t)+Vector((R.uniform(-.045, .045), R.uniform(-.045, .045), -.03)), (col,)) for t in (.45, .6, .75, .9)]
                if k % 2: soft(mb, tuple(e-Vector((0, 0, .012))), (.022, .022, .024), fl, 2, .1, 7, 5)
            ring_rod(mb, (x, y, z-.05), .018, .006, '#C9583E' if i % 3 == 0 else ROPE, 8)
    return mb
def p_crutches(R, w=.62):
    """Rastrelliera con tre grucce e un mazzo di stecche per le fratture."""
    mb = MB(); box(mb, R, (0, -.05, 1.12), (w, .07, .09), '#8A6438', 0, bev=.014)
    for i, (x, H, c) in enumerate(((-.21, 1.30, '#A87C4A'), (-.03, 1.22, '#8E6236'), (.15, 1.06, '#B88A54'))):
        [tube(mb, [(x, -.20, .02), (x+s_*.012, -.16, H*.45), (x+s_*.075, -.10, H-.03)], .014, .013, c, 8, W_PAINT[1], 4) for s_ in (-1, 1)]; box(mb, R, (x, -.12, H*.66), (.10, .024, .024), '#7E5636', 0, bev=.006); soft(mb, (x, -.10, H-.04), (.20, .06, .06), ('#C9973E', '#7E9A6E', '#E6DCC4')[i], 2.6, .04, 14, 8); turn(mb, [(.020, 0, .6), (.022, .035, .9), (.016, .04, .9)], '#3E342E', (x, -.20, 0), PLASTER, 10)
    [box(mb, R, (.27+.008*k, -.08-.018*(k % 2), .74+.02*k), (.032, .010, .60), R.choice(('#D9BC8A', '#C9A870')), 2, Matrix.Rotation(.05*(k-2), 4, 'Y'), .004) for k in range(5)]; [ring_rod(mb, (.285, -.09, z), .055, .008, '#EFE6D2', 14) for z in (.60, .92)]; return mb
def marsh_herb_house(R):
    rm = Room('marsh_herb_house'); X, Y, h, zr = 2.8, 2.4, 2.32, 4.4; marsh_deck(rm, R, X, Y, ('#A8895E', '#9A7C54', '#B4966A', '#8E724C'), ('#7E9A6E', '#C9A050'), .22, '#7E6242'); S_ = '#7E9A78'; wins = (('WallRight', 1.05, 1.02), ('WallRight', 3.75, 1.02), ('WallLeft', 1.5, 1.02), ('WallFront', .85, 1.02), ('WallFront', 4.75, 1.02))
    def wall(m, w, g):
        mud(m, R, w, h, '#DDB970', [q[1:] for q in (('WallLeft', 3.6, 1.9, .6, .45), ('WallBack', 2.05, 2.0, .5, .4), ('WallFront', 3.75, 1.95, .5, .42)) if q[0] == g], low=S_, zl=1.0)
        sprig_band(m, R, w, 1.10, '#5E7E56', '#C9683E')
    F = shell_in(rm, R, X, Y, h, wall, wins, .14, '#6E8E6A', '#6E8E6A', '#C9973E', n=(3, 2), pcol='#8E6E48'); thatch_in(rm, R, X, Y, h, zr, 'y', '#8E6E48', '#DDB970', n=7, straw='#C9B684', smoke=.1)
    on_wall(rm, F, 'WallBack', p_leech_shelf(R), .98, out=.06); on_wall(rm, F, 'WallBack', p_brick_hearth(R, 2.9, 1.35, ('#C08A52', '#B47C46', '#CC9860', '#A8703E')), 2.75, out=.03); on_wall(rm, F, 'WallBack', p_bandage_rack(R), 4.62, out=.08)
    on_wall(rm, F, 'WallLeft', p_sickbed(R), 3.28, out=.08); on_wall(rm, F, 'WallLeft', p_side_table(R), 2.02, out=.34); on_wall(rm, F, 'WallLeft', p_bench_seat(R, 1.1, ('#7E9A6E', '#C9973E', '#94AC80'), '#E6D8B4', '#8E6A42'), .82, out=.06)
    rm.put(p_copper_tub(R), 2.22, .62, 90); on_wall(rm, F, 'WallRight', p_washbench(R), 3.55, out=.06); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 2.55, 1.70, .05, False)
    m = p_round_table(R, .52, .74, '#9A7444'); z = .74; (turn(m, [(0, 0, .6), (.07, 0, .7), (.075, .02, .9), (.060, .035, .8), (.100, .12, 1), (.106, .135, 1.05), (.088, .13, .8), (.06, .06, .4), (0, .05, .35)], '#A8A49C', (-.18, .14, z), PLASTER, 24), rod(m, (-.21, .13, z+.07), (-.07, .19, z+.24), .015, '#B5B0A6', .020, 10, PLASTER))
    herb_pile(m, R, .16, .16, z, 14); herb_pile(m, R, .28, -.02, z, 10, '#94AC68'); [roll(m, -.02+.10*i, -.26, z+.040, .040, .10) for i in range(3)]; bowl(m, -.26, -.14, z, .095, '#7E9A78', '#C9B24E'); candlestick(m, R, .02, .02, z, .13); needle(m, R, .26, -.24, z, 30, .13, '#A89A8A'); jar(m, .0, .34, z, '#C9803E', .15, .055); rm.put(m, -.22, -.12, 0, solid=.74); rm.put(p_stool(R, .18, .46, '#9A7444', '#7E9A6E'), .52, -.52, 20, solid=.8); rm.put(p_stool(R, .17, .44, '#8E6A42', '#C9973E'), -.92, .32, 0, solid=.8)
    m = p_herb_canopy(R); m.hung = True; rm.put(m, -.22, -.05, 0, h+.62, 'Ceiling', False)
    on_wall(rm, F, 'WallFront', p_crutches(R), 1.62, out=.04); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 3.62, 1.72, .05, False); on_wall(rm, F, 'WallFront', p_trunk(R, .85, .46, .46, '#6E8E6A', BRASS, BRASS), 4.75, out=.32)
    rm.put(p_mat(R, 1.7, 1.15, '#C9A862', '#7E9A6E', 0), -.22, -.12, 6, .003, solid=False); m = MB(); reed_basket(m, R, 'hand', 0, 0, 0, 1.7); [roll(m, .05*math.cos(a), .05*math.sin(a), .16, .05, .09) for a in (0, 2.1, 4.2)]; rm.put(m, 1.32, 1.62, 15); on_wall(rm, F, 'WallBack', p_logs(R, .42, 4), 3.72, out=.0); rm.put(p_barrel(R, .22, .52, '#8FB0A8'), 2.42, -1.98, 10)
    m = MB(); plant(m, R, 0, -.12, 0, .8); on_wall(rm, F, 'WallRight', m, 1.05, 1.02, .06, False)
    m = p_ball_lantern(R, .15, .62); rm.put(m, 1.42, .35, 0, h+.62, 'Ceiling', False)
    rm.light('omni', (-.05, 1.55, .72), '#FF8A3A', 2.4, 5.2, True); rm.light('omni', (1.42, .35, 2.05), '#FFB45E', 1.6, 4.8); rm.light('omni', (-.20, -.10, 1.10), '#FFB45E', .9, 2.8, True); rm.light('omni', (-2.45, -.32, .98), '#FFB45E', .9, 3.0, True); rm.light('omni', (2.42, -.15, 1.60), '#FFB45E', .8, 3.0); rm.light('omni', (-.82, -2.0, 1.60), '#FFB45E', .9, 3.4)
    rm.exits += [dict(to='outside', at=[.14, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.14, .05, Y-.62], cam='corner', sky=2.4); return rm
# ---------- bottega della salamoia
def p_ferment_vat(R, r=.50, H=.92, wood='#A87E4E', state='stones', col='#5E8A72'):
    """Tino di fermentazione: doghe, cerchi verdi, salamoia; stones = asse e pietre, open = cetrioli a galla, lid = coperchio."""
    mb = MB(); n = 20
    with tint(mb, wood):
        for i in range(n): a = 2*math.pi*(i+.5)/n; plank(mb, R, (r*math.cos(a), r*math.sin(a), H/2), (.055, 2*math.pi*r/n-.005, H+R.uniform(-.02, .03)), Matrix.Rotation(a, 4, 'Z'), 2, .011)
    [turn(mb, [(r+.032, z-.032, .8), (r+.038, z, 1.05), (r+.032, z+.032, .95)], col, reg=PLASTER, n=30) for z in (.14, H*.52, H-.12)]; z = H-.10
    turn(mb, [(r-.02, z, .8), (r*.7, z+.002, .95), (r*.3, z, 1), (0, z, .95)], '#A8B466', reg=PLASTER, n=26)
    if state == 'open':
        for i in range(24): q = (r-.12)*math.sqrt(R.random()); t = R.uniform(0, 6.28); cuke(mb, R, q*math.cos(t), q*math.sin(t), z-.018+R.uniform(0, .012), R.uniform(0, 360), .15)
        for _ in range(12): t = R.uniform(0, 6.28); q = R.uniform(.05, r-.1); p = Vector((q*math.cos(t), q*math.sin(t), z+.012)); [leaf_to(mb, R, p, p+Vector((.04*math.cos(t+a), .04*math.sin(t+a), .006)), ('#94AC58',)) for a in (0, 2.1, 4.2)]
    else:
        [box(mb, R, (0, (r*2-.14)*(i-2)/5, z+.035), (2*math.sqrt(max(.01, (r-.06)**2-((r*2-.14)*(i-2)/5)**2)), (r*2-.14)/5-.008, .034), R.choice(('#C09A66', '#B48C58')), 0, bev=.008) for i in range(5)]; box(mb, R, (0, 0, z+.070), (.08, r*1.6, .045), '#8E6A42', 1, bev=.010)
        if state == 'stones': [soft(mb, (x, y, z+.085), (s_, s_*.82, s_*.62), c, 2.6, .10, 16, 10) for x, y, s_, c in ((-.17, .08, .27, '#9A9C96'), (.15, .13, .24, '#84887E'), (.04, -.17, .26, '#A8A89C'), (-.02, .05, .16, '#8E9288'))]
        else: soft(mb, (0, 0, z+.088), (.12, .05, .05), '#5E8A72', 2.4, 0, 10, 7)
    return mb
def p_jar_wall(R, w=2.5, H=2.35):
    """Parete dei vasi: quattro ripiani di conserve a colori alternati, scala a pioli sulla guida, cartellini di canna."""
    mb = MB(); c = '#E2DCCB'; d = .30; [box(mb, R, (x, -d/2, H/2), (.055, d, H), c, 2, bev=.012) for x in (-w/2, 0, w/2)]; box(mb, R, (0, -.014, H/2), (w, .026, H-.02), '#7E9A84', 2); box(mb, R, (0, -d/2, H+.02), (w+.14, d+.08, .07), c, 0, bev=.02); PC = (('#6E8A3E', '#8A9A3E'), ('#A83E5A', '#B8504E'), ('#C98A2E', '#D9A63E'), ('#5E7E46', '#7E9A48'))
    for j, z in enumerate((.12, .72, 1.24, 1.74)):
        box(mb, R, (0, -d/2, z), (w-.02, d, .040), c, 0, bev=.010); n = 11 if j else 5
        for i in range(n):
            x = -w/2+.12+(w-.24)*i/(n-1)
            if abs(x) < .06: x += .07
            if j: s_ = R.choice((.24, .28, .30)) if j < 3 else .24; pickles(mb, R, x, -d/2+R.uniform(-.02, .02), z+.022, PC[(j+(i//3)) % 4][i % 2], s_, .080)
            else: jar(mb, x, -d/2, z+.022, ('#7E9A84', '#C4B48C', '#6E8E7E')[i % 3], .40, .14); soft(mb, (x, -d/2, z+.40), (.20, .20, .05), '#E9DFC8', 3, .05, 16, 6)
        if j: [(box(mb, R, (x, -d-.006, z-.004), (.12, .010, .050), '#D9C08A', 0, bev=.003), box(mb, R, (x, -d-.012, z-.004), (.075, .004, .006), '#4A3A2E', 0, bev=.001)) for x in (-w*.36, -w*.12, w*.12, w*.36)]
    rod(mb, (-w/2, -d-.05, H-.22), (w/2, -d-.05, H-.22), .014, BRASS); return mb
def p_cuke_table(R, w=1.7, d=.74, h=.80):
    """Tavolo della cernita: mucchi di cetrioli, mastello del sale, aneto, coltello e vasi da riempire."""
    mb = p_table(R, w, d, h, '#D9CDB4'); box(mb, R, (0, 0, .22), (w-.24, d-.16, .040), '#A89A7E', 0, bev=.010); cuke_heap(mb, R, -.50, .04, h, 34, .27); bowl(mb, .02, .18, h, .13, '#E9E4D6', '#F4F1E8'); box(mb, R, (.10, -.14, h+.014), (.40, .26, .026), '#B08450', 0, bev=.008); [cuke(mb, R, .02+.05*i, -.14+.01*i, h+.028, 84, .15) for i in range(3)]; [turn(mb, [(0, 0, .8), (.020, 0, .9), (.021, .006, 1), (0, .007, 1.1)], '#C4D08A', (.20+.022*i, -.16+.02*(i % 3), h+.028), PLASTER, 10) for i in range(6)]
    rod(mb, (.04, -.25, h+.036), (.13, -.25, h+.036), .012, '#5E3A26', reg=W_PAINT[1]); box(mb, R, (.22, -.25, h+.036), (.19, .004, .034), '#B8BCB8', 0, bev=.001); [pickles(mb, R, x, y, h, c, .20, .062) for x, y, c in ((.48, .20, '#6E8A3E'), (.63, .14, '#8A9A3E'), (.50, .02, '#6E8A3E'))]; herb_pile(mb, R, .62, -.16, h, 14, '#94AC58'); jug(mb, R, .74, .24, h, '#7E9A84', .24)
    [reed_basket(mb, R, 'bowl', x, 0, .24, 1.6) for x in (-.50, .02, .50)]; [cuke_heap(mb, R, x, 0, .33, 10, .13) for x in (-.50, .02, .50)]; return mb
def p_kappa_raft(R, L=1.25, w=.62):
    """Zatterina di canne pronta da lasciare sull'acqua: cetrioli in fila, ciotola d'acqua, lumino e bandierine."""
    mb = MB(); H = .62
    for sx in (-1, 1): [seg(mb, R, (sx*L*.30, s_*.30, 0), (sx*L*.30, -s_*.10, H), (.050, .050), '#8E6A42', .010) for s_ in (-1, 1)]; rod(mb, (sx*L*.30, -.26, H-.02), (sx*L*.30, .26, H-.02), .024, '#8E6A42', reg=W_PAINT[1])
    for i in range(9): y = -w/2+w*(i+.5)/9; q = .06*math.cos((i-4)*.36); tube(mb, [(-L/2-q, y, H+.09), (-L*.3, y, H+.032), (0, y, H+.026), (L*.3, y, H+.032), (L/2+q, y, H+.09)], .034, .030, R.choice(('#C9A85E', '#B8944A', '#D6B86E')), 9, WICK, 3)
    [tube(mb, [(x, -w/2-.02, H+.045), (x, -w/4, H+.075), (x, w/4, H+.075), (x, w/2+.02, H+.045)], .012, col='#7E9A48', n=6, reg=PLASTER, k=4) for x in (-L*.40, -L*.12, L*.16, L*.40)]
    [cuke(mb, R, -.42+.062*i, .02+.02*(i % 2), H+.065, 86+R.uniform(-5, 5), .19, .025) for i in range(8)]; [cuke(mb, R, -.39+.062*i, .02, H+.108, 92+R.uniform(-5, 5), .18, .024) for i in range(6)]; bowl(mb, .24, .08, H+.062, .105, '#5E8AA0', '#A8CCD0'); jar(mb, .26, -.16, H+.06, '#E6DCC4', .10, .055); candle(mb, R, .44, -.02, H+.065, .10)
    [rod(mb, (sx*L*.47, 0, H+.07), (sx*L*.49, 0, H+.52), .009, '#A8804A', reg=W_PAINT[1]) for sx in (-1, 1)]; P = [(-L*.49+L*.98*t, 0, H+.51-.12*math.sin(math.pi*t)) for t in (i/12 for i in range(13))]; tube(mb, P, .004, col=ROPE, n=4, reg=PLASTER, k=1)
    for i in range(1, 12): p = P[i]; V = [(p[0]-.040, 0, p[2]), (p[0], -.004, p[2]-.095), (p[0]+.040, 0, p[2])]; c = ('#C9583E', '#EFE6D2', '#5E8AA0')[i % 3]; flat_poly(mb, [(q[0], q[2]) for q in V], c, -.004); flat_poly(mb, [(q[0], q[2]) for q in V[::-1]], c, .004)
    [soft(mb, (.10+.05*i, .20, H+.06), (.04, .04, .03), ('#E9C24A', '#E6DCEC', '#C96A8A')[i % 3], 2, .1, 8, 5) for i in range(6)]; return mb
def marsh_pickle_hall(R):
    rm = Room('marsh_pickle_hall'); X, Y, h = 3.2, 2.4, 3.0; marsh_deck(rm, R, X, Y, ('#B4A488', '#A89878', '#C0B094', '#9C8C70'), ('#7E9A84', '#6E8E7E'), .23, '#7E7058'); wins = (('WallLeft', 1.05, 1.25), ('WallFront', 1.25, 1.2)); G = '#5E8A72'
    def wall(m, w, g):
        n = round(w/.21); [box(m, R, (w*(i+.5)/n, -.020, h/2+.40), (w/n-.005, .036, h-.84), R.choice(('#E9E3D2', '#E2DAC6', '#EFEADC', '#DDD6C2')), 2, bev=.008) for i in range(n)]
        k = max(2, round(w/.24))
        for j in range(4): [box(m, R, (w*(i+.5)/k, -.040, .11+.205*j), (w/k-.010, .044, .196), ('#5E8A72', '#E9E3D2', '#6E9A80')[(i+j*2) % 3], 0, bev=.010) for i in range(k)]
        box(m, R, (w/2, -.062, .86), (w, .070, .060), '#4E7A62', 0, bev=.014)
    F = shell_in(rm, R, X, Y, h, wall, wins, -.81, G, '#8E7E62', G, n=(3, 3), w=.70, hh=.62, pcol='#8E7E62'); reed_ceiling(rm, R, X, Y, h, 6, '#8E7E62', ('#A89878', '#9A8A6C', '#B4A488'))
    on_wall(rm, F, 'WallBack', p_jar_wall(R), 1.62, out=.06); [rm.put(p_ferment_vat(R, *a), x, y, q) for a, x, y, q in (((.52, .95, '#A87E4E', 'stones'), .68, 1.72, 10), ((.46, .84, '#98704A', 'open', '#C9973E'), 1.80, 1.78, 40), ((.50, 1.04, '#B48C5A', 'lid'), 2.55, .92, 70), ((.36, .60, '#A87E4E', 'open'), 1.62, .82, 0))]
    rm.put(p_cuke_table(R), -1.98, -.25, 90); rm.put(p_stool(R, .19, .48, '#8E6A42', G), -1.18, -.02, 0, solid=.8); rm.put(p_kappa_raft(R), 1.45, -1.12, 14)
    on_wall(rm, F, 'WallRight', p_salt_trough(R), 3.05, out=.42); on_wall(rm, F, 'WallRight', p_shelf(R, 1.35, 2, .26, .40, '#E2DCCB', lambda mb, R, w, k: [pickles(mb, R, -w/2+w*(i+.5)/7, 0, 0, ('#6E8A3E', '#C98A2E', '#A83E5A')[(i+k) % 3], .24, .072) for i in range(7)]), 3.05, 1.30, .05, False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 1.35, 1.95, .06, False); on_wall(rm, F, 'WallRight', p_hanging_food(R, .8, ('garlic', 'herb', 'onion', 'herb')), 4.35, 2.05, .06, False)
    m = MB(); pole(m, R, (0, -.9, -.10), (0, .9, -.10), .07, '#7E6A50', .06); turn_y_at(m, (0, .1, -.32), .10, .07, '#8E5E3A'); ring_rod(m, (0, .1, -.32), .13, .012, IRONC, 20, 'y'); [tube(m, [(sx*.10, .1, -.32), (sx*.11, .1, -1.05), (sx*.02, .1, -1.32)], .012, col=ROPE, n=6, reg=PLASTER) for sx in (-1, 1)]; soft(m, (0, .1, -1.62), (.30, .28, .30), '#94988E', 2.6, .08, 18, 12); [ring_rod(m, (0, .1, -1.47), .155, .012, ROPE, 20, ax) for ax in ('x', 'y')]; rm.put(m, .68, 1.62, 0, h, 'Ceiling', False)
    rm.put(p_crate(R, .62, .36), 2.62, -1.88, 8); m = MB(); cuke_heap(m, R, 0, 0, 0, 30, .22); rm.put(m, 2.62, -1.88, 8, .30, 'Base', False); m = MB(); reed_basket(m, R, 'hand', 0, 0, 0, 2.2); cuke_heap(m, R, 0, 0, .14, 18, .14); rm.put(m, 1.98, -1.98, 30); rm.put(p_barrel(R, .25, .62), -2.82, 1.42); rm.put(p_bucket(R, .15, .26, '#A8B466'), -2.42, 1.12); m = MB(); reed_basket(m, R, 'lid', 0, 0, 0, 1.9); rm.put(m, -2.88, -1.95)
    on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.85, 1.86, .06, False); on_wall(rm, F, 'WallFront', p_pegs(R, .8, ((-.2, .34, .92, '#E9E3D2'), (.2, .34, .90, '#7E9A84'))), 2.25, 1.72, .05, False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 3.55, 1.90, .06, False)
    m = p_hanging_lantern(R, .72); m.hung = True; rm.put(m, -.55, -.25, 0, h-.05, 'Ceiling', False); rm.put(p_mat(R, 1.2, .8, '#B8A46A', '#5E8A72', 0), -.72, -1.35, 4, .003, solid=False)
    b = rm.g['Base']; [cuke(b, R, x, y, .004, a) for x, y, a in ((-1.35, .62, 20), (-1.12, -.92, 110), (1.05, .35, 70))]; [soft(b, (R.gauss(-1.45, .28), R.gauss(-.3, .5), .002), (.012, .012, .005), '#F4F1E8', 2, .1, 5, 4) for _ in range(70)]
    m = MB(); [candlestick(m, R, x, 0, 0, q) for x, q in ((-.10, .10), (.08, .15))]; rm.put(m, -2.82, 1.42, 0, .63, 'Base', False)
    rm.light('omni', (-.55, -.25, 1.95), '#FFB45E', 2.6, 6.2); rm.light('omni', (2.75, 1.05, 1.80), '#FFB45E', 1.4, 4.0); rm.light('omni', (.35, -1.95, 1.72), '#FFB45E', 1.2, 3.8); rm.light('omni', (-2.75, 1.15, 1.75), '#FFB45E', 1.3, 3.8); rm.light('omni', (1.90, -1.15, .95), '#FFB45E', .9, 2.6, True); rm.light('omni', (-2.70, 1.35, .98), '#FFB45E', .7, 2.4, True)
    rm.exits += [dict(to='outside', at=[-.81, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-.81, .05, Y-.62], cam='corner', sky=2.4); return rm
# ---------- casa della famiglia numerosa, sopra la salamoia
PLUM, MUST = '#7A4258', '#D9A640'
def p_step_beds(R, L=1.34, w=.76):
    """Tre lettini a scala incastrati uno sull'altro: cassetti e nicchie sotto, scalette, coperte diverse."""
    mb = MB(); c = '#A87848'; Z = (.26, .66, 1.06); PT = (plaid('#D9A640', '#7A4258', '#F0E2C0'), stripes('#EFE4CC', '#5E8E92', 7, .45, 1), plaid('#7A4258', '#C97A8A', '#EFE4CC'))
    for i, z in enumerate(Z):
        x = (i-1)*L; [box(mb, R, (x, -w/2+w*(j-1)/3, z), (L-.02, w/3-.006, .05), c, 0, bev=.010) for j in range(3)]; [box(mb, R, (x+s_*(L/2-.02), -w/2, z/2), (.05, w-.02, z), tuple_hex(c, .85), 1, bev=.012) for s_ in (-1, 1)]; box(mb, R, (x, -.02, z+.22), (L, .035, .42), tuple_hex(c, 1.1), 0, bev=.010); box(mb, R, (x+L/2-.03, -w/2, z+.24), (.05, w, .46), c, 1, bev=.018); box(mb, R, (x-L/2+.03, -w/2, z+.12), (.045, w, .22), c, 1, bev=.014)
        if i: [turn(mb, [(.016, 0, .8), (.022, .05, 1), (.014, .12, .9), (.020, .19, 1), (.014, .22, .9)], '#8A5A36', (x-L/2+.12+(L*.55)*k/4, -w+.03, z+.03), W_PAINT[1], 10) for k in range(5)]; rod(mb, (x-L/2+.06, -w+.03, z+.26), (x+L*.10, -w+.03, z+.26), .017, c, reg=W_PAINT[1])
        soft(mb, (x, -w/2, z+.025), (L-.10, w-.08, .13), '#EFE8DA', 6, .02, 26, 10); cushion(mb, (x+L/2-.24, -w/2, z+.20), .36, ('#E9D9B0', '#5E8E92', '#EFE4CC')[i], 76, 90, .11)
        W, D = w-.05, L*.66; hz = z+.166; pt = PT[i]; f = lambda u, v, x=x, hz=hz, i=i: Vector((x-L/2+.07+D*(1-v), -w/2+(u-.5)*W*1.10, hz+.020*math.sin(v*8+u*5+i*2)*math.sin(u*6+i)-.12*max(0, (.10-u)/.10)**1.4)); n = 12
        for a in range(n):
            for b in range(n): q = pt(a, b) if i != 1 else pt((a+.5)/n, (b+.5)/n); sheet_cell(mb, f, a/n, (a+1)/n, b/n, (b+1)/n, q)
    for k in (0, 1): box(mb, R, (-L*.27+k*L*.0-L*.73, -w-.006, .13), (.0+.42, .03, .16), '#B98A58', 0, bev=.010) if k == 0 else box(mb, R, (-L+.24, -w-.006, .13), (.42, .03, .16), '#B98A58', 0, bev=.010)
    [soft(mb, (x, -w-.03, .13), (.036, .036, .036), BRASS, 2, 0, 8, 6) for x in (-L, -L+.24)]
    [box(mb, R, (0, -w-.006, z), (L-.16, .03, .22), '#B98A58', 0, bev=.012) for z in (.17, .43)]; [soft(mb, (x, -w-.032, z), (.036, .036, .036), BRASS, 2, 0, 8, 6) for x in (-.30, .30) for z in (.17, .43)]
    with tint(mb, '#3E2A22'): quad(mb, [(L*.54, -w+.10, .08), (L*1.46, -w+.10, .08), (L*1.46, -w+.10, 1.0), (L*.54, -w+.10, 1.0)], PLASTER, .5)
    box(mb, R, (L, -w/2, .53), (L-.12, w-.06, .035), c, 0, bev=.008); box(mb, R, (L, -w/2, .07), (L-.12, w-.06, .035), c, 0, bev=.008); reed_basket(mb, R, 'hand', L-.34, -w+.24, .09, 1.35); reed_basket(mb, R, 'bowl', L+.10, -w+.24, .09, 1.35); toy_horse(mb, R, L+.44, -w+.20, .09, .9, 20, '#C98A56'); [book(mb, R, L-.36, -w+.22, .55+.052*k, q, rz=8*k) for k, q in enumerate((PLUM, '#5E8E92', MUST))]; toy_horse(mb, R, L+.05, -w+.20, .55, .8, -15, '#E6DCC4'); yarnball(mb, R, L+.40, -w+.18, .55, .07, '#C97A8A')
    return mb
def sheet_cell(mb, f, u0, u1, v0, v1, col, q=.0025):
    """Un riquadro di tessuto cucito sulla superficie f, a due facce."""
    tn = tint(mb, col); tn.__enter__(); g = lambda u, v: f(lerp(u0, u1, u), lerp(v0, v1, v)); both_sheet(mb, g, 1, 1, q); tn.__exit__(None, None, None)
def p_growth_post(R, H=4.0):
    """Palo di casa con le tacche dell'altezza dei bambini, nastri colorati e ganci bassi."""
    mb = MB(); pole(mb, R, (0, 0, 0), (0, 0, H), .10, '#9A7048', .05)
    for j, (a, c) in enumerate(((-1.9, '#D9A640'), (-1.2, '#C9583E'), (-.5, '#5E8E92'))):
        for k in range(5): z = .62+.13*k+.045*j+.01*(k*j % 3); q = [(math.cos(a+t)*.104, math.sin(a+t)*.104, z) for t in (-.22, 0, .22)]; tube(mb, q, .0065, col='#3E2A20', n=5, reg=PLASTER, k=2); soft(mb, (math.cos(a+.36)*.104, math.sin(a+.36)*.104, z), (.018, .018, .018), c, 2, 0, 7, 5)
    for z, c in ((1.42, '#C9583E'), (1.47, MUST), (1.52, '#5E8E92')): ring_rod(mb, (0, 0, z), .108, .015, c, 22, reg=PLASTER)
    for i, (a, c) in enumerate(((2.4, '#5E8E92'), (.9, PLUM))): x, y = math.cos(a), math.sin(a); rod(mb, (x*.09, y*.09, 1.16), (x*.20, y*.20, 1.20), .012, '#7E5636', reg=W_PAINT[1]); soft(mb, (x*.17, y*.17, .84), (.20, .20, .34), c, 2.2, .10, 16, 10); soft(mb, (x*.17, y*.17, 1.12), (.10, .10, .08), c, 2, .1, 10, 6)
    return mb
def p_swing(R, top=3.0, w=.46):
    """Altalena di corda legata alla trave, con cuscino legato al sedile."""
    mb = MB(); z = .46-top; [tube(mb, [(s_*w/2, 0, 0), (s_*w/2+.01, .02, z*.5), (s_*w/2, .05, z)], .015, col=ROPE, n=7, reg=PLASTER) for s_ in (-1, 1)]; [ring_rod(mb, (s_*w/2, 0, -.02), .09, .018, ROPE, 16, 'y') for s_ in (-1, 1)]; box(mb, R, (0, .05, z), (w+.12, .24, .035), '#B07E4A', 0, bev=.010); soft(mb, (0, .05, z+.016), (w-.10, .22, .06), '#C97A8A', 3, .03, 16, 8); [soft(mb, (s_*w/2, .05, z-.045), (.05, .05, .05), ROPE, 2, .1, 8, 6) for s_ in (-1, 1)]; return mb
def child_art(m, R, x, z, k):
    """Disegno di bambino a carboncino e terra colorata, sul muro."""
    y = -.058
    if k == 0: [tube(m, [(x+.13*math.cos(a), y, z+.13*math.sin(a)), (x+.20*math.cos(a), y, z+.20*math.sin(a))], .006, col='#D98A2E', n=5, reg=PLASTER) for a in (6.283*i/9 for i in range(9))]; flat_poly(m, [(x+.10*math.cos(a), z+.10*math.sin(a)) for a in (6.283*i/14 for i in range(14))], '#D98A2E', y)
    if k == 1:
        for i, (c, s_) in enumerate((('#7A4258', 1.), ('#5E8E92', .8), ('#C9583E', .6), ('#6E8A3E', .5))): xx = x+.17*i; flat_poly(m, [(xx-.05*s_, z), (xx+.05*s_, z), (xx, z+.20*s_)], c, y); flat_poly(m, [(xx+.035*s_*math.cos(a), z+.225*s_+.035*s_*math.sin(a)) for a in (6.283*i_/10 for i_ in range(10))], '#4A342C', y); [tube(m, [(xx+q*.02, y, z), (xx+q*.022, y, z-.06*s_)], .005, col='#4A342C', n=4, reg=PLASTER) for q in (-1, 1)]; tube(m, [(xx-.07*s_, y, z+.10*s_), (xx, y, z+.14*s_), (xx+.07*s_, y, z+.10*s_)], .005, col='#4A342C', n=4, reg=PLASTER)
    if k == 2: flat_poly(m, [(x-.14, z), (x+.14, z), (x+.14, z+.14), (x-.14, z+.14)], '#8A9A5E', y); flat_poly(m, [(x-.19, z+.14), (x+.19, z+.14), (x, z+.28)], '#C9A24A', y-.001); [tube(m, [(x+q, y, z), (x+q, y, z-.12)], .006, col='#4A342C', n=4, reg=PLASTER) for q in (-.11, 0, .11)]; [tube(m, [(x-.26+.13*i, y, z-.13), (x-.20+.13*i, y, z-.105), (x-.13+.13*i, y, z-.13)], .006, col='#5E8E92', n=4, reg=PLASTER) for i in range(5)]
def marsh_pickle_home(R):
    rm = Room('marsh_pickle_home'); x0, xc, Y, h, zr = -3.6, 1.2, 2.4, 2.4, 4.4; b = rm.g['Base']; W_ = '#E6BE62'; X = 3.6; arc_ = [(xc+Y*math.cos(math.radians(a)), Y*math.sin(math.radians(a))) for a in range(-90, 91, 9)]; B = [(x0, -Y)]+arc_+[(x0, Y)]; WC = (PLUM, '#84495F', '#6E3A50')
    fl_planks(b, R, B, .235, ('#B8946A', '#C4A076', '#A88458', '#CCAA80')); rim(rm, R, B, '#6E4A44'); poly_box(rm, B, h); [pole(b, R, (x, y, -.62), (x, y, -.02), .11, '#75644F') for x, y in B[::3]]; F = wall_frames(x0, xc, -Y, Y)
    for g, bare in (('WallBack', ((4.3, 1.9, .5, .4),)), ('WallLeft', ((4.3, 1.95, .5, .4),)), ('WallFront', ((4.35, 1.8, .5, .4),))):
        x, y, rz, w = F[g]; m = rm.g[g]
        with put(m, x, y, 0, rz):
            mud(m, R, w, h, W_, bare, .5)
            if g == 'WallFront': door_in(m, R, xc-.19, 1.0, 1.80, '#5E8E92', False, PLUM); window_in(m, R, 3.35, 1.0, .74, .74, PLUM, muntins=(1, 1)); child_art(m, R, 2.45, 1.10, 2)
            else: doghe(m, R, w, WC)
            if g == 'WallLeft': child_art(m, R, 1.0, 1.52, 0); child_art(m, R, 1.35, 1.40, 1)
            [pole(m, R, (q, -.05, -.02), (q, -.05, h), .080, '#8A6248', .06) for q in ((.06, w-.06) if g != 'WallBack' else (.06, w-.02))]
    curved_wall(rm, Y, Y, h, W_, ((-90, 90),), xc, 0., front=(270, 306))
    for i in range(12):
        a = -90+15*(i+.5); g = rm.g[side(a) if a > -54 else 'WallFront']; w = 2*Y*math.tan(math.radians(7.5))
        with put(g, xc), on_in(g, Y+.005, a), put(g, -w/2): doghe(g, R, w, WC)
    for a in (58, 27, -4, -35):
        g = rm.g[side(a)]
        with put(g, xc), on_in(g, Y-.01, a): window_in(g, R, 0, .95, .62, .45, PLUM, muntins=(1, 1)); arch_light(g, R, 0, 1.44, .31, PLUM)
    for a in (73, 42.5, 11.5, -19.5, -52): g = rm.g[side(a)]; q = math.radians(a); pole(g, R, (xc+(Y-.05)*math.cos(q), (Y-.05)*math.sin(q), -.02), (xc+(Y-.05)*math.cos(q), (Y-.05)*math.sin(q), h), .070, '#8A6248', .06)
    apse_roof(rm, R, x0, xc, Y, h, zr, '#8A6248', '#CDBA8A')
    on_wall(rm, F, 'WallLeft', p_step_beds(R), 2.18, out=.09); on_wall(rm, F, 'WallBack', p_box_bed(R, 1.95, .98, 1.86), 2.0, out=.05); rm.put(p_tile_like_stove(R, '#A8506A', 3.0), .02, 1.86, -8)
    rm.put(p_dresser(R), xc+.72, Y-.30, -17); m = p_long_table(R); rm.put(m, 1.62, -.22, 90); rm.put(p_growth_post(R, 3.6), -1.35, .22); m = p_swing(R, 2.9); rm.put(m, -.55, .36, 90, 2.9, 'Ceiling', False); rm.box((-.72, .10, 0), (-.38, .62, .5)); pole(rm.g['Ceiling'], R, (-1.35, .36, 2.94), (1.2, .36, 2.94), .075, '#8A6248', .06)
    rm.put(p_cradle(R, '#5E8E92', '#B07E4A'), -1.55, -1.12, 72); rm.put(p_stool(R, .18, .40, '#8A5A36', MUST), -1.05, -1.55, 0, solid=.8)
    on_wall(rm, F, 'WallFront', p_pegs(R, 1.0, ((-.34, .22, .52, '#C9583E'), (-.02, .24, .58, '#5E8E92'), (.30, .30, .86, PLUM))), 4.25, 1.55, .05, False); m = MB(); [boots(m, R, x, 0, 0, c, a) for x, c, a in ((-.32, '#5E4432', 0), (0, '#8A4A3A', 10), (.30, '#4E5E5E', -6))]; on_wall(rm, F, 'WallFront', m, 4.25, 0, .26, False)
    m = MB(); reed_basket(m, R, 'bowl', 0, 0, 0, 2.2); toy_horse(m, R, .02, .05, .10, .9, 40, '#B98A56'); [yarnball(m, R, x, y, .12, .06, c) for x, y, c in ((-.12, -.05, '#5E8E92'), (.13, -.08, MUST))]; rm.put(m, -.28, -.62, 0)
    rm.put(p_rug_oval(R, 1.15, .75, (PLUM, '#E9D3A0')), -.95, -.45, 0, .003, solid=False); b_ = rm.g['Base']; toy_horse(b_, R, -.98, -.18, .012, .8, 130, '#E6DCC4'); [box(b_, R, (x, y, .045), (.07, .07, .07), c, 2, Matrix.Rotation(a, 4, 'Z'), .008) for x, y, c, a in ((-.62, -.78, '#C9583E', .3), (-.74, -.70, MUST, .9), (-.67, -.74+.0, '#5E8E92', 1.4))]
    m = p_ring_chandelier(R, .46, 1.05, 7); m.hung = True; rm.put(m, 1.62, -.22, 0, zr-.22, 'Ceiling', False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.18, 1.74, .06, False); on_wall(rm, F, 'WallBack', p_hanging_food(R, .7, ('onion', 'herb', 'garlic')), 4.55, 1.95, .06, False); m = p_ball_lantern(R, .15, .95); rm.put(m, -2.25, -.35, 0, 3.2, 'Ceiling', False)
    for a, q in ((42.5, .52), (-19.5, .50)): t = math.radians(a); rm.put(p_hanging_plant(R, q, .85), xc+2.02*math.cos(t), 2.02*math.sin(t), 0, h+.02, 'Ceiling', False)
    rm.put(p_curved_bench(R, 2.28, -40, 22, '#8A5A48', (MUST, '#EADFC4', '#5E8E92', '#C97A8A')), xc, 0)
    rm.light('omni', (.10, 1.35, .62), '#FF8A3A', 1.7, 4.4, True); rm.light('omni', (1.62, -.22, 2.45), '#FFB45E', 2.0, 5.8); rm.light('omni', (-2.25, -.35, 1.92), '#FFB45E', 1.4, 4.4); rm.light('omni', (-.45, 2.05, 1.45), '#FFB45E', .7, 2.8); rm.light('omni', (1.62, -.1, 1.15), '#FFB45E', .8, 2.6, True)
    rm.exits += [dict(to='outside', at=[.19, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.19, .05, Y-.62], cam='corner', sky=2.4); return rm
# ---------- casa dei fischietti
def reed_pipe(mb, p, L, r=.013, col='#D9BC74', d=(0, 0, 1), cut=True):
    """Canna tagliata: nodi, bocca scura, tacca del fischio e legatura."""
    p, d = Vector(p), Vector(d).normalized(); q = p+d*L; rod(mb, tuple(p), tuple(q), r, col, n=10, reg=WICK); rod(mb, tuple(q-d*.001), tuple(q+d*.0012), r*.72, '#2E2218', n=8, reg=PLASTER)
    [rod(mb, tuple(p+d*(L*t-.004)), tuple(p+d*(L*t+.004)), r*1.16, tuple_hex(col, .82), n=10, reg=PLASTER) for t in (.32, .70)]
def pan_flute(mb, R, x, y, z, k=8, s=1., col='#D9BC74', band='#5E8A56'):
    for i in range(k): reed_pipe(mb, (x+(i-(k-1)/2)*.028*s, y, z-(.26-.018*i)*s), (.26-.018*i)*s, .013*s, col if i % 2 else tuple_hex(col, .9))
    [tube(mb, [(x-(k*.014+.006)*s, y-.016*s*e, z-.055*s-.012*j), (x+(k*.014+.006)*s, y-.016*s*e, z-.055*s-.012*j)], .0055*s, col=band, n=5, reg=PLASTER) for e in (-1, 1) for j in (0, 1)]
def whistle(mb, R, p, d, L=.17, col='#C9A25A', paint='#B8503A'):
    p, d = Vector(p), Vector(d).normalized(); reed_pipe(mb, p, L, .012, col, d); rod(mb, tuple(p+d*L*.12), tuple(p+d*L*.20), .0135, paint, n=10, reg=PLASTER); up = Vector((0, 0, 1)) if abs(d.z) < .8 else Vector((0, -1, 0)); [soft(mb, tuple(p+d*L*t+up*.0115), (.008, .008, .004), '#2E2218', 2, 0, 6, 4) for t in (.40, .50, .60, .82)]
def p_reed_organ(R, w=1.30, H=1.95):
    """Organo di canne: diciassette canne in fila su un cassone, tastiera di legno chiaro e mantice a pedale."""
    mb = MB(); c = '#8E6A40'; d = .50; box(mb, R, (0, -d/2, .06), (w, d, .12), c, 0, bev=.02); box(mb, R, (0, -.20, .46), (w-.06, .34, .70), '#A87E4E', 2, bev=.014); [box(mb, R, (s_*(w/2-.03), -d/2, .48), (.06, d, .84), c, 2, bev=.016) for s_ in (-1, 1)]; box(mb, R, (0, -d/2, .90), (w+.06, d+.04, .05), c, 0, bev=.016)
    for i in range(3): x = (i-1)*.38; box(mb, R, (x, -.378, .48), (.32, .02, .50), '#6E8E56', 2, bev=.010); [flat_poly(mb, [(x+.05*math.sin(math.pi*t)*q+.02*(k-1), .30+.10*k+.14*t) for t, q in [(j/6, 1) for j in range(7)]+[(1-j/6, -1) for j in range(1, 6)]], '#D9C48A', -.390) for k in range(3)]
    N = 17; hh = lambda i: .42+(H-1.40)*(1-abs(i-8)/8)**.8+.10
    for i in range(N): x = -w/2+.08+(w-.16)*i/(N-1); L = hh(i); y = -.13-.05*(i % 2); reed_pipe(mb, (x, y, .92), L, .030, ('#D9BC74', '#C9A85E', '#E2C98A')[i % 3]); box(mb, None or R, (x, y-.030, .92+.12), (.026, .010, .040), '#2E2218', 0, bev=.002)
    P = [(-w/2+.04+(w-.08)*i/(N-1), -.215, .92+hh(i)*.62) for i in range(N)]; tube(mb, P, .016, col=c, n=7, reg=W_PAINT[1], k=1); tube(mb, [(x, y-.006, z+.02) for x, y, z in P], .006, col='#B8503A', n=5, reg=PLASTER, k=1)
    [box(mb, R, (-w/2+.16+(w-.32)*(i+.5)/14, -.44, .945), ((w-.32)/14-.005, .16, .030), '#EFE6CE' if i % 7 not in (2, 5) else '#6E4A30', 1, bev=.005) for i in range(14)]
    for k in range(7): box(mb, R, (0, -.52-.0*k, .10+.024*k), (.50-.0*k, .26-(.03 if k % 2 else 0), .020), '#6E4430' if k % 2 else '#8A5A3E', 0, bev=.004)
    box(mb, R, (0, -.54, .28), (.54, .30, .022), '#A87E4E', 0, bev=.008); return mb
def p_whistle_bench(R, w=1.75, d=.56, h=.76):
    """Banco del fischiettaio: morsa di legno, canne tagliate a misura, coltellini, fischietti in fila ad asciugare."""
    mb = p_table(R, w, d, h, '#A8804E'); box(mb, R, (0, .02, .22), (w-.24, d-.14, .035), '#8E6A40', 0, bev=.010); box(mb, R, (0, d/2-.03, h+.05), (w-.04, .03, .10), '#8E6A40', 0, bev=.008)
    [whistle(mb, R, (-.70+.075*i, .16, h+.016), (0, -1, .02), .13+.012*(i % 4), ('#C9A25A', '#D9BC74')[i % 2], ('#B8503A', '#5E8A56', '#4E7E98', '#D9A640')[i % 4]) for i in range(9)]
    box(mb, R, (.30, .02, h+.05), (.10, .22, .10), '#7E5636', 1, bev=.014); box(mb, R, (.44, .02, h+.05), (.06, .22, .10), '#8E6A40', 1, bev=.014); rod(mb, (.47, .02, h+.05), (.60, .02, h+.05), .014, '#6E4A30', reg=W_PAINT[1]); rod(mb, (.60, -.06, h+.05), (.60, .10, h+.05), .010, '#6E4A30', reg=W_PAINT[1]); reed_pipe(mb, (.38, .10, h+.03), .24, .018, '#D9BC74', (0, -.5, .7))
    [(rod(mb, (.05+.07*i, -.20, h+.012), (.06+.07*i, -.10, h+.012), .010, ('#8A4A30', '#5E3A26', '#A8623A')[i], reg=W_PAINT[1]), box(mb, R, (.064+.07*i, -.055, h+.010), (.016, .085, .003), '#C4C8C2', 1, bev=.001)) for i in range(3)]; box(mb, R, (-.50, -.10, h+.012), (.40, .16, .020), '#5E8A56', 0, bev=.005); [rod(mb, (-.66+.045*i, -.16, h+.03), (-.66+.045*i, -.04, h+.03), .013, R.choice(('#D9BC74', '#C9A85E')), n=9, reg=WICK) for i in range(8)]
    wood_curls(mb, R, .15, -.05, .5, h, 22, ('#E2C98A', '#D9BC74', '#F0DDA8')); [rod(mb, (-.70+.0*i, -.10+.05*(i % 5), .255+.034*(i//5)), (.10, -.10+.05*(i % 5), .255+.034*(i//5)), .018, R.choice(('#C9A85E', '#B8944A', '#D9BC74')), n=9, reg=WICK) for i in range(14)]; reed_basket(mb, R, 'hand', .48, .02, .24, 1.4); return mb
def p_whistle_wall(R, w=1.5):
    """Asse a festoni con flauti di Pan, flauti lunghi e corni di canna, in ordine di voce."""
    mb = MB()
    for j, z in enumerate((0, -.52)): box(mb, R, (0, -.028, z), (w, .040, .085), '#8E6A40', 0, bev=.012); tube(mb, [(-w/2+w*i/24, -.052, z+.012*math.sin(i*1.57)) for i in range(25)], .005, col='#D9C48A', n=5, reg=PLASTER, k=1)
    for x, k, s_, c in ((-.56, 9, 1.05, '#5E8A56'), (-.22, 7, .95, '#B8503A'), (.10, 8, .85, '#4E7E98'), (.38, 6, .8, '#D9A640'), (.62, 5, .7, '#5E8A56')): rod(mb, (x, -.05, 0), (x, -.09, .01), .008, '#6E4A30', reg=W_PAINT[1]); tube(mb, [(x-.05, -.075, -.10), (x, -.085, .005), (x+.05, -.075, -.10)], .004, col=ROPE, n=4, reg=PLASTER); pan_flute(mb, R, x, -.075, -.055, k, s_, '#D9BC74', c)
    for i in range(9): x = -w/2+.12+(w-.24)*i/8; L = .46-.030*i; rod(mb, (x, -.05, -.52), (x, -.08, -.51), .007, '#6E4A30', reg=W_PAINT[1]); whistle(mb, R, (x, -.080, -.55), (0, 0, -1), L, ('#C9A25A', '#D9BC74', '#B8904A')[i % 3], ('#B8503A', '#5E8A56', '#4E7E98')[i % 3])
    return mb
def p_whistle_mobile(R, drop=.45, r=.34):
    """Giostrina di fischietti che suona quando si apre la porta."""
    mb = MB(); tube(mb, [(0, 0, 0), (0, 0, -drop)], .007, col=ROPE, n=5, reg=PLASTER, k=1); ring_rod(mb, (0, 0, -drop-.12), r, .014, '#A8804E', 30, reg=W_PAINT[1]); [tube(mb, [(0, 0, -drop), (r*math.cos(a), r*math.sin(a), -drop-.12)], .004, col=ROPE, n=4, reg=PLASTER, k=1) for a in (0, 2.09, 4.19)]
    for i in range(12): a = 6.283*i/12; x, y = r*math.cos(a), r*math.sin(a); L = .10+.16*((i*5) % 7)/7; tube(mb, [(x, y, -drop-.12), (x, y, -drop-.12-L)], .003, col=ROPE, n=4, reg=PLASTER, k=1); whistle(mb, R, (x, y, -drop-.12-L), (0, 0, -1), .13+.01*(i % 4), '#D9BC74', ('#B8503A', '#5E8A56', '#4E7E98', '#D9A640')[i % 4]); soft(mb, (x, y, -drop-.12-L), (.022, .022, .022), ('#E9D3A0', '#B8503A')[i % 2], 2, 0, 8, 6)
    wood_bird(mb, R, (0, 0, -drop-.30), .75, 40, '#C98A56', .3); tube(mb, [(0, 0, -drop-.0), (0, 0, -drop-.27)], .004, col=ROPE, n=4, reg=PLASTER, k=1); return mb
def reed_mural(m, R, w, z=.0, k=14, h=1.5, cols=('#7E9A5A', '#94AC68', '#5E7E4A')):
    """Canneto dipinto a pennello sul muro: steli curvi, foglie e tife."""
    for i in range(k):
        x = w*(i+.5)/k+R.uniform(-.05, .05); L = h*R.uniform(.62, 1); b = R.uniform(-.09, .09); c = R.choice(cols); y = -.059; tube(m, [(x, y, z), (x+b*.3, y, z+L*.5), (x+b, y, z+L)], .008, .004, c, 5, PLASTER, 4)
        for s_ in (-1, 1): t = R.uniform(.25, .6); p = (x+b*t*.7, z+L*t); q = (p[0]+s_*R.uniform(.09, .17), p[1]+R.uniform(.16, .30)); V = [p, ((p[0]+q[0])/2+.016, (p[1]+q[1])/2-.012), q, ((p[0]+q[0])/2-.016, (p[1]+q[1])/2+.012)]; flat_poly(m, V if s_ > 0 else [V[0], V[1], V[2], V[3]], c, y-.001)
        if i % 3 == 0: soft(m, (x+b, y, z+L-.02), (.034, .010, .15), '#8A5A34', 2.6, 0, 10, 8)
def marsh_whistle_cabin(R):
    rm = Room('marsh_whistle_cabin'); X, Y, h, zr = 2.2, 2.1, 2.1, 4.0; marsh_deck(rm, R, X, Y, ('#C4AC7E', '#B89E70', '#CEB88C', '#AC9262'), ('#7E9A5A',), .20, '#7E6A48'); wins = (('WallRight', 2.45, 1.02), ('WallLeft', 1.15, 1.0), ('WallFront', .90, 1.0)); G = '#5E8A56'
    def wall(m, w, g): mud(m, R, w, h, '#EFE6CC', [q[1:] for q in (('WallBack', .55, 1.85, .5, .4), ('WallLeft', 3.75, 1.85, .5, .4)) if q[0] == g], .3); reed_mural(m, R, w, .10, round(w/.24), 1.15 if g != 'WallBack' else 1.5); box(m, R, (w/2, -.066, .07), (w, .046, .14), G, 0, bev=.012)
    F = shell_in(rm, R, X, Y, h, wall, wins, .24, G, G, '#B8503A', n=(2, 2), w=.72, hh=.80, pcol='#9A7C50'); thatch_in(rm, R, X, Y, h, zr, 'y', '#9A7C50', '#EFE6CC', n=7, straw='#CDBC8E')
    on_wall(rm, F, 'WallBack', p_reed_organ(R), 2.05, out=.06); on_wall(rm, F, 'WallLeft', p_whistle_wall(R), 2.75, 1.86, .05, False); on_wall(rm, F, 'WallLeft', p_whistle_bench(R), 2.15, out=.44); rm.put(p_cast_stove(R, 2.8, .60, .50, .68), 1.62, 1.62, -30); on_wall(rm, F, 'WallRight', p_daybed(R, 1.62), 2.62, out=.08)
    rm.put(p_mat(R, 1.5, 1.25, '#C9A862', G, 0), .18, -.12, 0, .003, solid=False); [rm.put(p_stool(R, .15, q, '#B08A54', c), x, y, 20, solid=.8) for x, y, q, c in ((.72, .42, .28, '#B8503A'), (.02, .62, .32, '#D9A640'), (-.52, -.10, .28, '#4E7E98'))]
    m = MB(); stump(m, R, .19, .34, '#8E6A42'); [whistle(m, R, (-.08+.05*i, .07, .355), (0, -1, 0), .13, '#D9BC74', c) for i, c in enumerate(('#B8503A', '#5E8A56', '#4E7E98'))]; rm.put(m, .22, -.02, 15, solid=.8)
    rm.put(p_reed_sheaf(R, 1.55, .16, 36, ('#C9A85E', '#D9BC74', '#B8944A'), .2), -1.82, 1.74); rm.put(p_reed_sheaf(R, 1.2, .12, 26), -1.42, 1.80); on_wall(rm, F, 'WallFront', p_trunk(R, .75, .44, .44, G, BRASS, BRASS), .70, out=.34); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.95, 1.70, .05, False); on_wall(rm, F, 'WallFront', p_pegs(R, .7, ((-.16, .32, .90, '#5E8A56'), (.18, .24, .56, '#B8503A'))), 3.55, 1.60, .05, False)
    m = MB(); reed_basket(m, R, 'hand', 0, 0, 0, 1.6); [whistle(m, R, (.05*math.cos(a), .05*math.sin(a), .10), (.3*math.cos(a), .3*math.sin(a), 1), .16, '#D9BC74', ('#B8503A', '#4E7E98')[i % 2]) for i, a in enumerate((0, 1.2, 2.5, 3.8, 5))]; rm.put(m, -1.75, -1.72, 0); on_wall(rm, F, 'WallRight', p_shelf(R, .8, 1, .20, .30, '#B08A54', fill_pots(('#5E8A56', '#E6DCC4', '#C98A56'))), 1.35, 1.62, .05, False)
    m = p_whistle_mobile(R); m.hung = True; rm.put(m, .18, -.05, 0, h+.42, 'Ceiling', False); m = p_ball_lantern(R, .16, .40); rm.put(m, -.75, .60, 0, h+.30, 'Ceiling', False); wood_curls(rm.g['Base'], R, -1.15, .2, .7, .02, 30, ('#E2C98A', '#D9BC74', '#F0DDA8'))
    rm.light('omni', (1.38, 1.22, .58), '#FF8A3A', 1.6, 3.6, True); rm.light('omni', (-.75, .60, 1.70), '#FFB45E', 2.0, 5.0); rm.light('omni', (-.75, -1.72, 1.55), '#FFB45E', .9, 3.2); rm.light('omni', (1.6, -.6, 1.75), '#FFB45E', .7, 3.0)
    rm.exits += [dict(to='outside', at=[.24, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.24, .05, Y-.62], cam='corner', sky=2.5); return rm
# ---------- casa delle candele
DIP_COLS = ('#EBCB84', '#E2B864', '#F0DDB0', '#C9583E', '#5E7EA8', '#8AA870')
def dipped(mb, p, L=.24, r=.013, col='#EBCB84', wick=True):
    """Candela immersa: piu' grossa in basso, con la goccia e lo stoppino che la regge."""
    p = Vector(p); turn(mb, [(0, -L, .8), (r*.5, -L-.008, .9), (r*1.12, -L+.012, 1), (r, -L*.5, 1), (r*.72, -.02, 1.05), (r*.3, 0, 1)], col, tuple(p), PLASTER, 10); rod(mb, tuple(p), tuple(p+Vector((0, 0, .035))), .0025, '#EFE6D2', n=4, reg=PLASTER) if wick else None
def p_dip_wheel(R, H=1.95, r=.62):
    """Giostra d'immersione: palo tornito, sei bracci con cerchietti di candele a coppie, tino di cera tiepida sotto."""
    mb = MB(); c = '#8A5E3A'; [seg(mb, R, (0, 0, .07), (.52*math.cos(a), .52*math.sin(a), .05), (.09, .09), c, .016) for a in (.3, 1.87, 3.44, 5.01)]; [seg(mb, R, (.34*math.cos(a), .34*math.sin(a), .10), (.05*math.cos(a), .05*math.sin(a), .52), (.05, .05), '#7A5030', .010) for a in (.3, 1.87, 3.44, 5.01)]
    turn(mb, [(.065, .06, .8), (.055, .5, .95), (.075, .56, 1), (.050, .62, 1), (.045, H-.30, 1), (.070, H-.24, 1.05), (.070, H-.16, 1), (.030, H-.10, 1), (.045, H-.03, 1.1), (0, H, 1)], c, reg=W_PAINT[1], n=18)
    for i in range(6):
        a = 6.283*i/6; u = Vector((math.cos(a), math.sin(a), 0)); e = u*r+Vector((0, 0, H-.20)); seg(mb, R, tuple(u*.05+Vector((0, 0, H-.20))), tuple(e), (.045, .035), '#A8764A', .008); tube(mb, [tuple(u*.05+Vector((0, 0, H-.05))), tuple(u*r*.8+Vector((0, 0, H-.18)))], .006, col=ROPE, n=5, reg=PLASTER)
        z = H-.42-.05*(i % 3); [tube(mb, [tuple(e), (e.x+.12*math.cos(t), e.y+.12*math.sin(t), z)], .0035, col=ROPE, n=4, reg=PLASTER, k=1) for t in (0, 2.09, 4.19)]; ring_rod(mb, (e.x, e.y, z), .125, .010, '#A8764A', 22, reg=W_PAINT[1])
        [dipped(mb, (e.x+.125*math.cos(t), e.y+.125*math.sin(t), z-.045), .20+.05*(i % 3), .012+.003*(i % 3), DIP_COLS[i]) for t in (6.283*k/9 for k in range(9))]
    with put(mb, r, 0, 0): merge(mb, p_barrel(R, .22, .56, '#E6C478')); [soft(mb, (.215*math.cos(t), .215*math.sin(t), .50), (.045, .045, .10), '#EBD08E', 2.2, .08, 8, 8) for t in (.4, 1.3, 2.9, 4.4, 5.5)]
    return mb
def p_candle_rack(R, w=1.7, n=2):
    """Pertiche a muro con le candele finite appese a coppie, in ordine di colore e misura."""
    mb = MB(); [box(mb, R, (s_*(w/2+.02), -.10, -.18), (.05, .20, .55), '#6E4A30', 2, bev=.012) for s_ in (-1, 1)]
    for j in range(n):
        z = -.42*j; rod(mb, (-w/2, -.15+.06*j, z), (w/2, -.15+.06*j, z), .013, '#A8764A', reg=W_PAINT[1])
        for i in range(17): x = -w/2+.07+(w-.14)*i/16; L = (.30, .24)[j]-.035*(i % 3); col = DIP_COLS[(i//3+j*2) % 6]; [dipped(mb, (x, -.15+.06*j+s_*.022, z-.035), L, .011, col, False) for s_ in (-1, 1)]; tube(mb, [(x, -.15+.06*j-.022, z-.035), (x, -.15+.06*j, z+.016), (x, -.15+.06*j+.022, z-.035)], .0025, col='#EFE6D2', n=4, reg=PLASTER)
    return mb
def p_mould_table(R, w=1.5, d=.62, h=.76):
    """Banco degli stampi: forme di latta, pani di cera d'api, favi, stoppini in matassa, pigmenti."""
    mb = p_table(R, w, d, h, '#7E5638'); box(mb, R, (0, 0, .22), (w-.22, d-.14, .035), '#6E4A30', 0, bev=.010)
    for x in (-.52, -.28): box(mb, R, (x, .06, h+.02), (.20, .24, .03), '#A8AAA6', 0, bev=.006); [rod(mb, (x-.06+.06*(i % 3), .00+.12*(i//3), h+.03), (x-.06+.06*(i % 3), .00+.12*(i//3), h+.24), .020, '#B8BAB4', .023, 12, PLASTER) for i in range(6)]; [rod(mb, (x-.06+.06*(i % 3), .00+.12*(i//3), h+.24), (x-.06+.06*(i % 3), .00+.12*(i//3), h+.275), .003, '#EFE6D2', n=4, reg=PLASTER) for i in range(6)]
    [box(mb, R, (.02+.03*i, .12-.02*i, h+.032+.062*i), (.22, .15, .058), ('#E2B250', '#EBC468', '#D9A440')[i], 0, Matrix.Rotation(.2*i, 4, 'Z'), .016) for i in range(3)]
    for q in range(2):
        for i in range(9): a, b = i % 3, i//3; x, y = .30+.040*a+.02*(b % 2)+.16*q, -.14+.035*b; ring_rod(mb, (x, y, h+.022+.014*0), .020, .0065, '#D99A32', 6, reg=PLASTER)
        box(mb, R, (.35+.16*q, -.105, h+.008), (.14, .125, .014), '#E2B04A', 0, bev=.004)
    [bowl(mb, x, y, h, .062, '#C98A56', c) for x, y, c in ((.36, .16, '#C9583E'), (.52, .18, '#5E7EA8'), (.64, .06, '#8AA870'))]; spool(mb, R, -.02, -.18, h, '#EFE6D2', 1.1); spool(mb, R, -.17, -.20, h, '#E6D6B0', 1.); [dipped(mb, (-.60+.05*i, -.20, h+.225), .21, .015, DIP_COLS[i]) for i in range(3)]
    [reed_basket(mb, R, 'hive', x, 0, .24, 1.35) for x in (-.45, .02)]; [box(mb, R, (.45, 0, .27+.065*i), (.30, .24, .060), ('#E2B250', '#D9A440')[i % 2], 0, bev=.014) for i in range(3)]; return mb
def p_star_bed(R, L=1.9, w=.88):
    """Letto a nicchia con testiera a mezzaluna e coperta blu notte a stelle."""
    mb = MB(); c = '#8A5E3A'; [box(mb, R, (0, y, .24), (L, .05, .26), c, 0, bev=.014) for y in (-.03, -w+.03)]; n = 14; P = [(-w/2+w*i/n) for i in range(n+1)]
    for sx, H in ((1, .72), (-1, .30)): [box(mb, R, (sx*(L/2-.02), -w*(i+.5)/7, (.12+H*math.sin(math.pi*(i+.5)/7)**.6+.10)/2), (.045, w/7-.005, .22+H*math.sin(math.pi*(i+.5)/7)**.6), tuple_hex(c, R.uniform(.92, 1.1)), 2, bev=.010) for i in range(7)]
    star(mb, (L/2-.046, -w/2, .66), .10, '#E9C25A', (-1, 0, 0)); soft(mb, (0, -w/2, .30), (L-.08, w-.08, .17), '#EDE6D6', 7, .02, 28, 10); cushion(mb, (L/2-.26, -w/2, .52), .40, '#EFE6D2', 74, 90, .13); f = lambda u, v: Vector((-L/2+.06+(L*.66)*v, -w/2+(u-.5)*(w+.02), .475+.018*math.sin(v*9+u*3)*math.sin(u*7+1)-.17*max(0, (.12-u)/.12)**1.5-.05*max(0, (u-.94)/.06)))
    for i in range(14):
        for j in range(12): sheet_cell(mb, f, i/14, (i+1)/14, j/12, (j+1)/12, '#D9C08A' if j == 11 else ('#2E4468', '#34507A', '#2A3E60')[(i*3+j) % 3])
    for i, (u, v) in enumerate(((.25, .2), (.5, .42), (.75, .15), (.3, .65), (.72, .70), (.52, .86), (.9, .45), (.18, .42))): p = f(u, v); star(mb, (p.x, p.y, p.z+.006), .055 if i % 2 else .038, '#EBCB74')
    return mb
def marsh_candle_cabin(R):
    rm = Room('marsh_candle_cabin'); X, Y, h, zr = 2.2, 2.1, 2.1, 4.0; marsh_deck(rm, R, X, Y, ('#9A6E48', '#8E6440', '#A87A52', '#825A3A'), ('#4E6488',), .24, '#5E4432'); wins = (('WallRight', 2.55, 1.02), ('WallLeft', 1.15, 1.0), ('WallFront', .90, 1.0)); N_ = '#34507A'
    def wall(m, w, g):
        mud(m, R, w, h, N_, [q[1:] for q in (('WallRight', .55, 1.76, .5, .4),) if q[0] == g]); S = random.Random(g+'stelle')
        for i in range(int(w*7)): star(m, (S.uniform(.15, w-.15), -.060, S.uniform(1.05, h-.12)), S.choice((.022, .030, .042)), S.choice(('#E9C25A', '#EFDFA8', '#D9A640')), (0, -1, 0))
        doghe(m, R, w, ('#A8764A', '#9A6A42', '#B48254'), .86, '#7A5030')
        if g == 'WallBack': flat_poly(m, [(3.62+.17*math.cos(a), 1.72+.17*math.sin(a)) for a in (6.283*i/28 for i in range(28))], '#EFDFA8', -.060); flat_poly(m, [(3.69+.145*math.cos(a), 1.75+.145*math.sin(a)) for a in (6.283*i/24 for i in range(24))], N_, -.062)
    F = shell_in(rm, R, X, Y, h, wall, wins, .24, '#C9973E', '#C9973E', '#C9973E', n=(2, 2), w=.72, hh=.80, pcol='#7A5638'); thatch_in(rm, R, X, Y, h, zr, 'y', '#7A5638', N_, n=7, straw='#B8A070')
    on_wall(rm, F, 'WallBack', p_candle_rack(R), 1.25, 1.88, .05, False); on_wall(rm, F, 'WallBack', p_mould_table(R), 1.25, out=.40); rm.put(p_cauldron_stove(R, '#E6BE64'), 1.52, 1.42, -35); rm.put(p_dip_wheel(R), -.55, -.05, 25, solid=.62)
    on_wall(rm, F, 'WallRight', p_star_bed(R), 2.75, out=.07); on_wall(rm, F, 'WallLeft', p_candle_rack(R, .85, 2), 2.55, 1.80, .05, False); on_wall(rm, F, 'WallLeft', p_store_rack(R, .85, 1.05, 2, 1), 2.55, out=.06); on_wall(rm, F, 'WallLeft', p_bench_seat(R, .95, ('#C9973E', '#EFDFA8', '#5E7EA8'), '#D9C08A', '#7A5030'), 1.10, out=.06)
    m = MB(); n = 0
    for x, y, q, c in ((-.18, .02, .16, '#EBCB84'), (-.06, -.06, .24, '#F0DDB0'), (.06, .05, .11, '#C9583E'), (.17, -.03, .19, '#EBCB84'), (.02, .12, .30, '#F0DDB0'), (-.14, .14, .09, '#5E7EA8')): turn(m, [(0, 0, .7), (.050, 0, .8), (.046, .02, 1), (.040, .03, .9)], '#A8764A', (x, y, .46), W_PAINT[1], 14); candle(m, R, x, y, .485, q)
    merge(m, p_side_table(R, .28, .46, '#7A5030')); rm.put(m, 1.72, -1.72, 0)
    m = p_net_lantern(R, .60); m.hung = True; rm.put(m, .85, .30, 0, h+.45, 'Ceiling', False); on_wall(rm, F, 'WallFront', p_trunk(R, .75, .44, .44, '#34507A', BRASS, BRASS), 3.45, out=.34); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.95, 1.70, .05, False)
    rm.put(p_rug_round(R, .78, ('#34507A', '#E2B864', '#C9583E', '#EFE0B8')), .72, -.62, 0, .003, solid=False); m = MB(); reed_basket(m, R, 'bowl', 0, 0, 0, 1.6); [dipped(m, (.05*math.cos(a), .05*math.sin(a), .30), .22, .014, DIP_COLS[i]) for i, a in enumerate((0, 1.2, 2.5, 3.7, 5))]; rm.put(m, .45, 1.72); rm.put(p_big_jar(R, .52, .19, '#C9973E'), -1.88, 1.75)
    rm.light('omni', (1.32, 1.08, .62), '#FF8A3A', 1.5, 3.6, True); rm.light('omni', (.85, .30, 1.72), '#FFB45E', 1.9, 4.8); rm.light('omni', (1.72, -1.72, .98), '#FFB45E', 1.2, 3.4, True); rm.light('omni', (-.72, -1.72, 1.55), '#FFB45E', .8, 3.0); rm.light('omni', (-1.35, 1.35, 1.55), '#FFB45E', .8, 3.0)
    rm.exits += [dict(to='outside', at=[.24, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.24, .05, Y-.62], cam='corner', sky=2.2); return rm
# ---------- casa dei richiami
def decoy(mb, R, x, y, z, s=1., rz=0, kind=0, bare=False):
    """Richiamo di legno intagliato: corpo a barchetta, testa incollata, becco, penne dipinte a pennello."""
    K = (('#8A6A4E', '#3E6E52', '#C9A640', '#E6DCC4'), ('#A88C6A', '#8A5A3E', '#5E5A54', '#D9C8A4'), ('#5E6A74', '#2E3A48', '#8E9298', '#EFE6D6'), ('#B8683E', '#C98A4E', '#4A4642', '#E9D3A8'))[kind % 4]; W = '#D9B07A'; b, hd, bk, wg = (W, '#E2BC88', '#C99A62', '#CDA46E') if bare else K
    o = mb.M.copy(); mb.M = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(s, 4); soft(mb, (0, 0, 0), (.34, .165, .125), b, 2.5, .01, 22, 12, W_PAINT[1] if bare else PLASTER)
    tube(mb, [(-.13, 0, .070), (-.19, 0, .105), (-.215, 0, .125)], .034, .008, b, 9, PLASTER, 3); tube(mb, [(.105, 0, .085), (.125, 0, .135), (.128, 0, .165)], .040, .030, hd, 11, PLASTER, 3); soft(mb, (.142, 0, .150), (.092, .068, .070), hd, 2.1, 0, 14, 10); seg(mb, R, (.180, 0, .180), (.238, 0, .170), (.034, .014), bk, .005)
    [soft(mb, (.160, s_*.031, .186), (.012, .008, .012), '#1E1814', 2, 0, 7, 5) for s_ in (-1, 1)]
    if not bare: ring_rod(mb, (.120, 0, .118), .042, .007, '#F0E8D6', 14, reg=PLASTER)
    for s_ in (-1, 1): soft(mb, (-.035, s_*.070, .045), (.215, .030, .070), wg if not bare else '#CFA873', 2.2, 0, 14, 8, PLASTER); [tube(mb, [(-.02-.035*k, s_*.087, .100-.010*k), (-.075-.035*k, s_*.090, .078-.008*k), (-.125-.020*k, s_*.080, .070)], .0045, col=tuple_hex(b, .6), n=4, reg=PLASTER, k=2) for k in range(3)]
    mb.M = o
def egg(mb, x, y, z, col='#EFE6D2', s=1.): soft(mb, (x, y, z), (.052*s, .046*s, .046*s), col, 2, .02, 12, 8)
def feather(mb, R, x, y, z, a=None, L=.11, col=None):
    a = R.uniform(0, 6.28) if a is None else a; c = col or R.choice(('#EFE6D6', '#D9CDB8', '#A8927A', '#8E9AA0')); u = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-u.y, u.x, 0)); f = lambda p, v: Vector((x, y, z))+u*(L*v)+s*((p-.5)*.030*math.sin(math.pi*min(1, .12+v*.9))**.7)+Vector((0, 0, .010*math.sin(v*2.6)+.004)); tn = tint(mb, c); tn.__enter__(); both_sheet(mb, f, 4, 8, .0015); tn.__exit__(None, None, None)
def p_decoy_bench(R, w=1.65, d=.62, h=.76):
    """Banco dei richiami: uno sbozzato, uno liscio, due dipinti, sgorbie, colori e pennelli."""
    mb = p_table(R, w, d, h, '#A87C4E'); box(mb, R, (0, 0, .22), (w-.24, d-.14, .035), '#8E6640', 0, bev=.010); decoy(mb, R, -.58, .06, h, 1., 24, 0, True); decoy(mb, R, -.12, .10, h+.0, 1., -160, 0); decoy(mb, R, .34, .10, h, .95, 14, 2)
    soft(mb, (-.30, -.17, h), (.26, .13, .11), '#D9B07A', 3.2, .05, 14, 9, W_PAINT[1]); [chisel(mb, R, -.02+.07*i, -.20, h+.016, 84+4*i) for i in range(4)]; [(bowl(mb, .40+.12*i, -.18, h, .045, '#E6DCC4', c)) for i, c in enumerate(('#3E6E52', '#C9A640', '#B8683E'))]; clay_mug(mb, R, .70, .06, h, '#8E9AA0', 40); [rod(mb, (.70+.01*q, .06, h+.03), (.70+.035*q, .06+.02*q, h+.24), .005, '#C98A4E', n=5, reg=PLASTER) for q in (-1, 0, 1)]
    wood_curls(mb, R, -.45, -.05, .5, h, 24, ('#E8C48A', '#DDB272', '#F0D2A0')); [box(mb, R, (-.55+.14*i, .0, .27+.05*(i % 2)), (.12, .30, .09), ('#C9A272', '#B88E5E')[i % 2], 1, bev=.010) for i in range(4)]; reed_basket(mb, R, 'hand', .45, 0, .24, 1.45); return mb
def p_nest_wall(R, w=1.65, H=1.55):
    """Parete dei nidi: nove cassette con la paglia, uova azzurre e crema, una pala di legno e la scaletta."""
    mb = MB(); c = '#B88A5A'; d = .36; nx, nz = 4, 3; box(mb, R, (0, -.014, H/2+.12), (w, .028, H-.24), '#7E5A3C', 2)
    for j in range(nz+1): z = .24+(H-.24)*j/nz; box(mb, R, (0, -d/2, z), (w+.03, d, .038), c, 0, bev=.010)
    for i in range(nx+1): x = -w/2+w*i/nx; box(mb, R, (x, -d/2, H/2+.12), (.036, d-.01, H-.24), tuple_hex(c, .92), 2, bev=.010)
    [box(mb, R, (s_*(w/2-.02), -d/2+q, .12), (.07, .07, .24), '#7E5A3C', 2, bev=.012) for s_ in (-1, 1) for q in (-.12, .12)]
    for j in range(nz):
        for i in range(nx):
            x = -w/2+w*(i+.5)/nx; z = .26+(H-.24)*j/nz; box(mb, R, (x, -d+.012, z+.055), (w/nx-.05, .022, .085), '#A8764A', 0, bev=.008); soft(mb, (x, -d/2-.01, z), (w/nx-.07, d-.08, .10), '#D9B866', 2.8, .10, 18, 9)
            for _ in range(16): a = R.uniform(0, 6.28); p = (x+R.uniform(-.12, .12), -d/2+R.uniform(-.11, .10), z+.085); rod(mb, p, (p[0]+.08*math.cos(a), p[1]+.06*math.sin(a), z+R.uniform(.08, .12)), .0030, R.choice(('#E2C878', '#C9A650', '#EFD892')), n=4, reg=PLASTER)
            if (i+j*2) % 5 != 4: [egg(mb, x+.040*math.cos(t), -d/2-.02+.036*math.sin(t), z+.088, ('#A8C4BE', '#EFE6D2', '#C9D2B0')[(i+j) % 3]) for t in (R.uniform(0, 2)+2.1*q for q in range(3))]
            else: decoy(mb, R, x, -d/2, z+.055, .82, R.choice((-150, -30)), i+j)
    [feather(mb, R, R.uniform(-w/2, w/2), -d-R.uniform(.02, .2), .012) for _ in range(9)]; return mb
def p_feather_bed(R, L=2.0, w=1.15):
    """Letto alto con piumone gonfio a losanghe, testiera con due anatre intagliate; lungo la parete."""
    mb = MB(); c = '#9A5E3A'; [turn(mb, [(.045, 0, .7), (.055, .06, 1), (.040, .20, .9), (.050, .40, 1), (.036, H-.10, .95), (.055, H-.05, 1.05), (.035, H, 1), (0, H+.03, 1)], c, (sx*(L/2-.05), y, 0), W_PAINT[1], 16) for sx, H in ((1, 1.10), (-1, .74)) for y in (-.06, -w+.06)]
    [box(mb, R, (0, y, .32), (L-.10, .05, .18), c, 0, bev=.014) for y in (-.05, -w+.05)]; [box(mb, R, (L/2-.05, -w/2, .50+.16*i), (.035, w-.14, .15), tuple_hex(c, 1.08), 1, bev=.010) for i in range(3)]; [box(mb, R, (-L/2+.05, -w/2, .46+.14*i), (.035, w-.14, .13), tuple_hex(c, 1.08), 1, bev=.010) for i in range(2)]
    with put(mb, L/2-.075, -w/2+.20, .86, -90): decoy(mb, R, 0, 0, 0, .55, 0, 0)
    with put(mb, L/2-.075, -w/2-.20, .86, 90): decoy(mb, R, 0, 0, 0, .55, 0, 1)
    soft(mb, (0, -w/2, .34), (L-.12, w-.10, .22), '#F0EADC', 7, .02, 30, 10); [cushion(mb, (L/2-.30, -w/2+s_*.26, .66), .46, '#F2ECDE', 70, 90, .17) for s_ in (-1, 1)]
    A = lambda u, v: abs(math.sin(math.pi*(u*5+v*6)))*abs(math.sin(math.pi*(u*5-v*6))); f = lambda u, v: Vector((-L/2+.08+L*.70*v, -w/2+(u-.5)*(w+.16), .56+.15*(math.sin(math.pi*u)*math.sin(math.pi*min(1, v*.96+.02)))**.35*(.62+.38*A(u, v)**.6)-.30*max(0, (.13-u)/.13)**1.4)); tn = tint(mb, '#C9704A'); tn.__enter__(); sheet(mb, lambda u, v: f(1-u, v), 60, 60, PLASTER, lambda u, v: .72+.34*A(u, v)**.5, lambda u, v: (.1+.5*u, .1+.5*v)); tn.__exit__(None, None, None)
    [soft(mb, tuple(f((i+j+1)/10, (i-j+5)/12)+Vector((0, 0, -.004))), (.022, .022, .014), '#EFDFB8', 2, 0, 7, 5) for i in range(10) for j in range(10) if 0 < (i+j+1)/10 < 1 and 0 < (i-j+5)/12 < 1]; soft(mb, (L*.24, -w/2, .57), (.20, w+.02, .12), '#F0E6CE', 4, .05, 12, 14); return mb
def p_feather_sacks(R):
    """Tre sacchi di piume, uno slacciato da cui traboccano."""
    mb = MB(); [soft(mb, (x, y, 0), (s_, s_*.86, h), c, 2.6, .10, 20, 14) for x, y, s_, h, c in ((0, 0, .46, .58, '#D9CDB0'), (.40, .04, .40, .48, '#C9B894'), (.20, -.32, .38, .34, '#E2D6BC'))]; [ring_rod(mb, (x, y, h), .060, .012, ROPE, 14) for x, y, h in ((0, 0, .555), (.40, .04, .455))]; [soft(mb, (x, y, h), (.14, .14, .10), c, 2.2, .14, 12, 8) for x, y, h, c in ((0, 0, .55, '#D9CDB0'), (.40, .04, .45, '#C9B894'))]
    ring_rod(mb, (.20, -.32, .325), .105, .022, '#E2D6BC', 18, reg=PLASTER); [feather(mb, R, .20+R.gauss(0, .06), -.32+R.gauss(0, .06), .33+.004*i) for i in range(26)]; [feather(mb, R, .20+R.uniform(-.4, .4), -.52-R.uniform(0, .25), .006) for i in range(10)]; return mb
def duck_door(m, R, x):
    """Porticina delle anatre nel muro, con la rampetta a listelli."""
    box(m, R, (x, -.070, .24), (.42, .04, .48), '#8E4A2E', 2, bev=.012); [flat_poly(m, [(x+.17*math.cos(a), .27+.19*math.sin(a)) for a in (math.pi*i/14 for i in range(15))]+[(x-.17, .05), (x+.17, .05)], '#2A1E18', -.092)]; [tube(m, [(x+.18*math.cos(a), -.094, .27+.20*math.sin(a)) for a in (math.pi*i/12 for i in range(13))], .014, col='#E6DCC4', n=6, reg=PLASTER, k=1)]; box(m, R, (x, -.28, .045), (.32, .42, .022), '#B88A5A', 1, Matrix.Rotation(.16, 4, 'X'), .006); [box(m, R, (x, -.14-.09*i, .080-.014*i), (.32, .022, .016), '#8E6640', 0, Matrix.Rotation(.16, 4, 'X'), .004) for i in range(4)]
def marsh_duck_cabin(R):
    rm = Room('marsh_duck_cabin'); X, Y, h, zr = 2.2, 2.1, 2.1, 4.0; marsh_deck(rm, R, X, Y, ('#C0A080', '#B09070', '#CCAE8E', '#A48464'), ('#B8683E',), .26, '#7E5E46'); wins = (('WallRight', 2.55, 1.02), ('WallLeft', 1.15, 1.0), ('WallFront', .90, 1.0)); RU = '#A85236'
    def wall(m, w, g):
        mud(m, R, w, h, '#EFE2C8', [q[1:] for q in (('WallBack', .5, 1.8, .5, .4), ('WallLeft', 3.7, 1.85, .5, .4)) if q[0] == g], low=RU, zl=1.0)
        for i in range(int(w/.55)):                                                              # anatre in volo dipinte lungo la fascia
            x = .30+.55*i; z = 1.90+.03*math.sin(i*2.1); flat_poly(m, [(x-.10, z), (x, z-.022), (x+.10, z+.006), (x+.13, z+.018), (x+.10, z+.024), (x, z+.020)], '#4E5E68', -.060); flat_poly(m, [(x-.03, z+.012), (x+.035, z+.012), (x-.045, z+.095)], '#5E707A', -.061); flat_poly(m, [(x-.02, z+.0), (x-.07, z-.075), (x+.03, z+.0)], '#5E707A', -.061)
        if g == 'WallFront': duck_door(m, R, 3.62)
    F = shell_in(rm, R, X, Y, h, wall, wins, .24, RU, '#8E6A4A', '#4E7E7A', n=(2, 2), w=.72, hh=.80, pcol='#8E6A4A'); thatch_in(rm, R, X, Y, h, zr, 'y', '#8E6A4A', '#EFE2C8', n=7, straw='#CDB888')
    on_wall(rm, F, 'WallBack', p_nest_wall(R), 1.50, out=.06); rm.put(p_clay_stove(R, '#C9784E', 2.9, True, .80), 1.62, 2.02, 0); on_wall(rm, F, 'WallLeft', p_decoy_bench(R), 1.62, out=.42); rm.put(p_stool(R, .18, .46, '#8E6640', '#4E7E7A'), -1.05, -.50, 0, solid=.8); on_wall(rm, F, 'WallRight', p_feather_bed(R), 2.95, out=.06)
    on_wall(rm, F, 'WallLeft', p_shelf(R, 1.05, 2, .22, .34, '#A8764A', lambda mb, R, w, k: [decoy(mb, R, -w/2+w*(i+.5)/3, 0, 0, .78, R.choice((90, 60, 120)), i+k) for i in range(3)]), 3.05, 1.24, .05, False); rm.put(p_feather_sacks(R), .62, 1.62, 10)
    m = MB(); [(tube(m, [(x, y, 0), (x, y, z)], .003, col=ROPE, n=4, reg=PLASTER, k=1), wood_bird(m, R, (x, y, z), .95, a, c, .42)) for x, y, z, a, c in ((-.5, .25, -.55, 18, '#6E7E86'), (0, 0, -.40, 14, '#4E6E5E'), (.45, .30, -.62, 22, '#8A6A4E'))]; rm.put(m, -.25, -.20, 0, h+.50, 'Ceiling', False)
    rm.put(p_rug_oval(R, .95, .60, (RU, '#EFE2C8')), .20, -.45, 12, .003, solid=False); m = p_round_table(R, .34, .50, '#A8764A'); z = .50; bowl(m, 0, .04, z, .13, '#4E7E7A'); [egg(m, .05*math.cos(a), .04+.05*math.sin(a), z+.055, c) for a, c in ((0, '#EFE6D2'), (1.6, '#A8C4BE'), (3.1, '#C9D2B0'), (4.7, '#EFE6D2'))]; clay_mug(m, R, -.18, -.14, z, '#C9704A', 30); candlestick(m, R, .17, -.14, z, .12); rm.put(m, -.20, -.10, solid=.75)
    m = p_hanging_lantern(R, .50); m.hung = True; rm.put(m, .75, .25, 0, h+.30, 'Ceiling', False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 2.95, 1.70, .05, False); on_wall(rm, F, 'WallFront', p_trunk(R, .75, .44, .44, '#4E7E7A', BRASS, BRASS), .70, out=.34); [feather(rm.g['Base'], R, R.uniform(-1.6, 1.2), R.uniform(-1.5, 1.2), .006) for _ in range(16)]; m = MB(); reed_basket(m, R, 'hand', 0, 0, 0, 1.7); [egg(m, R.uniform(-.09, .09), R.uniform(-.07, .07), .13, c) for c in ('#A8C4BE', '#EFE6D2', '#EFE6D2', '#C9D2B0', '#A8C4BE', '#EFE6D2')]; rm.put(m, -1.72, 1.10, 20)
    rm.light('omni', (1.55, 1.15, .50), '#FF8A3A', 1.7, 3.8, True); rm.light('omni', (.75, .25, 1.70), '#FFB45E', 2.0, 5.0); rm.light('omni', (-.75, -1.72, 1.55), '#FFB45E', .9, 3.2); rm.light('omni', (-.05, -.20, .95), '#FFB45E', .6, 2.2, True); rm.light('omni', (-1.7, .6, 1.8), '#FFB45E', .6, 3.0)
    rm.exits += [dict(to='outside', at=[.24, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[.24, .05, Y-.62], cam='corner', sky=2.4); return rm
# ---------- lavanderia: bottega e casa
def p_copper_boiler(R, H=2.5):
    """Caldaia di rame murata in un forno di mattoni: fuoco vero sotto, panni a mollo, canna in rame e paletta."""
    mb = MB(); r = .46
    for j in range(8):
        for i in range(17):
            a = 6.283*(i+.5*(j % 2))/17; z = .055+.098*j; f = abs((a-1.5*math.pi+math.pi) % 6.283-math.pi)
            if f < .42 and .08 < z < .46: continue
            box(mb, R, (r*math.cos(a), r*math.sin(a), z), (.13, .162, .088), tuple_hex(R.choice(('#B8674A', '#A85A40', '#C4785A', '#9E5440')), R.uniform(.9, 1.1)), 0, Matrix.Rotation(a, 4, 'Z'), .012)
    turn(mb, [(.40, 0, .5), (.40, .74, .6)], '#4A322A', n=28, reg=PLASTER); [box(mb, R, (r*1.0*math.sin(a), -r*math.cos(a)-.035, .30+.18*math.cos(a*2.4)), (.10, .10, .085), '#D9A07A', 0, Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(a*1.6, 4, 'Y'), .012) for a in (-.40, -.24, -.08, .08, .24, .40)]
    turn(mb, [(.54, .80, .8), (.545, .835, 1), (.50, .86, 1.05), (.475, .89, 1.1), (.50, .915, 1.1), (.485, .925, 1), (.44, .90, .8), (.40, .80, .55), (.32, .70, .5), (0, .68, .5)], '#B8683A', n=36, reg=PLASTER); turn(mb, [(.425, .845, 1), (0, .848, 1)], '#CFE0E2', n=30, reg=PLASTER)
    [soft(mb, (.22*math.cos(a), .22*math.sin(a), .835), (.24, .17, .09), c, 2.3, .12, 16, 9) for a, c in ((.5, '#F0EBDF'), (2.4, '#8FB0C8'), (4.1, '#F0EBDF'))]; [soft(mb, (R.gauss(0, .2), R.gauss(0, .2), .848), (q, q, q*.5), '#F6F4EE', 2, 0, 8, 5) for q in (R.uniform(.02, .055) for _ in range(34))]
    [rod(mb, (.055*i, -.42+.02*(i % 2), .085+.03*(i % 2)), (.05*i*.4, -.14, .16), .030, '#7A5236', .024, 8) for i in range(-2, 3)]; 
    with put(mb, 0, -.30, .07): flame(mb, R, .26, .24, 3)
    rod(mb, (.10, .36, .84), (.10, .36, H), .075, '#B8683A', .075, 18, PLASTER); [ring_rod(mb, (.10, .36, z), .080, .012, '#A8603A', 20, reg=PLASTER) for z in (1.15, 1.75, H-.12)]; rod(mb, (-.12, -.05, .78), (-.40, -.28, 1.42), .018, '#A8764A', .015, 8, W_PAINT[1]); return mb
def folded_stack(mb, R, x, y, z, n=4, w=.30, d=.24, cols=('#F0EBDF', '#8FB0C8', '#F0EBDF', '#5E86A8', '#E9DFC8')):
    """Pila di lini piegati: ogni telo ha il suo bordo tondo davanti."""
    for i in range(n): c = R.choice(cols); a = R.uniform(-3, 3); soft(mb, (x+R.uniform(-.008, .008), y, z+.042*i), (w*R.uniform(.94, 1.02), d, .046), c, 6, .015, 16, 8); [tube(mb, [(x-w*.47, y-d/2+.004, z+.042*i+.014+.013*k), (x+w*.47, y-d/2+.004, z+.042*i+.014+.013*k)], .0045, col=tuple_hex(c, .82), n=4, reg=PLASTER, k=1) for k in range(2)]
    return z+.042*n
def p_linen_shelf(R, w=1.5, H=1.9):
    """Scaffale dei lini puliti: pile piegate, pacchi con lo spago e i cartellini delle famiglie."""
    mb = MB(); c = '#E6E2D6'; d = .38; [box(mb, R, (s_*(w/2-.02), -d/2, H/2), (.045, d, H), c, 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, -.012, H/2), (w-.05, .022, H-.06), '#8FB0C0', 2); box(mb, R, (0, -d/2, H+.01), (w+.08, d+.05, .045), c, 0, bev=.014)
    for j in range(4):
        z = .14+.43*j; box(mb, R, (0, -d/2, z), (w-.04, d-.02, .034), c, 0, bev=.010); z += .017
        for i in range(4):
            x = -w/2+w*(i+.5)/4
            if (i+j*3) % 4 == 1:
                box(mb, R, (x, -d/2-.01, z+.10), (.27, .25, .20), '#C9A878', 0, bev=.018); [tube(mb, P, .004, col='#B8443A', n=4, reg=PLASTER, k=1) for P in ([(x-.138, -d/2-.138, z+.10), (x+.138, -d/2-.138, z+.10)], [(x, -d/2-.138, z+.003), (x, -d/2-.138, z+.203), (x, -d/2+.10, z+.204)])]; box(mb, R, (x+.07, -d/2-.142, z+.06), (.07, .004, .045), '#F0E8D6', 0)
            else: folded_stack(mb, R, x, -d/2-.01, z, 4+(i+j) % 3)
    return mb
def p_flatiron_stove(R):
    """Fornello dei ferri da stiro: cassone di ghisa inclinato con sei ferri a scaldare e la bocca accesa."""
    mb = MB(); I = '#4A4442'; box(mb, R, (0, 0, .42), (.52, .46, .50), I, 0, bev=.020); [turn(mb, [(.030, 0, .8), (.022, .08, 1), (.030, .18, 1)], I, (x, y, 0), PLASTER, 10) for x in (-.21, .21) for y in (-.18, .18)]; box(mb, R, (0, 0, .69), (.60, .54, .045), '#55514E', 0, bev=.012)
    box(mb, R, (0, -.236, .40), (.26, .02, .20), '#2A1E1A', 0); 
    with glow(mb, '#F08A2A'): quad(mb, [(-.10, -.252, .32), (.10, -.252, .32), (.10, -.252, .42), (-.10, -.252, .42)], PLASTER, 1.)
    [rod(mb, (x, -.256, .31), (x, -.256, .49), .007, I, n=6, reg=PLASTER) for x in (-.08, -.04, 0, .04, .08)]
    for i in range(6):
        x = -.17+.17*(i % 3); y = -.12+.24*(i//3); P = [(x-.055, y+.075), (x+.055, y+.075), (x+.052, y-.01), (x+.03, y-.065), (x, y-.095), (x-.03, y-.065), (x-.052, y-.01)]; n = len(P); [soft(mb, (x, y+.01-.020*k, .712), (.108-.022*k, .13-.01*k, .045), '#6A6866', 3.2, 0, 12, 7, PLASTER) for k in (0, 1, 2)]; [rod(mb, (x, y+q, .74), (x, y+q, .80), .006, '#6A6866', n=5, reg=PLASTER) for q in (-.03, .05)]; rod(mb, (x, y-.045, .805), (x, y+.065, .805), .015, '#8A5A38', n=9, reg=W_PAINT[1])
    rod(mb, (0, .16, .70), (0, .16, 2.45), .055, I, .055, 14, PLASTER); [ring_rod(mb, (0, .16, z), .058, .010, '#6A6866', 16, reg=PLASTER) for z in (1.1, 1.7, 2.3)]; return mb
def p_ironing_table(R, w=1.55, d=.60, h=.84):
    """Tavolo da stiro imbottito con un lenzuolo steso che ricade, ferro sul treppiede, spruzzino di coccio e colletti pronti."""
    mb = p_table(R, w, d, h-.05, '#E6E2D6'); soft(mb, (0, 0, h-.055), (w+.01, d+.01, .06), '#E9DFC8', 9, 0, 30, 9); box(mb, R, (0, 0, .24), (w-.2, d-.14, .03), '#CFCABA', 0, bev=.008); [folded_stack(mb, R, x, 0, .256, n, .34, .30) for x, n in ((-.45, 5), (0, 3), (.44, 6))]
    f = lambda u, v: Vector((-.30+.80*u+.012*math.sin(v*11), (-d/2-.012-.006*math.sin(u*22)*max(0, (.45-v)/.45), h+.006-(.45-v)*1.05)[0] if v < .45 else -d/2-.012+(v-.45)/.55*(d-.06), (h+.010-(.45-v)*1.05) if v < .45 else h+.010+.004*math.sin(u*9+v*6)))
    for i in range(16):
        for j in range(18): sheet_cell(mb, f, i/16, (i+1)/16, j/18, (j+1)/18, '#5E86A8' if j in (1, 2) or i in (1, 14) else '#F4F0E6')
    soft(mb, (.30, .05, h+.02), (.11, .17, .05), '#6A6866', 3, 0, 14, 8, PLASTER); rod(mb, (.30, .0, h+.115), (.30, .11, h+.115), .016, '#8A5A38', n=9, reg=W_PAINT[1]); [rod(mb, (.30, y, h+.06), (.30, y, h+.11), .006, '#6A6866', n=5, reg=PLASTER) for y in (.01, .10)]
    turn(mb, [(.045, 0, .8), (.062, .04, 1), (.045, .10, 1), (.028, .125, 1), (.034, .14, 1.1), (0, .14, .6)], '#5E86A8', (.62, .12, h), PLASTER, 16); folded_stack(mb, R, -.58, .04, h, 4, .26, .30); return mb
def p_double_trough(R, w=1.5):
    """Lavatoio doppio di pietra chiara con due assi da lavare, sapone e il getto dell'acqua."""
    mb = MB(); S = '#B8B4A8'; d = .62; H = .74; box(mb, R, (0, 0, .20), (w-.16, d-.14, .40), '#A09A8E', 0, bev=.03); box(mb, R, (0, 0, .43), (w, d, .07), S, 0, bev=.025)
    [box(mb, R, (x, 0, .60), (.07, d, .28), S, 0, bev=.022) for x in (-w/2+.035, 0, w/2-.035)]; [box(mb, R, (0, y, .60), (w, .07, .28), S, 0, bev=.022) for y in (-d/2+.035, d/2-.035)]
    for s_, c in ((-1, '#BFDCE2'), (1, '#CFE4E2')):
        x = s_*w/4; box(mb, R, (x, 0, .655), (w/2-.09, d-.12, .012), c, 0); [soft(mb, (x+R.gauss(0, .11), R.gauss(0, .08), .660), (q, q, q*.55), '#F6F4EE', 2, 0, 8, 5) for q in (R.uniform(.025, .07) for _ in range(20))]; B = Matrix.Translation((x-.08*s_, -.10, .75)) @ Matrix.Rotation(-.62, 4, 'X'); o = mb.M.copy(); mb.M = o @ B; box(mb, R, (0, 0, 0), (.30, .50, .022), '#C9A070', 2, bev=.006); [rod(mb, (-.12, -.16+.032*k, .015), (.12, -.16+.032*k, .015), .0085, '#D9B486', n=6, reg=W_PAINT[1]) for k in range(11)]; mb.M = o
        soft(mb, (x+.10*s_, .02, .650), (.24, .20, .13), '#F0EBDF' if s_ < 0 else '#8FB0C8', 2.2, .14, 16, 10)
    [soft(mb, (x, -.28, .735), (.085, .055, .035), c, 4, 0, 10, 6) for x, c in ((.06, '#E9D9A8'), (-.62, '#B8C99A'))]; rod(mb, (0, d/2-.03, .72), (0, d/2-.03, 1.12), .022, '#B8683A', n=10, reg=PLASTER); tube(mb, [(0, d/2-.03, 1.10), (0, d/2-.10, 1.16), (0, d/2-.22, 1.12), (0, d/2-.24, 1.05)], .018, col='#B8683A', n=9, reg=PLASTER, k=3); return mb
def marsh_wash_shop(R):
    rm = Room('marsh_wash_shop'); X, Y, h = 2.7, 2.1, 2.42; marsh_deck(rm, R, X, Y, ('#C9C2B2', '#D4CDBE', '#BEB6A6', '#DAD4C6'), ('#8FB0C0',), side='#9A9284'); BL = '#7FA6BA'
    def wall(m, w, g): mud(m, R, w, h, '#EEF0EA', [q[1:] for q in (('WallBack', 5.0, 2.12, .5, .4), ('WallFront', .4, 2.1, .5, .4)) if q[0] == g]); doghe(m, R, w, (BL, '#8FB4C6', '#749CB2'), 1.16, '#EEF0EA')
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.1, 1.12), ('WallRight', 2.1, 1.05), ('WallFront', 1.55, 1.02)), -1.35, '#5E86A8', '#EEF0EA', '#5E86A8', n=(3, 2), pcol='#A89C88'); reed_ceiling(rm, R, X, Y, h)
    rm.put(p_copper_boiler(R, h), 1.92, 1.42, -28); on_wall(rm, F, 'WallBack', p_double_trough(R), 2.45, out=.42); on_wall(rm, F, 'WallBack', p_linen_shelf(R, 1.35), .82, out=.05); on_wall(rm, F, 'WallRight', p_flatiron_stove(R), 1.92, out=.42); on_wall(rm, F, 'WallRight', p_ironing_table(R), 3.35, out=.44)
    on_wall(rm, F, 'WallLeft', p_mangle(R), 2.75, out=.60); rm.put(p_laundry_cart(R, ('#F0EBDF', '#8FB0C8', '#E9DFC8')), .10, -1.38, 14); on_wall(rm, F, 'WallLeft', p_washbench(R), .95, out=.30)
    m = MB(); y0 = -.30; rod(m, (-1.5, 0, 0), (1.5, 0, 0), .024, '#A8764A', reg=W_PAINT[1]); [tube(m, [(x, 0, 0), (x, 0, .40)], .007, col=ROPE, n=5, reg=PLASTER) for x in (-1.3, 1.3)]
    for x, w, L, c, c2 in ((-1.02, .56, .72, '#F4F0E6', '#5E86A8'), (-.30, .62, .86, '#8FB0C8', '#F4F0E6'), (.44, .66, .78, '#F4F0E6', '#B8443A'), (1.10, .46, .64, '#E9D9A8', '#F4F0E6')):   # panni stesi alti, sopra la testa di Wren
        f = lambda u, v, x=x, w=w, L=L: Vector((x+(u-.5)*w*(1-.05*math.sin(math.pi*min(1, v*1.1))), .028*math.cos(min(1, v*9)*math.pi/2)*(1 if v < .11 else 1)-.012+.022*v*math.sin(u*17+x*5), .026-L*v*(.62)+.010*v*math.cos(u*17+x*5)))
        [sheet_cell(m, f, i/14, (i+1)/14, j/12, (j+1)/12, c2 if j in (9, 10) else c) for i in range(14) for j in range(12)]; [box(m, R, (x+q*w*.4, -.03, .02), (.018, .022, .075), '#C9A070', 0, bev=.003) for q in (-1, 1)]
    m.hung = True; rm.put(m, .20, .05, 0, h-.12, 'Ceiling', False)
    rm.put(p_striped(R, 1.5, .85, ('#EEF0EA', '#5E86A8', '#EEF0EA', '#8FB0C0', '#EEF0EA', '#5E86A8', '#EEF0EA')), -.75, -.55, 0, .004, solid=False); m = MB(); [reed_basket(m, R, k, x, y, 0, q) for k, x, y, q in (('hand', 0, 0, 1.9), ('bowl', .46, .02, 1.6))]; soft(m, (0, 0, .16), (.34, .26, .16), '#F0EBDF', 2.3, .14, 16, 10); soft(m, (.46, .02, .10), (.24, .22, .13), '#8FB0C8', 2.3, .14, 14, 9); rm.put(m, -1.05, .72, 12)
    on_wall(rm, F, 'WallFront', p_pegs(R, .8, ((-.2, .32, .85, '#F0EBDF'), (.18, .32, .80, '#8FB0C8'))), 2.72, 1.68, .05, False); rm.put(p_barrel(R, .22, .52), 2.30, -1.72); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.55, 1.80, .05, False); on_wall(rm, F, 'WallLeft', p_wall_lantern(R), 1.50, 1.72, .05, False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.95, 1.78, .05, False); m = p_hanging_lantern(R, .30); m.hung = True; rm.put(m, -.95, -.90, 0, h-.05, 'Ceiling', False)
    rm.light('omni', (1.72, .92, .42), '#FF8A3A', 1.9, 4.0, True); rm.light('omni', (-.95, -.90, 1.95), '#FFB45E', 1.6, 4.8); rm.light('omni', (.85, 1.80, 1.70), '#FFB45E', .9, 3.4); rm.light('omni', (-2.35, -.55, 1.62), '#FFB45E', .9, 3.4); rm.light('omni', (2.35, -1.75, 1.68), '#FFB45E', .9, 3.4)
    rm.exits += [dict(to='outside', at=[-1.35, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, h], spawn=[-1.35, .05, Y-.62], cam='corner', sky=2.2); return rm
QU = ('#B8607A', '#8E7EB0', '#E9C9C4', '#5E7EA8', '#D9A64A', '#7E9A72')
def quilt_col(u, v, n=5):
    """Trapunta a stelle: in ogni riquadro una stella a otto punte su fondo panna, con la cornice."""
    if min(u, 1-u, v, 1-v) < .045: return QU[1]
    if min(u, 1-u, v, 1-v) < .075: return '#F4EDE0'
    x, y = u*n, v*n; i, j = int(x), int(y); x, y = abs(x-i-.5), abs(y-j-.5); c = QU[(i*2+j*3) % 6]; d = max(x, y); e = min(x, y)
    return QU[(i+j+3) % 6] if d+e < .20 else c if (d+e < .46 and e < d*.42) or (d < .30 and d-e < .09) else '#F4EDE0'
def quilt_sheet(mb, f, a, b, n=5):
    [sheet_cell(mb, f, i/a, (i+1)/a, j/b, (j+1)/b, quilt_col((i+.5)/a, (j+.5)/b, n)) for i in range(a) for j in range(b)]
def p_quilt_frame(R, w=1.55, d=1.05, h=.74):
    """Telaio da trapunta: quattro stanghe sui cavalletti, la trapunta tesa con l'imbottitura, aghi, forbici e rotoli."""
    mb = MB(); c = '#A8764A'; [seg(mb, R, (sx*(w/2-.10), sy*(d/2+.02), 0), (sx*(w/2-.16), sy*(d/2-.10), h), (.055, .055), c, .010) for sx in (-1, 1) for sy in (-1, 1)]; [seg(mb, R, (sx*(w/2-.13), -d/2+.05, .22), (sx*(w/2-.13), d/2-.05, .22), (.045, .045), tuple_hex(c, .9), .008) for sx in (-1, 1)]; seg(mb, R, (-w/2+.13, 0, .22), (w/2-.13, 0, .22), (.05, .05), tuple_hex(c, .9), .008)
    [rod(mb, (-w/2-.08, y, h), (w/2+.08, y, h), .032, c, reg=W_PAINT[1]) for y in (-d/2, d/2)]; [rod(mb, (x, -d/2-.08, h+.035), (x, d/2+.08, h+.035), .022, tuple_hex(c, 1.1), reg=W_PAINT[1]) for x in (-w/2+.02, w/2-.02)]
    P = lambda u, v: abs(math.sin(u*math.pi*15))*abs(math.sin(v*math.pi*10)); quilt_sheet(mb, lambda u, v: Vector(((u-.5)*(w-.10), (v-.5)*(d-.04), h+.022-.035*math.sin(math.pi*u)*math.sin(math.pi*v)+.012*P(u, v)**.5)), 60, 40)
    rod(mb, (.36, -.14, h+.05), (.44, -.04, h+.035), .0025, STEEL, n=4, reg=PLASTER); tube(mb, [(.44, -.04, h+.035), (.36, .06, h+.03), (.24, .02, h+.03), (.16, .12, h+.028)], .0022, col='#B8443A', n=4, reg=PLASTER, k=3); spool(mb, R, -.40, .22, h+.018, QU[0], .9); spool(mb, R, -.28, .28, h+.018, QU[3], .9); return mb
def p_thread_cabinet(R, w=1.25, H=1.75):
    """Mobile dei fili: cassettini della minuteria sotto, rocchetti in ordine di colore sopra, scampoli arrotolati in cima."""
    mb = MB(); c = '#B8A0B0'; d = .36; box(mb, R, (0, -d/2, .40), (w, d, .72), c, 2, bev=.014); box(mb, R, (0, -d/2, .785), (w+.05, d+.05, .045), '#EFE6DC', 0, bev=.014); [box(mb, R, (s_*(w/2-.02), -.12, 1.27), (.04, .24, H-.80), c, 2, bev=.010) for s_ in (-1, 1)]; box(mb, R, (0, -.012, 1.27), (w-.04, .02, H-.80), '#8E7A8C', 2); box(mb, R, (0, -.13, H), (w+.06, .28, .04), '#EFE6DC', 0, bev=.012)
    [(box(mb, R, (-w/2+w*(i+.5)/5, -d-.006, .14+.17*(j+.5)), (w/5-.022, .022, .148), tuple_hex(QU[(i+j*2) % 6], 1.05), 0, bev=.008), soft(mb, (-w/2+w*(i+.5)/5, -d-.026, .13+.17*(j+.5)), (.026, .026, .026), BRASS, 2, 0, 8, 6)) for i in range(5) for j in range(4)]
    HUE = ('#B8443A', '#C9704A', '#D9A64A', '#E6D08A', '#8EA86A', '#5E8A72', '#5E9AA8', '#5E7EA8', '#7E6EA0', '#A0608A', '#B8607A', '#E9C9C4')
    for j in range(4): z = .86+.215*j; box(mb, R, (0, -.12, z), (w-.05, .22, .022), '#EFE6DC', 0, bev=.006) if j else None; [spool(mb, R, -w/2+.09+(w-.18)*i/11, -.13, z+.011, tuple_hex(HUE[(i+j) % 12], 1.12-.10*j), 1.05) for i in range(12)]
    [(rod(mb, (-w/2+.10, -.20+.085*k, H+.06+.05*(k == 1)), (w/2-.10-.1*k, -.20+.085*k, H+.06+.05*(k == 1)), .042, QU[(k*2+1) % 6], n=14, reg=PLASTER)) for k in range(3)]; return mb
def p_quilt_bed(R, L=1.95, w=1.18):
    """Letto matrimoniale di ferro battuto color panna con la trapunta a stelle, lungo la parete."""
    mb = MB(); I = '#EFE6DC'
    for sx, H in ((1, 1.12), (-1, .74)):
        x = sx*(L/2-.03); [(rod(mb, (x, y, 0), (x, y, H-.10), .024, I, n=12, reg=PLASTER), soft(mb, (x, y, H-.10), (.075, .075, .075), BRASS, 2, 0, 12, 9)) for y in (-.05, -w+.05)]; tube(mb, [(x, -.05-(w-.10)*i/14, H-.18+.16*math.sin(math.pi*i/14)) for i in range(15)], .018, col=I, n=9, reg=PLASTER, k=1); rod(mb, (x, -.05, .36), (x, -w+.05, .36), .016, I, n=9, reg=PLASTER)
        for i in range(1, 8): y = -.05-(w-.10)*i/8; rod(mb, (x, y, .36), (x, y, H-.18+.16*math.sin(math.pi*i/8)), .010, I, n=7, reg=PLASTER); ring_rod(mb, (x, y, .36+(H-.4)*.45), .030, .007, BRASS, 12, reg=PLASTER) if i % 2 else None
    soft(mb, (0, -w/2, .28), (L-.12, w-.06, .28), '#F0EADC', 7, .015, 30, 10); [cushion(mb, (L/2-.26, -w/2+s_*.27, .66), .46, c, 72, 90, .15) for s_, c in ((-1, '#F4EDE0'), (1, '#E9C9C4'))]
    quilt_sheet(mb, lambda u, v: Vector((-L/2+.10+L*.68*v, -w/2+(u-.5)*(w+.04), .572+.016*abs(math.sin(u*25)*math.sin(v*25))**.5-.26*max(0, (.14-u)/.14)**1.3-.07*max(0, (u-.95)/.05))), 48, 56, 4); return mb
def p_wall_quilt(R, w=1.35, h=1.25):
    """Trapunta appesa a una stanga, con le pieghe morbide del peso."""
    mb = MB(); rod(mb, (-w/2-.10, -.09, 0), (w/2+.10, -.09, 0), .020, '#A8764A', reg=W_PAINT[1]); [(soft(mb, (s_*(w/2+.11), -.09, -.03), (.06, .06, .06), BRASS, 2, 0, 10, 7), rod(mb, (s_*(w/2+.02), 0, 0), (s_*(w/2+.02), -.10, 0), .012, IRONC, n=7, reg=PLASTER)) for s_ in (-1, 1)]; quilt_sheet(mb, lambda u, v: Vector(((u-.5)*w, -.118-.018*math.sin(u*19)*v, .012-h*v)), 50, 46); return mb
def marsh_wash_home(R):
    rm = Room('marsh_wash_home'); X, Y, h, zr = 2.85, 2.2, 2.22, 4.35; marsh_deck(rm, R, X, Y, ('#B89A7E', '#C4A88C', '#AC8E72', '#CEB498'), ('#B08A9A',), side='#7E6654'); LV = '#D6C6D8'
    def wall(m, w, g): mud(m, R, w, h, LV, [q[1:] for q in (('WallBack', 5.2, 1.85, .5, .4), ('WallLeft', .5, 1.8, .5, .4)) if q[0] == g], low='#B8788A', zl=.92); sprig_band(m, R, w, 1.12, '#7E8A6A', '#B8607A')
    F = shell_in(rm, R, X, Y, h, wall, (('WallLeft', 2.45, 1.10), ('WallRight', 2.2, 1.10), ('WallFront', .95, 1.02), ('WallFront', 4.75, 1.02)), -.05, '#8E7EB0', '#EFE6DC', '#B8607A', n=(3, 2), pcol='#8A6A52'); thatch_in(rm, R, X, Y, h, zr, gcol=LV, straw='#C2AC80')
    on_wall(rm, F, 'WallBack', p_quilt_bed(R), 1.25, out=.06); on_wall(rm, F, 'WallBack', p_wall_quilt(R), 3.15, 1.98, .04, False); on_wall(rm, F, 'WallBack', p_thread_cabinet(R), 4.70, out=.05); rm.put(p_quilt_frame(R), .85, .10, 8); rm.put(p_stool(R, .19, .46, '#8A6A52', '#B8607A'), .75, -.78, solid=.8)
    rm.put(p_clay_stove(R, '#E9DCD0', 3.1, True, .86), -X+.10, -1.05, 90); on_wall(rm, F, 'WallRight', p_washstand(R), .85, out=.06); on_wall(rm, F, 'WallRight', p_shell_mirror(R), .85, 1.55, .05, False); on_wall(rm, F, 'WallRight', p_trunk(R, .90, .50, .52, '#8E7EB0', BRASS, BRASS), 3.30, out=.34); on_wall(rm, F, 'WallRight', p_pegs(R, .8, ((-.2, .32, .90, '#B8607A'), (.18, .32, .85, '#8E7EB0'))), 3.35, 1.70, .05, False)
    m = p_round_table(R, .34, .52, '#8A6A52'); clay_mug(m, R, -.12, .05, .52, '#E9C9C4', 40); clay_mug(m, R, .13, -.10, .52, '#8E7EB0', 160); candlestick(m, R, .03, .14, .52, .12); rm.put(m, -1.52, -.05, 0, solid=.75); rm.put(p_bench_seat(R, 1.0, (QU[0], QU[2], QU[1]), '#F4EDE0', '#8A6A52'), -1.55, .62, 0)
    rm.put(p_rug_oval(R, 1.15, .75, ('#B8607A', '#F4EDE0')), .45, -.75, 6, .003, solid=False); rm.put(yarn_basket(R, .24, (QU[0], QU[1], QU[4], QU[3], QU[2])), 1.95, .95); m = MB(); folded_stack(m, R, 0, 0, 0, 7, .42, .36, QU); rm.put(m, 2.28, -.85, 4, .0, solid=.6); on_wall(rm, F, 'WallFront', p_store_rack(R, .95, 1.30, 3, 2), 1.95, out=.05); on_wall(rm, F, 'WallFront', p_shelf(R, .75, 2, .22, .34, '#EFE6DC', lambda mb, R, w, k: [folded_stack(mb, R, -w/2+w*(i+.5)/2, 0, 0, 3+(i+k) % 2, .26, .19, QU) for i in range(2)]), 3.85, 1.22, .05, False)
    for x, y, d in ((.70, -.20, 1.05), (-1.65, .35, 1.0)): rm.put(p_ball_lantern(R, .19, d), x, y, 0, lerp(h, zr, 1-abs(y)/Y)-.12, 'Ceiling', False)
    [on_wall(rm, F, g, p_wall_lantern(R), t, 1.72, .05, False) for g, t in (('WallBack', 2.32), ('WallRight', 1.42))]
    rm.light('omni', (-X+.85, -1.05, .60), '#FF8A3A', 1.8, 4.0, True); rm.light('omni', (.70, -.20, 2.40), '#FFB45E', 1.9, 5.4); rm.light('omni', (-1.65, .35, 2.45), '#FFB45E', 1.5, 5.0); rm.light('omni', (-.50, 1.85, 1.62), '#FFB45E', .8, 3.2); rm.light('omni', (2.5, .75, 1.62), '#FFB45E', .8, 3.2)
    rm.exits += [dict(to='outside', at=[-.05, 0, Y-.12])]; rm.info = dict(size=[2*X, 2*Y, zr], spawn=[-.05, .05, Y-.62], cam='corner', sky=2.4); return rm
ROOMS.update(marsh_herb_house=marsh_herb_house, marsh_pickle_hall=marsh_pickle_hall, marsh_pickle_home=marsh_pickle_home, marsh_whistle_cabin=marsh_whistle_cabin, marsh_candle_cabin=marsh_candle_cabin, marsh_duck_cabin=marsh_duck_cabin, marsh_wash_shop=marsh_wash_shop, marsh_wash_home=marsh_wash_home)
THEME_OF.update(marsh_herb_house='herbs', marsh_pickle_hall='store', marsh_pickle_home='bed', marsh_whistle_cabin='wood', marsh_candle_cabin='store', marsh_duck_cabin='wood', marsh_wash_shop='dye', marsh_wash_home='bed')
