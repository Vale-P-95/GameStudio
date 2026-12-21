extends GdUnitTestSuite
## Traversal moves of the moveset plan (mosse 5-10) on boxes built by each test
## in an empty corner of the test range, away from the hodag.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
## Empty ground in the test range: Wren starts here and runs towards -Z.
const START := Vector3(-25.0, 0.1, 20.0)

var _runner: GdUnitSceneRunner
var _player: Player
var _states: Array[Player.State] = []


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_player.stats = _player.stats.duplicate()
	_player.camera_rig.yaw = 0.0
	_player.global_position = START
	_player.visual.rotation.y = 0.0
	_states.clear()
	_player.state_changed.connect(func(s: Player.State) -> void: _states.append(s))
	await PhysicsTicks.run(self, 10)


## A static box whose base centre sits at `base`.
func _box(size: Vector3, base: Vector3, group: StringName = &"") -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.position.y = size.y * 0.5
	body.add_child(shape)
	if group != &"":
		body.add_to_group(group)
	_runner.scene().add_child(body)
	body.global_position = base
	return body


func test_running_into_a_low_wall_vaults_over_it() -> void:
	_box(Vector3(3.0, 1.0, 0.4), START + Vector3(0, -0.1, -4.0))
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 90)
	assert_bool(_states.has(Player.State.VAULT)).is_true()
	assert_float(_player.global_position.z).is_less(START.z - 5.0)
	assert_float(_player.global_position.y).is_less(0.3)


func test_a_wall_too_high_to_vault_stops_wren() -> void:
	_box(Vector3(3.0, 3.0, 0.4), START + Vector3(0, -0.1, -3.0))
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	assert_bool(_states.has(Player.State.VAULT)).is_false()
	assert_float(_player.global_position.z).is_greater(START.z - 3.0)


func test_jumping_at_a_ledge_climbs_onto_it() -> void:
	_box(Vector3(3.0, 1.8, 3.0), START + Vector3(0, -0.1, -2.0))
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 30)
	_player.input.jump_pressed = true
	await PhysicsTicks.run(self, 60)
	assert_bool(_states.has(Player.State.LEDGE)).is_true()
	assert_float(_player.global_position.y).is_greater(1.6)


func test_dodge_while_sprinting_slides_low_then_stands() -> void:
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 40)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.SLIDE)
	var capsule := _player.body_shape.shape as CapsuleShape3D
	assert_float(capsule.height).is_equal_approx(_player.stats.slide_height, 0.001)
	await PhysicsTicks.run(self, int(_player.stats.slide_time * 60.0) + 5)
	assert_int(_player.state).is_not_equal(Player.State.SLIDE)
	assert_float(capsule.height).is_greater(1.5)


func test_a_slide_keeps_going_under_a_low_ceiling() -> void:
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 20)
	# Ceiling from 1.1 m up, long enough that the slide ends under it.
	_box(Vector3(3.0, 1.0, 6.0), _player.global_position + Vector3(0, 1.0, -4.5))
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, int(_player.stats.slide_time * 60.0) + 2)
	assert_int(_player.state).is_equal(Player.State.SLIDE)


func test_walking_into_a_marked_wall_climbs_it() -> void:
	_box(Vector3(3.0, 8.0, 1.0), START + Vector3(0, -0.1, -2.0), &"climbable")
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	assert_int(_player.state).is_equal(Player.State.CLIMB)
	var start_y := _player.global_position.y
	await PhysicsTicks.run(self, 60)
	assert_float(_player.global_position.y).is_greater(start_y + 1.0)


func test_an_unmarked_wall_is_not_climbed() -> void:
	_box(Vector3(3.0, 8.0, 1.0), START + Vector3(0, -0.1, -2.0))
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	assert_bool(_states.has(Player.State.CLIMB)).is_false()


func test_climbing_to_the_top_pulls_wren_up() -> void:
	_box(Vector3(3.0, 3.5, 3.0), START + Vector3(0, -0.1, -2.5), &"climbable")
	_player.input.move = Vector2(0, -1)
	for i in 240:
		await PhysicsTicks.run(self, 1)
		if _states.has(Player.State.LEDGE):
			break
	# Let go of the stick on top so Wren does not walk off the far side.
	_player.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 50)
	assert_bool(_states.has(Player.State.LEDGE)).is_true()
	assert_float(_player.global_position.y).is_greater(3.2)


func test_long_climbs_run_out_of_grip() -> void:
	_player.stats.climb_free_time = 0.2
	_player.stats.climb_grip = 0.3
	_player.grip = 0.3
	_box(Vector3(3.0, 20.0, 1.0), START + Vector3(0, -0.1, -2.0), &"climbable")
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 50)
	assert_bool(_states.has(Player.State.CLIMB)).is_true()
	await PhysicsTicks.run(self, 40)
	assert_int(_player.state).is_not_equal(Player.State.CLIMB)


func test_a_high_fall_while_moving_rolls() -> void:
	_player.global_position = START + Vector3.UP * 4.0
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 90)
	assert_bool(_states.has(Player.State.ROLL)).is_true()
	assert_float(_player.health.current).is_equal(_player.stats.max_health)


func test_a_high_fall_standing_still_locks_briefly() -> void:
	_player.global_position = START + Vector3.UP * 4.0
	await PhysicsTicks.run(self, 90)
	assert_bool(_states.has(Player.State.LAND_HARD)).is_true()


func test_a_very_high_fall_costs_health() -> void:
	_player.global_position = START + Vector3.UP * 9.0
	await PhysicsTicks.run(self, 120)
	assert_float(_player.health.current).is_less(_player.stats.max_health)
