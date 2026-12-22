extends GdUnitTestSuite


func test_dry_ground_makes_no_rings() -> void:
	assert_bool(WaterWake.in_water(NAN, 0.0, 0.05, 1.6)).is_false()


func test_wading_makes_rings() -> void:
	assert_bool(WaterWake.in_water(0.4, 0.0, 0.05, 1.6)).is_true()


func test_a_puddle_is_too_shallow() -> void:
	assert_bool(WaterWake.in_water(0.02, 0.0, 0.05, 1.6)).is_false()


func test_too_deep_is_out_of_range() -> void:
	assert_bool(WaterWake.in_water(2.0, 0.0, 0.05, 1.6)).is_false()
