extends GdUnitTestSuite


func test_every_scene_preset_exists() -> void:
	var lighting := StillmereLighting.load_file()
	assert_object(lighting).is_not_null()
	for scene_id: String in lighting.scene_presets:
		assert_bool(lighting.presets.has(lighting.scene_presets[scene_id])).is_true()


func test_apply_sets_sun_and_fog() -> void:
	var lighting := StillmereLighting.load_file()
	var sun: DirectionalLight3D = auto_free(DirectionalLight3D.new())
	var env := Environment.new()
	assert_bool(lighting.apply("tarantasio", sun, env)).is_true()
	assert_float(sun.light_energy).is_equal_approx(0.55, 0.001)
	assert_float(env.fog_density).is_equal_approx(0.016, 0.0001)


func test_unknown_preset_changes_nothing() -> void:
	var lighting := StillmereLighting.load_file()
	var sun: DirectionalLight3D = auto_free(DirectionalLight3D.new())
	var env := Environment.new()
	assert_bool(lighting.apply("nope", sun, env)).is_false()
	assert_str(lighting.preset_for_scene("unknown_scene")).is_empty()


func test_ordered_names_follow_the_moment() -> void:
	var lighting := StillmereLighting.load_file()
	var names := lighting.ordered_names()
	assert_str(names[0]).is_equal("dawn_fog")
	assert_str(names[names.size() - 1]).is_equal("night")


func test_next_preset_advances_and_wraps() -> void:
	var lighting := StillmereLighting.load_file()
	assert_str(lighting.next_preset("dawn_fog")).is_equal("morning_lift")
	assert_str(lighting.next_preset("night")).is_equal("dawn_fog")
	assert_str(lighting.next_preset("")).is_equal("dawn_fog")
