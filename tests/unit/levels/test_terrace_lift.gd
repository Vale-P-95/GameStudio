extends GdUnitTestSuite
## The goods hoist of the Narrows terraces: when it leaves, when it answers a
## call, how it travels (design/levels/narrows/gen_terraces.py, LIFT).

const STEP := 1.0 / 60.0
const SPEC := {"x": 75.4, "z": -25.5, "low": 25.6, "high": 32.1}
const LOW := 25.6 + TerraceLift.LIP
const HIGH := 32.1


func _lift() -> TerraceLift:
	var lift: TerraceLift = auto_free(TerraceLift.new())
	lift.build(SPEC)
	return lift


func _run(
	lift: TerraceLift, seconds: float, rider: bool, low: bool = false, high: bool = false
) -> void:
	for i in roundi(seconds / STEP):
		lift.step(STEP, rider, low, high)


func test_it_starts_at_the_bottom() -> void:
	var lift := _lift()
	assert_float(lift.height).is_equal_approx(LOW, 0.001)
	assert_vector(lift.position).is_equal_approx(Vector3(75.4, 0.0, -25.5), Vector3.ONE * 0.001)


func test_it_waits_for_the_rider_to_settle_before_leaving() -> void:
	var lift := _lift()
	_run(lift, 0.7, true)
	assert_bool(lift.is_moving()).is_false()
	_run(lift, 0.2, true)
	assert_bool(lift.is_moving()).is_true()


func test_a_short_visit_does_not_add_up_to_a_trip() -> void:
	var lift := _lift()
	_run(lift, 0.5, true)
	_run(lift, 0.1, false)
	_run(lift, 0.5, true)
	assert_bool(lift.is_moving()).is_false()


func test_a_trip_is_eased_and_averages_two_metres_a_second() -> void:
	var lift := _lift()
	_run(lift, TerraceLift.DWELL + STEP, true)
	var trip := (HIGH - LOW) / TerraceLift.SPEED
	var before := lift.height
	lift.step(STEP, true, false, false)
	assert_float(lift.height - before).is_less(0.5 * TerraceLift.SPEED * STEP)
	_run(lift, trip * 0.5, true)
	assert_float(lift.height).is_equal_approx((LOW + HIGH) * 0.5, 0.15)
	_run(lift, trip * 0.5 + 0.1, true)
	assert_bool(lift.is_moving()).is_false()
	assert_float(lift.height).is_equal_approx(HIGH, 0.001)


func test_it_does_not_leave_again_until_the_rider_steps_off() -> void:
	var lift := _lift()
	_run(lift, 6.0, true)
	_run(lift, 3.0, true)
	assert_bool(lift.is_moving()).is_false()
	assert_float(lift.height).is_equal_approx(HIGH, 0.001)
	_run(lift, 0.1, false)
	_run(lift, TerraceLift.DWELL + 0.1, true)
	assert_bool(lift.is_moving()).is_true()


func test_a_call_from_either_stop_brings_an_idle_deck() -> void:
	var lift := _lift()
	_run(lift, 5.0, false, false, true)
	assert_float(lift.height).is_equal_approx(HIGH, 0.001)
	_run(lift, 5.0, false, true, false)
	assert_float(lift.height).is_equal_approx(LOW, 0.001)


func test_a_call_at_its_own_level_or_with_a_rider_does_nothing() -> void:
	var lift := _lift()
	lift.step(STEP, false, true, false)
	assert_bool(lift.is_moving()).is_false()
	lift.step(STEP, true, false, true)
	assert_bool(lift.is_moving()).is_false()


func test_a_descending_deck_holds_while_someone_is_beneath() -> void:
	var lift := _lift()
	_run(lift, 5.0, false, false, true)
	_run(lift, 1.0, false, true, false)
	var held := lift.height
	lift.step(STEP, false, false, false, true)
	assert_float(lift.height).is_equal(held)
	lift.step(STEP, false, false, false, false)
	assert_float(lift.height).is_less(held)


func test_aboard_means_on_the_deck_and_not_beside_or_beneath_it() -> void:
	var lift := _lift()
	assert_bool(lift.is_aboard(Vector3(0.0, LOW, 0.0))).is_true()
	assert_bool(lift.is_aboard(Vector3(0.0, LOW + 1.2, 0.0))).is_true()
	assert_bool(lift.is_aboard(Vector3(1.8, LOW, 0.0))).is_false()
	assert_bool(lift.is_aboard(Vector3(0.0, LOW - 2.0, 0.0))).is_false()
	assert_bool(lift.is_under(Vector3(0.0, LOW - 2.0, 0.0))).is_true()


func test_the_deck_is_solid_world_with_a_floor_and_two_rails() -> void:
	var lift := _lift()
	var deck := lift.get_node("Platform") as AnimatableBody3D
	assert_int(deck.collision_layer).is_equal(ObjectPlacer.LAYER_WORLD)
	assert_int(deck.find_children("*", "CollisionShape3D", false, false).size()).is_equal(3)


func test_the_ropes_hang_from_the_deck_to_the_pulleys() -> void:
	var lift := _lift()
	var rope := lift.get_node("Rope0") as MeshInstance3D
	assert_float(rope.position.y - rope.scale.y * 0.5).is_equal_approx(LOW, 0.001)
	assert_float(rope.position.y + rope.scale.y * 0.5).is_equal_approx(
		25.6 + TerraceLift.ROPE_TOP, 0.001
	)
