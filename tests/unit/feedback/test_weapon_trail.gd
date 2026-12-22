extends GdUnitTestSuite
## The weapon trail draws a curve, not a polygon, through its samples.


func test_rounded_passes_through_the_samples_and_bends_between_them() -> void:
	var samples := PackedVector3Array(
		[Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(-1, 0, 0), Vector3(0, 0, -1)]
	)

	var curve := WeaponTrail.rounded(samples, 4)

	assert_int(curve.size()).is_equal(13)
	assert_vector(curve[4]).is_equal_approx(samples[1], Vector3.ONE * 0.001)
	assert_vector(curve[12]).is_equal_approx(samples[3], Vector3.ONE * 0.001)
	var chord_middle := samples[1].lerp(samples[2], 0.5)
	assert_float(curve[6].length()).is_greater(chord_middle.length() + 0.05)


func test_stroke_is_a_crescent_narrow_at_the_tail() -> void:
	assert_float(WeaponTrail.crescent_width(0.0)).is_equal(0.0)
	assert_float(WeaponTrail.crescent_width(1.0)).is_less(0.5)
	assert_float(WeaponTrail.crescent_width(0.25)).is_less(WeaponTrail.crescent_width(1.0))


func test_a_fast_swing_stays_an_arc_between_two_far_samples() -> void:
	var bases := PackedVector3Array([Vector3.ZERO, Vector3.ZERO])
	var tips := PackedVector3Array([Vector3(2, 0, 0), Vector3(0, 0, 2)])

	var path := WeaponTrail.swept(bases, tips, 4)

	for point in path:
		assert_float(point.length()).is_equal_approx(2.0, 0.001)
