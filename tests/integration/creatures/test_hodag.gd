extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hodag = _runner.find_child("Hodag")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 5)


func _place_player_in_front(distance: float) -> void:
	_player.global_position = _hodag.global_position + _hodag.facing() * distance + Vector3.UP * 0.1


func test_hodag_spots_player_and_attacks() -> void:
	_place_player_in_front(5.0)
	var state := {"attacks": 0}
	_hodag.attack_started.connect(func(_a: AttackData) -> void: state.attacks += 1)
	await PhysicsTicks.run(self, 240)
	assert_object(_hodag.target()).is_equal(_player)
	assert_int(state.attacks).is_greater(0)


func test_hodag_hits_an_idle_player() -> void:
	_place_player_in_front(3.0)
	await PhysicsTicks.run(self, 300)
	assert_float(_player.health.current).is_less(_player.stats.max_health)


func test_posture_break_stuns_hodag() -> void:
	_hodag.resolve.damage_posture(_hodag.data.max_poise + 1.0)
	assert_bool(_hodag.resolve.is_stunned()).is_true()
	assert_bool(_hodag.is_attacking()).is_false()


func test_zero_resolve_yields_and_stops_attacking() -> void:
	var state := {"yielded": false}
	Events.creature_yielded.connect(func(_id: StringName) -> void: state.yielded = true)
	_place_player_in_front(3.0)
	_hodag.resolve.apply_tale_action(_hodag.data.max_resolve)
	await PhysicsTicks.run(self, 120)
	assert_bool(state.yielded).is_true()
	assert_bool(_hodag.is_attacking()).is_false()
	assert_float(_player.health.current).is_equal(_player.stats.max_health)


func test_hodag_recovers_half_when_player_fades() -> void:
	_place_player_in_front(4.0)
	await PhysicsTicks.run(self, 60)
	_hodag.resolve.apply_tale_action(60.0)
	var lost := _hodag.data.max_resolve - _hodag.resolve.resolve
	_player.health.spend(_player.health.current)
	await PhysicsTicks.run(self, 2)
	var expected := _hodag.data.max_resolve - lost * 0.5
	assert_float(_hodag.resolve.resolve).is_equal_approx(expected, 0.01)


func test_hodag_wears_its_3d_model_and_glows_during_the_tell() -> void:
	var model := _hodag.get_node_or_null("Visual/Model")
	assert_object(model).is_not_null()
	assert_bool(model.find_children("*", "MeshInstance3D", true, false).is_empty()).is_false()
	assert_bool(_hodag.is_telling()).is_false()
	var attack := AttackData.new()
	attack.windup = 0.5
	_hodag.bt_player.active = false
	_hodag.start_attack(attack)
	assert_bool(_hodag.is_telling()).is_true()
	_hodag.cancel_attack()
	assert_bool(_hodag.is_telling()).is_false()
