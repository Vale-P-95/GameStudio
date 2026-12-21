extends GdUnitTestSuite

const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
const LIGHT := "res://src/levels/cedar_deep/data/cedar_deep_light_presets.json"


func test_layout_is_consistent() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()


func test_cedar_deep_has_no_water() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	assert_bool(layout.has_water()).is_false()
	assert_float(StillmereWater.speed_scale(layout.water_level() - 5.0)).is_equal(1.0)


func test_stillmere_still_has_water() -> void:
	assert_bool(StillmereLayout.load_file().has_water()).is_true()


func test_three_arenas_and_rest_points() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	for id in ["leshy", "sasabonsam", "humbaba"]:
		assert_bool(layout.arena(id).is_empty()).is_false()
	var rests := 0
	for entry: Dictionary in layout.pois():
		if entry["kind"] == "rest":
			rests += 1
	assert_int(rests).is_equal(4)


func test_every_scene_has_a_preset_and_rest_cycles() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var lighting := StillmereLighting.load_file(LIGHT)
	assert_object(lighting).is_not_null()
	for entry: Dictionary in layout.pois():
		for scene_id: String in entry["dialogue"]:
			assert_str(lighting.preset_for_scene(scene_id)).is_not_empty()
	var current := "cedar_morning"
	for i in lighting.presets.size():
		current = lighting.next_preset(current)
	assert_str(current).is_equal("cedar_morning")
