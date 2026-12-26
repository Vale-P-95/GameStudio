# Interni di Cedar Deep, montaggio: stanza del registro (piano alto della casa alta), dormitorio e corderia (le due case tonde sui cedri).
# I pezzi stanno nei file 50-56. Le case tonde hanno raggio 3,75 m dentro: poco piu' del guscio di fuori, la porta e' un passaggio.
C57_R, C57_H, C57_TOP = 3.75, 2.55, 2.35
C57_MOSS = ('#7A5236', '#6E4A30', '#865C3C', '#745034')                                              # tronchi scuri del dormitorio
C57_TEAL = ('#6A8480', '#5E7874', '#76908A', '#546E6A')                                              # assi verde petrolio scolorite della corderia


def c57_sag(w):
    """Distanza dal muro tondo a cui un pezzo dritto largo w non lo buca con gli angoli."""
    return C57_R-math.sqrt(C57_R**2-(w/2)**2)


def c57_round_logs(mb, R, a0, a1, h, cols, z0=0.):
    """Muro tondo di tronchi: corsi sfalsati di spicchi bombati, fondo scuro dietro le fughe."""
    with tint(mb, '#3A221C'):
        sheet(mb, lambda u, v: Vector(((C57_R+.03)*math.cos(math.radians(lerp(a0, a1, u))), (C57_R+.03)*math.sin(math.radians(lerp(a0, a1, u))), lerp(z0, z0+h, v))), max(4, round((a1-a0)/7)), 1, PLASTER, .8, None, flip=True)
    n = max(1, round(h/.212))
    k = h/n
    for j in range(n):
        m = max(1, round((a1-a0)/12))
        for i in range(m):
            b0, b1 = lerp(a0, a1, i/m), lerp(a0, a1, (i+1)/m)
            L = 2*(C57_R+.02)*math.sin(math.radians(b1-b0)/2)
            with on_in(mb, C57_R*math.cos(math.radians(b1-b0)/2), (b0+b1)/2, z0+k*(j+.5)):
                box(mb, R, (0, .01, 0), (L+.012, .085, k-.018), cols[(j*3+(i+j)//2) % len(cols)], 0, bev=.028)


def c57_round_boards(mb, R, a0, a1, h, cols, z0=0.):
    """Muro tondo di assi in piedi dipinte, coi coprigiunti."""
    with tint(mb, '#2E3634'):
        sheet(mb, lambda u, v: Vector(((C57_R+.03)*math.cos(math.radians(lerp(a0, a1, u))), (C57_R+.03)*math.sin(math.radians(lerp(a0, a1, u))), lerp(z0, z0+h, v))), max(4, round((a1-a0)/7)), 1, PLASTER, .8, None, flip=True)
    m = max(1, round((a1-a0)/4.2))
    for i in range(m):
        b = lerp(a0, a1, (i+.5)/m)
        with on_in(mb, C57_R, b, z0+h/2):
            box(mb, R, (0, .012, 0), (2*C57_R*math.sin(math.radians((a1-a0)/m)/2)-.006, .040, h), R.choice(cols), 2, bev=.010)
    if z0 < .1:
        for z in (.16, 1.02):                                                                        # due correnti che tengono le assi
            q = max(1, round((a1-a0)/12))
            for i in range(q):
                b0, b1 = lerp(a0, a1, i/q), lerp(a0, a1, (i+1)/q)
                with on_in(mb, C57_R-.03, (b0+b1)/2, z):
                    box(mb, R, (0, 0, 0), (2*C57_R*math.sin(math.radians(b1-b0)/2)+.02, .050, .13), C50_WOOD, 0, bev=.014)


def c57_roof(rm, R):
    """Tetto a cono di assi visto da dentro: corona, puntoni, mozzo torno, tre giri di correnti."""
    r, h, top = C57_R, C57_H, C57_TOP
    zf = lambda q: h+.22+top*(1-q/(r+.12))
    for a0, a1, ring, g in ((0, 180, 'WallBack', 'WallBack'), (180, 360, 'WallFront', 'Ceiling')):
        mb, mc = rm.g[ring], rm.g[g]
        for i in range(12):
            with on_in(mb, r-.02, lerp(a0, a1, (i+.5)/12), h+.10):
                box(mb, R, (0, 0, 0), (math.pi*r/12+.05, .24, .26), C50_WOOD, 0, bev=.025)
        k = 30
        for j in range(4):                                                                           # assi a spicchio, quattro giri sfalsati
            q0, q1 = lerp(r+.12, .20, j/4), lerp(r+.12, .20, (j+1)/4)
            for i in range(k):
                b0, b1 = (math.radians(lerp(a0, a1, (i+e)/k)) for e in (.02, .98))
                P = [(math.cos(b)*q, math.sin(b)*q, zf(q)+.012*(j % 2)) for q, b in ((q0, b0), (q0, b1), (q1, b1), (q1, b0))]
                with tint(mc, R.choice(('#8A6040', '#7E5636', '#96693F', '#744E30'))):
                    quad(mc, P[::-1], W_PAINT[1], R.uniform(.72, .95), [(.1, .1), (.1, .9), (.9, .9), (.9, .1)])
        with tint(mc, '#2E1E16'):
            sheet(mc, lambda u, v: (lambda a, q: Vector((math.cos(a)*q, math.sin(a)*q, zf(q)+.05)))(math.radians(lerp(a0-1, a1+1, u)), lerp(r+.2, .02, v)), 24, 4, PLASTER, .5, None, flip=True)
        for i in range(8+(g == 'WallBack')):
            a = math.radians(lerp(a0, a1, i/8))
            log(mc, R, (r*math.cos(a), r*math.sin(a), zf(r)-.07), (.16*math.cos(a), .16*math.sin(a), zf(.16)-.07), .070, .055, wob=.10)
        for q in (1.15, 2.45):
            for i in range(12):
                b0, b1 = (math.radians(lerp(a0, a1, (i+e)/12)) for e in (0, 1))
                rod(mc, (q*math.cos(b0), q*math.sin(b0), zf(q)-.035), (q*math.cos(b1), q*math.sin(b1), zf(q)-.035), .030, '#96643A', reg=W_PAINT[1])
    z = zf(0)
    turn(rm.g['WallBack'], [(0, z-.62, .8), (.05, z-.60, 1), (.075, z-.52, 1), (.05, z-.44, .9), (.15, z-.38, 1), (.17, z-.10, 1)], '#7E5232', reg=W_PAINT[1], n=16)
    for x in (-1.45, 1.45):                                                                          # due catene: reggono lanterne e cose appese
        y = math.sqrt(r*r-x*x)-.02
        box(rm.g['WallBack'], R, (x, 0, h+.12), (.17, 2*y, .19), C50_WOOD, 1, bev=.025)


def c57_shell(rm, R, wall, cols, door, wins, frame):
    """Guscio di una casa tonda: assi a raggiera, muro, porta a 270 gradi, finestre sul bosco (gradi, quota, larghezza, altezza)."""
    r, h = C57_R, C57_H
    b, wb, wf = (rm.g[k] for k in ('Base', 'WallBack', 'WallFront'))
    B = ngon(r, 48)
    fl_fan(b, R, B, (.34, 1.10, 1.95, 2.85, r/math.cos(math.pi/48)), C50_FLOOR)
    rim(rm, R, B, C50_DARK, t=.24)
    poly_box(rm, B, 3.4)
    rm.within = r-.3
    dg = math.degrees(math.asin(.60/r))
    wall(wb, R, 0, 180, h, cols)
    wall(wf, R, 180, 270-dg, h, cols)
    wall(wf, R, 270+dg, 360, h, cols)
    wall(wf, R, 270-dg, 270+dg, h-2.16, cols, 2.16)
    with on_in(wf, r-.03, 270):
        door_in(wf, R, 0, 1.12, 2.10, door, False, frame)
    G = globals()
    old = G['view']
    G['view'] = wood_pane
    try:
        for d, z, w, hh in wins:
            m = wb if d <= 180 else wf
            with on_in(m, r-c57_sag(w)-.03, d):
                lattice_window(m, R, 0, z, w, hh, frame, (3, 3))
    finally:
        G['view'] = old
    c57_roof(rm, R)
    rm.exits += [dict(to='outside', at=[0, 0, r-.30])]
    rm.info = dict(size=[2*r, 2*r, h+C57_TOP], spawn=[0, .05, 2.85], cam='front', sky=2.2)


def c57_posts(rm, R, D, col=C50_WOOD):
    """Ritti contro il muro tondo alle direzioni D, con le saette sotto la corona."""
    for d in D:
        m = rm.g['WallBack' if d <= 180 else 'WallFront']
        with on_in(m, C57_R-.06, d):
            box(m, R, (0, 0, C57_H/2), (.17, .15, C57_H), col, 2, bev=.022)
            for s in (-1, 1):
                curve_seg(m, R, (s*.06, -.03, C57_H-.55), (s*.12, -.05, C57_H-.14), (s*.46, -.09, C57_H+.02), (.09, .09), C50_DARK)


def c57_lantern(rm, R, x, y, z, drop, k=1.):
    """Lanterna appesa con la sua luce."""
    rm.put(p_ship_lantern(R, drop, **RUSTL), x, y, R.uniform(-20, 20), z, 'Ceiling', False)
    rm.light('omni', (x, y, z-drop-.42), '#FFB45E', 1.6*k, 5.2)


def cd_great_loft(R):
    """La stanza del registro, sotto il tetto della casa alta: il capomastro prepara i tagli sul plastico della gola, tiene le paghe che nessuno ritira e guarda il cortile. Gli undici spilli dicono dove cadono gli uomini."""
    rm = Room('cd_great_loft')
    X, Y, h, zr = 4.30, 3.45, 2.40, 4.70
    H = (-3.95, -2.40, 2.25, 3.20)
    F = port_room(rm, R, X, Y, h, [('WallFront', X-1.35, '#A8432F', C50_WOOD, 'outside')],
                  [('WallFront', X+1.95, 1.02, 1.30, 1.0, C50_WOOD), ('WallLeft', 1.15, 1.0, .95, 1.05, C50_WOOD), ('WallRight', 5.55, 1.0, .95, 1.05, C50_WOOD)],
                  {'*': ('tronchi', C50_LOGS), 'WallRight': ('assi', C50_PAINT), 'WallLeft': ('assi', C50_PAINT)}, pane=wood_pane, paint={'tronchi': log_wall},
                  wood=C50_WOOD, dado=0, floor='x', fcol=C50_FLOOR, top='x', zr=zr, ext='#7E7C86', planks=('#7E5636', '#8A6040', '#704A2E'), n=4, hole=H)
    port_stair_head(rm, R, H, 'cd_great_hall', C50_WOOD)
    on_wall(rm, F, 'WallBack', p_c51_ledger_desk(R), X-.95, out=.06)
    rm.light('omni', (-1.54, Y-.62, 1.10), '#FFB45E', .8, 2.6)
    on_wall(rm, F, 'WallBack', p_c51_plan_chest(R), X+.90, out=.06)
    on_wall(rm, F, 'WallBack', p_c51_tally_wall(R), X+.90, 1.26, .08, False)
    on_wall(rm, F, 'WallRight', p_c52_alcove_bed(R), 1.95, out=.06)
    rm.light('omni', (X-.45, Y-1.95+.62, 1.34), '#FFB45E', .8, 2.4)
    sx, sy = 2.42, 2.52
    rm.put(p_c52_stove(R, h+(zr-h)*(1-sy/Y)+.30), sx, sy, 20, solid=False)
    rm.box((sx-.50, sy-.44, 0), (sx+.50, sy+.44, 1.5))
    rm.light('omni', (sx+.15, sy-.62, .55), '#FF8A3A', 1.7, 5.0, True)
    rm.put(p_c52_rocker(R), 2.15, 1.05, 172)
    on_wall(rm, F, 'WallFront', p_c52_lookout(R), X+1.95, out=.06)
    on_wall(rm, F, 'WallLeft', p_c52_bell_board(R), 3.30, 1.02, .07, False)
    on_wall(rm, F, 'WallFront', d42_entry_pegs(R, .96), .72, out=.05, solid=False)
    rm.put(p_rug_oval(R, 1.75, 1.32, ('#3E6E72', '#3E6E72', '#E2D2B0', '#A8432F', '#3E6E72', '#C9923E')), -.10, -.35, 0, .004, solid=False)
    rm.put(p_c51_gorge_table(R), -.10, -.35, 0)
    for x, y, d, k in ((-.10, -.35, .24, 1.0), (-2.75, .75, .10, .9), (2.75, -1.60, .10, .9)):
        c57_lantern(rm, R, x, y, h+.02, d, k)
    rm.info['spawn'] = [1.35, .05, Y-.66]
    rm.ampia = True
    return rm


def cd_ring_west(R):
    """Il dormitorio tondo: sei letti curvi attorno alla stufa, lontano dall'umido. Uno e' rifatto da tempo."""
    rm = Room('cd_ring_west')
    r, h = C57_R, C57_H
    c57_shell(rm, R, c57_round_logs, C57_MOSS, '#3E6E72', ((20, 1.10, .85, 1.0), (166, 1.10, .85, 1.0), (347, 1.32, .85, .85)), '#8E5E38')
    at = ringer(rm, r)
    for k, d in enumerate((126, 90, 54)):
        at(p_c53_curved_bunk(R, k), d, .05, solid=False)
        for e in (-12, 0, 12):                                                                       # collisione che segue la curva
            a = math.radians(d+e)
            rm.col.append((Matrix.Translation((3.22*math.cos(a), 3.22*math.sin(a), 0)) @ Matrix.Rotation(a-math.pi/2, 4, 'Z'), [-.38, -.50, 0], [.38, .50, 2.2]))
    rm.light('omni', (2.3*math.cos(math.radians(50)), 2.3*math.sin(math.radians(50)), 1.18), '#FFB45E', .7, 2.6)
    c57_posts(rm, R, (32, 148, 214, 330, 4), C50_DARK)
    for k, d in ((0, 19), (1, 165)):
        at(p_c53_footlocker(R, k), d, .30)
    at(p_c53_footlocker(R, 2), 183, .36, solid=.9)
    at(p_c54_washstand(R), 200, .10+c57_sag(.95))
    at(p_c53_peg_rail(R, 28), 232, .05, solid=False)
    at(p_c54_snow_rack(R), 302, .05+c57_sag(1.44))
    at(p_c53_hammock(R, 2.14, 1.66, .92), 347, .42, solid=False)
    sx, sy = 0, .15
    rm.put(p_c54_drying_stove(R, h+C57_TOP-.20), sx, sy, 0, solid=False)
    [rm.col.append((Matrix.Translation((sx, sy, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), [-.56, -.24, 0], [.56, .24, 1.5])) for a in (0, 45, 90, 135)]
    rm.light('omni', (sx, sy-.72, .75), '#FF8A3A', 2.0, 6.0, True)
    tx, ty = 1.62, -1.12
    rm.put(p_c54_card_table(R), tx, ty, 20)
    rm.light('omni', (tx+.13, ty+.22, 1.15), '#FFB45E', .22, 2.4)
    for k, a in enumerate((100, 215, 335)):
        a = math.radians(a)
        rm.put(p_c54_stools(R, k), tx+.66*math.cos(a), ty+.66*math.sin(a), math.degrees(a)+90)
    a = math.radians(215)
    m = MB()
    prop(m, 'keepsake', 'c54_calzino', c54_darning, tx+.66*math.cos(a)+.02, ty+.66*math.sin(a)+.01, .462, 20)
    rm.put(m, 0, 0, solid=False)
    rm.put(p_c54_cone_mobile(R), -1.45, -1.10, 0, h+.06, 'Ceiling', False)
    c57_lantern(rm, R, 1.45, .95, h+.04, .06, .9)
    c57_lantern(rm, R, -1.45, .55, h+.04, .06, .9)
    c57_lantern(rm, R, 1.45, -1.75, h+.04, .02, .8)
    return rm


def cd_ring_east(R):
    """La corderia: qui nascono le corde dei ponti e delle imbracature, e sotto la finestra crescono undici cedri nuovi."""
    rm = Room('cd_ring_east')
    r, h = C57_R, C57_H
    c57_shell(rm, R, c57_round_boards, C57_TEAL, '#C9923E', ((168, 1.16, 1.10, .95), (343, 1.10, .85, 1.0), (300, 1.10, .85, 1.0)), '#8E5E38')
    at = ringer(rm, r)
    c57_posts(rm, R, (27, 60, 104, 145, 192, 222, 330), C50_WOOD)
    at(p_c56_nursery(R), 168, .06+c57_sag(1.79))
    at(p_c55_bobbin_rack(R), 125, .06+c57_sag(1.54))
    at(p_c55_coil_wall(R), 82, .04+c57_sag(1.90), 0, 'WallBack', solid=False)
    at(p_c56_harness_wall(R), 43, .04+c57_sag(2.0), 0, 'WallBack', solid=False)
    at(p_c56_block_rack(R), 8, .04+c57_sag(1.41), 0, 'WallBack', solid=False)
    at(p_c56_lantern_station(R), 207, .06+c57_sag(1.10))
    at(p_c55_splice_bench(R), 239, .42+c57_sag(1.5), rz=0)
    at(p_c55_bridge_piece(R), 315, .55+c57_sag(1.83))
    rm.put(p_c55_rope_walk(R), .10, .55, 0)
    rm.put(p_c56_wind_harp(R), -1.45, -.85, 25, h+.05, 'Ceiling', False)
    c57_lantern(rm, R, 1.45, -.55, h+.04, .06)
    c57_lantern(rm, R, -1.45, .75, h+.04, .06)
    c57_lantern(rm, R, 1.45, 1.75, h+.04, .02, .8)
    rm.light('omni', (-2.75, -1.05, 1.75), '#FFB45E', .8, 3.0)
    at(p_wall_lantern(R), 239, .10, 1.80, solid=False)
    a = math.radians(239)
    rm.light('omni', (3.35*math.cos(a), 3.35*math.sin(a), 1.72), '#FFB45E', .9, 3.4)
    m = MB()
    dustfloor(rm, R, ((.9, .1, .34, .26),))
    prop(m, 'coil', 'c57_cima', lambda q, Q: coil(q, Q, 0, 0, 0, .15), .95, -1.95, .004)
    rm.put(m, 0, 0, solid=False)
    return rm


ROOMS.update(cd_great_loft=cd_great_loft, cd_ring_west=cd_ring_west, cd_ring_east=cd_ring_east)
THEME_OF.update(cd_great_loft='d42_wood', cd_ring_west='d42_inn', cd_ring_east='d42_wood')
FEW.update(cd_great_loft=10, cd_ring_west=9, cd_ring_east=8)
