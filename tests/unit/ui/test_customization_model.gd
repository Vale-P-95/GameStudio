extends GdUnitTestSuite

const SPINE := "res://src/resources/weapons/grafts/graft_hodag_spine.tres"
const WAX := "res://src/resources/weapons/grafts/graft_beeswax.tres"

var _model: CustomizationModel


func before_test() -> void:
	_model = CustomizationModel.new()
	_model.load_all()


func test_all_eight_families_are_listed() -> void:
	var ids := _model.family_ids()
	for id in [&"pole", &"blade", &"twin", &"maul", &"flail", &"hook", &"sling", &"crossbow"]:
		assert_bool(ids.has(id)).override_failure_message(String(id)).is_true()


func test_only_families_with_a_moveset_are_playable() -> void:
	assert_bool(_model.is_playable(&"pole")).is_true()
	assert_bool(_model.is_playable(&"blade")).is_true()
	assert_bool(_model.is_playable(&"maul")).is_true()
	_model.families[&"bare"] = WeaponFamily.new()
	assert_bool(_model.is_playable(&"bare")).is_false()


func test_parts_are_filtered_by_family_and_slot() -> void:
	_model.select_family(&"maul")
	for part in _model.parts_for(WeaponPart.Slot.HEAD):
		assert_bool(part.fits(&"maul")).is_true()
		assert_int(part.slot).is_equal(WeaponPart.Slot.HEAD)
	assert_bool(_model.parts_for(WeaponPart.Slot.HEAD).is_empty()).is_false()


func test_every_family_builds_a_complete_weapon() -> void:
	for id in _model.family_ids():
		_model.select_family(id)
		var weapon := _model.build()
		assert_array(weapon.validate()).override_failure_message(String(id)).is_empty()
		assert_bool(_model.stats_lines(weapon).is_empty()).is_false()


func test_a_part_from_another_family_is_ignored() -> void:
	_model.select_family(&"pole")
	var before := _model.head
	_model.select_part(load("res://src/resources/weapons/parts/head_binder_mallet.tres"))
	assert_object(_model.head).is_same(before)


func test_grafts_go_into_the_weapon_in_socket_order() -> void:
	_model.select_family(&"pole")
	var spine: Graft = load("res://src/resources/weapons/grafts/graft_pike_tooth.tres")
	var wax: Graft = load(WAX)
	_model.select_graft(0, spine)
	_model.select_graft(2, wax)
	var weapon := _model.build()
	assert_int(weapon.grafts.size()).is_equal(2)
	assert_object(weapon.grafts[0]).is_same(spine)
	assert_object(weapon.grafts[1]).is_same(wax)


func test_default_coat_is_selected_first() -> void:
	assert_str(String(_model.outfit.id)).is_equal("default")


func test_a_graft_waiting_for_a_line_is_locked_with_its_category() -> void:
	var spine: Graft = load(SPINE)
	assert_bool(_model.is_locked(spine)).is_true()
	assert_str(_model.lock_reason(spine)).contains("Appearance line")
	assert_str(_model.lock_reason(spine)).contains("Hodag")


func test_a_locked_graft_cannot_be_chosen() -> void:
	var spine: Graft = load(SPINE)
	_model.select_graft(0, spine)
	assert_object(_model.chosen_grafts[0]).is_null()


func test_writing_the_line_unlocks_the_graft() -> void:
	var spine: Graft = load(SPINE)
	_model.known.append(&"hodag.tracks")
	assert_bool(_model.is_locked(spine)).is_false()
	assert_str(_model.lock_reason(spine)).is_empty()
	_model.select_graft(0, spine)
	assert_object(_model.chosen_grafts[0]).is_same(spine)


func test_a_gift_waits_for_its_outcome() -> void:
	var gift: Graft = load("res://src/resources/weapons/grafts/graft_kappa_gift.tres")
	assert_str(_model.lock_reason(gift)).is_equal("Kappa: bowed")
	_model.known.append(&"kappa.bowed")
	assert_bool(_model.is_locked(gift)).is_false()


func test_free_grafts_are_never_locked() -> void:
	var wax: Graft = load(WAX)
	assert_bool(_model.is_locked(wax)).is_false()


func test_every_land_has_a_wear_and_the_coat_starts_clean() -> void:
	assert_object(_model.wear).is_null()
	var lands: Array[String] = []
	for look in _model.wears:
		lands.append(look.land)
	for land: String in [
		"Stillmere", "Cedar Deep", "Hollow Plains", "Eight Vales", "Narrows", "Floe", "Scrivenhold"
	]:
		assert_bool(lands.has(land)).override_failure_message(land).is_true()
