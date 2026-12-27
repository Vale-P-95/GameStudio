# Seconda revisione delle stanze: altre dodici tra le piu' vuote o buie, con le armi in rastrelliera (eseguito da hollow_plains_interiors.py).
# Coordinate prima di grow(), come nei file 8 e 19.
def edge_blade(mb, prof, t, col=STEEL):
    """Lama a sezione di rombo lungo Z: prof = [(z, mezza larghezza), ...], spigolo centrale spesso t."""
    k = len(prof)-1; V, U, F_ = [], [], []
    for i, (z, w) in enumerate(prof):
        q = t if w > .004 else .001; V += [(-w, 0, z), (0, -q, z), (w, 0, z), (0, q, z)]; U += [uv(PLASTER, .1+.8*j/3, .1+.8*i/k) for j in range(4)]
        if i: a, b = 4*i-4, 4*i; F_ += [(a+j, a+(j+1) % 4, b+(j+1) % 4, b+j) for j in range(4)]
    with tint(mb, col): mb.add(V, F_, U, [1.]*len(V), smooth=False)
def arm(mb, R, kind):
    """Un'arma in piedi con la punta in alto, il calcio a z = 0."""
    ash = R.choice(('#7A5232', '#8E6238', '#6A4630'))
    if kind == 'sword':
        turn(mb, [(0, 0, .6), (.032, .012, 1), (.036, .034, 1), (.014, .056, .9)], BRASS, reg=PLASTER, n=14); turn(mb, [(.016, .05, .8), (.021, .11, 1), (.017, .20, .9)], '#6E3A2A', n=12); [ring_rod(mb, (0, 0, .075+.022*i), .020, .0035, '#4A2A20', 12) for i in range(6)]
        seg(mb, R, (-.125, 0, .205), (.125, 0, .205), (.028, .032), BRASS, .010); [soft(mb, (s_*.13, 0, .205), (.022, .020, .022), BRASS, 2, 0, 10, 7, reg=PLASTER) for s_ in (-1, 1)]
        with put(mb, 0, 0, .215): edge_blade(mb, [(0, .030), (.10, .029), (.62, .023), (.78, .017), (.90, .001)], .0075)
    elif kind == 'axe':
        rod(mb, (0, 0, 0), (0, 0, 1.06), .017, ash, .021, reg=W_PAINT[1]); box(mb, R, (0, 0, .95), (.062, .050, .13), IRONC, 2, bev=.008); [ring_rod(mb, (0, 0, .18+.03*i), .020, .005, '#6E3A2A', 12) for i in range(5)]
        for s_ in (-1, 1):
            P = [(.028, .055), (.13, .11), (.155, .02), (.155, -.05), (.12, -.13), (.028, -.045)] if s_ > 0 else [(-.028, .035), (-.085, .012), (-.085, -.012), (-.028, -.03)]; k = len(P); V = [(x, -.018+.012*(abs(x) > .1), .95+z) for x, z in P]+[(x, .018-.012*(abs(x) > .1), .95+z) for x, z in P]
            f = tuple(range(k)); g = tuple(range(2*k-1, k-1, -1)); S_ = [(j, k+j, k+(j+1) % k, (j+1) % k) for j in range(k)]; L_ = [f[::-1], g[::-1]]+[q[::-1] for q in S_] if s_ > 0 else [f, g]+S_
            with tint(mb, STEEL): mb.add(V, L_, [uv(PLASTER, .5+x*2, .5+z*2) for x, z in P]*2, [1.]*(2*k), smooth=False)
    elif kind == 'spear':
        rod(mb, (0, 0, 0), (0, 0, 1.62), .015, ash, .013, reg=W_PAINT[1]); turn(mb, [(.019, 1.54, .8), (.022, 1.60, 1), (.015, 1.68, .9)], IRONC, reg=PLASTER, n=14); [ring_rod(mb, (0, 0, 1.46+.016*i), .017, .005, '#A8432F', 12) for i in range(5)]
        with put(mb, 0, 0, 1.66): edge_blade(mb, [(0, .012), (.07, .040), (.13, .036), (.30, .001)], .009)
    else:
        rod(mb, (0, 0, 0), (0, 0, .92), .018, ash, .020, reg=W_PAINT[1]); seg(mb, R, (-.10, 0, .90), (.10, 0, .90), (.088, .088), '#77757C', .014); [seg(mb, R, (s_*.10, 0, .90), (s_*.118, 0, .90), (.10, .10), STEEL, .012) for s_ in (-1, 1)]; [ring_rod(mb, (0, 0, .10+.03*i), .021, .005, '#4A2A20', 12) for i in range(6)]
def p_weapon_rack(R, w=1.7, kinds=('spear', 'sword', 'axe', 'sword', 'hammer', 'sword', 'spear'), wood='#7A5030'):
    """Rastrelliera a muro con le armi in piedi: zoccolo con gli incavi, due traverse e montanti intagliati."""
    mb = MB(); box(mb, R, (0, -.20, .07), (w, .34, .14), wood, 0, bev=.018); box(mb, R, (0, -.20, .15), (w-.10, .22, .025), '#5E3C26', 0, bev=.006)
    for s_ in (-1, 1): box(mb, R, (s_*(w/2-.045), -.09, .72), (.09, .10, 1.36), wood, 2, bev=.018); soft(mb, (s_*(w/2-.045), -.09, 1.44), (.062, .062, .055), BRASS, 2, 0, 14, 9, reg=PLASTER); seg(mb, R, (s_*(w/2-.045), -.34, .14), (s_*(w/2-.045), -.12, .52), (.06, .06), wood, .012)
    for z in (.70, 1.24): box(mb, R, (0, -.10, z), (w-.06, .055, .075), tuple_hex(wood, 1.12), 0, bev=.012)
    n = len(kinds)
    for i, k in enumerate(kinds):
        x = -w/2+.16+(w-.32)*i/(n-1); [curve_seg(mb, R, (x+s_*.035, -.125, .70), (x+s_*.050, -.175, .705), (x+s_*.028, -.205, .73), (.014, .014), IRONC) for s_ in (-1, 1)]
        with put(mb, x, -.165, .165, R.uniform(-6, 6)): arm(mb, R, k)
    return mb
def p_shield(R, r=.34, cols=('#A8432F', '#E2CFA0'), kind=0):
    """Scudo tondo dipinto a spicchi, con umbone e bordo di ferro, appeso al muro."""
    mb = MB(); n = 8; K = 5; C = [hx(c) for c in cols]
    for i in range(n):
        a, c = 2*math.pi*i/n+.2*kind, 2*math.pi*(i+1)/n+.2*kind; V = [(0, -.085, 0)]; U = [uv(W_PAINT[i % len(W_PAINT)], .5, .1)]
        for q in (.5, 1.):
            for j in range(K+1): t = lerp(a, c, j/K); V.append((r*q*math.cos(t), -.085+.05*q*q, r*q*math.sin(t))); U.append(uv(W_PAINT[i % len(W_PAINT)], .1+.8*j/K, .1+.8*q))
        F_ = [(0, j+1, j+2) for j in range(K)]+[(j+1, K+2+j, K+3+j, j+2) for j in range(K)]
        with tint(mb, cols[i % len(cols)] if kind != 1 else cols[(i//2) % len(cols)]): mb.add(V, F_, U, [R.uniform(.86, 1.)]*len(V), smooth=True)
    ring_rod(mb, (0, -.034, 0), r, .017, IRONC, 40, 'y'); [soft(mb, ((r-.02)*math.cos(2*math.pi*i/16), -.055, (r-.02)*math.sin(2*math.pi*i/16)), (.012, .010, .012), BRASS, 2, 0, 8, 5, reg=PLASTER) for i in range(16)]
    ring_rod(mb, (0, -.085, 0), .088, .010, IRONC, 24, 'y'); soft(mb, (0, -.092, 0), (.076, .052, .076), STEEL, 2, 0, 18, 10, reg=PLASTER); return mb
def p_trade_rack(R, kind='forge', w=1.30, h=1.95, wood='#7A5232'):
    """Scaffale di mestiere: 'forge' ha lingotti, elmi, catene e barattoli di chiodi; 'wheel' ha mozzi, fasci di raggi, cerchioni e latte di vernice."""
    mb = MB(); d = .36; Z = [.14+(h-.30)*i/3 for i in range(4)]
    for sx in (-1, 1): [box(mb, R, (sx*(w/2-.03), y, h/2), (.06, .06, h), wood, 2, bev=.012) for y in (-.05, -d+.02)]; seg(mb, R, (sx*(w/2-.03), -.05, .20), (sx*(w/2-.03), -d+.02, h-.25), (.035, .035), wood, .008)
    for z in Z: [box(mb, R, (0, -.095-.112*i, z), (w-.04, .106, .030), tuple_hex(wood, R.uniform(.95, 1.2)), 0, bev=.006) for i in range(3)]
    box(mb, R, (0, -d/2, h), (w+.08, d+.06, .04), wood, 0, bev=.012); y = -.20; T = [z+.016 for z in Z]
    if kind == 'forge':
        for x, c in ((-.40, '#77757C'), (-.02, '#A9793C'), (.38, '#54525A')): [box(mb, R, (x+(-.055+.11*(i % 2) if q < 2 else 0), y, T[0]+.025+.050*q), (.098, .24, .046), c, 1, bev=.012) for q in range(3) for i in range(2 if q < 2 else 1)]
        for x, c in ((-.40, STEEL), (.02, '#77757C'), (.42, STEEL)):
            turn(mb, [(.125, 0, .7), (.130, .02, 1), (.124, .10, 1), (.100, .165, 1), (.055, .205, 1), (0, .216, .95)], c, (x, y, T[1]), reg=PLASTER, n=24, sm=1); ring_rod(mb, (x, y, T[1]+.022), .131, .011, BRASS, 28); box(mb, R, (x, y-.128, T[1]+.030), (.026, .016, .13), BRASS, 2, bev=.004); soft(mb, (x, y, T[1]+.222), (.018, .018, .022), BRASS, 2, 0, 10, 7, reg=PLASTER)
        for x in (-.36, .08): [ring_rod(mb, (x+R.uniform(-.012, .012), y+R.uniform(-.012, .012), T[2]+.012+.021*i), .115-.007*i, .011, IRONC, 22) for i in range(5)]
        for i in range(4): ring_rod(mb, (.34+.055*i, y+.02, T[2]+.075), .068, .012, '#54525A', 18, 'x')
        for i in range(5):
            x = -.46+.225*i; turn(mb, [(.062, 0, .8), (.068, .015, 1), (.066, .12, 1), (.060, .125, .7), (.056, .10, .5)], ('#A86A42', '#8A5A3E', '#7E8894')[i % 3], (x, y, T[3]), n=16); [rod(mb, (x+R.uniform(-.035, .035), y+R.uniform(-.035, .035), T[3]+.07), (x+R.uniform(-.06, .06), y+R.uniform(-.05, .05), T[3]+.175), .0045, IRONC, n=5) for _ in range(9)]
    else:
        for i in range(3): turn(mb, [(.075, 0, .7), (.080, .02, 1), (.105, .07, 1), (.112, .13, 1), (.098, .19, 1), (.072, .24, 1), (.034, .242, .6), (.030, .20, .4)], ('#A87444', '#8E6238', '#B88450')[i], (-.40+.39*i, y, T[0]), reg=W_PAINT[i % 2], n=22); ring_rod(mb, (-.40+.39*i, y, T[0]+.045), .096, .009, IRONC, 24); ring_rod(mb, (-.40+.39*i, y, T[0]+.205), .094, .009, IRONC, 24)
        for x in (-.30, .28): [rod(mb, (x-.24, y+.035*(j-1.5), T[1]+.022+.036*q), (x+.24, y+.035*(j-1.5), T[1]+.022+.036*q), .016, R.choice(('#B88450', '#A87444', '#C99660')), reg=W_PAINT[1], n=8) for q in range(3) for j in range(4)]; [ring_rod(mb, (x+s_*.15, y, T[1]+.058), .085, .008, ROPE, 18, 'x') for s_ in (-1, 1)]
        for i, c in enumerate(('#A8432F', '#3F6E9A', '#3F7A4E', '#D9A23A')): x = -.45+.30*i; turn(mb, [(.078, 0, .8), (.080, .010, 1), (.076, .020, 1), (.076, .150, 1), (.081, .158, 1), (.072, .160, .8), (.070, .135, .7)], '#77757C', (x, y, T[2]), reg=PLASTER, n=22); turn(mb, [(0, .137, 1), (.071, .137, 1)], c, (x, y, T[2]), reg=PLASTER, n=22); soft(mb, (x+.03, y-.076, T[2]+.115), (.016, .008, .045), c, 2, .1, 9, 7, reg=PLASTER)
        [ring_rod(mb, (-.30, y, T[3]+.014+.026*i), .150-.006*i, .012, IRONC, 28) for i in range(4)]; box(mb, R, (.26, y, T[3]+.065), (.46, .22, .13), '#8E3A2E', 0, bev=.010); [box(mb, R, (.26+.20*s_, y-.112, T[3]+.065), (.035, .012, .13), IRONC, 2, bev=.003) for s_ in (-1, 1)]; [rod(mb, (.10+.07*i, y-.02, T[3]+.12), (.12+.07*i, y+.03, T[3]+.21), .011, '#C99660', reg=W_PAINT[1], n=8) for i in range(5)]
    return mb
FURNITURE.update({'trade_rack_forge': p_trade_rack, 'trade_rack_wheel': lambda R: p_trade_rack(R, 'wheel'), 'weapon_rack': p_weapon_rack, 'shield_red': p_shield, 'shield_blue': lambda R: p_shield(R, .34, ('#3F6E9A', '#E2CFA0'), 1)})
@enrich('smithy')
def _(rm, R, F):
    relight(rm, 1.7); on_wall(rm, F, 'WallFront', p_weapon_rack(R), 5.45, out=.10)
    for t, z, c, k in ((2.95, 1.98, ('#A8432F', '#E2CFA0'), 0), (3.80, 2.05, ('#3F6E9A', '#D9A23A'), 1), (4.65, 1.98, ('#3F7A4E', '#E2CFA0'), 2)): on_wall(rm, F, 'WallRight', p_shield(R, .33, c, k), t, z, out=.02, solid=False)
    on_wall(rm, F, 'WallFront', p_trade_rack(R), 1.25, out=.10); over_lantern(rm, R, -.35, -.75, 3.15, .7, 2.6); rm.light('omni', (1.9, -.6, 2.0), '#DCE8F5', 2.6, 5.)
@enrich('keep_undercroft')
def _(rm, R, F):
    relight(rm, 1.7); rm.put(p_rug(R, 3.0, 1.9, ('#5E2F3A', '#C9A050', '#2F4E6A', '#D9C49A', '#7A3A3E')), 1.85, -1.85, 12, .004, solid=False)
    on_wall(rm, F, 'WallRight', p_weapon_rack(R, 2.1, ('spear', 'sword', 'axe', 'spear', 'sword', 'hammer', 'axe', 'spear')), 5.05, out=.08); [on_wall(rm, F, 'WallRight', p_shield(R, .34, c, k), t, 2.45, out=.03, solid=False) for t, c, k in ((4.85, ('#5E2F3A', '#C9A050'), 1), (5.65, ('#2F4E6A', '#D9C49A'), 0))]
    on_wall(rm, F, 'WallFront', p_bottle_lattice(R), 5.65, out=.10); on_wall(rm, F, 'WallFront', p_store_rack(R), 8.0, out=.10)
    for x, y in ((-2.55, .75), (.75, 2.45)): rm.put(p_candle_stand(R), x, y); rm.light('omni', (x, y, 1.75), '#FFC274', 3.0, 5.5, True)
    rm.put(p_strongbox(R), 3.95, 2.35, -72); rm.light('omni', (0, 0, 2.7), '#B9C8DC', 2.6, 8.)
@enrich('dyer')
def _(rm, R, F):
    relight(rm, 1.65); on_wall(rm, F, 'WallLeft', p_linen_shelf(R), 3.85, out=.03); rm.put(p_drying_pole(R, ('#D9A23A', '#C4402E', '#3E62B8', '#6E8E3A', '#9A4AA0'), 2.3, 1.35, 1.2), -1.05, -1.25, 0, 5.05, 'Base', False)
    rm.put(p_striped(R, 1.25, .80, ('#3650A8', CREAM, '#C4402E', '#D9A23A')), 1.20, -1.85, 0, solid=False); rm.put(p_wave_tub(R, '#2F6E9A', .32, .56), -.55, 1.35, 15); rm.light('omni', (.2, -.8, 3.6), '#F2EDE2', 7.5, 9.); rm.light('omni', (-.9, .75, 1.85), '#FFC98A', 4.2, 5.); rm.light('omni', (.35, -1.7, 2.2), '#FFDDB0', 4.2, 5.5)
@enrich('tower_house')
def _(rm, R, F):
    relight(rm, 1.1); rm.put(p_rug_round(R, 1.05, ('#2F5E6A', CREAM, '#A8432F', '#D9A23A')), .52, .25, 0, .02, solid=False); on_wall(rm, F, 'WallRight', p_wall_quilt(R), 3.55, 2.25, out=.05, solid=False)
    on_wall(rm, F, 'WallBack', p_drying_rail(R, 1.3), 1.85, 2.35, out=.05, solid=False); over_lantern(rm, R, .52, .25, 2.85, .55, 1.8, 4.); on_wall(rm, F, 'WallFront', p_store_shelf(R), 1.0, 1.55, out=.05, solid=False)
@enrich('tower_cellar')
def _(rm, R, F):
    rm.put(p_weights_table(R), -.25, -1.42, 180); on_wall(rm, F, 'WallFront', p_jar_shelves(R, 1.7), 2.45, 1.05, out=.05, solid=False); rm.put(p_striped(R, 1.7, 1.0, ('#2F6E7A', CREAM, '#C98A2E', '#8E3A2E', CREAM)), .05, -.05, 6, solid=False)
    on_wall(rm, F, 'WallRight', p_tapestry(R), 2.35, 2.05, out=.05, solid=False); over_lantern(rm, R, -.25, -1.15, 2.5, .45, 1.8, 3.6); rm.light('omni', (.2, .1, 1.9), '#CFE4EE', 1.8, 4.)
@enrich('nr_net_store')
def _(rm, R, F):
    relight(rm, 1.15); rm.put(p_net_table(R), -.55, .45); rm.put(p_flag_line(R, 2.4), -.4, -1.1, 0, 2.52, 'Base', False); on_wall(rm, F, 'WallFront', p_rope_shelf(R), 4.7, 1.35, out=.04, solid=False)
    on_wall(rm, F, 'WallBack', p_canvas_rolls(R), 3.72, out=.05); on_wall(rm, F, 'WallRight', p_coast_map(R), 2.85, 1.85, out=.05, solid=False)
    for x, y, d_, c in ((-1.75, -.55, .55, '#4E9A78'), (-1.45, -.80, .75, '#D98A4E'), (-1.95, -.90, .65, '#4E7EA0')): rm.put(p_glass_float(R, d_, .17, c), x, y, 0, 2.72, 'Base', False)
    rm.put(p_net_heap(R), 1.35, 1.05, 30, solid=False)
@enrich('marsh_smoke_hall')
def _(rm, R, F):
    relight(rm, 1.15); rm.put(p_striped(R, 2.5, 1.5, ('#A8432F', '#E2CFA0', '#3F7A78', '#D9A23A', '#E2CFA0')), -.15, -.45, 6, solid=False); rm.put(p_weights_table(R), -.20, -.30, 6); rm.put(p_wave_tub(R, '#3F6E9A', .32, .56), .95, -.05, 25)
    rm.put(p_fish_basket(R), -1.35, .95, 10); over_lantern(rm, R, -.2, -.3, 2.9, .6, 2.4)
@enrich('marsh_net_shop')
def _(rm, R, F):
    relight(rm, 1.1); rm.put(p_net_table(R), .75, -1.40, 180); rm.put(p_striped(R, 2.1, 1.2, ('#3F6E9A', '#E6D6A6', '#B0402E', '#E6D6A6', '#3F7A4E')), .75, -.62, 4, solid=False)
    on_wall(rm, F, 'WallFront', p_toy_boats(R), 1.85, 1.60, out=.04, solid=False); [rm.put(p_glass_float(R, d_, .15, c), x, y, 0, 2.30, 'Base', False) for x, y, d_, c in ((1.95, -.35, .35, '#4E9A78'), (2.20, -.55, .50, '#D98A4E'), (1.80, -.70, .45, '#4E7EA0'))]
@enrich('ev_mill_loft')
def _(rm, R, F):
    relight(rm, 1.35); on_wall(rm, F, 'WallBack', p_scroll(R, kind=1), 3.1, 2.20, out=.04, solid=False)
    [on_wall(rm, F, 'WallRight', p_kite(R, .5, a, b, i), 5.2-.55*i, 2.05+.12*(i % 2), out=.05, solid=False) for i, (a, b) in enumerate((('#EBDCB8', '#B8432F'), ('#E2CFA0', '#2F6E7A'), ('#EBDCB8', '#C98A2E')))]; rm.put(p_flag_line(R, 1.9), -.3, .55, 0, 2.62, 'Base', False); rm.put(p_striped(R, .95, 1.7, ('#3F7A5E', '#E2D2AE', '#B8432F', '#D9A64A')), -1.20, -1.85, 0, solid=False); over_lantern(rm, R, -.85, -.35, 3.0, .65, 2.4)
@enrich('cd_a_frame')
def _(rm, R, F):
    relight(rm, 1.1); rm.put(p_fur_hide(R), .1, -.30, 14, .004, solid=False); rm.put(p_armchair(R, '#4E6E4A', '#C98A2E'), 1.35, -.45, -72); on_wall(rm, F, 'WallFront', p_fur_rolls(R), 4.60, out=.48)
    on_wall(rm, F, 'WallFront', p_wall_quilt(R, 1.2, 1.0), 4.60, 2.05, out=.05, solid=False); over_lantern(rm, R, .15, -.35, 3.9, .95, 2.4)
@enrich('bell_ringer')
def _(rm, R, F):
    relight(rm, 1.65); on_wall(rm, F, 'WallFront', p_store_rack(R), 2.75, out=.05); rm.put(p_armchair(R, '#A8553A', '#E2CFA0'), .25, -.95, 150); on_wall(rm, F, 'WallLeft', p_coast_map(R), 3.75, 1.65, out=.05, solid=False)
    over_lantern(rm, R, -.1, -.35, 2.6, .45, 2.0, 4.5)
@enrich('marsh_fisher_cabin')
def _(rm, R, F):
    relight(rm, 1.05); rm.put(p_striped(R, 2.0, 1.4, ('#A8432F', '#E6DCC2', '#3F6E9A', '#E6DCC2', '#D9A23A')), -.20, -.20, 8, solid=False); rm.put(p_rudder_table(R), -.20, -.20, 8)
    on_wall(rm, F, 'WallRight', p_coast_map(R), 2.55, 1.60, out=.05, solid=False); [rm.put(p_glass_float(R, d_, .15, c), x, y, 0, 2.75, 'Base', False) for x, y, d_, c in ((.75, 1.35, .75, '#4E9A78'), (1.0, 1.10, .95, '#D98A4E'))]
