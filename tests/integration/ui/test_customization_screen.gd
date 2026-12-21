extends GdUnitTestSuite

const SCREEN := "res://src/ui/customization/customization_screen.tscn"

var _runner: GdUnitSceneRunner
var _screen: CustomizationScreen


func before_test() -> void:
	_runner = scene_runner(SCREEN)
	_screen = _runner.scene()
	await _runner.simulate_frames(3)


func _models_in_hand() -> Array[Node]:
	return _screen.rig.hand_mount.get_children().filter(
		func(n: Node) -> bool: return n.is_in_group(WeaponVisual.GROUP)
	)


func test_wren_holds_the_chosen_weapon() -> void:
	assert_int(_models_in_hand().size()).is_equal(1)


func test_changing_family_rebuilds_the_weapon() -> void:
	var family: OptionButton = _screen.find_child("Family", true, false)
	var maul := _screen.model.family_ids().find(&"maul")
	family.select(maul)
	family.item_selected.emit(maul)
	await _runner.simulate_frames(2)
	assert_str(String(_screen.model.family_id)).is_equal("maul")
	assert_int(_models_in_hand().size()).is_equal(1)
	assert_str(String(_models_in_hand()[0].name)).contains("Maul")


func test_choosing_a_coat_dresses_wren() -> void:
	var coat: OptionButton = _screen.find_child("Coat", true, false)
	var index := -1
	for i in _screen.model.outfits.size():
		if _screen.model.outfits[i].id == &"cold":
			index = i
	coat.item_selected.emit(index)
	await _runner.simulate_frames(2)
	var dressed: MeshInstance3D = _screen.rig.outfit_body()
	assert_object(dressed).is_not_null()
	assert_object(dressed.skin).is_not_null()
	assert_bool(_screen.rig.body_mesh().visible).is_false()
