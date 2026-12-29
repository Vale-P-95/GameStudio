extends GdUnitTestSuite
## The two boats of the harbour with Wren's real controller: into the hold under the crane and out
## of it again, and down the slipway past the rowing boat on its rollers.

const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const REACHED := 0.35
const PATIENCE := 420
## In the plan of the harbour: x east, y toward the mountain, height.
const HOLD := [8.3, -3.2, 0.6]
const SAND := [8.3, -5.6, 0.05]

var _level: NarrowsPorto
var _wren: Player


func before_test() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)
	# The basket stays up, out of her way.
	_wren = PLAYER.instantiate()
	_wren.read_device_input = false


func after_test() -> void:
	_level.free()


func _stand(at: Array) -> void:
	_wren.position = _at(at)
	_level.add_child(_wren)
	NarrowsPorto.welcome(_wren)
	for i in 30:
		await get_tree().physics_frame


func _at(plan: Array) -> Vector3:
	return Vector3(plan[0], plan[2], -plan[1])


## Runs to a point of the plan; with `leaps` she presses jump while something stops her.
func _run_to(plan: Array, leaps := false) -> bool:
	var goal := _at(plan)
	for tick in PATIENCE:
		var way := (goal - _wren.global_position) * Vector3(1, 0, 1)
		var level := absf(goal.y - _wren.global_position.y) < 0.4
		if way.length() < REACHED and level and _wren.is_on_floor():
			_wren.input.move = Vector2.ZERO
			_wren.input.jump_pressed = false
			return true
		var local := way.normalized().rotated(Vector3.UP, -_wren.camera_yaw)
		_wren.input.move = Vector2(local.x, local.z)
		_wren.input.jump_pressed = leaps and tick % 9 == 0
		await get_tree().physics_frame
	_wren.input.move = Vector2.ZERO
	return false


func test_she_climbs_into_the_hold_and_out_again() -> void:
	await _stand(SAND)
	assert_bool(await _run_to(HOLD, true)).override_failure_message(_where("in")).is_true()
	assert_bool(await _run_to(SAND, true)).override_failure_message(_where("out")).is_true()


func test_nothing_holds_her_in_the_hold() -> void:
	await _stand(HOLD)
	assert_float(_wren.global_position.y).is_equal_approx(0.56, 0.05)
	assert_bool(await _run_to(SAND, true)).override_failure_message(_where("out")).is_true()


func test_the_slipway_stays_open_on_both_sides_of_the_rowing_boat() -> void:
	await _stand([33.5, 5.4, 3.6])
	for x: float in [31.7, 35.35]:
		var down: Array[Array] = [[x, 3.4, 3.35], [x, -4.5, 1.375]]
		for stop in down:
			assert_bool(await _run_to(stop)).override_failure_message(_where("down")).is_true()
		down.reverse()
		for stop in down:
			assert_bool(await _run_to(stop)).override_failure_message(_where("up")).is_true()
		assert_bool(await _run_to([33.5, 5.4, 3.5])).is_true()


func _where(what: String) -> String:
	return "%s: stopped at %s" % [what, _wren.global_position]
