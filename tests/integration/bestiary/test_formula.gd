extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature


func before_test() -> void:
	GameSession.bestiary.load_state({})
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hodag = _runner.find_child("Hodag")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await _runner.simulate_frames(5, 16)


func _yield_hodag_next_to_player() -> void:
	_player.global_position = _hodag.global_position + _hodag.facing() * 2.2 + Vector3.UP * 0.1
	_hodag.resolve.apply_tale_action(_hodag.data.max_resolve)
	await _runner.simulate_frames(5, 16)


func test_approaching_writes_the_smell_line() -> void:
	_player.global_position = _hodag.global_position + Vector3(0, 0.1, 5.0)
	await _runner.simulate_frames(30, 16)
	assert_bool(GameSession.bestiary.has_line(&"hodag", &"smell")).is_true()


func test_holding_interact_catalogues_and_grants_bellow() -> void:
	await _yield_hodag_next_to_player()
	assert_object(_player.formula_candidate()).is_equal(_hodag)
	_player.input.interact_held = true
	await _runner.simulate_frames(int(_player.stats.formula_time * 60.0) + 20, 16)
	assert_int(GameSession.bestiary.state_of(&"hodag")).is_equal(Bestiary.State.CATALOGUED)
	assert_bool(GameSession.bestiary.has_passage(&"bellow")).is_true()
	assert_object(_player.passage_caster.technique).is_not_null()
	assert_int(_player.state).is_equal(Player.State.MOVE)


func test_letting_go_interrupts_the_formula() -> void:
	await _yield_hodag_next_to_player()
	_player.input.interact_held = true
	await _runner.simulate_frames(30, 16)
	assert_int(_player.state).is_equal(Player.State.FORMULA)
	_player.input.interact_held = false
	await _runner.simulate_frames(3, 16)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_int(GameSession.bestiary.state_of(&"hodag")).is_less(Bestiary.State.CATALOGUED)


func test_a_hit_interrupts_the_formula() -> void:
	await _yield_hodag_next_to_player()
	_player.input.interact_held = true
	await _runner.simulate_frames(30, 16)
	var info := DamageInfo.new()
	info.amount = 5.0
	info.direction = Vector3.BACK
	_player.health.apply_damage(info)
	await _runner.simulate_frames(2, 16)
	assert_int(_player.state).is_equal(Player.State.HURT)
	assert_int(GameSession.bestiary.state_of(&"hodag")).is_less(Bestiary.State.CATALOGUED)


func test_no_formula_while_the_creature_still_resists() -> void:
	_player.global_position = _hodag.global_position + _hodag.facing() * 2.2 + Vector3.UP * 0.1
	await _runner.simulate_frames(2, 16)
	assert_object(_player.formula_candidate()).is_null()
