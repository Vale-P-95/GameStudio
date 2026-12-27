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


func test_dressing_rules_are_valid_and_deterministic() -> void:
	var rules := LandDressing.load_rules(
		"res://src/levels/cedar_deep/data/cedar_deep_dressing.json"
	)
	assert_bool(rules.is_empty()).is_false()
	var shapes := ["reed", "tree", "cedar", "stump", "rock"]
	for rule: Dictionary in rules["rules"]:
		var known: bool = rule.has("bush") or rule.has("grass") or shapes.has(rule.get("shape"))
		assert_bool(known).is_true()
		assert_bool(int(rule["count"]) > 0).is_true()
		assert_bool((rule["colors"] as Array).is_empty()).is_false()


func test_dressing_scatters_on_flat_ground_and_skips_paths() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var rules := {
		"seed": 5,
		"rules":
		[
			{
				"id": "t",
				"shape": "rock",
				"count": 50,
				"colors": ["#ffffff"],
				"area": [-20, -20, 20, 20]
			}
		]
	}
	var dressing: LandDressing = auto_free(LandDressing.new())
	# The plants dropped by later changes of the land are not what is counted here.
	layout.data.erase("scatter_base")
	dressing.build(rules, layout, 1024.0, func(_x: float, _z: float) -> float: return 3.0)
	assert_int(dressing.placed("t")).is_equal(50)
	assert_int(dressing.placed("missing")).is_equal(0)


func test_cedar_deep_never_rains() -> void:
	# Valerio, 27/12/2026: no rain for now. It came from a scene and from every third rest.
	var lighting := StillmereLighting.load_file(LIGHT)
	assert_bool(lighting.presets.has("cedar_storm")).is_false()
	assert_str(lighting.preset_for_scene("a2_storm")).is_equal("cedar_noon")
	assert_str(lighting.next_preset("cedar_noon")).is_equal("cedar_dusk")
	var file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LIGHT))
	assert_bool((file["day_cycle"] as Dictionary).has("showers")).is_false()
	for preset: String in file["day_cycle"]["rain"]:
		assert_bool(lighting.presets.has(preset)).is_false()
