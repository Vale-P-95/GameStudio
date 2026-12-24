## The parts of the adaptive shading that need no graphics card.
extends GdUnitTestSuite

const Probe := preload("res://tools/godot/rendering_ideas_probe.gd")


func test_the_side_of_the_tiles_comes_from_the_size_of_the_map() -> void:
	assert_vector(AdaptiveShading.tile_side(Vector2i(1920, 1080), Vector2i(120, 68))).is_equal(
		Vector2i(16, 16)
	)
	assert_vector(AdaptiveShading.tile_side(Vector2i(2560, 1440), Vector2i(320, 180))).is_equal(
		Vector2i(8, 8)
	)


func test_the_constants_follow_the_order_of_the_shader() -> void:
	var effect: AdaptiveShading = auto_free(AdaptiveShading.new())
	effect.sensitivity = 0.5
	var bytes := effect.push_constant(
		Projection(Transform3D(Basis(), Vector3(7, 8, 9))),
		Vector2i(2560, 1440),
		Vector2i(16, 16),
		8
	)
	assert_int(bytes.size()).is_equal(AdaptiveShading.PUSH_BYTES)
	assert_float(bytes.decode_float(48)).is_equal(7.0)
	assert_int(bytes.decode_s32(64)).is_equal(2560)
	assert_int(bytes.decode_s32(76)).is_equal(16)
	assert_float(bytes.decode_float(80)).is_equal(0.5)
	assert_int(bytes.decode_s32(92)).is_equal(8)


func test_switching_it_on_and_off_leaves_the_other_effects_alone() -> void:
	var viewport: SubViewport = auto_free(SubViewport.new())
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.compositor = Compositor.new()
	var other := CompositorEffect.new()
	node.compositor.compositor_effects = [other]
	AdaptiveShading.apply(viewport, node, AdaptiveShading.new())
	AdaptiveShading.apply(viewport, node, AdaptiveShading.new())
	assert_int(node.compositor.compositor_effects.size()).is_equal(2)
	assert_int(viewport.vrs_mode).is_equal(Viewport.VRS_TEXTURE)
	AdaptiveShading.apply(viewport, node, null)
	assert_array(node.compositor.compositor_effects).is_equal([other])
	assert_int(viewport.vrs_mode).is_equal(Viewport.VRS_DISABLED)


func test_the_share_of_colours_spared() -> void:
	# whole, two across, two down, four together
	assert_float(Probe.spared(PackedByteArray([0, 4, 1, 5]))).is_equal_approx(0.4375, 0.0001)
