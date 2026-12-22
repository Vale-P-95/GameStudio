extends GdUnitTestSuite

const WIDEST := 2.356


func test_the_view_eases_behind_the_walk() -> void:
	var walk := Vector3.RIGHT
	var goal := MovementMath.yaw_of(walk)
	var after := PlayerCamera.recentred_yaw(0.0, walk, 0.5, 1.2, WIDEST)
	assert_float(absf(angle_difference(after, goal))).is_less(absf(angle_difference(0.0, goal)))
	assert_float(absf(after)).is_less(absf(goal))


func test_walking_towards_the_camera_leaves_the_view_alone() -> void:
	var after := PlayerCamera.recentred_yaw(0.0, Vector3.BACK, 0.5, 1.2, WIDEST)
	assert_float(after).is_equal(0.0)
