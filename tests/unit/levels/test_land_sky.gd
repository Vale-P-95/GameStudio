extends GdUnitTestSuite


func test_a_land_picks_its_own_clouds() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(
		sky, {"cloud_place": [0.3, 0.6], "cumulus": 0.5, "great_cloud": [0.0, -1.0, 0.4, 0.3]}
	)

	assert_vector(sky.get_shader_parameter("cloud_place")).is_equal(Vector2(0.3, 0.6))
	assert_float(sky.get_shader_parameter("cumulus")).is_equal_approx(0.5, 0.001)
	assert_that(sky.get_shader_parameter("great_cloud")).is_equal(Vector4(0.0, -1.0, 0.4, 0.3))


func test_a_land_that_says_nothing_has_no_great_cloud() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(sky, {})

	assert_that(sky.get_shader_parameter("great_cloud")).is_equal(Vector4.ZERO)
	assert_float(sky.get_shader_parameter("cumulus")).is_equal_approx(0.8, 0.001)
