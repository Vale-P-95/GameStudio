extends GdUnitTestSuite
## Sling aim view (piano animazioni e controlli, PR 5): over the shoulder,
## a crosshair on screen and aimed stones that fly where it points.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _stones: Array[SlingStone] = []


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = PI
	_stones.clear()
	_player.stone_thrown.connect(func(stone: SlingStone) -> void: _stones.append(stone))
	await PhysicsTicks.run(self, 20)


func _aim(ticks: int) -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, ticks)


func test_aiming_moves_the_camera_over_the_shoulder_and_back() -> void:
	var rig := _player.camera_rig
	await _aim(60)
	assert_float(rig.aim_blend).is_equal(1.0)
	assert_float(rig.pcam.spring_length).is_equal_approx(rig.aim_spring_length, 0.01)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 30)
	assert_float(rig.aim_blend).is_equal(0.0)
	assert_float(rig.pcam.spring_length).is_greater(rig.aim_spring_length + 1.0)


func test_crosshair_shows_only_while_aiming() -> void:
	var hud := _runner.find_child("Hud")
	assert_bool(hud.crosshair_visible()).is_false()
	await _aim(60)
	assert_bool(hud.crosshair_visible()).is_true()
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 5)
	assert_bool(hud.crosshair_visible()).is_false()


func test_aimed_stone_rises_when_the_view_looks_up() -> void:
	_player.camera_rig.pitch = deg_to_rad(25.0)
	await _aim(60)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_stones.size()).is_equal(1)
	assert_float(_stones[0].velocity.y).is_greater(2.0)


func test_aimed_stone_flies_toward_the_crosshair() -> void:
	_player.camera_rig.pitch = 0.0
	await _aim(60)
	var hit := _player.camera_rig.aim_hit()
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 1)
	assert_int(_stones.size()).is_equal(1)
	var stone := _stones[0]
	var to_point: Vector3 = hit["point"] - stone.global_position
	var flat_dir := Vector2(stone.velocity.x, stone.velocity.z).normalized()
	var flat_goal := Vector2(to_point.x, to_point.z).normalized()
	assert_float(flat_dir.dot(flat_goal)).is_greater(0.98)
