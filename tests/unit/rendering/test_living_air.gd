## The air with volume of Cedar Deep: what can be told without a graphics card.
extends GdUnitTestSuite

const FOLDER := "res://src/rendering/living_air/"
const HOURS: Array[float] = [0.0, 6.0, 9.5, 12.5, 18.0, 18.9, 19.5, 23.9]


func test_living_air_cedar_deep_waits_for_its_measure() -> void:
	var settings := AirSettings.for_land("cedar_deep")
	assert_object(settings).is_not_null()
	# D-069: on only once the time on the graphics card is inside its budget.
	assert_bool(settings.get("data")["on"]).is_false()


func test_living_air_land_without_file_has_none() -> void:
	assert_object(AirSettings.for_land("no_such_land")).is_null()


func test_living_air_without_a_card_stays_off() -> void:
	# Headless runs have no rendering device: the land must build all the same.
	var land: Node3D = auto_free(Node3D.new())
	LivingAir.follow_quality(land, true)
	assert_int(land.get_child_count()).is_equal(0)
	LivingAir.follow_quality(land, false)


func test_living_air_every_hour_has_all_its_numbers() -> void:
	var settings := AirSettings.for_land("cedar_deep")
	for hour in HOURS:
		var air: Dictionary = settings.call("sample", hour)
		for key: String in ["sigma", "height", "far_sigma", "sun_gain", "shade_gain", "gaps"]:
			assert_bool(is_finite(float(air[key]))).is_true()
		assert_float(float(air["sigma"])).is_greater(0.0)


func test_living_air_moon_does_not_get_the_strength_of_the_sun() -> void:
	var settings := AirSettings.for_land("cedar_deep")
	var evening: Dictionary = settings.call("sample", 18.0)
	var night: Dictionary = settings.call("sample", 19.1)
	assert_float(float(evening["sun_gain"])).is_greater(50.0)
	assert_float(float(night["sun_gain"])).is_less(2.0)


func test_living_air_effect_knows_every_number_of_the_file() -> void:
	var settings := AirSettings.for_land("cedar_deep")
	var known := LivingAirSettings.new()
	for key: String in settings.get("data")["effect"]:
		assert_bool(key in known).override_failure_message(key).is_true()


func test_living_air_shader_pieces_are_there() -> void:
	var asked := RegEx.create_from_string('"([a-z_]+\\.(?:glslinc|png))"')
	for script: String in ["living_air_effect.gd", "cloud_map.gd", "heavy_air.gd"]:
		var found := asked.search_all(FileAccess.get_file_as_string(FOLDER + script))
		assert_int(found.size()).is_greater(0)
		for one in found:
			assert_bool(FileAccess.file_exists(FOLDER + one.get_string(1))).is_true()
