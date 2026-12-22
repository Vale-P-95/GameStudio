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
