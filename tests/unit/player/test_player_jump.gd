extends GdUnitTestSuite
## Take-off timing and the landing spring of Wren.


func test_take_off_lasts_until_the_apex() -> void:
	assert_float(PlayerAnimator.rise_time(5.0, 10.0)).is_equal_approx(0.5, 0.001)
	assert_float(PlayerAnimator.rise_time(1.0, 10.0)).is_equal(PlayerAnimator.RISE_TIME_MIN)
	assert_float(PlayerAnimator.rise_time(20.0, 10.0)).is_equal(PlayerAnimator.RISE_TIME_MAX)


func test_the_landing_spring_dips_and_returns() -> void:
	var offset := 0.0
	var speed := -6.0 * FootPlanter.DIP_GAIN
	var deepest := 0.0
	for i in 90:
		var next := FootPlanter.dip_step(offset, speed, 1.0 / 60.0)
		offset = next[0]
		speed = next[1]
		deepest = minf(deepest, offset)
	assert_float(deepest).is_between(-FootPlanter.DIP_MAX, -0.08)
	assert_float(offset).is_equal_approx(0.0, 0.005)
