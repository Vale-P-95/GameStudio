extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _dummy: TargetDummy


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_dummy = _runner.find_child("DummyA")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	# Stand next to dummy A and face it.
	_player.global_position = _dummy.global_position + Vector3(0, 0.1, 1.6)
	await PhysicsTicks.run(self, 15)


func test_light_attack_lowers_dummy_resolve() -> void:
	var before := _dummy.resolve.resolve
	_player.input.lock_on_pressed = true
	await PhysicsTicks.run(self, 2)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 40)
	assert_float(_dummy.resolve.resolve).is_less(before)
	assert_float(_player.flow.current).is_greater(0.0)


## With the sword in its sheath the press is kept: she draws, then the blow starts on its own.
func test_the_first_blow_waits_for_the_blade() -> void:
	assert_bool(_player.weapon_drawn).is_false()
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 5)
	assert_bool(_player.weapon_drawn).is_true()
	assert_int(_player.state).is_equal(Player.State.MOVE)
	await PhysicsTicks.run(self, 30)
	assert_int(_player.state).is_equal(Player.State.ATTACK)


func test_combo_chains_three_light_attacks() -> void:
	var states: Array[int] = []
	_player.weapon_drawn = true  # the draw has its own test
	await PhysicsTicks.run(self, 70)
	_player.input.lock_on_pressed = true
	await PhysicsTicks.run(self, 2)
	for i in 3:
		_player.input.attack_light_pressed = true
		await PhysicsTicks.run(self, 18)
		states.append(_player._combo_index)
	assert_array(states).contains([1, 2])


func test_attack_needs_stamina() -> void:
	_player.stamina.current = 0.0
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_not_equal(Player.State.ATTACK)


func test_parry_returns_flow_and_takes_no_damage() -> void:
	_player.input.block_held = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.BLOCK)
	var info := DamageInfo.new()
	info.amount = 20.0
	info.direction = _player.facing() * -1.0
	var hurtbox: Hurtbox = _player.get_node("Hurtbox")
	hurtbox.receive_hit(info)
	assert_bool(info.parried).is_true()
	assert_float(_player.health.current).is_equal(_player.stats.max_health)
	assert_float(_player.flow.current).is_equal(_player.stats.flow_on_parry)


func test_unblocked_hit_hurts_and_knocks_back() -> void:
	var info := DamageInfo.new()
	info.amount = 20.0
	info.knockback = 5.0
	info.direction = Vector3.BACK
	var hurtbox: Hurtbox = _player.get_node("Hurtbox")
	hurtbox.receive_hit(info)
	assert_float(_player.health.current).is_less(_player.stats.max_health)
	assert_int(_player.state).is_equal(Player.State.HURT)
