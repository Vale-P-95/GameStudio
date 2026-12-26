# Torre campanaria e mastio in rovina: base del campanile, camera del campanaro, sotterraneo, archivio nascosto.
def dome_half(rm, R, pr, z0, rise, col, close=.93, nu=40, nv=10):
    """Mezza cupola per gruppo: pr(gradi) = raggio della pianta. Ritorna la funzione punto(gradi, quota 0..1)."""
    P = lambda a, v: (lambda q: Vector((pr(a)*math.cos(q)*math.cos(math.radians(a)), pr(a)*math.cos(q)*math.sin(math.radians(a)), z0+rise*math.sin(q))))(v*close*math.pi/2)
    for a0, a1, g in ((0, 180, 'WallBack'), (180, 360, 'Ceiling')):
        with tint(rm.g[g], col): sheet(rm.g[g], lambda u, v: P(lerp(a0, a1, u), v), nu, nv, PLASTER, lambda u, v: lerp(.82, 1, v), lambda u, v: (tri_wave(u*2.4), .05+.9*v), flip=True)
    return P
def bell_base(R):
    rm = Room('bell_base'); r, h, zt, w = 2.45, 2.15, 3.85, '#6E4A30'; b = rm.g['Base']; B = ngon(r, 36); at = ringer(rm, r); lime = '#D9BE92'; poly_box(rm, B, 3.4)
    slate = ('#5C74A2', '#6880AC', '#4E6896', '#7488AE', '#5670A4'); fl_rings(b, R, B, [(0, .58, 9., ('#C9B48E', '#D2BE98'), S_PAINT[0])]+[(.58+.47*i, .58+.47*(i+1), .62, list(slate), S_PAINT[1 % len(S_PAINT)]) for i in range(5)]); rim(rm, R, B, w, '#D2B98C', .24)
    ring_rod(b, (0, 0, .012), .57, .018, '#A8946E', 36, reg=S_PAINT[0])
    for g, a0, a1 in (('WallBack', 0, 180), ('WallFront', 180, 360)):
        mb = rm.g[g]; radial_wall(mb, R, r, h, lime, a0, a1)
        with tint(mb, '#CDB083'):
            for _ in range(22):
                a = R.uniform(a0+5, a1-5)
                if 252 < a < 288 or 84 < a < 118: continue
                with on_in(mb, r+.02, a, R.uniform(.1, h-.4)): [stone(mb, R, -.3+.25*q, R.uniform(-.03, .03)+.17*(q % 2), R.uniform(.20, .28), .16, .05) for q in range(R.choice((2, 3)))]
        for i in range(11):
            with on_in(mb, r-.03, lerp(a0, a1, (i+.5)/11), h+.02): box(mb, R, (0, 0, .06), (math.pi*r/11+.06, .24, .22), w, bev=.03)
    P = dome_half(rm, R, lambda a: r, h+.10, zt-h, '#DCC59C', .84)
    for i in range(14):
        a = 360*(i+.5)/14; m = rm.g['WallBack' if a < 180 else 'Ceiling']; [seg(m, R, P(a, k/5)*1.-Vector((0, 0, .03)), P(a, (k+1)/5)-Vector((0, 0, .03)), (.13, .13), w) for k in range(5)]
    mc = rm.g['Ceiling']; q, zf = .52, P(0, 1).z-.02
    for s_ in (-1, 1): box(mc, R, (0, s_*q, zf), (2*q+.42, .20, .24), w, 1, bev=.03); box(mc, R, (s_*q, 0, zf+.01), (.20, 2*q+.42, .22), w, 1, bev=.03); box(mc, R, (0, s_*.27, zf+.16), (.74, .09, .12), '#8E6240', bev=.015); box(mc, R, (s_*.27, 0, zf+.16), (.09, .74, .12), '#8E6240', bev=.015)
    with tint(mc, '#2E2620'): quad(mc, [(-q, -q, zf+.30), (-q, q, zf+.30), (q, q, zf+.30), (q, -q, zf+.30)], PLASTER, .4)
    rm.put(p_bell_ropes(R, zf+.1, .78), 0, 0, 20, 0, 'Base', False)
    with on_in(rm.g['WallFront'], r-.02, 270): door_in(rm.g['WallFront'], R, 0, 1.05, 1.95, '#7E5434', stones='#D9C6A0')
    with on_in(rm.g['WallBack'], r-.03, 101): window_in(rm.g['WallBack'], R, 0, .92, .50, .98, w, sill='#E0D0AC', muntins=(0, 0))
    rm.put(p_curved_bench(R, r-.03, 150, 218), 0, 0); m = p_table(R, .66, .66, .46, '#8E6240'); turn(m, [(0, 0, .8), (.09, 0, .8), (.08, .09, 1), (.03, .13, 1), (.02, .18, .9), (0, .18, .9)], BRASS, c=(-.12, .05, .46), reg=PLASTER, n=16); ring_rod(m, (.13, .08, .475), .09, .016, '#C9A868', 16); rm.put(m, -1.15, .22, 20)
    at(p_clockwork(R), 63, .06); at(p_handbells(R), 24, .04, 1.25, 'WallBack', False); at(p_rope_coils(R), 143, .03, 1.62, 'WallBack', False); at(p_bell_moulds(R), 4, .62, rz=8)
    at(p_straw(R, 'broom'), 168, .05, 1.55, 'WallBack', False); at(p_wall_lantern(R), 122, .03, 1.62, 'WallBack', False); at(p_wall_lantern(R), 3, .03, 1.62, 'WallBack', False); at(p_wall_lantern(R), 236, .03, 1.62, 'WallFront', False)
    at(p_crate(R, .42, .30, None), 322, .46, rz=12); at(p_rope_coils(R, 2), 318, .03, 1.45, 'WallFront', False); at(p_basket(R, .22, .26, 'straw'), 240, .42)
    for x, y, z, e, l in ((-1.35, 1.55, 1.55, 1.35, 3.6), (2.05, .15, 1.55, 1.15, 3.4), (-1.15, -1.65, 1.55, .95, 3.2)): rm.light('omni', (x, y, z), '#FFB45E', e, l)
    rm.exits += [dict(to='outside', at=[0, 0, r-.15])]; rm.info = dict(size=[2*r, 2*r, 3.9], spawn=[0, .05, r-.80], cam='front'); return rm
def bell_ringer(R):
    rm = Room('bell_ringer'); A, h, w = 2.25, 2.75, '#7A5236'; b = rm.g['Base']; B = rect_poly(-A, A, -A, A); F = wall_frames(-A, A, -A, A); room_box(rm, -A, A, -A, A, 3.); teal = ('#3F7F7C', '#4A8C86', '#377370', '#52968E'); cream = '#E6D8B8'
    fl_planks(b, R, B, .22, ('#9A6A40', '#A87648', '#8C5E38', '#B08050'), 'x', 0, (1.4, 2.6)); rim(rm, R, B, w)
    beams_ceiling(rm, R, -A, A, -A, A, h, 3, w, ('#4A8C86',))
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz): wall_planks_in(mb, R, W, h, teal, pw=.19, mat_dark='#1E3A3A'); [box(mb, R, (W*k, -.02, h/2), (.055, .05, h-.1), cream, 1, bev=.008) for k in (.10, .22, .36, .64, .78, .90)]; frame_in(mb, R, W, h, 0, 2, w, .17)
    def shuttered(g, t, z=.98):
        x, y, rz, W = F[g]; mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            window_in(mb, R, t, z, .58, .80, w, arch=True, muntins=(1, 1))
            for s_ in (-1, 1):
                with put(mb, t+s_*.37, -.14, z, -s_*30): [box(mb, R, (s_*(.05+.085*i), 0, .38), (.08, .03, .76-.05*i), cream, 1, bev=.006) for i in range(3)]; [box(mb, R, (s_*.135, -.02, q), (.24, .016, .035), IRONC) for q in (.14, .58)]
    shuttered('WallLeft', 2.05); shuttered('WallRight', 2.0); shuttered('WallFront', 3.2)
    x, y, rz, W = F['WallBack']
    with put(rm.g['WallBack'], x, y, 0, rz): door_in(rm.g['WallBack'], R, 2.05, .92, 1.88, '#7A4E32', False, '#6A4630')
    on_wall(rm, F, 'WallBack', p_wind_dial(R), .98, 1.55, out=.06, solid=False); on_wall(rm, F, 'WallBack', p_pegs(R, .55, ((-.10, .22, .46, cream),)), .98, 1.02, out=.05, solid=False)
    on_wall(rm, F, 'WallBack', p_ladder(R, h, .44, .42), 3.15, out=.06); m = p_iron_stove(R, h-.1); kettle(m, R, 0, -.02, .80); on_wall(rm, F, 'WallBack', m, 4.02, out=.42)
    rm.put(p_drawer_bunk(R), -A+.52, .92, 0)
    rm.put(p_flag_basket(R), 1.72, .82); rm.put(p_spyglass(R), 1.55, -.18, -20); rm.put(p_timer_desk(R), -1.35, -1.62, 180); rm.put(p_stool(R, .17, .40, '#8E5C36'), -.45, -1.35)
    rm.put(p_rug_round(R, .92, (NAVY, cream, '#3A548C')), .35, -.30, 0, .003, solid=False)
    zr = h+.02; rm.put(p_bell_ropes(R, zr, .80), .10, .10, 15, 0, 'Base', False); mc = rm.g['Ceiling']; ring_rod(mc, (.10, .10, h-.06), .26, .055, '#9A6A40', 24, reg=W_PAINT[1]); [box(mc, R, (.10+s_*.36, .10, h-.05), (.14, 2*A, .16), w, 1, bev=.02) for s_ in (-1, 1)]
    on_wall(rm, F, 'WallLeft', p_straw(R, 'broom'), 1.05, 1.70, out=.06, solid=False); on_wall(rm, F, 'WallRight', p_wall_lantern(R), 3.05, 1.60, out=.06, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 2.80, 1.62, out=.06, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 1.75, 1.60, out=.06, solid=False)
    on_wall(rm, F, 'WallRight', p_shelf(R, .9, 2, .20, .32, HONEY, fill_bottles), .72, 1.35, out=.02, solid=False); on_wall(rm, F, 'WallFront', p_trunk(R, .80, .46, .48, '#3F7F7C'), .75, out=.32)
    for x, y, z, e, l in ((A-.25, -.85, 1.5, 2.3, 4.0), (.52, A-.25, 1.5, 2.3, 4.0), (-1.35, -1.55, 1.15, 1.5, 3.0)): rm.light('omni', (x, y, z), '#FFB45E', e, l)
    rm.light('omni', (1.72, 1.62, .45), '#FF8A3A', 1.2, 2.4, True)
    rm.exits += [dict(to='outside', at=[-A+2.05, 0, -A+.18])]; rm.info = dict(size=[2*A, 2*A, h], spawn=[-.20, .05, -1.30], cam='corner'); return rm
def keep_undercroft(R):
    rm = Room('keep_undercroft'); X, Y, zs, rise = 5., 3.6, 1.95, 2.10; b = rm.g['Base']; B = rect_poly(-X, X, -Y, Y); F = wall_frames(-X, X, -Y, Y); grey = ('#8C8278', '#7E766E', '#988E82', '#746C68', '#A09686'); w = '#5E4434'; room_box(rm, -X, X, -Y, Y, 4.)
    fl_slabs(b, R, B, .95, ('#66768A', '#728296', '#5A6A80', '#7E8A98'), .30, .045); under(b, B, '#3E3C40'); rim(rm, R, B, w, '#7E766E', .26)
    top = lambda u: zs+rise*math.sqrt(max(0, 1-((u-Y)/Y)**2)); gates = [(1.85, 0, 1.15, 1.72, 1.), (4.45, 0, 1.15, 1.72, 1.), (7.05, 0, 1.15, 1.72, 1.)]; bx, bw, bh = 2*Y-1.75, 1.15, 1.75
    for g, (x, y, rz, W) in F.items():
        mb = rm.g[g]
        with put(mb, x, y, 0, rz):
            if g in ('WallLeft', 'WallRight'): block_wall(mb, R, W, zs+rise, grey, [(W-bx, 0, bw+.25, bh+.1, 1.)] if g == 'WallRight' else (), .52, .26, .045, top=top, back='#5A524C')
            else: block_wall(mb, R, W, zs+.06, grey, gates if g == 'WallBack' else (), .52, .26, .045, back='#5A524C')
            if g == 'WallBack':
                for i, (gx, gz, gw, gh, k) in enumerate(gates):
                    with put(mb, gx, 0, 0): recess(mb, R, gw, gh, .75, 1., 0., '#4E4640', .16, grey[:3], .22, .40)
                    if i != 1: merge(mb, p_iron_gate(R, gw-.04, gh), gx, .10, 0)
                with put(mb, 4.45, 0, 0): rubble(mb, R, 0, .30, .9, .6, 9, grey, .22)
            if g == 'WallRight':
                with put(mb, W-bx, 0, 0): recess(mb, R, bw+.1, bh, .9, 1., 0., '#C9B48E', .20, grey[:3], .10, .45, trim=False); [stone(mb, R, s_*(.62+R.uniform(-.06, .10))-.14, .1+.24*i, R.uniform(.26, .42), .23, .22) for i in range(7) for s_ in (-1, 1)]; [stone(mb, R, -.60+.27*i, bh-.05+.14*math.sin(i*.8), .30, .24, .20) for i in range(5)]
    x_vault(rm, R, X, Y, zs, rise, grey, .56, 9, back='#5A524C'); xs = (-X+.16, -1.85, .75, 3.35, X-.16); x_ribs(rm, R, xs, Y, zs, rise, ('#A0968A', '#8E857A'), .34, .22)
    for x in xs:
        for s_, g in ((1, 'WallBack'), (-1, 'WallFront')):
            turn(rm.g[g], [(0, 0, .6), (.32, 0, .7), (.32, .16, .9), (.24, .26, .85), (.22, .9, 1), (.22, 1.55, 1), (.25, 1.60, .9), (.34, 1.88, 1), (.35, 2.0, .9), (0, 2.0, .8)], '#968C80', c=(x, s_*(Y-.05), 0), reg=S_PAINT[0], n=16); rm.box((x-.24, min(s_*Y, s_*(Y-.30)), 0), (x+.24, max(s_*Y, s_*(Y-.30)), 2.))
    sx, y0, y1, lz = -X+.62, 2.55, -1.15, 2.55; p0, p1 = Vector((sx, y0, 0)), Vector((sx, y1, lz)); v = p1-p0; n = 13                         # scala verso la botola, lungo la parete di sinistra
    for s_ in (-1, 1): seg(b, R, p0+Vector((s_*.48, .05, .02)), p1+Vector((s_*.48, 0, -.10)), (.09, .26), w)
    for i in range(n): box(b, R, tuple(p0+v*(i+.7)/n+Vector((0, 0, .03))), (.94, .30, .06), R.choice(('#7E5E44', '#8A684C', '#72543C')), 1, bev=.012)
    for i in range(6): q = p0+v*(i+.3)/6+Vector((.50, 0, 0)); rod(b, q, q+Vector((0, 0, .92)), .018, IRONC, n=8)
    rod(b, p0+v*.05+Vector((.50, 0, .92)), p1+Vector((.50, 0, .92)), .024, IRONC, n=8); rm.info['ramp'] = [tuple(p0), tuple(p1), .90]
    box(b, R, (sx, y1-.55, lz-.06), (1.10, 1.14, .10), '#7E5E44', 1, bev=.02); [box(b, R, (sx+s_*.45, y1-1.02, lz/2-.06), (.14, .14, lz-.12), w, 1, bev=.02) for s_ in (-1, 1)]; box(b, R, (sx+.45, y1-.10, lz/2-.06), (.14, .14, lz-.12), w, 1, bev=.02); rm.box((sx-.56, y1-1.12, lz-.14), (sx+.56, y1+.02, lz)); rm.box((sx+.50, y1-1.12, lz), (sx+.56, y1, lz+1.)); rm.box((sx-.56, y1-1.18, lz), (sx+.56, y1-1.12, lz+1.))
    [rod(b, (sx+.52, y1-1.08+.5*i, lz), (sx+.52, y1-1.08+.5*i, lz+.92), .018, IRONC, n=8) for i in range(3)]; rod(b, (sx+.52, y1-1.08, lz+.92), (sx+.52, y1, lz+.92), .024, IRONC, n=8)
    zc = zs+rise*math.sqrt(1-((y1-.55)/Y)**2)-.30; wl = rm.g['WallLeft']; o = wl.M.copy(); wl.M = o @ Matrix.Translation((sx, y1-1.0, zc)) @ Matrix.Rotation(math.pi/2, 4, 'X'); view(wl, .92, .92, 3); wl.M = o
    for s_ in (-1, 1): box(wl, R, (sx+s_*.52, y1-.54, zc), (.14, 1.16, .18), w, 1, bev=.02); box(wl, R, (sx, y1-.54+s_*.52, zc), (1.16, .14, .18), w, 1, bev=.02)
    m = p_trapdoor(R, .88, w); o = wl.M.copy(); wl.M = o @ Matrix.Translation((sx+.62, y1-.54, zc-.42)) @ Matrix.Rotation(math.radians(-100), 4, 'Y'); merge(wl, m, 0, 0, 0); wl.M = o; chain(wl, [(sx+.60, y1-.98, zc-.05), (sx+.60, y1-.98, zc-.85)])
    rm.put(p_covered_well(R), -.55, .55); rm.put(p_ruin_table(R), 1.85, -1.75, 12); rm.put(p_fallen_bench(R), 2.05, -2.72, 6); rm.put(p_candle_stand(R), 3.55, -.55); rm.put(p_helmets(R), -2.55, 2.65); rm.put(p_broken_casks(R), 3.10-.95, 2.75)
    m = p_trunk(R, .95, .55, .58, '#5E4030'); rm.put(m, 1.05, 2.85, 4); on_wall(rm, F, 'WallRight', p_torn_banner(R), 3.75, 2.95, out=.05, solid=False); rubble(b, R, X-.75, Y-1.85+.9, .9, .7, 9, grey, .26); rubble(b, R, X-.55, -Y+.7, 1.3, 1.1, 18, grey, .32); rubble(b, R, -2.6, -Y+.45, 1.1, .7, 10, grey, .26)
    for x, y, q, s_ in ((X-.45, .55, 7, 1.2), (-4.6, 3.1, 5, .9), (.35, -3.0, 6, 1.), (4.2, -2.35, 6, 1.1), (-3.1, -1.4, 4, .8)): rm.put(p_mushroom_tuft(R, q, s_), x, y, solid=False)
    for x, y, a, c in ((.5, 1.75, 1.6, .9), (2.9, .75, 1.3, .8), (-1.6, -1.7, 1.8, 1.)): puddle(b, R, x, y, a, c)
    for _ in range(26): grass(b, R, R.uniform(-4.6, 4.6), R.choice((-1, 1))*R.uniform(2.2, 3.4), 9, .16)
    on_wall(rm, F, 'WallBack', p_wall_lantern(R), 3.15, 1.62, out=.26, solid=False); on_wall(rm, F, 'WallBack', p_wall_lantern(R), 8.35, 1.62, out=.26, solid=False); on_wall(rm, F, 'WallFront', p_wall_lantern(R), 6.85, 1.62, out=.26, solid=False)
    for x, y, z, e, l in ((-1.85, 3.0, 1.55, 2.8, 5.), (3.35, 3.0, 1.55, 2.6, 5.), (3.55, -.55, 1.65, 2.0, 4.2), (-1.85, -3.0, 1.55, 2.2, 4.6)): rm.light('omni', (x, y, z), '#FFB45E', e, l)
    rm.exits += [dict(to='outside', at=[sx, lz, -(y1-.34)]), dict(to='keep_archive', at=[X-.15, 0, -(Y-1.75)])]; rm.info.update(size=[2*X, 2*Y, 4.05], spawn=[-3.0, .05, 1.0], cam='corner', sky=2.4); return rm
def keep_archive(R):
    rm = Room('keep_archive'); ap, h, rise = 3.0, 2.45, 1.75; r = ap/math.cos(math.pi/8); W = 2*r*math.sin(math.pi/8); b = rm.g['Base']; B = ngon(r, 8, .5); poly_box(rm, B, 3.); lime = ('#E6D8B6', '#DCCCA8', '#EEE2C4', '#D4C39E'); gold = '#D2A64A'; at = ringer(rm, ap)
    ter, grn, ivo = ('#B4633E', '#A85836', '#C07048'), ('#3F7A56', '#366C4C', '#4A8860'), ('#EADDBC', '#E0D0AA'); S = S_PAINT[0]
    fl_rings(b, R, B, [(0, .55, 1.2, grn, S), (.55, .78, .22, ivo, S), (.78, 1.08, .30, ter, S), (1.08, 1.20, .16, ivo, S), (1.20, 1.42, .24, grn, S), (1.42, 1.66, .16, ivo, S), (1.66, 1.92, .30, ter, S), (1.92, 2.04, .16, ivo, S), (2.04, 2.28, .26, grn, S), (2.28, 2.40, .16, ivo, S), (2.40, 3.4, .42, ter, S)]); rim(rm, R, B, '#C9B48E', '#D9C8A2', .24)
    for i in range(72):                                                                             # fregio di spighe nell'anello chiaro
        a = 2*math.pi*i/72; o = b.M.copy(); b.M = o @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((1.54, 0, .006)); [soft(b, (s_*.035, 0, 0), (.055, .030, .006), gold, 2, 0, 7, 4) for s_ in (-1, 1)]; b.M = o
    kinds = ('books', 'scrolls', 'flat', 'scrolls', 'tablets', 'books')
    for i in range(8):
        d = 45*i; mb = rm.g['WallBack' if 0 <= d <= 180 else 'WallFront']; nic = [] if d == 270 else [(0, .14, .72, 1.95, 1.55)] if d in (225, 315) else [(-.52, .14, .72, 1.95, 1.55), (.52, .14, .72, 1.95, 1.55)]
        with on_in(mb, ap, d):
            block_wall(mb, R, W+.02, h, lime, nic+([(0, 0, 1.25, 1.95, 1.)] if d == 270 else []), .46, .24, .02, x0=-W/2-.01, back='#B8A682')
            for nx, nz, nw, nh, k in nic:
                with put(mb, nx, 0, nz):
                    recess(mb, R, nw, nh, .34, k, 0., '#A8895E', .50, ('#F0E4C8', '#E6D8B8'), .09, .70); box(mb, R, (0, -.06, -.05), (nw+.22, .20, .10), '#EADFC4', bev=.015)
                    for q in range(4):
                        z_ = .02+.41*q; box(mb, R, (0, .16, z_), (nw-.01, .30, .030), '#7A5236', 0, bev=.004)
                        with put(mb, 0, .30, z_+.016): fill_archive(mb, R, (nw-.05)*(1 if q < 3 else .72), .36 if q < 3 else .30, R.choice(kinds))
            for z, t, p in ((h-.05, .12, .14), (h-.20, .05, .07)): box(mb, R, (0, -p/2, z), (W+.05, p, t), '#F0E6CC', bev=.015)
            box(mb, R, (0, -.05, .07), (W+.02, .10, .14), '#D2C09A', bev=.012) if d != 270 else None
            if d == 270:
                recess(mb, R, 1.15, 1.85, .9, 1., 0., '#4E4640', .12, None, .1, .35, trim=False); [stone(mb, R, s_*(.62+R.uniform(-.05, .12))-.14, .05+.24*j, R.uniform(.24, .40), .23, .22) for j in range(8) for s_ in (-1, 1)]; [stone(mb, R, -.62+.27*j, 1.82+.12*math.sin(j*.9), .30, .22, .20) for j in range(5)]
    for i in range(8):
        a = math.radians(22.5+45*i); g = 'WallBack' if 0 < 22.5+45*i < 180 else 'WallFront'; turn(rm.g[g], [(0, 0, .7), (.15, 0, .8), (.15, .12, 1), (.10, .18, .9), (.085, .5, 1), (.08, h-.42, 1), (.10, h-.36, .9), (.15, h-.22, 1), (.15, h-.12, 1), (0, h-.12, .9)], '#EADFC4', c=((r-.10)*math.cos(a), (r-.10)*math.sin(a), 0), reg=S, n=14)
    pr = lambda a: ap/math.cos(math.radians((a+22.5) % 45-22.5)); P = dome_half(rm, R, pr, h, rise, '#2E4684', 1., 48, 12)
    for i in range(16):
        a = 22.5*i; m = rm.g['WallBack' if a <= 180 else 'Ceiling']; tube(m, [P(a, k/8)-Vector((0, 0, .015)) for k in range(9)], .030 if i % 2 else .020, col=gold, n=7, reg=PLASTER)
    for _ in range(230):
        a, v_ = R.uniform(0, 360), R.random()**1.2*.92; p = P(a, v_); nrm = (Vector((0, 0, h))-p).normalized(); star(rm.g['WallBack' if a < 180 else 'Ceiling'], p+nrm*.022, R.choice((.022, .030, .042)), '#E8C25E', nrm)
    turn(rm.g['Ceiling'], [(0, -.10, 1), (.10, -.09, 1), (.17, -.04, .9), (.20, .02, .8)], gold, c=(0, 0, h+rise), reg=PLASTER, n=20)
    rm.put(p_reading_stand(R), 0, .15, 0, 0, 'Base', False)
    for k in range(10):
        a = math.radians(-55+290*k/9); x, y = .98*math.cos(a), .98*math.sin(a)+.15; rm.box((x-.20, y-.20, 0), (x+.20, y+.20, .46))
    rm.box((-.42, -.27, 0), (.42, .57, .9)); m = MB(); cup(m, 0, 0, 0, '#5E6468', 1.2); rm.put(m, -.93, .22, 0, .455, solid=False)
    def throw(u, v):                                                                                # coperta di traverso sulla panca: segue il cuscino e ricade fuori
        t = math.radians(lerp(196, 226, u)+1.5*math.sin(v*7)); q = min(v/.62, 1); rr = .80+.41*q+.03*max(0, v-.62); z_ = .345+.13*(1-abs(2*q-1)**5)+.012+.006*math.sin(u*11+v*5) if v < .62 else .357-(v-.62)*.78
        return Vector(((rr+.012*math.sin(u*14)*max(0, v-.55))*math.cos(t), (rr+.012*math.sin(u*14)*max(0, v-.55))*math.sin(t)+.15, z_))
    with tint(b, '#C8553E'): [sheet(b, throw, 22, 26, PLASTER, lambda u, v: (.62+.38*(int(u*7) % 2))*(.78+.22*(int(v*10) % 2)), flip=fl) for fl in (True, False)]
    lad = p_rolling_ladder(R, ap-.30, -14, 38); rm.put(lad, 0, 0, 0, 0, 'Base', False)
    for k in range(7): a = math.radians(-14+52*(k+.5)/7); q = ap-.62; rm.box((q*math.cos(a)-.26, q*math.sin(a)-.24, 0), (q*math.cos(a)+.26, q*math.sin(a)+.24, 1.0+.1*k))
    at(p_trunk(R, .92, .54, .60, '#8A4A34'), 62, .50)
    lamps = ((112, .52), (203, .50), (337, .50), (158, .48)); [at(p_oil_lamp(R), d, q) for d, q in lamps]
    for d in (45, 135): at(p_wall_lantern(R), d, .02, 1.62, 'WallBack', False)
    rubble(b, R, -.55, -ap+.40, .7, .5, 9, lime, .20); rubble(b, R, .75, -ap+.35, .5, .5, 6, lime, .18); rm.put(p_mushroom_tuft(R, 4, .8), -1.15, -ap+.62, solid=False); [grass(b, R, x_, -ap+.30, 8, .15) for x_ in (-.75, .70, .95)]; at(p_straw(R, 'broom'), 22.5, .16, 1.75, 'WallBack', False)
    for d, q in lamps[:3]: a = math.radians(d); rm.light('omni', ((ap-q)*math.cos(a), (ap-q)*math.sin(a), 1.42), '#FFB45E', 2.0, 4.6)
    rm.light('omni', (0, .15, 2.1), '#FFB45E', 1.3, 4.6)
    rm.exits += [dict(to='keep_undercroft', at=[0, 0, ap-.10])]; rm.info = dict(size=[2*ap, 2*ap, h+rise], spawn=[0, .05, ap-.85], cam='front'); return rm
ROOMS.update(tithe_barn=tithe_barn, barn_cellar=barn_cellar, cooperage=cooperage, gate_room=gate_room, bell_base=bell_base, bell_ringer=bell_ringer, keep_undercroft=keep_undercroft, keep_archive=keep_archive)
