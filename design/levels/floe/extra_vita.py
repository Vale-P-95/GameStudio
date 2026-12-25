"""Floe, tema "vita": il primo piano del campo riempito per gruppi, ognuno con la sua funzione, come nella tavola 10-floe-costa.

  sedute     un ceppo in piu' alla tavola bassa accanto al fuoco: il cerchio ha gia' le sue panche
  pesce      due stenditoi in fila dal banco della riva alla cucina, col vento del mare; ossa e coltelli dove si pulisce
  slitte     la sosta delle slitte dove la strada sul ghiaccio entra nel campo: si scarica verso il banco, i finimenti restano al palo
  barche     l'umiak rovesciato a impeciare sulla riva, arpioni e galleggianti ai piedi del molo
  soglie     davanti a ogni tenda la legna di scorta e le racchette
Le orme che li uniscono stanno in gen_camp.py, `tracks()`.
"""

ROWS = [
    # sedute
    ("floe_log_seat", 10.0, 41.9, 50),
    # pesce
    ("floe_fish_rack", -9.4, 43.6, 38), ("floe_fish_rack", -12.9, 46.4, 38), ("floe_knives", -7.2, 46.2, 20), ("floe_bone_bundle", -9.0, 47.4, -30),
    # slitte
    ("floe_travel_sled", 0.8, 51.2, 78), ("floe_sled", -1.9, 52.2, 84), ("floe_rope_post", 2.9, 47.4, 10), ("floe_harness", 2.2, 45.9, 5),
    ("floe_supplies", 0.9, 55.6, 15), ("floe_pelts", -2.3, 55.6, -20),
    # barche
    ("floe_umiak_upturned", -18.7, 40.0, -48), ("floe_log_bundle", -14.9, 42.9, 30), ("floe_harpoon_float", -29.6, 31.9, 15), ("floe_fishing_set", -31.0, 30.9, 10),
    ("floe_barrel_nook", -30.0, 22.2, 80), ("floe_gear_rack", -30.7, 17.6, 95),
    # soglie
    ("floe_log_bundle", 30.6, 47.6, 100), ("floe_snowshoes", 23.4, 43.4, 30), ("floe_cape_rack", 24.8, 47.0, 60),
    ("floe_log_bundle", 24.1, 26.5, 40), ("floe_snowshoes", 23.6, 24.6, 60), ("floe_log_bundle", -16.6, 36.4, 10), ("floe_log_bundle", -19.3, 14.9, 60), ("floe_snowshoes", -6.6, 13.6, 10),
]


def objects(ground):
    return [dict(k=k, x=x, z=z, yaw=yaw, zone="vita") for k, x, z, yaw in ROWS]
