# Quanti oggetti che si toccano tiene ogni stanza: ogni cosa in vista ha un motivo, il riempimento non copre i pezzi scelti a mano.
FEW.update({n: 16 for n in ('bakery', 'bakery_cellar', 'bakery_loft', 'windmill_base', 'windmill_top', 'paper_shop', 'paper_loft', 'cd_long_house', 'cd_root_hut', 'cd_saw_hall', 'gate_room', 'keep_archive', 'ev_gate_room', 'ev_pavilion_room',
    'ev_water_mill', 'ev_slope_house', 'ev_weaver_house', 'ev_tea_shop', 'floe_ice_cellar', 'floe_outpost_room', 'nr_shell_up', 'herbalist', 'potter', 'inn_landing', 'granary_room', 'tower_top')}, elders_hall=26, house_courtyard=22, house_wavy=20, ev_teahouse=20)
# Una tinta per ogni terra: muri e soffitti, mai gli arredi, cosi' le stanze di paesi diversi non hanno tutte lo stesso ocra.
_VALLI, _CEDRI, _CARTA = ((.93, 1.0, .97), (.90, .95, .92)), ((.95, 1.0, .90), (.88, .94, .84)), ((.90, .96, 1.06), (.86, .92, 1.0))
TONE.update({n: _VALLI for n in ('ev_gate_room', 'ev_water_mill', 'ev_mill_loft', 'ev_slope_house', 'ev_elders_house', 'ev_tea_shop')}, **{n: _CEDRI for n in ('cd_root_hut', 'cd_saw_hall', 'cd_stilt_hut')}, paper_shop=_CARTA, paper_loft=_CARTA,
    bakery_cellar=((.90, .97, 1.02), (.88, .95, 1.0)), gate_room=((.93, .95, .98), (.94, .94, .94)), windmill_base=((1.0, 1.03, 1.08), (.95, .95, .95)), windmill_top=((1.0, 1.03, 1.08), (.92, .94, .96)))
