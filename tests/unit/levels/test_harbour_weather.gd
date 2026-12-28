extends GdUnitTestSuite
## The grey weather of the new harbour: it takes the sun away and gives back light from the whole
## sky, and leaves everything as it was when it goes.

const HARBOUR := "res://src/levels/narrows_porto/narrows_porto.tscn"

var _port: NarrowsPorto
var _weather: HarbourWeather
var _clock: DayNightCycle


func before_test() -> void:
	_port = auto_free((load(HARBOUR) as PackedScene).instantiate())
	_port.with_player = false
	add_child(_port)
	# The clock reads its hours and paints its sky after the first frames.
	for i in 3:
		await get_tree().process_frame
	_weather = _port.get_node("Weather") as HarbourWeather
	_clock = _port.get_node("DayNightCycle") as DayNightCycle
	_clock.set_process(false)
	_clock.time_of_day = 13.0


func test_an_overcast_noon_has_no_sun_to_speak_of_and_more_light_from_the_sky() -> void:
	_clock.apply()
	var sun := _port.sun.light_energy
	var ambient := _port.environment.ambient_light_energy
	_weather.overcast = 1.0
	_clock.apply()
	assert_float(_port.sun.light_energy).is_less(sun * 0.2)
	assert_float(_port.environment.ambient_light_energy).is_greater(ambient * 1.5)
	assert_float(_sky(&"stratus")).is_equal(1.0)


func test_the_mist_thickens_the_air_and_veils_the_sky() -> void:
	_weather.mist = 1.0
	_clock.apply()
	assert_float(_port.environment.fog_density).is_equal_approx(_weather.mist_density, 0.0001)
	assert_float(_sky(&"mist_veil")).is_equal(1.0)


func test_when_it_clears_everything_is_as_before() -> void:
	_clock.apply()
	var before := _light()
	_weather.overcast = 1.0
	_weather.mist = 1.0
	_clock.apply()
	assert_array(_light()).is_not_equal(before)
	_weather.overcast = 0.0
	_weather.mist = 0.0
	_clock.apply()
	assert_array(_light()).is_equal(before)


func _light() -> Array:
	var air := _port.environment
	return [
		_port.sun.light_energy,
		air.ambient_light_energy,
		air.ambient_light_color,
		air.fog_light_color,
		air.fog_light_energy,
		air.fog_density,
		air.fog_sun_scatter,
		air.fog_aerial_perspective,
		_sky(&"cloud_coverage"),
		_sky(&"sky_top_color"),
		_sky(&"stratus"),
		_sky(&"mist_veil"),
	]


func _sky(title: StringName) -> Variant:
	return (_port.environment.sky.sky_material as ShaderMaterial).get_shader_parameter(title)


func test_the_lanterns_are_lit_by_day_only_under_a_dark_sky() -> void:
	var corners := _port.find_children("*", "FinishedCorner", false, false)
	assert_array(corners).is_not_empty()
	for overcast: float in [0.0, 1.0]:
		_weather.overcast = overcast
		_clock.apply()
		for corner: FinishedCorner in corners:
			assert_float(corner.gloom).is_equal_approx(_weather.lamps_lit * overcast, 0.0001)


func test_at_sunset_the_horizon_has_two_colours_and_only_the_clock_of_that_hour_asks_for_them(
) -> void:
	_clock.apply()
	assert_float(_sky(&"far_side")).is_equal(0.0)
	assert_float(_port.environment.ambient_light_sky_contribution).is_equal_approx(0.5, 0.0001)
	_clock.time_of_day = 18.4
	_clock.apply()
	assert_float(_sky(&"far_side")).is_equal(1.0)
	assert_float(_port.environment.ambient_light_sky_contribution).is_equal_approx(0.2, 0.0001)
	_weather.overcast = 1.0
	_clock.apply()
	assert_float(_sky(&"far_side")).is_less(0.5)
