extends GdUnitTestSuite
## Under FSR 2.2 the shadows of sun and open sky read their map half as many times, and their edge
## is blurred more to stay as wide. In any other case nothing changes.

const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const NOON := 12.0
const NIGHT := 23.0

var _level: NarrowsPorto
var _sky: OpenSky
var _sky_blur := 0.0
var _upscaler: GraphicsSettings.Upscaler


func before() -> void:
	_upscaler = GameSession.graphics.upscaler
	_level = LEVEL.instantiate()
	_sky = _level.get_node(^"OpenSky")
	_sky_blur = _sky.shadow_blur
	_level.with_player = false
	add_child(_level)
	_level.get_node(^"DayNightCycle").set_process(false)
	_sky.set_process(false)


func after() -> void:
	GameSession.graphics.upscaler = _upscaler
	_level.free()
	# What the project asks for, as it was before the harbour.
	RenderingServer.directional_soft_shadow_filter_set_quality(
		ProjectSettings.get_setting(
			"rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality"
		)
	)


func _blurs_at(hour: float, upscaler: GraphicsSettings.Upscaler, high := true) -> Vector2:
	GameSession.graphics.upscaler = upscaler
	(_level.get_node(^"DayNightCycle") as DayNightCycle).time_of_day = hour
	_sky.visible = false
	_level.apply_quality(high)
	return Vector2(_level.sun.shadow_blur, _sky.shadow_blur)


func test_fsr_2_widens_both_edges() -> void:
	var wider := _blurs_at(NOON, GraphicsSettings.Upscaler.TEMPORAL)
	var kept := Vector2(_level.sun_shadow_blur, _sky_blur)
	assert_vector(wider).is_equal_approx(kept * NarrowsPorto.SAME_EDGE, Vector2.ONE * 0.001)


func test_without_fsr_2_at_night_and_on_low_nothing_changes() -> void:
	var kept := Vector2(_level.sun_shadow_blur, _sky_blur)
	for blurs: Vector2 in [
		_blurs_at(NOON, GraphicsSettings.Upscaler.SHARP),
		_blurs_at(NIGHT, GraphicsSettings.Upscaler.TEMPORAL),
		_blurs_at(NOON, GraphicsSettings.Upscaler.TEMPORAL, false),
	]:
		assert_vector(blurs).is_equal_approx(kept, Vector2.ONE * 0.001)


func test_it_can_be_taken_back_to_compare() -> void:
	_blurs_at(NOON, GraphicsSettings.Upscaler.TEMPORAL)
	_level.half_readings = false
	assert_float(_level.sun.shadow_blur).is_equal_approx(_level.sun_shadow_blur, 0.001)
	_level.half_readings = true
	assert_float(_level.sun.shadow_blur).is_greater(_level.sun_shadow_blur)
