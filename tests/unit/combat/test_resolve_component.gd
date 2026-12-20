extends GdUnitTestSuite

var _resolve: ResolveComponent


func before_test() -> void:
	_resolve = auto_free(ResolveComponent.new())
	_resolve.max_resolve = 100.0
	_resolve.max_poise = 30.0
	_resolve.poise_regen = 10.0
	_resolve.stun_time = 3.5
	_resolve.stun_damage_scale = 2.0
	_resolve.skin = CombatTypes.SkinType.TOUGH
	_resolve.defense = 0.0
	_resolve.reset()


func _hit(amount: float, poise := 0.0) -> DamageInfo:
	var info := DamageInfo.new()
	info.amount = amount
	info.poise_damage = poise
	info.hit_type = CombatTypes.HitType.BLUNT
	return info


func test_hit_lowers_resolve_after_type_and_defense() -> void:
	_resolve.defense = CombatTypes.DEFENSE_K
	_resolve.apply_damage(_hit(20.0))
	assert_float(_resolve.resolve).is_equal_approx(90.0, 0.001)


func test_posture_break_stuns_and_doubles_damage() -> void:
	var state := {"broken": 0}
	_resolve.posture_broken.connect(func() -> void: state.broken += 1)
	_resolve.apply_damage(_hit(10.0, 30.0))
	assert_int(state.broken).is_equal(1)
	assert_bool(_resolve.is_stunned()).is_true()
	_resolve.apply_damage(_hit(10.0))
	assert_float(_resolve.resolve).is_equal_approx(70.0, 0.001)


func test_stun_ends_after_stun_time() -> void:
	_resolve.apply_damage(_hit(0.0, 30.0))
	_resolve.tick(3.4)
	assert_bool(_resolve.is_stunned()).is_true()
	_resolve.tick(0.2)
	assert_bool(_resolve.is_stunned()).is_false()


func test_zero_resolve_yields_and_stops_hits() -> void:
	var state := {"yielded": 0}
	_resolve.yielded.connect(func() -> void: state.yielded += 1)
	_resolve.apply_damage(_hit(150.0))
	assert_float(_resolve.resolve).is_equal(0.0)
	assert_int(state.yielded).is_equal(1)
	assert_bool(_resolve.can_be_hit()).is_false()
	assert_float(_resolve.apply_damage(_hit(10.0))).is_equal(0.0)


func test_tale_action_and_offense() -> void:
	_resolve.apply_tale_action(60.0)
	assert_float(_resolve.resolve).is_equal(40.0)
	_resolve.apply_offense(25.0)
	assert_float(_resolve.resolve).is_equal(65.0)


func test_offense_after_yield_resumes_resistance() -> void:
	var state := {"again": false}
	_resolve.resisting_again.connect(func() -> void: state.again = true)
	_resolve.apply_tale_action(100.0)
	assert_bool(_resolve.has_yielded()).is_true()
	_resolve.apply_offense(30.0)
	assert_bool(state.again).is_true()
	assert_bool(_resolve.can_be_hit()).is_true()
