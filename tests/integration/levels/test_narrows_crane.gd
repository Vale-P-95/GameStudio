extends GdUnitTestSuite
## Wren works the crane of the harbour with her real controller: up the steps to the crank, the load
## up from the shore, the house round with the pole, back to the crank and the load down on the
## planks of the quay.

const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const REACHED := 0.3
## Ticks before a way or a job counts as failed.
const PATIENCE := 2400
## From the head of the steps to the crank, from the pivot.
const TO_CRANK: Array[Vector2] = [Vector2(-2.3, 0.0), Vector2(-1.75, -0.2)]

var _level: NarrowsPorto
var _crane: HarbourCrane
var _wren: Player


func before_test() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)
	_crane = _level.get_node("Gru")
	_wren = PLAYER.instantiate()
	_wren.read_device_input = false
	_wren.position = NarrowsPorto.point_of([2.5, 3.6, -3.4])
	_level.add_child(_wren)
	NarrowsPorto.welcome(_wren)
	_crane.walker = _wren
	await _wait(20)


func after_test() -> void:
	_level.free()


func _wait(ticks: int) -> void:
	for i in ticks:
		await get_tree().physics_frame


## Walks her through points given from the pivot, in the level or, `turning`, in the house.
func _go(points: Array[Vector2], turning := false) -> bool:
	for point in points:
		var goal := Vector3(point.x, 0.0, point.y)
		if turning:
			goal = goal.rotated(Vector3.UP, _crane.turn)
		goal += _crane.position
		var left := PATIENCE / 6
		while true:
			var way := (goal - _wren.global_position) * Vector3(1, 0, 1)
			if way.length() < REACHED:
				break
			left -= 1
			if left <= 0:
				_wren.input.move = Vector2.ZERO
				return false
			_steer(way)
			await get_tree().physics_frame
	_wren.input.move = Vector2.ZERO
	return true


func _steer(way: Vector3) -> void:
	var local := way.normalized().rotated(Vector3.UP, -_wren.camera_yaw)
	_wren.input.move = Vector2(local.x, local.z)


## Turns the crank (1 lifts, -1 lets down) until the rope is as long as asked.
func _crank_until(way: float, rope: float) -> bool:
	for i in PATIENCE:
		if (rope - _crane.payout) * way >= 0.0:
			break
		_wren.input.move = Vector2(0.0, -way)
		await get_tree().physics_frame
	_wren.input.move = Vector2.ZERO
	await _wait(60)
	return (rope - _crane.payout) * way >= -0.1


func _push_pole(side: float, until: float) -> bool:
	for i in PATIENCE:
		if absf(rad_to_deg(_crane.turn) - until) < 0.5:
			break
		var hand := Vector3(_crane.pole_to.x, 0.0, _crane.pole_to.z + 0.25)
		hand = hand.rotated(Vector3.UP, _crane.turn) + _crane.position
		_steer((hand - _wren.global_position) * Vector3(1, 0, 1))
		await get_tree().physics_frame
	_wren.input.move = Vector2.ZERO
	await _wait(30)
	return side != 0.0 and absf(rad_to_deg(_crane.turn) - until) < 2.0


func test_wren_lifts_a_load_from_the_shore_and_puts_it_on_the_quay() -> void:
	assert_bool(await _go(TO_CRANK)).override_failure_message(_where("at the crank")).is_true()
	assert_bool(_crane.take_crank()).override_failure_message(_where("take")).is_true()
	assert_bool(await _crank_until(-1.0, _crane.longest(0.0) - 0.01)).is_true()
	assert_float(_crane._bottom()).is_equal_approx(_crane.hold_floor, 0.05)
	assert_bool(await _crank_until(1.0, 2.2)).override_failure_message(_where("lift")).is_true()
	assert_float(_crane._bottom()).is_greater(_crane.quay + _crane.passes_over)
	_crane.leave_crank()
	assert_int(_wren.state).is_equal(Player.State.MOVE)
	# Down the steps and round to the pole.
	var to_pole: Array[Vector2] = [
		Vector2(-2.2, 0.0),
		Vector2(-5.0, 0.0),
		Vector2(-4.6, -2.6),
		Vector2(-1.0, -4.6),
		Vector2(1.6, -4.4),
		Vector2(1.3, -3.4)
	]
	assert_bool(await _go(to_pole)).override_failure_message(_where("to the pole")).is_true()
	assert_bool(await _push_pole(1.0, 68.0)).override_failure_message(_where("push")).is_true()
	assert_bool(_crane.is_over_quay(_crane.turn)).is_true()
	# Back up; the crank now looks at the sea, round the corner of the house.
	var back: Array[Vector2] = [Vector2(-3.2, -2.9), Vector2(-5.0, 0.0), Vector2(-2.45, 0.0)]
	assert_bool(await _go(back)).override_failure_message(_where("back")).is_true()
	var round_corner: Array[Vector2] = [Vector2(-1.72, -1.7), Vector2(-1.75, -0.2)]
	assert_bool(await _go(round_corner, true)).override_failure_message(_where("round")).is_true()
	assert_bool(_crane.take_crank()).override_failure_message(_where("again")).is_true()
	assert_bool(await _crank_until(-1.0, _crane.longest(_crane.turn) - 0.01)).is_true()
	assert_float(_crane._bottom()).is_equal_approx(_crane.quay + 0.1, 0.05)
	# On the planks it cannot be dragged back over the edge.
	assert_bool(_crane.may_turn(_crane.turn, _crane.turn - 0.05, _crane._bottom())).is_false()


func test_her_hands_stay_on_the_handle_while_it_turns() -> void:
	assert_bool(await _go(TO_CRANK)).is_true()
	assert_bool(_crane.take_crank()).is_true()
	await _wait(60)
	var skeleton := _wren.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	if _wren.real_wren != null:  # the old body is still there, hidden and still
		skeleton = _wren.real_wren.skeleton
	var from := _crane.wound
	# The hands are where the last modifier leaves them, and only while it is told.
	var worst: Array[float] = [0.0]
	skeleton.skeleton_updated.connect(
		func() -> void:
			for side: String in ["L", "R"]:
				var bone := skeleton.find_bone("DEF-f_middle.01." + side)
				var at := skeleton.global_transform * skeleton.get_bone_global_pose(bone).origin
				var far := (_wren.work.bar.affine_inverse() * at) * Vector3(0.0, 1.0, 1.0)
				worst[0] = maxf(worst[0], far.length())
	)
	for i in 160:
		_wren.input.move = Vector2(0.0, -1.0)
		await get_tree().physics_frame
	assert_float(_crane.wound - from).is_greater(1.0)
	# The knuckle lies on the bar: its own thickness and that of the finger.
	assert_float(worst[0]).is_less(0.075)


func test_the_pawl_holds_the_load_when_she_lets_go() -> void:
	assert_bool(await _go(TO_CRANK)).is_true()
	assert_bool(_crane.take_crank()).is_true()
	assert_bool(await _crank_until(1.0, 3.0)).is_true()
	_wren.input.jump_pressed = true
	await _wait(2)
	assert_int(_wren.state).is_not_equal(Player.State.WORK)
	var rope := _crane.payout
	await _wait(120)
	assert_float(_crane.payout).is_equal_approx(rope, 0.01)


func test_nobody_walks_into_the_wheel() -> void:
	assert_bool(await _go(TO_CRANK)).is_true()
	var inside: Array[Vector2] = [Vector2(-0.6, 0.0)]
	assert_bool(await _go(inside)).is_false()
	assert_float(_wren.global_position.x - _crane.position.x).is_less(-1.3)


func test_a_low_load_does_not_swing_into_the_quay() -> void:
	var most := deg_to_rad(_crane.turn_most)
	assert_bool(_crane.is_over_quay(0.0)).is_false()
	assert_bool(_crane.is_over_quay(most)).is_true()
	# In the hold it is held by the sides of the boat, past the boat it is free over the sand.
	var past := deg_to_rad(44.0)
	assert_bool(_crane.is_over_boat(0.0)).is_true()
	assert_float(_crane.ground_at(0.0)).is_equal(_crane.hold_floor)
	assert_bool(_crane.may_turn(0.0, 0.1, _crane.hold_floor)).is_false()
	assert_bool(_crane.may_turn(0.0, 0.1, _crane.boat_rim + 0.5)).is_true()
	assert_float(_crane.ground_at(deg_to_rad(15.0))).is_equal(_crane.boat_rim)
	assert_float(_crane.ground_at(past)).is_equal(_crane.sand)
	assert_bool(_crane.may_turn(past, past + 0.02, _crane.sand)).is_true()
	assert_bool(_crane.may_turn(0.0, most, _crane.sand)).is_false()
	assert_bool(_crane.may_turn(0.0, most, _crane.quay + 1.0)).is_true()


func _where(what: String) -> String:
	var at := _wren.global_position - _crane.position
	return (
		"%s: Wren at %s, state %s, rope %.2f, turn %.1f"
		% [what, at, Player.State.keys()[_wren.state], _crane.payout, rad_to_deg(_crane.turn)]
	)
