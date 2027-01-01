extends GdUnitTestSuite
## Keeping low: a shorter body, the pace of the low step, and no getting up under a roof.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_player.camera_rig.yaw = 0.0
	await PhysicsTicks.run(self, 20)


func _press() -> void:
	_player.input.crouch_pressed = true
	await PhysicsTicks.run(self, 2)


func _height() -> float:
	return (_player.body_shape.shape as CapsuleShape3D).height


## A slab 1.5 m over the floor, `deep` metres long, over her head.
func _roof(deep: float) -> void:
	var slab := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(3.0, 0.2, deep)
	shape.shape = box
	slab.add_child(shape)
	_player.get_parent().add_child(slab)
	slab.global_position = _player.global_position + Vector3.UP * 1.6


func test_the_switch_lowers_her_and_gets_her_up_again() -> void:
	var tall := _height()
	await _press()
	assert_bool(_player.crouch.is_low).is_true()
	assert_float(_height()).is_equal_approx(_player.stats.crouch_height, 0.001)
	assert_bool(_player.is_on_floor()).is_true()
	await _press()
	assert_bool(_player.crouch.is_low).is_false()
	assert_float(_height()).is_equal_approx(tall, 0.001)


func test_low_she_goes_at_the_pace_of_the_low_step() -> void:
	await _press()
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 40)
	var flat := Vector2(_player.velocity.x, _player.velocity.z).length()
	assert_float(flat).is_equal_approx(_player.stats.crouch_speed, 0.02)


func test_under_a_roof_she_gets_up_only_once_out() -> void:
	await _press()
	_roof(1.2)
	await PhysicsTicks.run(self, 2)
	await _press()
	assert_bool(_player.crouch.is_low).is_true()
	_player.input.jump_pressed = true
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 3)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_bool(_player.is_on_floor()).is_true()
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 120)
	assert_bool(_player.crouch.is_low).is_false()


func test_her_shoulders_count_as_well_as_her_head() -> void:
	await _press()
	_roof(1.2)
	# The middle of her is out of the slab, her back is not.
	_player.global_position.z -= 0.75
	await PhysicsTicks.run(self, 2)
	assert_bool(_player.crouch.stand()).is_false()


func test_running_and_jumping_get_her_up() -> void:
	await _press()
	_player.input.move = Vector2(0, -1)
	_player.input.sprint = true
	await PhysicsTicks.run(self, 3)
	assert_bool(_player.crouch.is_low).is_false()
	_player.input.sprint = false
	_player.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 20)
	await _press()
	_player.input.jump_pressed = true
	await PhysicsTicks.run(self, 3)
	assert_bool(_player.crouch.is_low).is_false()
	assert_float(_player.velocity.y).is_greater(0.0)


func test_low_her_planted_foot_stays_where_it_is() -> void:
	await _press()
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	var bones := _player.real_wren.skeleton
	var feet := [bones.find_bone("DEF-toe.L"), bones.find_bone("DEF-toe.R")]
	var last := []
	var slid := 0.0
	for tick in 86:
		await PhysicsTicks.run(self, 1)
		var now := feet.map(
			func(bone: int) -> Vector3:
				return bones.global_transform * bones.get_bone_global_pose(bone).origin
		)
		if not last.is_empty():
			var steps := [0, 1].map(
				func(i: int) -> float:
					return Vector2(now[i].x - last[i].x, now[i].z - last[i].z).length()
			)
			slid += steps.min()
		last = now
	# Over a whole cycle of 1.2 m.
	assert_float(slid).is_less(0.06)


func test_low_her_chest_stays_three_quarters_and_her_hand_on_the_sheath() -> void:
	await _press()
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	var bones := _player.real_wren.skeleton
	var at := func(bone: String) -> Vector3:
		return bones.get_bone_global_pose(bones.find_bone(bone)).origin
	for tick in 86:
		await PhysicsTicks.run(self, 1)
		# In her own space: +X is her left, +Z where she goes.
		var shoulders: Vector3 = at.call("DEF-upper_arm.L") - at.call("DEF-upper_arm.R")
		assert_float(rad_to_deg(atan2(shoulders.z, shoulders.x))).is_between(22.0, 38.0)
		var hand: Vector3 = at.call("DEF-hand.L") - at.call("DEF-hips")
		assert_float(hand.length()).is_less(0.32)
