extends GdUnitTestSuite

const LANDS: Array[String] = [
	"narrows", "eight_vales", "hollow_plains", "stillmere", "cedar_deep", "floe", "scrivenhold"
]


func _cycle(land: String) -> Dictionary:
	var path := "res://src/levels/%s/data/%s_light_presets.json" % [land, land]
	return JSON.parse_string(FileAccess.get_file_as_string(path))["day_cycle"]


func test_a_land_picks_its_own_clouds() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(
		sky, {"cloud_place": [0.3, 0.6], "cloud_belt": "swept", "belt_turn": 40, "belt_soft": 1.5}
	)

	assert_vector(sky.get_shader_parameter("cloud_place")).is_equal(Vector2(0.3, 0.6))
	var belt := sky.get_shader_parameter("cloud_belt") as Texture2D
	assert_str(belt.resource_path).is_equal(DayNightCycle.CLOUD_BELT % "swept")
	assert_float(sky.get_shader_parameter("belt_turn")).is_equal_approx(40.0, 0.001)
	assert_float(sky.get_shader_parameter("belt_soft")).is_equal_approx(1.5, 0.001)


func test_a_land_that_says_nothing_has_cumuli_and_a_bare_horizon() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(sky, {})

	var belt := sky.get_shader_parameter("cloud_belt") as Texture2D
	assert_str(belt.resource_path).is_equal(DayNightCycle.CLOUD_BELT % "cumuli")
	assert_bool(sky.get_shader_parameter("range_on")).is_false()


func test_a_land_without_a_far_range_lets_go_of_the_one_before() -> void:
	var sky := ShaderMaterial.new()

	DayNightCycle.shape_sky(sky, _cycle("eight_vales"))
	assert_bool(sky.get_shader_parameter("range_on")).is_true()
	DayNightCycle.shape_sky(sky, {})

	assert_bool(sky.get_shader_parameter("range_on")).is_false()
	assert_object(sky.get_shader_parameter("range_light")).is_null()


func test_every_land_has_its_clouds_and_its_far_country() -> void:
	for land in LANDS:
		var cycle := _cycle(land)
		assert_bool(ResourceLoader.exists(DayNightCycle.CLOUD_BELT % cycle["cloud_belt"])).is_true()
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
