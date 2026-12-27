extends GdUnitTestSuite
## SplitShading: the small picture, the lens moved aside and the giving back of the screen.


func test_the_small_picture_has_an_edge_point_for_every_pixel() -> void:
	for screen: Vector2i in [Vector2i(2560, 1440), Vector2i(1921, 1081), Vector2i(1, 1)]:
		var small := SplitShading.small_size(screen)
		assert_int(small.x * small.y * 4).is_greater_equal(screen.x * screen.y)


func test_the_share_of_the_side_makes_the_small_picture_larger() -> void:
	assert_vector(SplitShading.small_size(Vector2i(2560, 1440), 0.75)).is_equal(
		Vector2i(1920, 1080)
	)


func test_a_round_of_looks_leans_to_no_side() -> void:
	var sum := Vector2.ZERO
	for look in SplitShading.LOOKS:
		sum += look
	assert_vector(sum).is_equal_approx(Vector2.ZERO, Vector2.ONE * 0.0001)


func test_the_near_plane_is_that_of_the_camera() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	camera.fov = 60.0
	camera.near = 0.1
	var plane := SplitShading.near_plane(camera, 16.0 / 9.0)
	var lens := Projection.create_frustum_aspect(plane.x, 16.0 / 9.0, Vector2.ZERO, 0.1, 100.0)
	var expected := Projection.create_perspective(60.0, 16.0 / 9.0, 0.1, 100.0)
	assert_float(lens.y.y).is_equal_approx(expected.y.y, 0.001)
	assert_float(lens.x.x).is_equal_approx(expected.x.x, 0.001)


func test_the_nudge_is_read_from_the_lens() -> void:
	var lens := Projection.create_perspective(60.0, 16.0 / 9.0, 0.1, 100.0)
	assert_vector(SplitShadingEye.nudge_of(lens, Vector2i(1280, 720))).is_equal(Vector2.ZERO)
	var aside := lens
	aside.z.x = 0.5 / 1280.0
	aside.z.y = -0.5 / 720.0
	var nudge := SplitShadingEye.nudge_of(aside, Vector2i(1280, 720))
	assert_vector(nudge).is_equal_approx(Vector2(-0.25, 0.25), Vector2.ONE * 0.0001)
	assert_bool(SplitShadingEye.straight(aside) == lens).is_true()


func test_the_constants_fill_what_the_shader_reads() -> void:
	var eye := SplitShadingEye.new()
	var bytes := eye.push_constant(
		Projection.IDENTITY, Vector2i(2560, 1440), Vector2i(1280, 720), Vector2(0.25, -0.25), 6.0
	)
	assert_int(bytes.size()).is_equal(SplitShadingEye.PUSH_BYTES)
	assert_int(bytes.decode_s32(64)).is_equal(2560)
	assert_int(bytes.decode_s32(76)).is_equal(720)
	assert_float(bytes.decode_float(84)).is_equal_approx(-0.25, 0.0001)
	assert_float(bytes.decode_float(88)).is_equal_approx(6.0, 0.0001)
	assert_float(bytes.decode_float(100)).is_equal_approx(eye.centre, 0.0001)
	assert_float(bytes.decode_float(108)).is_equal_approx(eye.doubt, 0.0001)


func test_the_finish_of_the_land_passes_to_the_screen() -> void:
	var screen: SubViewport = auto_free(SubViewport.new())
	screen.own_world_3d = true
	screen.size = Vector2i(64, 32)
	add_child(screen)
	var camera := Camera3D.new()
	camera.environment = Environment.new()
	camera.environment.glow_enabled = true
	camera.environment.tonemap_exposure = 1.7
	screen.add_child(camera)
	camera.make_current()
	var split := SplitShading.new()
	screen.add_child(split)
	split._prepare()
	assert_vector(split.small.size).is_equal(Vector2i(32, 16))
	assert_bool(split._finish.glow_enabled).is_true()
	assert_float(split._finish.tonemap_exposure).is_equal_approx(1.7, 0.0001)
	assert_object(screen.get_camera_3d()).is_same(camera)
	screen.remove_child(split)
	split.free()
