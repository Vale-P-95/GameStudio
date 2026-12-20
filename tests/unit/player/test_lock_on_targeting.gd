extends GdUnitTestSuite

const RANGE := 20.0


func _points(values: Array) -> Array[Vector3]:
	var out: Array[Vector3] = []
	out.assign(values)
	return out


func test_pick_best_prefers_centred_target() -> void:
	var points := _points([Vector3(-6, 0, -6), Vector3(0, 0, -8), Vector3(6, 0, -6)])
	var best := LockOnTargeting.pick_best(Vector3.ZERO, Vector3.FORWARD, points, RANGE)
	assert_int(best).is_equal(1)


func test_pick_best_ignores_targets_behind() -> void:
	var points := _points([Vector3(0, 0, 5)])
	assert_int(LockOnTargeting.pick_best(Vector3.ZERO, Vector3.FORWARD, points, RANGE)).is_equal(-1)


func test_pick_best_ignores_out_of_range() -> void:
	var points := _points([Vector3(0, 0, -30)])
	assert_int(LockOnTargeting.pick_best(Vector3.ZERO, Vector3.FORWARD, points, RANGE)).is_equal(-1)


func test_pick_best_closer_wins_at_same_angle() -> void:
	var points := _points([Vector3(0, 0, -15), Vector3(0, 0, -5)])
	assert_int(LockOnTargeting.pick_best(Vector3.ZERO, Vector3.FORWARD, points, RANGE)).is_equal(1)


func test_pick_next_right_and_left() -> void:
	# Looking down -Z: +X is to the right.
	var points := _points([Vector3(0, 0, -8), Vector3(5, 0, -8), Vector3(-5, 0, -8)])
	assert_int(LockOnTargeting.pick_next(Vector3.ZERO, points, 0, 1, RANGE)).is_equal(1)
	assert_int(LockOnTargeting.pick_next(Vector3.ZERO, points, 0, -1, RANGE)).is_equal(2)


func test_pick_next_keeps_current_when_nothing_on_that_side() -> void:
	var points := _points([Vector3(0, 0, -8), Vector3(-5, 0, -8)])
	assert_int(LockOnTargeting.pick_next(Vector3.ZERO, points, 0, 1, RANGE)).is_equal(0)
