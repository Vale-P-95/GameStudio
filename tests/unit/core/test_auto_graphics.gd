extends GdUnitTestSuite

const QHD := Vector2i(2560, 1440)
const FRAME := 1.0 / 60.0


func test_the_first_step_is_the_full_picture() -> void:
	var ladder := AutoGraphics.make_ladder(QHD)
	assert_float(ladder[0]["scale"]).is_equal(1.0)
	assert_int(ladder[0]["quality"]).is_equal(GraphicsSettings.Quality.HIGH)
	# Resolution goes down to the floor before the quality is touched.
	assert_float(ladder[5]["scale"]).is_equal(0.67)
	assert_int(ladder[5]["quality"]).is_equal(GraphicsSettings.Quality.HIGH)
	assert_int(ladder[6]["quality"]).is_equal(GraphicsSettings.Quality.MEDIUM)


func test_a_4k_screen_may_go_to_half_before_losing_quality() -> void:
	var ladder := AutoGraphics.make_ladder(Vector2i(3840, 2160))
	assert_float(ladder[7]["scale"]).is_equal(0.5)
	assert_int(ladder[7]["quality"]).is_equal(GraphicsSettings.Quality.HIGH)


func test_the_first_guess_follows_the_card_and_the_screen() -> void:
	var auto := AutoGraphics.new(QHD)
	var separate := auto.first_guess(RenderingDevice.DEVICE_TYPE_DISCRETE_GPU, QHD)
	assert_float(auto.ladder[separate]["scale"]).is_equal(0.77)
	var full_hd := Vector2i(1920, 1080)
	var small := AutoGraphics.new(full_hd)
	assert_int(small.first_guess(RenderingDevice.DEVICE_TYPE_DISCRETE_GPU, full_hd)).is_equal(0)
	var built_in := auto.first_guess(RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU, QHD)
	assert_int(auto.ladder[built_in]["quality"]).is_equal(GraphicsSettings.Quality.MEDIUM)


func test_a_slow_card_steps_down_and_a_spike_does_not() -> void:
	var auto := AutoGraphics.new(QHD)
	auto.start_at(0)
	_run(auto, 12.0, 10.0)
	auto.add_sample(60.0, FRAME)
	_run(auto, 12.0, 5.0)
	assert_int(auto.step).is_equal(0)
	_run(auto, 18.0, 6.0)
	assert_int(auto.step).is_equal(1)


func test_room_is_taken_back_slowly() -> void:
	var auto := AutoGraphics.new(QHD)
	auto.start_at(3)
	_run(auto, 9.0, 5.0)
	assert_int(auto.step).is_equal(3)
	_run(auto, 9.0, 5.0)
	assert_int(auto.step).is_equal(2)


func test_a_climb_that_had_to_be_undone_is_not_tried_again() -> void:
	var auto := AutoGraphics.new(QHD)
	auto.start_at(3)
	_run(auto, 9.0, 10.0)
	assert_int(auto.step).is_equal(2)
	_run(auto, 17.0, 6.0)
	assert_int(auto.step).is_equal(3)
	_run(auto, 9.0, 60.0)
	assert_int(auto.step).is_equal(3)


func test_a_limit_of_thirty_frames_gives_the_card_twice_the_time() -> void:
	var auto := AutoGraphics.new(QHD, 30)
	auto.start_at(0)
	_run(auto, 28.0, 20.0)
	assert_int(auto.step).is_equal(0)


func test_choosing_by_hand_starts_from_what_is_on_screen() -> void:
	var settings := GraphicsSettings.new(create_temp_dir("auto").path_join("s.cfg"))
	settings.auto = true
	settings.auto_step = 3
	settings.upscaler = GraphicsSettings.Upscaler.SHARP
	var viewport: SubViewport = auto_free(SubViewport.new())
	viewport.size = QHD
	add_child(viewport)
	settings.apply_picture(viewport)
	assert_float(viewport.scaling_3d_scale).is_equal_approx(0.77, 0.001)
	assert_int(viewport.scaling_3d_mode).is_equal(Viewport.SCALING_3D_MODE_FSR)
	settings.stop_automatic()
	assert_bool(settings.auto).is_false()
	assert_float(GraphicsSettings.SCALES[settings.render_scale]).is_equal(0.75)


func test_the_game_starts_at_two_thirds_rebuilt_over_time() -> void:
	var settings := GraphicsSettings.new()
	var viewport: SubViewport = auto_free(SubViewport.new())
	add_child(viewport)
	settings.apply_picture(viewport)
	assert_int(viewport.scaling_3d_mode).is_equal(Viewport.SCALING_3D_MODE_FSR2)
	assert_float(viewport.scaling_3d_scale).is_equal_approx(0.67, 0.001)
	assert_int(viewport.msaa_3d).is_equal(Viewport.MSAA_DISABLED)


func test_lighter_levels_follow_the_dots_really_drawn() -> void:
	var settings := GraphicsSettings.new()
	var viewport: SubViewport = auto_free(SubViewport.new())
	add_child(viewport)
	settings.apply_picture(viewport)
	assert_float(viewport.mesh_lod_threshold).is_equal_approx(1.0 / 0.67, 0.001)
	settings.render_scale = GraphicsSettings.SCALES.find(0.5)
	settings.apply_picture(viewport)
	assert_float(viewport.mesh_lod_threshold).is_equal(GraphicsSettings.LEAST_DETAIL)
	settings.render_scale = 0
	settings.apply_picture(viewport)
	assert_float(viewport.mesh_lod_threshold).is_equal(1.0)


func test_lighter_levels_are_only_for_fsr_2_and_can_be_switched_off() -> void:
	var settings := GraphicsSettings.new()
	var viewport: SubViewport = auto_free(SubViewport.new())
	add_child(viewport)
	settings.apply_picture(viewport)
	settings.detail_by_drawn_dots = false
	settings.apply_picture(viewport)
	assert_float(viewport.mesh_lod_threshold).is_equal(1.0)
	settings.detail_by_drawn_dots = true
	settings.upscaler = GraphicsSettings.Upscaler.SHARP
	settings.apply_picture(viewport)
	assert_float(viewport.mesh_lod_threshold).is_equal(1.0)


func test_at_full_size_the_picture_is_left_as_it_was() -> void:
	var settings := GraphicsSettings.new()
	settings.render_scale = 0
	settings.upscaler = GraphicsSettings.Upscaler.SHARP
	var viewport: SubViewport = auto_free(SubViewport.new())
	add_child(viewport)
	settings.apply_picture(viewport)
	assert_int(viewport.scaling_3d_mode).is_equal(Viewport.SCALING_3D_MODE_BILINEAR)
	assert_float(viewport.scaling_3d_scale).is_equal(1.0)


## Feeds `seconds` of frames that all take `gpu_ms`.
func _run(auto: AutoGraphics, gpu_ms: float, seconds: float) -> void:
	for i in int(seconds / FRAME):
		auto.add_sample(gpu_ms, FRAME)
