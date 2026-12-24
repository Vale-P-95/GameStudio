extends GdUnitTestSuite


func _attack(id: StringName, damage: float, reach: float, phase := 1) -> AttackData:
	var a := AttackData.new()
	a.id = id
	a.damage = damage
	a.reach = reach
	a.min_phase = phase
	return a


func _attacks() -> Array[AttackData]:
	var out: Array[AttackData] = [
		_attack(&"gore", 18.0, 2.6), _attack(&"sweep", 12.0, 3.0), _attack(&"charge", 24.0, 9.0, 2)
	]
	return out


func test_strongest_in_reach_wins() -> void:
	assert_str(String(AttackSelector.choose(_attacks(), 2.0, 1, {}).id)).is_equal("gore")


func test_only_sweep_reaches_at_three_metres() -> void:
	assert_str(String(AttackSelector.choose(_attacks(), 2.9, 1, {}).id)).is_equal("sweep")


func test_charge_locked_until_phase_two() -> void:
	assert_str(String(AttackSelector.choose(_attacks(), 7.0, 1, {}).id)).is_equal("sweep")
	assert_str(String(AttackSelector.choose(_attacks(), 7.0, 2, {}).id)).is_equal("charge")


func test_cooldown_skips_attack() -> void:
	var cooldowns := {&"gore": 1.0}
	assert_str(String(AttackSelector.choose(_attacks(), 2.0, 1, cooldowns).id)).is_equal("sweep")


func test_phase_for_threshold() -> void:
	var thresholds: Array[float] = [0.5]
	assert_int(AttackSelector.phase_for(0.8, thresholds)).is_equal(1)
	assert_int(AttackSelector.phase_for(0.5, thresholds)).is_equal(2)


func test_attack_retires_after_its_last_phase() -> void:
	var lunge := _attack(&"lunge", 22.0, 13.0)
	lunge.max_phase = 1
	var slam := _attack(&"slam", 28.0, 12.0, 3)
	var attacks: Array[AttackData] = [lunge, slam]
	assert_str(String(AttackSelector.choose(attacks, 10.0, 1, {}).id)).is_equal("lunge")
	assert_object(AttackSelector.choose(attacks, 10.0, 2, {})).is_null()
	assert_str(String(AttackSelector.choose(attacks, 10.0, 3, {}).id)).is_equal("slam")


func test_three_phase_thresholds() -> void:
	var thresholds: Array[float] = [0.66, 0.33]
	assert_int(AttackSelector.phase_for(0.9, thresholds)).is_equal(1)
	assert_int(AttackSelector.phase_for(0.5, thresholds)).is_equal(2)
	assert_int(AttackSelector.phase_for(0.2, thresholds)).is_equal(3)


func _next(attacks: Array[AttackData], last: AttackData, roll: float, draw: float) -> String:
	return String(AttackSelector.next(attacks, 2.0, 1, {}, last, 0.65, roll, draw).id)


func test_the_design_chain_comes_first() -> void:
	var attacks := _attacks()
	attacks[0].follow_ups = [&"sweep"]
	assert_str(_next(attacks, attacks[0], 0.1, 0.0)).is_equal("sweep")


func test_the_same_attack_never_comes_twice_while_another_reaches() -> void:
	var attacks := _attacks()
	for draw: float in [0.0, 0.5, 0.999]:
		assert_str(_next(attacks, attacks[0], 0.9, draw)).is_equal("sweep")


func test_the_draw_covers_every_attack_in_reach() -> void:
	assert_str(_next(_attacks(), null, 0.9, 0.0)).is_equal("gore")
	assert_str(_next(_attacks(), null, 0.9, 0.999)).is_equal("sweep")


func test_a_lone_attack_may_repeat() -> void:
	var lone: Array[AttackData] = [_attacks()[0]]
	assert_str(_next(lone, lone[0], 0.1, 0.5)).is_equal("gore")


func test_a_chain_on_cooldown_or_out_of_phase_is_skipped() -> void:
	var attacks := _attacks()
	attacks[0].follow_ups = [&"charge", &"sweep"]
	assert_str(_next(attacks, attacks[0], 0.0, 0.0)).is_equal("sweep")
	var next := AttackSelector.next(attacks, 2.0, 1, {&"sweep": 1.0}, attacks[0], 1.0, 0.0, 0.0)
	assert_str(String(next.id)).is_equal("gore")
