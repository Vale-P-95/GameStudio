extends GdUnitTestSuite

var _stamina: StaminaComponent


func before_test() -> void:
	_stamina = auto_free(StaminaComponent.new())
	_stamina.max_stamina = 100.0
	_stamina.regen_rate = 50.0
	_stamina.regen_delay = 0.5
	_stamina.current = 100.0


func test_spend_reduces_and_blocks_regen() -> void:
	assert_bool(_stamina.spend(30.0)).is_true()
	assert_float(_stamina.current).is_equal(70.0)
	_stamina.tick(0.4)
	assert_float(_stamina.current).is_equal(70.0)


func test_regen_after_delay() -> void:
	_stamina.spend(30.0)
	_stamina.tick(0.5)
	_stamina.tick(0.2)
	assert_float(_stamina.current).is_equal_approx(80.0, 0.001)


func test_regen_caps_at_max() -> void:
	_stamina.current = 95.0
	_stamina.tick(1.0)
	assert_float(_stamina.current).is_equal(100.0)


func test_overdraw_clamps_to_zero_and_emits_depleted() -> void:
	var state := {"depleted": 0}
	_stamina.depleted.connect(func() -> void: state.depleted += 1)
	_stamina.current = 10.0
	assert_bool(_stamina.spend(25.0)).is_true()
	assert_float(_stamina.current).is_equal(0.0)
	assert_int(state.depleted).is_equal(1)


func test_cannot_spend_when_empty() -> void:
	_stamina.current = 0.0
	assert_bool(_stamina.spend(1.0)).is_false()
	assert_bool(_stamina.drain(10.0, 0.1)).is_false()


func test_drain_per_second() -> void:
	assert_bool(_stamina.drain(20.0, 0.5)).is_true()
	assert_float(_stamina.current).is_equal(90.0)
