extends GdUnitTestSuite
## Wind strength over ten periods, covering both oscillations.

const MEAN := 1.6
const PERIOD := 17.0
const SAMPLES_PER_PERIOD := 64
const SAMPLE_COUNT := 10 * SAMPLES_PER_PERIOD


func test_zero_swing_keeps_the_mean() -> void:
	for sample in SAMPLE_COUNT:
		var time := PERIOD * sample / SAMPLES_PER_PERIOD
		assert_float(WindField.strength_at(time, MEAN, 0.0, PERIOD)).is_equal(MEAN)


func test_large_swing_never_produces_negative_strength() -> void:
	# A swing above one exercises the lower clamp during deep lulls.
	var minimum := INF
	for sample in SAMPLE_COUNT:
		var time := PERIOD * sample / SAMPLES_PER_PERIOD
		minimum = minf(minimum, WindField.strength_at(time, MEAN, 2.0, PERIOD))
	assert_float(minimum).is_equal(0.0)


func test_fractional_swing_stays_within_relative_bounds() -> void:
	const SWING := 0.35
	for sample in SAMPLE_COUNT:
		var time := PERIOD * sample / SAMPLES_PER_PERIOD
		var strength := WindField.strength_at(time, MEAN, SWING, PERIOD)
		assert_float(strength).is_between(MEAN * (1.0 - SWING), MEAN * (1.0 + SWING))
