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
