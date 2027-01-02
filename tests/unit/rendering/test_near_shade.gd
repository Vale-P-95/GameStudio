## NearShade: it takes the place of the occlusion of the engine and gives it back, steps aside in
## rooms, and its constants are laid out as its shader reads them.
extends GdUnitTestSuite


func _node(shaded: bool) -> WorldEnvironment:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.environment = Environment.new()
	node.environment.ssao_enabled = shaded
	node.environment.ssao_radius = 1.2
	return node


func test_it_takes_the_place_of_the_engine_and_gives_it_back() -> void:
	var node := _node(true)
	var effect := NearShade.take_over(node)
	assert_object(NearShade.of(node)).is_same(effect)
	assert_bool(node.environment.ssao_enabled).is_false()
	assert_int(node.compositor.compositor_effects.size()).is_equal(2)
	NearShade.give_back(node)
	assert_object(NearShade.of(node)).is_null()
	assert_bool(node.environment.ssao_enabled).is_true()


func test_where_there_was_no_occlusion_it_adds_none() -> void:
	var node := _node(false)
	assert_object(NearShade.take_over(node)).is_null()
	NearShade.give_back(node)
	assert_bool(node.environment.ssao_enabled).is_false()


func test_it_asks_for_no_normals() -> void:
	# They are what makes the occlusion of the engine dear.
	var node := _node(true)
	NearShade.take_over(node)
	for effect in node.compositor.compositor_effects:
		assert_bool(effect.needs_normal_roughness).is_false()


func test_it_steps_aside_for_rooms_and_for_the_engine() -> void:
	var node := _node(true)
	var effect := NearShade.take_over(node)
	assert_bool(effect.is_at_home()).is_true()
	node.environment.ssao_enabled = true
	assert_bool(effect.is_at_home()).is_false()
	node.environment = Environment.new()
	assert_bool(effect.is_at_home()).is_false()


func test_constants_follow_the_order_of_the_shader() -> void:
	var effect := NearShade.take_over(_node(true))
	var lens := Projection.create_perspective(65.0, 16.0 / 9.0, 0.05, 4000.0)
	var bytes := effect.push_constant(lens, Vector2i(200, 100))
	assert_int(bytes.size()).is_equal(NearShade.PUSH_BYTES)
	assert_float(bytes.decode_float(8)).is_equal_approx(0.005, 1e-6)
	assert_float(bytes.decode_float(20)).is_equal_approx(tan(deg_to_rad(32.5)), 1e-4)
	assert_float(bytes.decode_float(32)).is_equal_approx(1.2, 1e-5)
	assert_float(bytes.decode_float(60)).is_equal_approx(NearShade.FADE_TO, 1e-3)
	assert_float(bytes.decode_float(64)).is_equal_approx(0.98, 1e-5)
