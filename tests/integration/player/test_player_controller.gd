extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	# Let the body settle on the ground.
	await PhysicsTicks.run(self, 20)


func test_walks_forward_relative_to_camera() -> void:
	var start := _player.global_position
	_player.camera_rig.yaw = 0.0
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 60)
	assert_float(_player.global_position.z).is_less(start.z - 2.0)


func test_dodge_spends_stamina_and_grants_iframes() -> void:
	var before := _player.stamina.current
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.DODGE)
	assert_bool(_player.is_invulnerable()).is_true()
	assert_float(_player.stamina.current).is_less(before)


func test_lock_on_picks_dummy_in_front() -> void:
	_player.camera_rig.yaw = 0.0
	_player.input.lock_on_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player.lock_on.target).is_not_null()
	assert_str(_player.lock_on.target.name).is_equal("DummyA")


func test_walk_toggle_slows_to_stroll_speed() -> void:
	_player.camera_rig.yaw = 0.0
	_player.input.walking = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 40)
	var flat := Vector2(_player.velocity.x, _player.velocity.z).length()
	assert_float(flat).is_equal_approx(_player.stats.stroll_speed, 0.2)
