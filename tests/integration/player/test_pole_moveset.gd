extends GdUnitTestSuite
## Pole moveset (piano del moveset, PR C, mosse 11-18): charged heavy,
## heavy follow-up, running, air and dodge attacks, dodge cancel and trails.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	OldWren.restore()


## Same test scene again, on the body that still has the paused moves.
func _reload_as_old_wren() -> void:
	_runner.scene().free()
	OldWren.use()
	await before_test()


## Her first blow waits for the sword to leave the sheath: these tests start with it in hand.
func _draw_sword() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 90)


func test_holding_heavy_charges_up_to_three_levels() -> void:
	# The realistic Wren has no charged blow yet: holding the button charges nothing.
	_player.input.attack_heavy_pressed = true
	_player.input.attack_heavy_held = true
	await PhysicsTicks.run(self, 90)
	assert_int(_player.charge_level()).is_equal(0)
	# PAUSED MOVE: bring back to the realistic Wren when its charged blow exists.
	await _reload_as_old_wren()
	var levels: Array[int] = []
	_player.charge_level_changed.connect(func(level: int) -> void: levels.append(level))
	var base_damage := _player._heavy_attack.damage
	_player.input.attack_heavy_pressed = true
	_player.input.attack_heavy_held = true
	await PhysicsTicks.run(self, 90)
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	assert_int(_player.charge_level()).is_equal(3)
	_player.input.attack_heavy_held = false
	await PhysicsTicks.run(self, 2)
	assert_array(levels).contains([1, 2, 3])
	assert_float(_player._attack.damage).is_greater(base_damage)


func test_a_quick_heavy_is_not_charged() -> void:
	var base_damage := _player._heavy_attack.damage
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, 30)
	assert_int(_player.charge_level()).is_equal(0)
	assert_float(_player._attack.damage).is_equal(base_damage)


func test_heavy_after_a_light_is_the_follow_up() -> void:
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 4)
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, 30)
	assert_object(_player._attack).is_same(_player._heavy_followup)


func test_light_while_sprinting_is_the_running_attack() -> void:
	# PAUSED MOVE (running attack): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	_player.input.sprint = true
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 40)
	var z_before := _player.global_position.z
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player._attack).is_same(_player._running_attack)
	await PhysicsTicks.run(self, 15)
	# The running thrust carries Wren forward (-Z with the camera at yaw 0).
	assert_float(_player.global_position.z).is_less(z_before - 1.0)


func test_air_attack_stays_live_until_landing() -> void:
	# PAUSED MOVE (air attack): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	_player.input.jump_pressed = true
	await PhysicsTicks.run(self, 8)
	assert_bool(_player.is_on_floor()).is_false()
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_object(_player._attack).is_same(_player._air_attack)
	var landed := false
	for i in 120:
		await PhysicsTicks.run(self, 1)
		if _player.is_on_floor():
			landed = true
			break
		assert_int(_player.state).is_equal(Player.State.ATTACK)
	assert_bool(landed).is_true()


func test_light_during_a_dodge_becomes_the_sweep() -> void:
	# PAUSED MOVE (dodge attack): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 4)
	assert_int(_player.state).is_equal(Player.State.DODGE)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 40)
	assert_object(_player._attack).is_same(_player._dodge_attack)
	assert_bool(_player._attack.hit_centered).is_true()


func test_light_recovery_can_be_cut_by_a_dodge() -> void:
	await _draw_sword()
	_player.input.attack_light_pressed = true
	var light := _player._light_attacks[0]
	var ticks := ceili((light.windup + light.active) * 60.0) + 2
	await PhysicsTicks.run(self, ticks)
	assert_int(_player.state).is_equal(Player.State.ATTACK)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.DODGE)


func test_heavy_recovery_cannot_be_cut_by_a_dodge() -> void:
	_player.input.attack_heavy_pressed = true
	var heavy := _player._heavy_attack
	var ticks := ceili((heavy.windup + heavy.active) * 60.0) + 2
	await PhysicsTicks.run(self, ticks)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.ATTACK)


func test_trail_draws_while_the_hit_is_live() -> void:
	await _draw_sword()
	var trail: WeaponTrail = _player.get_node("WeaponTrail")
	_player.input.attack_light_pressed = true
	var light := _player._light_attacks[0]
	await PhysicsTicks.run(self, ceili(light.windup * 60.0) + 3)
	assert_bool(trail.emitting).is_true()
	assert_int(trail.point_count()).is_greater(0)
	await PhysicsTicks.run(self, 60)
	assert_bool(trail.emitting).is_false()


func test_spin_hitbox_is_centred_on_wren() -> void:
	# PAUSED MOVE (spinning third blow): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	_player._start_attack(_player._light_attacks[2], 2)
	await PhysicsTicks.run(self, 1)
	assert_float(_player.hitbox_shape.position.z).is_equal(0.0)
	_player._start_attack(_player._light_attacks[0], 0)
	await PhysicsTicks.run(self, 1)
	assert_float(_player.hitbox_shape.position.z).is_less(0.0)
