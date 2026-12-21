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
