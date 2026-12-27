# Revisione delle 88 stanze: le piu' deboli per dettaglio, luce e ripetizione, arricchite a partire dalle peggiori (eseguito da hollow_plains_interiors.py).
# Le coordinate sono quelle della stanza prima di grow(), come in hollow_plains_interiors_8.py.
def relight(rm, k):
    """Riporta a k volte la luce delle stanze che restavano buie."""
    for l in rm.lights: l['energy'] = round(l['energy']*k, 3)
def over_lantern(rm, R, x, y, z, drop, energy=2.6, rng=5.):
    """Lanterna appesa sopra un punto di lavoro, con la sua luce di fiamma."""
    rm.put(p_hanging_lantern(R, drop), x, y, 0, z, 'Base', False); rm.light('omni', (x, y, z-drop-.35), '#FFB968', energy, rng, True)
@enrich('dyer_attic')
def _(rm, R, F):
    relight(rm, 1.55); on_wall(rm, F, 'WallBack', p_thread_cabinet(R), .80, out=.03)
    on_wall(rm, F, 'WallLeft', p_dye_barrel(R), 3.35, out=.42); rm.put(p_wave_tub(R, '#2F6E9A'), -2.32, 1.42, 20); rm.put(p_wave_tub(R, '#C98A2E', .30, .52), -1.72, .98, -30)
    on_wall(rm, F, 'WallFront', p_linen_shelf(R), 3.45, out=.03); rm.put(p_striped(R, 1.9, 1.15, ('#3650A8', CREAM, '#B8365A', '#D9A23A', CREAM, '#6E8E3A')), .45, .55, -8, solid=False)
    rm.put(p_wave_tub(R, '#8E3A6E', .32, .56), 2.36, -.35, 40); over_lantern(rm, R, -.6, -.75, 2.95, .55)
@enrich('inn_guest')
def _(rm, R, F):
    relight(rm, 1.35); on_wall(rm, F, 'WallFront', p_wave_wardrobe(R), 3.45, out=.03)
    rm.put(p_copper_tub(R), 1.42, 1.36, 8); on_wall(rm, F, 'WallRight', p_towel_stand(R), 1.62, out=.26); rm.put(p_silk_mat(R, 1.0, .55), 1.40, .80, 4, solid=False)
    rm.put(p_armchair(R, '#4E7E86', '#D9A23A'), 2.45, -.62, -62); rm.put(p_side_table(R), 2.62, -.02); on_wall(rm, F, 'WallRight', p_tapestry(R), 3.15, 1.98, out=.03, solid=False)
    over_lantern(rm, R, .55, -.55, 3.3, .75, 2.2)
@enrich('inn_cellar')
def _(rm, R, F):
    relight(rm, 1.25); rm.put(p_screw_press(R), .95, .55, 24); rm.put(p_crate(R, .5, .32, '#A8432F'), 1.55, 1.10, -18); rm.put(p_wave_tub(R, '#8E2F3E', .30, .50), .55, 1.15, 10)
    m = p_ham_pole(R, 1.7, 5); [rod(m, (q, 0, .02), (q, 0, 1.15), .012, ROPE) for q in (-.62, .62)]; rm.put(m, 2.25, .30, 90, 2.55, 'Base', False); rm.put(p_striped(R, 1.5, .85, ('#A8432F', CREAM, '#5F80B4', '#D9A23A')), 1.0, -.55, 12, solid=False)
    on_wall(rm, F, 'WallFront', p_wax_banner(R), 5.4, 2.05, out=.03, solid=False); on_wall(rm, F, 'WallFront', p_wax_banner(R), 1.75, 2.05, out=.03, solid=False); over_lantern(rm, R, 1.0, .1, 3.25, .8, 2.4)
@enrich('inn_attic')
def _(rm, R, F):
    relight(rm, 1.2); rm.put(p_rug(R, 2.7, 1.9, ('#8E3A3A', '#D9B25A', '#2F5E6A', '#E2CFA0', '#A8553A')), .1, -.20, 8, .004, solid=False)
    on_wall(rm, F, 'WallRight', p_wall_quilt(R), 1.95, 2.45, out=.03, solid=False); on_wall(rm, F, 'WallLeft', p_tapestry(R), 4.45, 2.20, out=.03, solid=False)
    on_wall(rm, F, 'WallFront', p_boot_rack(R), 3.15, out=.03); rm.put(p_flag_line(R, 1.9), .2, 1.15, 0, 2.64, 'Base', False); over_lantern(rm, R, .15, -.2, 3.45, .75, 2.4)
    rm.put(p_armchair(R, '#A8553A', '#E2CFA0'), -2.25, -.75, 118); rm.put(p_candle_stand(R), -2.75, -1.35)
@enrich('cartwright')
def _(rm, R, F):
    relight(rm, 1.15); on_wall(rm, F, 'WallLeft', p_trade_rack(R, 'wheel'), 4.05, out=.03); on_wall(rm, F, 'WallFront', p_board_stack(R), 2.95, out=.04)
    rm.put(p_tar_pot(R), -2.05, 1.05, 30); rm.light('omni', (-2.05, 1.05, .55), '#FF8A3E', 1.6, 2.6, True); rm.put(p_stick_barrel(R), 3.35, -2.05); rm.put(p_wave_tub(R, '#8E3A2E', .30, .50), 1.62, .55, 15)
    on_wall(rm, F, 'WallRight', p_rope_shelf(R), 2.15, 1.35, out=.02, solid=False); on_wall(rm, F, 'WallBack', p_wax_banner(R), 6.6, 2.2, out=.03, solid=False); over_lantern(rm, R, 0, -.35, 3.75, .9, 3.2, 6.)
@enrich('potter_cellar')
def _(rm, R, F):
    relight(rm, 1.15); rm.put(p_clay_rack(R), 2.90, .62, -90); rm.put(p_mould_table(R), .60, -2.12, 180); rm.light('omni', (1.4, .4, 2.0), '#DCEBF5', 2.6, 5.)
    rm.put(p_wave_tub(R, '#3F8E88', .32, .55), 1.75, -1.35, 25); on_wall(rm, F, 'WallFront', p_store_shelf(R), 2.7, 1.55, out=.02, solid=False)
@enrich('marsh_reed_shop')
def _(rm, R, F):
    on_wall(rm, F, 'WallFront', p_basket_rack(R), 2.05, .13, out=.03); rm.put(p_reed_boat_model(R), .35, .1, 24, 1.62, 'Base', False)
    rm.put(p_striped(R, 1.9, 1.35, ('#3F7A4E', '#E6D6A6', '#C98A2E', '#8E4A2E', '#E6D6A6')), -.15, .1, 5, solid=False); rm.put(p_floor_cushion(R, .56, '#3F7A78'), .85, .55, 20, solid=False); rm.put(p_floor_cushion(R, .56, '#B0402E'), -1.05, -.55, -25, solid=False)
    rm.put(p_split_basket(R), 1.55, 1.50); rm.put(p_split_basket(R, .24, .30), 1.15, 1.62)
@enrich('marsh_wash_shop')
def _(rm, R, F):
    rm.put(p_ironing_table(R), .42, .12, 8)
    on_wall(rm, F, 'WallFront', p_linen_shelf(R), 1.15+1.1, out=.03); on_wall(rm, F, 'WallRight', p_wall_quilt(R, 1.05, .95), 1.75, 2.12, out=.03, solid=False)
@enrich('herbalist_cellar')
def _(rm, R, F):
    relight(rm, 1.75); rm.light('omni', (0, -.3, 1.95), '#D2E4B4', 3.2, 6.); rm.put(p_herb_canopy(R), .75, -.85, 14, 2.50, 'Base', False); rm.put(p_reed_chair(R, '#7A5436', '#8E9A4A'), .95, -1.85, 172)
    rm.put(p_firefly_jar(R), -1.05, .35, 20); rm.light('omni', (-1.05, .35, .85), '#FFE08A', 1.8, 3.0); a = math.radians(-45); ap = 3.15*math.cos(math.pi/8)
    rm.put(p_jar_shelves(R, 1.7), (ap-.06)*math.cos(a), (ap-.06)*math.sin(a), -135, .95); rm.light('omni', (1.75, -1.75, 2.0), '#FFC67E', 2.0, 3.4)
@enrich('barn_cellar')
def _(rm, R, F):
    rm.put(p_ferment_vat(R, col='#3F6E9A'), -.45, .72, 12); rm.put(p_herb_canopy(R), -.75, .30, 6, 3.30, 'Base', False); on_wall(rm, F, 'WallRight', p_pickle_shelf(R), 2.15, 1.15, out=.02, solid=False)
    rm.put(p_wave_tub(R, '#3F7A4E', .32, .56), -1.95, 1.55, 30); rm.put(p_striped(R, 1.5, .8, ('#3F6E9A', CREAM, '#A8432F', CREAM)), 2.45, .50, 0, solid=False)
    on_wall(rm, F, 'WallFront', p_wall_quilt(R, 1.25, .85), 3.9, 1.95, out=.03, solid=False); rm.light('omni', (1.2, .3, 1.9), '#DCE8F5', 2.2, 4.5)
@enrich('elders_cellar')
def _(rm, R, F):
    rm.put(p_rug(R, 2.9, 1.9, ('#2F4E6A', '#D9B25A', '#8E2F3E', '#E2CFA0', '#3F6E7C')), -.50, 1.05, 4, .004, solid=False); rm.put(p_armchair(R, '#3F6E4E', '#D9A23A'), 1.20, .80, 62); rm.put(p_candle_stand(R), .62, 1.62)
    on_wall(rm, F, 'WallFront', p_wax_banner(R), 5.35, 2.15, out=.03, solid=False); on_wall(rm, F, 'WallFront', p_wax_banner(R), 3.05, 2.15, out=.03, solid=False); on_wall(rm, F, 'WallLeft', p_tapestry(R), 4.0, 2.10, out=.03, solid=False)
    rm.light('omni', (.4, -.2, 2.1), '#DCE8F5', 2.0, 5.)
@enrich('cooperage')
def _(rm, R, F):
    rm.put(p_wave_tub(R, '#3F6E7C', .34, .60), 1.55, -1.55, 15); rm.put(p_barrel(R, .34, .80), 3.45, -.75); rm.put(p_barrel(R, .28, .62), 3.40, -1.35); on_wall(rm, F, 'WallRight', p_rope_shelf(R), 2.2, 1.45, out=.02, solid=False)
