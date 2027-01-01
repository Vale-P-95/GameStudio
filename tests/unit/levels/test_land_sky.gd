extends GdUnitTestSuite

const LANDS: Array[String] = [
	"narrows", "eight_vales", "hollow_plains", "stillmere", "cedar_deep", "floe", "scrivenhold"
]

const HARBOUR := "res://src/levels/narrows_porto/data/porto_luci.json"


func _cycle(land: String) -> Dictionary:
	var path := "res://src/levels/%s/data/%s_light_presets.json" % [land, land]
	return JSON.parse_string(FileAccess.get_file_as_string(path))["day_cycle"]


func test_a_land_picks_its_own_clouds() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(
		sky, {"cloud_place": [0.3, 0.6], "clouds": {"set": "swept", "soft": 0.4}}
	)

	assert_vector(sky.get_shader_parameter("cloud_place")).is_equal(Vector2(0.3, 0.6))
	var sheet := sky.get_shader_parameter("cloud_sheet") as Texture2D
	assert_str(sheet.resource_path).is_equal(CloudDrift.SHEET % "swept")
	assert_float(sky.get_shader_parameter("cloud_soft")).is_equal_approx(0.4, 0.001)


func test_a_land_that_says_nothing_has_cumuli_and_a_bare_horizon() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(sky, {})

	var sheet := sky.get_shader_parameter("cloud_sheet") as Texture2D
	assert_str(sheet.resource_path).is_equal(CloudDrift.SHEET % "cumuli")
	assert_bool(sky.get_shader_parameter("range_on")).is_false()


func test_a_land_without_a_far_range_lets_go_of_the_one_before() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(sky, _cycle("eight_vales"))
	assert_bool(sky.get_shader_parameter("range_on")).is_true()
	DayNightCycle.shape_sky(sky, {})

	assert_bool(sky.get_shader_parameter("range_on")).is_false()
	assert_object(sky.get_shader_parameter("range_light")).is_null()


func test_the_harbour_has_real_cirrus_and_who_does_not_ask_keeps_its_threads() -> void:
	var sky := ShaderMaterial.new()
	var harbour: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HARBOUR))

	DayNightCycle.shape_sky(sky, harbour["day_cycle"])

	assert_float(sky.get_shader_parameter("cirrus_ice")).is_greater(0.0)
	var sheet := sky.get_shader_parameter("cirrus_sheet") as Texture2D
	assert_str(sheet.resource_path).is_equal(DayNightCycle.CIRRUS_SHEET)
	DayNightCycle.shape_sky(sky, {})
	assert_float(sky.get_shader_parameter("cirrus_ice")).is_equal(0.0)


func test_every_land_has_its_clouds_and_its_far_country() -> void:
	for land in LANDS:
		var cycle := _cycle(land)
		var set_name: String = cycle["clouds"]["set"]
		assert_bool(ResourceLoader.exists(CloudDrift.SHEET % set_name)).is_true()
		assert_int(CloudDrift.pictures_of(set_name).size()).is_greater_equal(8)
		assert_str(cycle["range"]["name"]).is_equal(land)
		assert_bool(ResourceLoader.exists(DayNightCycle.RANGE_LIGHT % land)).is_true()
		assert_bool(ResourceLoader.exists(DayNightCycle.RANGE_PAINT % land)).is_true()


func test_the_pictures_of_the_sky_are_compressed_for_the_card() -> void:
	var folder := "res://assets/art/sky/"
	for file in DirAccess.get_files_at(folder):
		if not file.ends_with(".png.import"):
			continue
		var how := ConfigFile.new()
		assert_int(how.load(folder + file)).is_equal(OK)
		assert_int(how.get_value("params", "compress/mode")).is_equal(2)
		assert_bool(how.get_value("params", "mipmaps/generate")).is_true()


func test_the_sun_is_a_small_disc_and_only_narrows_has_a_great_moon() -> void:
	# Headless there is no renderer to ask for the default values: they are read in the code.
	var code := (load("res://assets/art/shaders/storybook_sky.gdshader") as Shader).code
	var sun := _default_of(code, "sun_disc_size")
	var moon := _default_of(code, "moon_disc_size")
	assert_float(rad_to_deg(acos(1.0 - sun)) * 2.0).is_between(2.0, 4.0)
	for land in LANDS:
		var size := float((_cycle(land).get("moon", {}) as Dictionary).get("size", 1.0))
		var wide := rad_to_deg(acos(1.0 - moon * size)) * 2.0
		assert_float(wide).is_between(3.0, 15.0 if land == "narrows" else 6.0)


func _default_of(code: String, uniform_name: String) -> float:
	var pattern := RegEx.create_from_string("uniform float %s[^=]*= ([0-9.]+);" % uniform_name)
	return float(pattern.search(code).get_string(1))
