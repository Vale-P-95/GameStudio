extends GdUnitTestSuite

const CATALOG_JSON := "res://design/mechanics/data/armi-oggetti.json"
const W := "res://src/resources/weapons/"

var _catalog: ItemCatalog
var _stores: Stores


func before_test() -> void:
	_catalog = ItemCatalog.new()
	_stores = Stores.new()


func test_catalog_matches_the_design_data() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CATALOG_JSON))
	assert_int(_catalog.materials().size()).is_equal((data.materials as Array).size())
	assert_int(_catalog.consumables().size()).is_equal((data.consumables as Array).size())
	for entry: Dictionary in data.consumables:
		var item := _catalog.get_consumable(StringName(entry.id))
		assert_int(item.kit_base).is_equal(int(entry.kit_limit[0]))
		assert_int(item.kit_max).is_equal(int(entry.kit_limit[1]))
		for material: StringName in item.recipe:
			assert_object(_catalog.get_material(material)).is_not_null()


func test_save_and_load_lose_nothing() -> void:
	_stores.add_coins(42)
	_stores.add_material(&"herbs", 5)
	_stores.add_graft(&"graft_hodag_spine")
	_stores.add_consumable(_catalog.get_consumable(&"bandage"), 5)
	var part := _stores.add_part(&"head_iron_cap", 3)
	part.wear_in = 12
	part.traits.append(&"keen")
	part.note = "Parried the breath."
	var json := JSON.stringify(_stores.save_state())
	var loaded := Stores.new()
	loaded.load_state(JSON.parse_string(json))
	assert_str(JSON.stringify(loaded.save_state())).is_equal(json)
	assert_int(loaded.parts[0].wear_in).is_equal(12)
	assert_int(loaded.next_uid()).is_greater(part.uid)


func test_built_weapon_survives_a_load_and_returns_the_same_parts() -> void:
	var family: WeaponFamily = load(W + "families/pole.tres")
	var head: WeaponPart = load(W + "parts/head_iron_cap.tres")
	var haft: WeaponPart = load(W + "parts/haft_ash_pole.tres")
	var binding: WeaponPart = load(W + "parts/binding_waxed_cord.tres")
	var bench := WeaponBench.new(_stores)
	_stores.add_part(head.id, 2).wear_in = 7
	bench.add(haft)
	bench.add(binding)
	assert_object(bench.build("Mine", family, head, haft, binding)).is_not_null()
	var loaded := Stores.new()
	loaded.load_state(JSON.parse_string(JSON.stringify(_stores.save_state())))
	var second := WeaponBench.new(loaded)
	var components := {head.id: head, haft.id: haft, binding.id: binding}
	var weapon := second.restore(loaded.weapons[0], {family.id: family}, components)
	assert_object(weapon).is_not_null()
	second.disassemble(weapon)
	assert_array(loaded.weapons).is_empty()
	var back := loaded.take_part(head.id)
	assert_int(back.grade).is_equal(2)
	assert_int(back.wear_in).is_equal(7)


func test_upgrading_one_part_leaves_its_twin_and_the_resource() -> void:
	var head: WeaponPart = load(W + "parts/head_iron_cap.tres")
	var first := _stores.add_part(head.id)
	var second := _stores.add_part(head.id)
	first.grade = 2
	assert_int(second.grade).is_equal(1)
	assert_int(head.grade).is_equal(1)


func test_rest_fills_only_free_items_and_never_past_the_limit() -> void:
	var bandage := _catalog.get_consumable(&"bandage")
	var remedy := _catalog.get_consumable(&"herbal_remedy")
	var items: Array[ConsumableData] = [bandage, remedy]
	_stores.refill_at_rest(items)
	_stores.refill_at_rest(items)
	assert_int(_stores.kit.get(&"bandage", 0)).is_equal(bandage.kit_base)
	assert_int(_stores.kit.get(&"herbal_remedy", 0)).is_equal(0)


func test_overflow_waits_at_the_refuge_and_tops_up_at_rest() -> void:
	var remedy := _catalog.get_consumable(&"herbal_remedy")
	_stores.add_consumable(remedy, remedy.kit_base + 1)
	assert_int(_stores.kit[remedy.id]).is_equal(remedy.kit_base)
	assert_bool(_stores.use_consumable(remedy.id)).is_true()
	var items: Array[ConsumableData] = [remedy]
	_stores.refill_at_rest(items)
	assert_int(_stores.kit[remedy.id]).is_equal(remedy.kit_base)
	assert_int(_stores.spares[remedy.id]).is_equal(0)


func test_crafting_without_materials_takes_nothing() -> void:
	var remedy := _catalog.get_consumable(&"herbal_remedy")
	_stores.add_material(&"herbs", 1)
	assert_bool(_stores.craft_consumable(remedy)).is_false()
	assert_int(_stores.materials[&"herbs"]).is_equal(1)
	_stores.add_material(&"herbs", 1)
	assert_bool(_stores.craft_consumable(remedy)).is_true()
	assert_int(_stores.materials[&"herbs"]).is_equal(0)
	assert_int(_stores.kit[remedy.id]).is_equal(1)


func test_pouches_stop_at_the_maximum() -> void:
	var bandage := _catalog.get_consumable(&"bandage")
	while _stores.add_pouch(bandage):
		pass
	assert_int(_stores.kit_limit(bandage)).is_equal(bandage.kit_max)
