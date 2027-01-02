extends GdUnitTestSuite
## Sling (piano del moveset, PR E): quick stone on a tap (20), aimed and
## charged shots while held (21), and the stone breaking a long windup.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _stones: Array[SlingStone] = []


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	_stones.clear()
	_player.stone_thrown.connect(func(stone: SlingStone) -> void: _stones.append(stone))
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	OldWren.restore()


func test_a_tap_throws_one_quick_stone_after_its_windup() -> void:
	_player.input.sling_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.AIM)
	assert_int(_stones.size()).is_equal(0)
	await PhysicsTicks.run(self, 10)
	assert_int(_stones.size()).is_equal(1)
	assert_bool(_stones[0].attack.interrupts_charge).is_true()
	await PhysicsTicks.run(self, 20)
	assert_int(_player.state).is_equal(Player.State.MOVE)


func test_holding_aims_and_light_throws_a_charged_shot() -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, 80)
	assert_bool(_player.is_aiming()).is_true()
	assert_bool(_player.camera_rig.aiming).is_true()
	assert_float(_player.sling_charge()).is_equal(1.0)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_stones.size()).is_equal(1)
	var aimed := _player.shooter.aimed_attack
	assert_float(_stones[0].attack.damage).is_greater(aimed.damage)
	assert_float(_stones[0].speed).is_greater(_player.stats.sling_projectile_speed)


func test_aimed_shots_wait_for_the_reload() -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, 20)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_stones.size()).is_equal(1)


func test_letting_go_throws_the_charged_shot_and_stops_aiming() -> void:
	await _hold_sling(80)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 2)
	assert_int(_stones.size()).is_equal(1)
	assert_float(_stones[0].attack.damage).is_greater(_player.shooter.aimed_attack.damage)
	assert_bool(_player.is_aiming()).is_false()
	assert_bool(_player.camera_rig.aiming).is_false()
	await PhysicsTicks.run(self, 40)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_int(_stones.size()).is_equal(1)


func test_letting_go_after_a_click_does_not_throw_again() -> void:
	await _hold_sling(30)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 40)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 20)
	assert_int(_stones.size()).is_equal(1)
	assert_int(_player.state).is_equal(Player.State.MOVE)


func test_wren_whirls_the_sling_again_after_a_click_shot() -> void:
	# PAUSED MOVE: the clips are the old body's, loaded only with it.
	_runner.scene().free()
	OldWren.use()
	await before_test()
	var animator: PlayerAnimator = _player.find_children("*", "PlayerAnimator", true, false)[0]
	await _hold_sling(30)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_str(String(animator.current)).is_equal("throw")
	await PhysicsTicks.run(self, 40)
	assert_str(String(animator.current)).is_equal("aim")


func test_the_guard_puts_the_sling_away_without_throwing() -> void:
	await _hold_sling(30)
	_player.input.block_held = true
	await PhysicsTicks.run(self, 2)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 10)
	assert_int(_stones.size()).is_equal(0)
	assert_int(_player.state).is_equal(Player.State.BLOCK)


func test_the_aim_line_says_which_keys_throw_and_cancel() -> void:
	var badge: SlingAmmoBadge = _runner.scene().find_children("*", "SlingAmmoBadge", true, false)[0]
	assert_str(badge.keys_text()).is_empty()
	await _hold_sling(30)
	await await_idle_frame()
	await await_idle_frame()
	assert_str(badge.keys_text()).contains("[X]").contains("[Q]")


func test_a_stone_breaks_a_long_windup_but_not_a_short_one() -> void:
	var creature: Creature = _runner.find_child("Hodag")
	creature.bt_player.active = false
	var long_attack := AttackData.new()
	long_attack.windup = 0.9
	var short_attack := AttackData.new()
	short_attack.windup = 0.3
	var info := DamageInfo.from_attack(_player.shooter.quick_attack, _player, creature)
	creature.start_attack(long_attack)
	creature.resolve.damaged.emit(info)
	assert_bool(creature.is_attacking()).is_false()
	creature.start_attack(short_attack)
	creature.resolve.damaged.emit(info)
	assert_bool(creature.is_attacking()).is_true()


func _hold_sling(ticks: int) -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, ticks)
