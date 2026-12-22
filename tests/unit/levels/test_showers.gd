extends GdUnitTestSuite

const SPEC := {"chance": 1.0, "hours": 3.0, "peak": 0.8}


func test_the_first_day_and_a_land_without_showers_stay_dry() -> void:
	for hour in 24:
		assert_float(Showers.amount(0, hour, SPEC)).is_equal(0.0)
		assert_float(Showers.amount(3, hour, {})).is_equal(0.0)


func test_a_shower_reaches_its_peak_and_ends_the_same_day() -> void:
	var highest := 0.0
	for step in 240:
		highest = maxf(highest, Showers.amount(3, step / 10.0, SPEC))

	assert_float(highest).is_equal_approx(0.8, 0.001)
	assert_float(Showers.amount(3, 23.0, SPEC)).is_equal(0.0)


func test_rain_weakens_the_sun_and_closes_the_sky() -> void:
	var clear := {
		"energy": 2.0,
		"fog_density": 0.002,
		"cloud_coverage": 0.2,
		"sky_top": Color("#2F7CCB"),
	}

	var wet := Showers.overcast(clear, 1.0)

	assert_float(wet["energy"]).is_less(1.0)
	assert_float(wet["fog_density"]).is_greater(0.002)
	assert_float(wet["cloud_coverage"]).is_greater(0.9)
	assert_float((wet["sky_top"] as Color).s).is_less((clear["sky_top"] as Color).s)
	assert_float(clear["energy"]).is_equal(2.0)


func test_distance_fog_leaves_the_near_ground_clear() -> void:
	var env := Environment.new()

	DayNightCycle.apply_depth_fog(env, {"begin": 40, "end": 300, "strength": 200}, 0.01)

	assert_int(env.fog_mode).is_equal(Environment.FOG_MODE_DEPTH)
	assert_float(env.fog_depth_begin).is_equal(40.0)
	assert_float(env.fog_density).is_equal_approx(0.92, 0.001)
