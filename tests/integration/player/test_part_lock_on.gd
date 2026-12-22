extends GdUnitTestSuite
## Locking one part of a creature, and the pencil pages in play (piano del
## combattimento, B3 and B4).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature
var _before: AccessibilitySettings


func before_test() -> void:
	_before = GameSession.accessibility
	GameSession.accessibility = AccessibilitySettings.new()
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hodag = _runner.find_child("Hodag")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	# Within lock range, or the lock drops on the next tick.
	_player.global_position = _hodag.global_position + Vector3(0, 0.2, 7)
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	GameSession.accessibility = _before


func test_cycling_goes_through_the_parts_of_the_locked_creature() -> void:
	_player.lock_on.set_target(_hodag)
	assert_object(_player.lock_on.locked_part()).is_null()
	_player.lock_on.cycle(1)
	var part := _player.lock_on.locked_part()
	assert_str(part.part_name).is_equal("Spines")
	assert_object(_player.lock_on.target).is_same(_hodag)
	assert_float(_player.lock_on.target_point().distance_to(_hodag.get_lock_on_point())).is_greater(
		0.1
	)
	_player.lock_on.cycle(-1)
	assert_object(_player.lock_on.locked_part()).is_null()


func test_a_broken_part_leaves_the_lock_on_the_body() -> void:
	_player.lock_on.set_target(_hodag)
	_player.lock_on.cycle(1)
	var part := _player.lock_on.locked_part()
	var info := DamageInfo.new()
	info.amount = 10000.0
	part.damage_part(info)
	await PhysicsTicks.run(self, 2)
	assert_bool(part.is_broken()).is_true()
	assert_object(_player.lock_on.locked_part()).is_null()
	assert_object(_player.lock_on.target).is_same(_hodag)


func test_damage_taken_scale_softens_hits() -> void:
	GameSession.accessibility.damage_taken_scale = 0.5
	var info := DamageInfo.new()
	info.amount = 20.0
	info.direction = -_player.facing()
	_player.filter_hit(info)
	var full := 20.0 * CombatTypes.defense_scale(_player.stats.defense)
	assert_float(info.amount).is_equal_approx(full * 0.5, 0.001)


func test_dodge_window_never_outlasts_the_dodge() -> void:
	GameSession.accessibility.dodge_window_scale = 2.0
	_player.lock_on.set_target(_hodag)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_float(_player._dodge_iframes).is_equal_approx(_player.stats.dodge_time, 0.001)


func test_cracked_posture_lowers_the_head_and_lifts_it_again() -> void:
	_hodag.resolve.damage_posture(_hodag.resolve.max_poise * 0.6)
	await PhysicsTicks.run(self, 3)
	assert_float(_hodag.visual.rotation.x).is_less(-0.05)
	_hodag.resolve.reset()
	await PhysicsTicks.run(self, 3)
	assert_float(_hodag.visual.rotation.x).is_equal(0.0)
