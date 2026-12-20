extends GdUnitTestSuite


func test_camera_relative_forward_with_zero_yaw() -> void:
	var dir := MovementMath.camera_relative(Vector2(0, -1), 0.0)
	assert_vector(dir).is_equal_approx(Vector3.FORWARD, Vector3.ONE * 0.001)


func test_camera_relative_rotates_with_yaw() -> void:
	# Camera turned 90 degrees left: pushing forward walks toward -X.
	var dir := MovementMath.camera_relative(Vector2(0, -1), PI * 0.5)
	assert_vector(dir).is_equal_approx(Vector3.LEFT, Vector3.ONE * 0.001)


func test_approach_limits_acceleration_and_keeps_vertical() -> void:
	var v := MovementMath.approach(Vector3(0, -3, 0), Vector3(10, 0, 0), 20.0, 0.1)
	assert_vector(v).is_equal_approx(Vector3(2, -3, 0), Vector3.ONE * 0.001)


func test_yaw_of_matches_forward() -> void:
	assert_float(MovementMath.yaw_of(Vector3.FORWARD)).is_equal_approx(0.0, 0.001)
	assert_float(MovementMath.yaw_of(Vector3.LEFT)).is_equal_approx(PI * 0.5, 0.001)


func test_dodge_button_tap_dodges_on_release() -> void:
	var input := PlayerInput.new()
	input.update_dodge_button(true, 0.016)
	input.update_dodge_button(true, 0.05)
	assert_bool(input.dodge_pressed).is_false()
	input.update_dodge_button(false, 0.016)
	assert_bool(input.dodge_pressed).is_true()
	assert_bool(input.sprint).is_false()


func test_dodge_button_hold_sprints_without_dodge() -> void:
	var input := PlayerInput.new()
	input.update_dodge_button(true, 0.016)
	for i in 20:
		input.update_dodge_button(true, 0.016)
	assert_bool(input.sprint).is_true()
	input.update_dodge_button(false, 0.016)
	assert_bool(input.dodge_pressed).is_false()
