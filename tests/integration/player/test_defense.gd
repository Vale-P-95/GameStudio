extends GdUnitTestSuite
## Defence moves (piano del moveset, PR D): side step and roll (25-26),
## perfect dodge with the I-48 window (27), counter (24), page strike (19).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hurtbox: Hurtbox


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hurtbox = _player.get_node("Hurtbox")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	await PhysicsTicks.run(self, 20)


func _hit_from_front() -> DamageInfo:
	var info := DamageInfo.new()
	info.amount = 20.0
	info.direction = _player.facing() * -1.0
	return info


func _dodge_distance() -> float:
	var start := _player.global_position
	_player.input.move = Vector2(1, 0)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 40)
	_player.input.move = Vector2.ZERO
	var moved := _player.global_position - start
	moved.y = 0.0
	return moved.length()


func test_dodge_without_lock_on_is_a_long_roll() -> void:
	var before := _player.stamina.current
	var distance: float = await _dodge_distance()
	assert_float(before - _player.stamina.current).is_equal(_player.stats.roll_cost)
	assert_float(distance).is_greater(_player.stats.dodge_distance + 0.5)


func test_dodge_with_lock_on_is_a_short_side_step() -> void:
	var creature: Node3D = _runner.find_child("Hodag")
	_player.lock_on.set_target(creature)
	var before := _player.stamina.current
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_float(_player.dodge_duration()).is_equal(_player.stats.dodge_time)
	assert_float(before - _player.stamina.current).is_equal(_player.stats.dodge_cost)


func test_last_moment_dodge_opens_the_perfect_window() -> void:
	var fired := [0]
	_player.perfect_dodge.connect(func() -> void: fired[0] += 1)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_bool(_hurtbox.receive_hit(_hit_from_front())).is_false()
	assert_bool(_player.is_perfect_window_open()).is_true()
	assert_bool(_player.can_counter()).is_true()
	assert_float(_player.flow.current).is_equal(_player.stats.flow_on_close_dodge)
	assert_int(fired[0]).is_equal(1)


func test_perfect_window_closes_after_a_second_and_never_stacks() -> void:
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	_hurtbox.receive_hit(_hit_from_front())
	_hurtbox.receive_hit(_hit_from_front())
	assert_float(_player._perfect_left).is_equal(_player.stats.perfect_window)
	await PhysicsTicks.run(self, ceili(_player.stats.perfect_window * 60.0) + 2)
	assert_bool(_player.is_perfect_window_open()).is_false()


func test_attacks_in_the_window_carry_the_marked_part_bonus() -> void:
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	_hurtbox.receive_hit(_hit_from_front())
	var dealt := _player._with_window_bonus(_player._light_attacks[0])
	assert_float(dealt.marked_bonus).is_equal(_player.stats.perfect_part_bonus)
	assert_float(_player._light_attacks[0].marked_bonus).is_equal(1.0)


func test_light_after_a_parry_is_the_counter() -> void:
	_player.input.block_held = true
	await PhysicsTicks.run(self, 2)
	var info := _hit_from_front()
	_hurtbox.receive_hit(info)
	assert_bool(info.parried).is_true()
	_player.input.block_held = false
	await PhysicsTicks.run(self, 2)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player._attack).is_same(_player._counter_attack)


func test_light_after_the_counter_window_is_a_normal_light() -> void:
	_player.input.block_held = true
	await PhysicsTicks.run(self, 2)
	_hurtbox.receive_hit(_hit_from_front())
	_player.input.block_held = false
	await PhysicsTicks.run(self, ceili(_player.stats.counter_window * 60.0) + 4)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player._attack).is_same(_player._light_attacks[0])


func test_light_next_to_a_stunned_creature_is_the_page_strike() -> void:
	var creature: Creature = _runner.find_child("Hodag")
	creature.bt_player.active = false
	_player.global_position = creature.global_position + Vector3(0, 0.1, 2.0)
	await PhysicsTicks.run(self, 5)
	creature.resolve.damage_posture(creature.resolve.max_poise * 2.0)
	assert_bool(creature.resolve.is_stunned()).is_true()
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player._attack).is_same(_player._page_strike)
	await PhysicsTicks.run(self, ceili(_player._page_strike.windup * 60.0) + 2)
	assert_bool(_player.camera_rig.is_focused()).is_true()


func test_step_reports_its_side_from_wren() -> void:
	_player.camera_rig.yaw = 0.0
	_player.visual.rotation.y = 0.0
	_player.lock_on.set_target(_runner.find_child("DummyA"))
	_player.input.move = Vector2(1, 0)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_bool(_player.dodge_is_step()).is_true()
	assert_float(absf(_player.dodge_local_direction().x)).is_greater(0.7)
