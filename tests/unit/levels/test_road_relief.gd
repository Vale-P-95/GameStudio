## The lines that RoadRelief writes into the storybook ground shader, and the road that sways.
extends GdUnitTestSuite

const LANDS: Array[String] = ["stillmere", "hollow_plains", "cedar_deep"]


func test_the_roads_enter_the_shader_once() -> void:
	var code := RoadRelief.patched(_storybook())
	assert_int(code.count("RoadWay road_way(vec2 at) {")).is_equal(1)
	assert_int(code.count("float road_on = 0.0;")).is_equal(1)
	assert_str(code).contains("near * (1.0 - road_on);")
	# The relief is known before the paint of the meadow reads the share of turf.
	assert_int(code.find("straw = mix(straw")).is_less(code.find("float meadow_far"))


func test_the_sun_is_declared_once() -> void:
	assert_int(RoadRelief.patched(_storybook()).count(RoadRelief.SUN)).is_equal(1)
	var shaded := '#include "%s"\n' % RoadRelief.SUN_FILE + _storybook()
	assert_int(RoadRelief.patched(shaded).count(RoadRelief.SUN)).is_equal(0)


func test_the_yard_follows_the_ground_that_the_eye_meets() -> void:
	var code := _storybook().replace(
		TerrainQuality.YARD_AT, TerrainQuality.YARD_PAINT + TerrainQuality.YARD_AT
	)
	assert_str(RoadRelief.patched(code)).contains("length(ground_at - yard.xy)")


func test_a_changed_shader_keeps_its_flat_roads() -> void:
	var other := _storybook().replace("float eye = length(VERTEX);", "")
	assert_str(RoadRelief.patched(other)).is_equal(other)


func test_a_road_covers_turf_its_earth_and_the_named_layers() -> void:
	assert_int(RoadRelief.cover_bits([], 1)).is_equal(0b11)
	assert_int(RoadRelief.cover_bits([3, 5.0], 2)).is_equal(0b101101)


func test_a_road_sways_only_when_asked() -> void:
	var road := [[[-20.0, 0.0], [20.0, 0.0]], 2.0]
	var sway := func(x: float, _z: float, half: float) -> float: return half * 0.25 * signf(x)
	var image := RoadMap.build([road], 64.0, sway)
	assert_float(image.get_pixel(40, 32).g * RoadMap.REACH).is_equal_approx(1.5, 0.05)
	assert_float(image.get_pixel(24, 32).g * RoadMap.REACH).is_equal_approx(2.5, 0.05)
	assert_float(image.get_pixel(40, 34).r).is_equal(
		RoadMap.build([road], 64.0).get_pixel(40, 34).r
	)


func test_every_value_of_a_land_is_known() -> void:
	for land in LANDS:
		var rules := LandDressing.load_rules(
			"res://src/levels/%s/data/%s_dressing.json" % [land, land]
		)
		for key: String in rules["ground"]["roads"]:
			assert_array(RoadRelief.DEFAULTS.keys() + ["over", "earth", "crust"]).contains([key])


func _storybook() -> String:
	return (
		TerrainQuality.STORYBOOK_HEAD
		+ "void fragment() {\n"
		+ TerrainQuality.STORYBOOK_PAINT
		+ "}\n"
	)
