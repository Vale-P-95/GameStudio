extends GdUnitTestSuite
## The kappa of the ford, "il patto" (design/mechanics/incontri-e-bestiario.md, section 3).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const CUCUMBER := 2

var _runner: GdUnitSceneRunner
var _player: Player
var _kappa: Kappa


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_kappa = _runner.find_child("Kappa")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 5)


## Puts Wren `distance` metres in front of the kappa, facing it (or away).
func _stand_before_kappa(distance: float, face_it := true) -> void:
	_player.global_position = _kappa.global_position + _kappa.facing() * distance + Vector3.UP * 0.1
	var look := (
		_kappa.global_position
		if face_it
		else _player.global_position * 2.0 - _kappa.global_position
	)
	look.y = _player.visual.global_position.y
	_player.visual.look_at(look, Vector3.UP)


func _bow() -> void:
	_player.input.bow_pressed = true
	await PhysicsTicks.run(self, 3)


func _strike(heavy := false) -> void:
	var info := DamageInfo.new()
	info.attacker = _player
	info.amount = 10.0
	info.poise_damage = 5.0
	info.heavy = heavy
	(_kappa.get_node("Visual/Hurtbox") as Hurtbox).receive_hit(info)


func test_a_bow_face_to_face_at_the_right_distance_ends_the_encounter() -> void:
	var state := {"bowed": false}
	_kappa.bowed_back.connect(func() -> void: state.bowed = true)
	_stand_before_kappa(4.5)
	await PhysicsTicks.run(self, 15)
	await _bow()
	assert_int(_player.state).is_equal(Player.State.BOW)
	assert_bool(state.bowed).is_true()
	assert_bool(_kappa.resolve.has_yielded()).is_true()
	assert_bool(_kappa.wrestling).is_false()


func test_a_bow_from_too_far_or_with_the_back_turned_does_nothing() -> void:
	_stand_before_kappa(7.0)
	await PhysicsTicks.run(self, 15)
	await _bow()
	assert_bool(_kappa.has_bowed).is_false()
	await PhysicsTicks.run(self, ceili(_player.stats.bow_time * 60.0) + 2)
	_stand_before_kappa(4.5, false)
	await PhysicsTicks.run(self, 15)
	await _bow()
	assert_bool(_kappa.has_bowed).is_false()
	assert_float(_kappa.resolve.resolve).is_equal(_kappa.data.max_resolve)


func test_stepping_onto_its_gravel_starts_the_wrestle() -> void:
	_stand_before_kappa(2.0)
	await PhysicsTicks.run(self, 3)
	assert_bool(_kappa.wrestling).is_true()
	assert_object(_kappa.target()).is_equal(_player)
	await _bow()
	assert_bool(_kappa.has_bowed).is_false()


func test_a_strike_holds_a_grudge_against_the_bow() -> void:
	_stand_before_kappa(4.5)
	await PhysicsTicks.run(self, 15)
	_strike()
	assert_bool(_kappa.wrestling).is_true()
	assert_bool(_kappa.would_bow_back(_player)).is_false()


func test_striking_it_after_the_bow_offends_it() -> void:
	var state := {"offended": false}
	_kappa.offended.connect(func() -> void: state.offended = true)
	_stand_before_kappa(4.5)
	await PhysicsTicks.run(self, 15)
	await _bow()
	assert_bool(_kappa.resolve.has_yielded()).is_true()
	_strike()
	assert_bool(state.offended).is_true()
	assert_float(_kappa.resolve.resolve).is_equal_approx(
		_kappa.data.max_resolve * _kappa.offense_share, 0.01
	)
	assert_bool(_kappa.wrestling).is_true()
	assert_bool(_kappa.would_bow_back(_player)).is_false()


func test_a_heavy_blow_while_it_staggers_tips_the_dish_once() -> void:
	_kappa.start_wrestle(_player)
	_kappa.bt_player.set_active(false)
	_kappa.resolve.damage_posture(_kappa.data.max_poise + 1.0)
	assert_bool(_kappa.resolve.is_stunned()).is_true()
	var before := _kappa.resolve.resolve
	_strike(true)
	var after_first := _kappa.resolve.resolve
	var dish := _kappa.data.max_resolve * _kappa.dish_share
	assert_float(before - after_first).is_greater_equal(dish)
	_strike(true)
	var second_drop := after_first - _kappa.resolve.resolve
	assert_float(second_drop).is_less(dish)


func test_the_dish_starts_full_and_a_tipping_blow_leaves_it_half_empty() -> void:
	var dish: KappaDish = _kappa.get_node("Dish")
	assert_float(dish.level).is_equal(1.0)
	_kappa.start_wrestle(_player)
	_kappa.bt_player.set_active(false)
	_kappa.resolve.damage_posture(_kappa.data.max_poise + 1.0)
	_strike(true)
	await PhysicsTicks.run(self, 60)
	assert_float(dish.level).is_equal_approx(dish.tipped_level, 0.001)


func test_the_bow_pours_the_whole_dish_out() -> void:
	var dish: KappaDish = _kappa.get_node("Dish")
	var state := {"emptied": 0}
	dish.emptied.connect(func() -> void: state.emptied += 1)
	_stand_before_kappa(4.5)
	await PhysicsTicks.run(self, 15)
	await _bow()
	assert_float(dish.level).is_equal(1.0)
	await PhysicsTicks.run(self, ceili((dish.longest_wait + dish.pour_time) * 60.0) + 30)
	assert_float(dish.level).is_equal(0.0)
	assert_int(state.emptied).is_equal(1)
	dish.refill()
	assert_float(dish.level).is_equal(1.0)


func test_the_water_narrows_and_sinks_as_the_dish_empties() -> void:
	var full := KappaDish.surface_at(1.0, 0.055)
	var half := KappaDish.surface_at(0.45, 0.055)
	assert_float(half.x).is_less(full.x)
	assert_float(half.y).is_less(full.y)
	assert_float(KappaDish.surface_at(0.0, 0.055).x).is_equal_approx(0.0, 0.001)


func test_a_cucumber_counts_only_before_the_wrestle() -> void:
	_stand_before_kappa(2.9)
	await PhysicsTicks.run(self, 15)
	_player.input.tool_pressed = CUCUMBER
	var cucumber := _player.belt.tool_at(CUCUMBER)
	await PhysicsTicks.run(self, ceili(cucumber.gesture_time * 60.0) + 3)
	var expected := _kappa.data.max_resolve * (1.0 - cucumber.amount)
	assert_float(_kappa.resolve.resolve).is_equal_approx(expected, 0.01)
	_kappa.start_wrestle(_player)
	assert_bool(_kappa.accept_offering(cucumber)).is_false()
	assert_float(_kappa.resolve.resolve).is_equal_approx(expected, 0.01)


func test_kappa_wears_its_3d_model_and_glows_during_the_tell() -> void:
	var model := _kappa.get_node_or_null("Visual/Model")
	assert_object(model).is_not_null()
	assert_bool(model.find_children("*", "MeshInstance3D", true, false).is_empty()).is_false()
	var shove: AttackData = _kappa.data.attacks[1]
	_kappa.start_attack(shove)
	assert_bool(_kappa.is_telling()).is_true()
	_kappa.cancel_attack()
	assert_bool(_kappa.is_telling()).is_false()
