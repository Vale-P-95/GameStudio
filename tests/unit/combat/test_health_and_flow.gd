extends GdUnitTestSuite


func _hit(amount: float) -> DamageInfo:
	var info := DamageInfo.new()
	info.amount = amount
	return info


func test_health_iframes_block_second_hit() -> void:
	var health: HealthComponent = auto_free(HealthComponent.new())
	health.max_health = 100.0
	health.hurt_iframes = 0.4
	health.reset()
	assert_float(health.apply_damage(_hit(30.0))).is_equal(30.0)
	assert_float(health.apply_damage(_hit(30.0))).is_equal(0.0)
	health.tick(0.5)
	assert_float(health.apply_damage(_hit(30.0))).is_equal(30.0)


func test_health_dies_once() -> void:
	var health: HealthComponent = auto_free(HealthComponent.new())
	health.reset()
	var state := {"died": 0}
	health.died.connect(func() -> void: state.died += 1)
	health.apply_damage(_hit(500.0))
	health.spend(10.0)
	assert_bool(health.is_dead()).is_true()
	assert_int(state.died).is_equal(1)


func test_flow_spend_needs_enough() -> void:
	var flow: FlowComponent = auto_free(FlowComponent.new())
	flow.add(30.0)
	assert_bool(flow.spend(40.0)).is_false()
	assert_bool(flow.spend(25.0)).is_true()
	assert_float(flow.current).is_equal(5.0)
	flow.add(500.0)
	assert_float(flow.current).is_equal(100.0)
