"""Giro di arricchimento (Valerio, 22/12/2026): stanze gia' unite che avevano pavimenti o pareti vuoti ricevono altri arredi e materiali, senza toccare la loro pianta."""
def enrich(name):
    """Decoratore: fn(rm, R, F) aggiunge arredi alla stanza gia' costruita."""
    def deco(fn):
        base = ROOMS[name]
        def f(R): rm = base(R); w, d = rm.info['size'][:2]; fn(rm, random.Random(name+'+'), wall_frames(-w/2, w/2, -d/2, d/2)); return rm
        ROOMS[name] = f; return fn
    return deco
@enrich('inn_cellar')
def _(rm, R, F):
    X, Y = 4.2, 3.0; b = rm.g['Base']; rm.put(p_cask_pyramid(R), -3.25, -2.25, 90); rm.put(p_cask_table(R), -.55, -1.95, 10); rm.put(p_stool(R, .17, .42, '#7A4A2E'), -1.22, -2.05, 20); rm.put(p_stool(R, .17, .42, '#8A5A36'), .08, -2.30, 70); rm.put(p_candle_stand(R), -1.55, -2.62)
    on_wall(rm, F, 'WallFront', p_store_rack(R, 1.15, 1.75, 4, 1), 3.2, out=.05); on_wall(rm, F, 'WallFront', p_provisions_rack(R, 1.5), 1.35, 1.15, out=.05, solid=False); on_wall(rm, F, 'WallFront', p_sack_pile(R, (3, 2), '#C6A878'), 1.25, out=.42); on_wall(rm, F, 'WallFront', p_big_jar(R, .85, .28, '#6E5A7A'), 6.9, out=.36); on_wall(rm, F, 'WallFront', p_big_jar(R, .68, .24, '#A8553A'), 7.45, out=.32)
    straw_litter(b, R, -3.9, -2.2, -2.8, -1.4, 130, .008); m = MB(); puddle(m, R, -2.35, .55, .55, .34); rm.put(m, 0, 0, 0, .006, solid=False)
    on_wall(rm, F, 'WallFront', p_wall_lantern(R), 4.35, 1.80, out=.04, solid=False); rm.light('omni', (-.15, -2.62, 1.70), '#FFB45E', 2.4, 4.4); rm.light('omni', (-.55, -1.90, 1.10), '#FFB45E', 1.7, 3.4)
    rm.open = [(Matrix.Translation((0, .9, 3.05)) @ Matrix.Rotation(math.pi/2, 4, 'X'), 3.4, 1.8)]; rm.info['sky'] = .55      # chiarore freddo diffuso sotto la volta, come nella tavola 7
@enrich('inn_landing')
def _(rm, R, F):
    on_wall(rm, F, 'WallFront', p_console(R), 5.95, out=.03); on_wall(rm, F, 'WallFront', p_tapestry(R, 1.0, .82), 5.95, 2.10, out=.03, solid=False); on_wall(rm, F, 'WallFront', p_trunk(R, .85, .46, .50, '#3F6E70', IRONC, BRASS), 2.0, out=.32); on_wall(rm, F, 'WallFront', p_cloaks(R, .9), 2.0, 1.72, out=.04, solid=False)
    rm.put(p_laundry_cart(R, ('#7E5A8E', '#E2D2AE', '#8E8E92')), .55, -1.18, 8); rm.put(p_rug_round(R, .48, ('#6E3A5A', '#D9C08A', '#3F6E70')), 3.25, -.10, 0, .008, solid=False)
    for x, y, s in ((-2.32, 1.50, .85), (1.22, 1.52, .75), (3.92, -1.48, 1.0)): m = MB(); plant(m, R, 0, 0, 0, s); rm.put(m, x, y)
    m = MB(); [painted_plate(m, R, x, z, .125, a, b_, c) for x, z, a, b_, c in ((-.30, 0, '#E6D8B0', '#7E5A8E', '#C9973E'), (0, .10, '#DCE0D2', '#3F6E70', '#C9683A'), (.30, 0, '#E6CE94', '#7E5A8E', '#3F6E70'))]; on_wall(rm, F, 'WallLeft', m, 1.0, 1.85, .03, False)
@enrich('barn_cellar')
def _(rm, R, F):
    b = rm.g['Base']; on_wall(rm, F, 'WallRight', p_store_rack(R, .95, 1.70, 4, 2), 3.92, out=.05); rm.put(p_handcart(R, None, 2), .15, -1.25, 24); on_wall(rm, F, 'WallFront', p_sack_pile(R, (4, 3, 2), '#C9B088'), 2.2, out=.52); on_wall(rm, F, 'WallFront', p_store_rack(R, 1.10, 1.70, 4, 0), 5.75, out=.05); on_wall(rm, F, 'WallFront', p_hanging_food(R, 1.6, ('onion', 'garlic', 'herb', 'ham', 'onion', 'herb')), 3.7, 2.02, out=.05, solid=False)
    straw_litter(b, R, -2.9, 1.2, -1.9, -.4, 210, .008); rm.put(p_basket(R, .24, .28, '#C9683A'), -1.05, -1.55); rm.put(p_barrel(R, .24, .60), -2.95, -.72); m = MB(); [pumpkin(m, R, x, y, 0, s, c) for x, y, s, c in ((0, 0, .17, '#D6762C'), (.30, .10, .14, '#C9862E'), (.12, -.26, .12, '#B8A04A'))]; rm.put(m, -.95, .92, solid=False)
@enrich('tithe_barn')
def _(rm, R, F):
    b = rm.g['Base']; rm.put(p_handcart(R, None, 2), 3.55, -.30, -18); on_wall(rm, F, 'WallFront', p_sack_pile(R, (4, 3, 2), '#D3BC8E', '#A8432F'), 8.0, out=.60); on_wall(rm, F, 'WallFront', p_scale_bench(R), 1.75, out=.40); on_wall(rm, F, 'WallFront', p_barn_tools(R, 2.0), 10.4, .05, out=.05, solid=False); on_wall(rm, F, 'WallFront', p_wicker_cage(R, .95, .30, '#C79A5E'), 9.1, out=.42)
    m = MB(); hay(m, R, 1.3, .9, .55, 320); rm.put(m, -3.35, -2.35, 10); straw_litter(b, R, -4.2, 4.6, -2.7, .6, 620, .008); [rm.put((lambda m: (sheaf(m, R, 0, 0, 0, 1.), m)[-1])(MB()), x, y, a) for x, y, a in ((1.40, -2.70, 0), (1.72, -2.62, 40))]
    m = MB(); [pumpkin(m, R, x, y, 0, s, c) for x, y, s, c in ((0, 0, .20, '#D6762C'), (.36, .06, .16, '#C9862E'), (.16, -.30, .15, '#B8A04A'), (.52, -.22, .13, '#D6762C'))]; rm.put(m, 1.15, -1.05)
    rm.exits[0]['lontano'] = 1.9                                                                       # la telecamera sta 2,4 m dietro chi entra: deve restare lontana dal portone
@enrich('gate_room')
def _(rm, R, F):
    rm.put(p_rug(R, 2.2, 1.5, ('#A8453A', '#D9C08A', '#5F7A42', '#C9973E', '#7E342C')), -.45, -.35, -8, .010, solid=False); on_wall(rm, F, 'WallFront', p_desk(R), 1.70, out=.30); on_wall(rm, F, 'WallFront', p_plain_map(R, .42), 2.55, 1.05, out=.03, solid=False) if False else on_wall(rm, F, 'WallFront', p_notice_board(R, .95, .68), 1.25, 1.55, out=.05, solid=False)
    on_wall(rm, F, 'WallFront', p_trunk(R, .85, .50, .52, '#5F7A42', IRONC, BRASS), 4.75, out=.36); on_wall(rm, F, 'WallFront', p_shelf(R, 1.0, 2, .24, .36, '#8A5A36', fill_tavern), 4.75, 1.25, out=.06, solid=False); on_wall(rm, F, 'WallLeft', p_torn_banner(R, .70, 1.20, '#A8453A'), 3.45, 1.95, out=.05, solid=False) if False else None
    rm.put(p_rug_round(R, .46, ('#5F7A42', '#D9C08A', '#A8453A')), 2.35, .55, 0, .010, solid=False); m = MB(); plant(m, R, 0, 0, 0, .8); rm.put(m, 2.95, -1.75)
def bay_gate(mb, R, t0, t1, h, cols, seed=0, bar=False):
    """Portone di assi a due ante chiuse tra due montanti, con traverse, cerniere di ferro e sopraluce a vetri. In coordinate di parete."""
    w, c, zt = t1-t0, (t0+t1)/2, 1.95; n = max(4, 2*round(w/.36)); box(mb, R, (c, .15, zt/2), (w+.3, .03, zt+.1), '#2E241E', 2)
    for i in range(n): box(mb, R, (t0+w*(i+.5)/n, .085+R.uniform(-.006, .006), zt/2+R.uniform(-.012, .006)), (w/n-.010, .055, zt-.03), R.choice(cols), 2, bev=.010)
    for s_ in (-1, 1):
        x0, x1 = (t0+.03, c-.015) if s_ < 0 else (c+.015, t1-.03); m = (x0+x1)/2; lw = x1-x0
        for z in (.30, 1.05, 1.74): box(mb, R, (m, .035, z), (lw, .045, .13), cols[0], 0, bev=.010)
        a, b_ = (x0+.06, x1-.06) if s_ > 0 else (x1-.06, x0+.06)
        for z0, z1 in ((.37, .98), (1.12, 1.67)): seg(mb, R, (a, .036, z1), (b_, .036, z0), (.10, .040), cols[1], .008)
        for z in (.42, 1.62):
            e = x0 if s_ < 0 else x1; box(mb, R, (e-s_*lw*.36, .050, z), (lw*.72, .016, .055), IRONC, bev=.004); [soft(mb, (e-s_*lw*(.08+.19*i), .036, z-.012), (.028, .020, .028), '#6A6866', 2, 0, 8, 5) for i in range(4)]
        ring_rod(mb, (c+s_*.13, .000, 1.02), .060, .009, IRONC, 16, 'y'); soft(mb, (c+s_*.13, .006, 1.065), (.045, .035, .045), IRONC, 2, 0, 9, 6)
    if bar:
        seg(mb, R, (t0+.05, -.045, .74), (t1-.05, -.045, .75), (.085, .085), '#A67A4A', .015)
        for x in (t0+w*.22, t1-w*.22): box(mb, R, (x, -.020, .70), (.06, .15, .03), IRONC, bev=.004); box(mb, R, (x, -.095, .755), (.06, .018, .12), IRONC, bev=.004)
    box(mb, R, (c, .05, zt+.05), (w, .16, .12), cols[0], 0, bev=.020); z0 = zt+.11; hh = h-.17-z0
    with put(mb, c, .10, z0): view(mb, w-.02, hh, seed)
    k = max(3, round(w/.42)); [box(mb, R, (t0+w*i/k, .065, z0+hh/2), (.045, .05, hh), cols[1], 2, bev=.008) for i in range(k+1)]
def close_front(rm, R, F, xs, h, cols, door):
    """Chiude il lato aperto di una tettoia: un portone per ogni campata tra i montanti xs, sprangato dove non si passa."""
    x, y, rz, w = F['WallFront']; mb = rm.g['WallFront']; rm.open = []; rm.info_sky = 2.4
    with put(mb, x, y, 0, rz):
        for i, (a, b_) in enumerate(zip(xs, xs[1:])): bay_gate(mb, R, x-b_+.04, x-a-.04, h, cols, i, i != door)
@enrich('smithy')
def _(rm, R, F): close_front(rm, R, F, (-3.3, -.9, 1.3, 3.3), 2.75, ('#6E4C34', '#7E583C', '#624430', '#8A6242'), 1)
@enrich('cartwright')
def _(rm, R, F): close_front(rm, R, F, (-3.9, -1.35, 1.35, 3.9), 2.7, ('#8E6238', '#A3A2A0', '#959492', '#AEACA8'), 0)
