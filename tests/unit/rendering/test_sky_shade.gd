extends GdUnitTestSuite
## SkyShade: the light of the sky keeps the strength of the land and takes our hue; the constants
## fit the shader; the compositor is left as it was.


func _luma(colour: Color) -> float:
	return colour.get_luminance()


func test_the_sky_is_as_strong_as_the_land_says() -> void:
	var effect := SkyShade.new()
	effect.sky_fill = 0.7
	effect.sky_share = 1.0
	for ambient: Color in [Color(0.28, 0.23, 0.17), Color(0.02, 0.03, 0.05)]:
		var light := effect.sky_light(ambient)
		var before := _luma(ambient.srgb_to_linear())
		assert_float(_luma(light.srgb_to_linear())).is_equal_approx(before * 0.7, 0.002)


func test_warm_land_light_leans_to_blue() -> void:
	var plain := Color(0.73, 0.66, 0.58)
	var light := SkyShade.new().sky_light(plain)
	assert_float(light.b).is_greater(plain.b)
	assert_float(light.r).is_less(plain.r)


func test_no_light_stays_no_light() -> void:
	var light := SkyShade.new().sky_light(Color.BLACK)
	assert_float(light.r + light.g + light.b).is_equal(0.0)


func test_the_constants_turn_depth_into_metres() -> void:
	var lens := Projection.create_perspective(60.0, 1.5, 0.05, 1000.0)
	var bytes := SkyShade.new().push_constant(lens, Vector2i(150, 100))
	assert_int(bytes.size()).is_equal(SkyShade.PUSH_BYTES)
	for far: float in [0.5, 12.0, 300.0]:
		var clip := lens * Vector4(0.0, 0.0, -far, 1.0)
		var metres := bytes.decode_float(20) / (clip.z / clip.w + bytes.decode_float(16))
		assert_float(metres).is_equal_approx(far, far * 0.01)


## The engine drops the whole pass, saying so only in the log, when the lengths differ.
func test_the_block_of_the_shader_is_as_long_as_what_it_gets() -> void:
	var code := FileAccess.get_file_as_string("res://src/rendering/sky_shade.glsl")
	var block := code.get_slice("uniform Params {", 1).get_slice("}", 0)
	var sizes := {"float": 4, "vec2": 8, "ivec2": 8, "vec4": 16}
	var bytes := 0
	for line in block.split("\n", false):
		var kind := line.strip_edges().get_slice(" ", 0)
		if kind != "":
			bytes += int(sizes[kind])
	assert_int(bytes).is_equal(SkyShade.PUSH_BYTES)


func test_the_other_effects_stay_when_it_comes_and_goes() -> void:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.environment = Environment.new()
	node.compositor = Compositor.new()
	var other := CompositorEffect.new()
	node.compositor.compositor_effects = [other]
	SkyShade.apply(node, SkyShade.new())
	SkyShade.apply(node, SkyShade.new())
	assert_array(node.compositor.compositor_effects).has_size(3)
	SkyShade.apply(node, null)
	assert_array(node.compositor.compositor_effects).contains_exactly([other])


func test_it_steps_aside_in_a_room() -> void:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.environment = Environment.new()
	var open_air := node.environment
	var effect := SkyShade.new()
	SkyShade.apply(node, effect)
	assert_bool(effect.is_outdoors()).is_true()
	node.environment = Environment.new()
	assert_bool(effect.is_outdoors()).is_false()
	node.environment = open_air
	assert_bool(effect.is_outdoors()).is_true()
