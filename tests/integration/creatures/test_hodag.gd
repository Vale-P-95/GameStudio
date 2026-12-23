extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature


func before_test() -> void:
	GameSession.onboarding.load_state({"first_parry": true, "first_defeat": true})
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


## A broken posture is a pause, not the end of the fight.
func test_hodag_fights_again_after_the_stun() -> void:
	_place_player_in_front(3.0)
	await PhysicsTicks.run(self, 90)
	_hodag.resolve.damage_posture(_hodag.data.max_poise + 1.0)
	await PhysicsTicks.run(self, 5)
	assert_bool(_hodag.is_attacking()).is_false()
	var state := {"attacks": 0}
	_hodag.attack_started.connect(func(_a: AttackData) -> void: state.attacks += 1)
	await PhysicsTicks.run(self, ceili((_hodag.resolve.stun_time + 4.0) * 60.0))
	assert_bool(_hodag.resolve.is_stunned()).is_false()
	assert_int(state.attacks).is_greater(0)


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
	GameSession.onboarding.load_state({"first_defeat": true})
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


func test_the_first_defeat_sends_the_hodag_back_to_its_lair() -> void:
	GameSession.onboarding.load_state({})
	var state := {"fled": false}
	Events.creature_fled.connect(func(_id: StringName) -> void: state.fled = true)
	_place_player_in_front(4.0)
	await PhysicsTicks.run(self, 60)
	_hodag.resolve.apply_tale_action(60.0)
	_player.health.spend(_player.health.current)
	await PhysicsTicks.run(self, 2)
	assert_bool(state.fled).is_true()
	assert_float(_hodag.resolve.resolve).is_equal(_hodag.data.max_resolve)
	assert_object(_hodag.target()).is_null()
	assert_bool(GameSession.onboarding.first_defeat_done).is_true()


func test_the_first_white_tell_lasts_longer_until_the_first_parry() -> void:
	GameSession.onboarding.load_state({})
	_hodag.bt_player.active = false
	var gore := AttackData.new()
	gore.windup = 0.5
	gore.active = 0.2
	gore.recovery = 0.3
	gore.parryable = true
	_hodag.start_attack(gore)
	await PhysicsTicks.run(self, ceili((gore.windup + 0.1) * 60.0))
	assert_bool(_hodag.is_telling()).is_true()
	await PhysicsTicks.run(self, ceili(_hodag.first_parry_extra_windup * 60.0))
	assert_bool(_hodag.is_telling()).is_false()
	var info := DamageInfo.new()
	info.target = _player
	info.parried = true
	Events.hit_landed.emit(info)
	assert_bool(GameSession.onboarding.first_parry_done).is_true()
	await PhysicsTicks.run(self, 60)
	_hodag.start_attack(gore)
	await PhysicsTicks.run(self, ceili((gore.windup + 0.05) * 60.0))
	assert_bool(_hodag.is_telling()).is_false()


func test_a_blow_pushes_the_body_and_it_springs_back() -> void:
	_place_player_in_front(5.0)
	var info := DamageInfo.new()
	info.direction = Vector3(1.0, 0.0, 0.0)
	_hodag.resolve.damaged.emit(info)
	var visual := _hodag.get_node("Visual") as Node3D
	var most := 0.0
	for tick in 40:
		await PhysicsTicks.run(self, 0)
		most = maxf(most, Vector2(visual.position.x, visual.position.z).length())

	assert_float(most).is_greater(0.05)
	assert_float(Vector2(visual.position.x, visual.position.z).length()).is_less(0.01)


func test_wren_cannot_walk_into_the_head() -> void:
	_hodag.bt_player.active = false
	_place_player_in_front(3.5)
	_player.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 10)

	var toward := _hodag.global_position - _player.global_position
	_player.velocity = Vector3.ZERO
	for i in 120:
		_player.move_and_collide(toward.normalized() * 0.05)

	assert_float(_hodag.distance_to(_player)).is_greater(1.8)


func _break_part(part_name: String) -> BreakablePart:
	var part: BreakablePart = _hodag.get_node(part_name)
	var info := DamageInfo.new()
	info.amount = part.max_hp
	part.damage_part(info)
	return part


func test_breaking_the_horns_takes_the_charge_away_for_good() -> void:
	var charge: AttackData = load("res://src/resources/attacks/hodag_charge.tres")
	# Broken in the middle of a charge: its own cooldown must not give it back.
	_hodag.start_attack(charge)
	assert_bool(_break_part("HornsPart").is_broken()).is_true()
	_hodag.cancel_attack()
	assert_float(_hodag.cooldowns[charge.id]).is_equal(INF)
	assert_bool((_hodag.get_node("Visual/Model/Rig/Skeleton3D/Horns") as Node3D).visible).is_false()


func test_breaking_the_tail_tip_hides_it_and_keeps_every_attack() -> void:
	_break_part("TailPart")
	(
		assert_bool((_hodag.get_node("Visual/Model/Rig/Skeleton3D/TailTip") as Node3D).visible)
		. is_false()
	)
	assert_float(_hodag.cooldowns.get(&"hodag_charge", 0.0)).is_less(INF)


func test_it_waits_in_its_place_until_the_ground_has_collision() -> void:
	# The terrain has collision just around Wren: far from her there is nothing under its feet.
	_hodag.global_position = Vector3(4000.0, 40.0, 4000.0)
	_hodag.velocity = Vector3.ZERO
	await PhysicsTicks.run(self, 60)
	assert_float(_hodag.global_position.y).is_equal_approx(40.0, 0.01)
