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
	assert_object(material.get_shader_parameter("deep_color")).is_equal(Color("#4F6B66"))


func test_every_water_kind_has_its_bible_colours() -> void:
	for kind: String in StorybookAtmosphere.WATER_KINDS:
		var spec: Dictionary = StorybookAtmosphere.WATER_KINDS[kind]
		for key: String in ["deep", "shallow", "foam", "fade"]:
			assert_bool(spec.has(key)).override_failure_message("%s lacks %s" % [kind, key]).is_true()
