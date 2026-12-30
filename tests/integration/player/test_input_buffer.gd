extends GdUnitTestSuite
## Input buffer and recovery cancel (piano animazioni e controlli, PR 2): a
## press made while Wren is busy fires on her first free frame if it is
## younger than `stats.input_buffer`, and the tail of a light attack gives
## way to the stick.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	_player.weapon_drawn = true  # these are the times of a blow with the blade already out
	await PhysicsTicks.run(self, 70)


func _ticks(seconds: float) -> int:
	return ceili(seconds * 60.0)


func _start_roll() -> void:
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.DODGE)


func test_heavy_pressed_late_in_a_roll_fires_when_it_ends() -> void:
	await _start_roll()
	var lead := _player.stats.input_buffer * 0.5
	await PhysicsTicks.run(self, _ticks(_player.stats.roll_time - lead) - 2)
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, _ticks(lead) + 3)
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	assert_object(_player._attack).is_same(_player._heavy_attack)


func test_heavy_pressed_too_early_in_a_roll_is_dropped() -> void:
	await _start_roll()
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, _ticks(_player.stats.roll_time) + 3)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_bool(_player.has_buffered_press()).is_false()


func test_dodge_pressed_during_the_hit_fires_once_the_hit_is_over() -> void:
	_player.input.attack_light_pressed = true
	var light := _player._light_attacks[0]
	await PhysicsTicks.run(self, _ticks(light.windup) + 1)
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, _ticks(light.active) + 2)
	assert_int(_player.state).is_equal(Player.State.DODGE)


func test_stick_cuts_the_tail_of_a_light_recovery() -> void:
	_player.input.attack_light_pressed = true
	var light := _player._light_attacks[0]
	var cut_at := light.windup + light.active
	cut_at += light.recovery * (1.0 - _player.stats.move_cancel_fraction)
	await PhysicsTicks.run(self, _ticks(cut_at) - 3)
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 1)
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	await PhysicsTicks.run(self, 4)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_float(_player._state_time).is_less(light.total_time())


func test_stick_does_not_cut_a_heavy() -> void:
	_player.input.attack_heavy_pressed = true
	var heavy := _player._heavy_attack
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, _ticks(heavy.windup + heavy.active + heavy.recovery * 0.8))
	assert_int(_player.state).is_equal(Player.State.ATTACK)


func test_the_guard_raised_during_a_light_fires_once_the_hit_is_over() -> void:
	_player.input.attack_light_pressed = true
	var light := _player._light_attacks[0]
	await PhysicsTicks.run(self, _ticks(light.windup) + 1)
	_player.input.block_pressed = true
	_player.input.block_held = true
	await PhysicsTicks.run(self, 1)
	_player.input.block_pressed = false
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	await PhysicsTicks.run(self, _ticks(light.active) + 2)
	assert_int(_player.state).is_equal(Player.State.BLOCK)


func test_the_guard_does_not_cut_a_heavy() -> void:
	_player.input.attack_heavy_pressed = true
	var heavy := _player._heavy_attack
	await PhysicsTicks.run(self, 2)
	_player.input.block_pressed = true
	_player.input.block_held = true
	await PhysicsTicks.run(self, _ticks(heavy.windup + heavy.active + heavy.recovery * 0.5))
	assert_int(_player.state).is_equal(Player.State.ATTACK)
