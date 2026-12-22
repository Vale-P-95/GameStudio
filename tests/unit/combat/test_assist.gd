extends GdUnitTestSuite
## "Pencil pages" and the screen marks (piano del combattimento, B3 and B4).

var _before: AccessibilitySettings


func before_test() -> void:
	_before = GameSession.accessibility
	GameSession.accessibility = AccessibilitySettings.new()


func after_test() -> void:
	GameSession.accessibility = _before


func test_assist_values_are_saved_and_read_back() -> void:
	var path := create_temp_dir("assist") + "/settings.cfg"
	var saved := AccessibilitySettings.new()
	saved.parry_window_scale = 1.6
	saved.game_speed = 0.8
	saved.offscreen_indicator = false
	saved.save_assist(path)
	var loaded := AccessibilitySettings.new()
	loaded.load_assist(path)
	assert_float(loaded.parry_window_scale).is_equal_approx(1.6, 0.001)
	assert_float(loaded.game_speed).is_equal_approx(0.8, 0.001)
	assert_bool(loaded.offscreen_indicator).is_false()
	assert_float(loaded.posture_scale).is_equal(1.0)


func test_posture_scale_breaks_posture_sooner() -> void:
	var resolve: ResolveComponent = auto_free(ResolveComponent.new())
	resolve.max_poise = 50.0
	resolve.reset()
	GameSession.accessibility.posture_scale = 2.0
	resolve.damage_posture(25.0)
	assert_bool(resolve.is_stunned()).is_true()


func test_posture_under_half_is_cracked_until_it_recovers_or_breaks() -> void:
	var resolve: ResolveComponent = auto_free(ResolveComponent.new())
	resolve.max_poise = 50.0
	resolve.poise_regen = 10.0
	resolve.reset()
	var changes: Array[bool] = []
	resolve.cracked_changed.connect(func(on: bool) -> void: changes.append(on))
	resolve.damage_posture(20.0)
	assert_bool(resolve.is_cracked()).is_false()
	resolve.damage_posture(10.0)
	assert_bool(resolve.is_cracked()).is_true()
	resolve.tick(1.0)
	assert_bool(resolve.is_cracked()).is_false()
	resolve.damage_posture(10.0)
	resolve.damage_posture(30.0)
	assert_bool(resolve.is_stunned()).is_true()
	assert_bool(resolve.is_cracked()).is_false()
	assert_array(changes).is_equal([true, false, true, false])


func test_edge_direction_points_to_where_the_attacker_is() -> void:
	# Camera space: x right, y up, -z forward.
	assert_vector(CombatMarkers.edge_direction(Vector3(5, 0, -1))).is_equal_approx(
		Vector2(1, -0.0).normalized(), Vector2(0.01, 0.01)
	)
	assert_vector(CombatMarkers.edge_direction(Vector3(0, 0, 4))).is_equal(Vector2.DOWN)
	assert_vector(CombatMarkers.edge_direction(Vector3(-3, 0, 4))).is_equal_approx(
		Vector2(-0.6, 0.8), Vector2(0.01, 0.01)
	)


func test_edge_point_stays_inside_the_margin() -> void:
	var screen := Vector2(1000, 600)
	assert_vector(CombatMarkers.edge_point(Vector2.RIGHT, screen, 50.0)).is_equal(Vector2(950, 300))
	assert_vector(CombatMarkers.edge_point(Vector2.DOWN, screen, 50.0)).is_equal(Vector2(500, 550))


func test_the_pencil_pages_screen_changes_the_settings() -> void:
	var screen := AssistScreen.new()
	screen.settings = AccessibilitySettings.new()
	screen.path = create_temp_dir("assist_screen") + "/settings.cfg"
	add_child(screen)
	var slider: HSlider = screen.find_child("parry_window_scale", true, false)
	slider.value = 1.5
	assert_float(screen.settings.parry_window_scale).is_equal_approx(1.5, 0.001)
	screen.close()
	var loaded := AccessibilitySettings.new()
	loaded.load_assist(screen.path)
	assert_float(loaded.parry_window_scale).is_equal_approx(1.5, 0.001)
