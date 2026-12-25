extends GdUnitTestSuite

var _fx: CombatFeedback


func before_test() -> void:
	Engine.time_scale = 1.0
	GameSession.accessibility = AccessibilitySettings.new()
	_fx = auto_free(CombatFeedback.new())
	add_child(_fx)


func after_test() -> void:
	Engine.time_scale = 1.0


## Waits on the clock that the feedback reads: a timer started in a slow frame counts that whole
## frame too and rings early.
func _wait_real(seconds: float) -> void:
	var until := Time.get_ticks_usec() + int(seconds * 1_000_000.0)
	while Time.get_ticks_usec() < until:
		await get_tree().process_frame
	await get_tree().process_frame


func test_overlapping_hitstops_restore_normal_speed() -> void:
	_fx.hitstop(0.05)
	await get_tree().create_timer(0.03, true, false, true).timeout
	_fx.hitstop(0.05)
	assert_float(Engine.time_scale).is_equal(_fx.hitstop_scale)
	await _wait_real(0.12)
	assert_float(Engine.time_scale).is_equal(1.0)
	assert_bool(_fx.is_slowed()).is_false()


func test_slow_motion_inside_hitstop_keeps_the_slowest() -> void:
	_fx.slow_time(0.4, 0.1)
	_fx.hitstop(0.03)
	assert_float(Engine.time_scale).is_equal(_fx.hitstop_scale)
	await _wait_real(0.16)
	assert_float(Engine.time_scale).is_equal(1.0)


func test_trauma_follows_the_shake_option() -> void:
	GameSession.accessibility.shake_strength = 0.0
	_fx.add_trauma(0.8)
	assert_float(_fx.trauma).is_equal(0.0)
	GameSession.accessibility.shake_strength = 1.0
	_fx.add_trauma(2.0)
	assert_float(_fx.trauma).is_equal(1.0)


func test_trauma_decays_to_zero_in_real_time() -> void:
	_fx.add_trauma(0.3)
	_fx.hitstop(0.5)
	await _wait_real(0.3)
	assert_float(_fx.trauma).is_equal(0.0)


func test_tier_event_adds_the_tier_trauma() -> void:
	_fx.enable_hitstop = false
	Feedback.emit(Feedback.Tier.LARGE, Vector3.ZERO)
	assert_float(_fx.trauma).is_equal_approx(_fx.tiers.trauma_for(Feedback.Tier.LARGE), 0.05)


func test_hitstop_strength_zero_never_freezes() -> void:
	GameSession.accessibility.hitstop_strength = 0.0
	_fx.hitstop(0.1)
	assert_float(Engine.time_scale).is_equal(1.0)
	assert_bool(_fx.is_slowed()).is_false()


func test_no_more_than_three_flashes_per_second() -> void:
	var allowed := 0
	for i in 6:
		if _fx.allow_flash():
			allowed += 1
	assert_int(allowed).is_equal(CombatFeedback.MAX_FLASHES_PER_SECOND)
	await _wait_real(1.05)
	assert_bool(_fx.allow_flash()).is_true()


func test_reduced_flashing_blocks_every_flash() -> void:
	GameSession.accessibility.reduce_flashing = true
	assert_bool(_fx.allow_flash()).is_false()


func test_rumble_grows_with_the_tier_and_follows_the_option() -> void:
	var small := _fx.rumble_of(Feedback.Tier.SMALL, Feedback.INK)
	var large := _fx.rumble_of(Feedback.Tier.LARGE, Feedback.GOLD)
	assert_float(large.y).is_greater(small.y)
	assert_float(large.z).is_greater(small.z)
	assert_vector(_fx.rumble_of(Feedback.Tier.LARGE, Feedback.DUST)).is_equal(Vector3.ZERO)
	GameSession.accessibility.vibration_strength = 0.0
	assert_vector(_fx.rumble_of(Feedback.Tier.LARGE, Feedback.INK)).is_equal(Vector3.ZERO)
