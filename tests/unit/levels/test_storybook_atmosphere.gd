extends GdUnitTestSuite

const LAKE_PRESET := {
	"light_color": "#FFD9A8",
	"ambient_color": "#C9D3CE",
	"fog_color": "#B9C6C2",
}


func test_explicit_sky_colours_win_over_derived_ones() -> void:
	var preset := LAKE_PRESET.duplicate()
	preset["sky_top"] = "#112233"
	preset["sky_horizon"] = "#445566"
	var values := StorybookAtmosphere.sky_values(preset)
	assert_object(values["sky_top_color"]).is_equal(Color("#112233"))
	assert_object(values["sky_horizon_color"]).is_equal(Color("#445566"))


func test_missing_sky_colours_are_derived_from_fog_and_ambient() -> void:
	var values := StorybookAtmosphere.sky_values(LAKE_PRESET)
	var top: Color = values["sky_top_color"]
	var horizon: Color = values["sky_horizon_color"]
	# The horizon is the pale, misty band; the zenith is darker and bluer.
	assert_bool(horizon.get_luminance() > top.get_luminance()).is_true()
	assert_bool(top.b >= top.r).is_true()
	assert_object(values["sun_glow_color"]).is_equal(Color("#FFD9A8"))


func test_cloud_coverage_defaults_to_half_sky() -> void:
	assert_float(StorybookAtmosphere.sky_values(LAKE_PRESET)["cloud_coverage"]).is_equal(0.5)
	var overcast := LAKE_PRESET.duplicate()
	overcast["cloud_coverage"] = 0.9
	assert_float(StorybookAtmosphere.sky_values(overcast)["cloud_coverage"]).is_equal(0.9)


func test_unknown_water_kind_falls_back_to_the_lake() -> void:
	var material := StorybookAtmosphere.make_water_material("nope")
	assert_object(material.get_shader_parameter("deep_color")).is_equal(Color("#1C3236"))


func test_every_water_kind_has_its_bible_colours() -> void:
	for kind: String in StorybookAtmosphere.WATER_KINDS:
		var spec: Dictionary = StorybookAtmosphere.WATER_KINDS[kind]
		for key: String in ["deep", "shallow", "foam", "fade"]:
			(
				assert_bool(spec.has(key))
				. override_failure_message("%s lacks %s" % [kind, key])
				. is_true()
			)


func test_ellipse_points_stay_inside_and_repeat_with_the_seed() -> void:
	var lake := {"c": [100.0, -60.0], "a": 30.0, "b": 20.0}
	var flat := func(_x: float, _z: float) -> float: return 2.0
	var first := StorybookAtmosphere.ellipse_points(lake, 25, 7, flat)
	var again := StorybookAtmosphere.ellipse_points(lake, 25, 7, flat)
	assert_int(first.size()).is_equal(25)
	assert_bool(first == again).is_true()
	for p in first:
		var u := (p.x - 100.0) / 30.0
		var v := (p.z + 60.0) / 20.0
		assert_bool(u * u + v * v <= 1.0001).is_true()
		assert_float(p.y).is_equal(2.0)
