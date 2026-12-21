extends GdUnitTestSuite


func test_dry_land_does_not_slow() -> void:
	assert_float(StillmereWater.speed_scale(0.0)).is_equal(1.0)
	assert_float(StillmereWater.speed_scale(-2.0)).is_equal(1.0)


func test_pools_wading_and_deep_water_slow_in_steps() -> void:
	assert_float(StillmereWater.speed_scale(0.3)).is_equal(StillmereWater.SCALE_POOL)
	assert_float(StillmereWater.speed_scale(0.7)).is_equal(StillmereWater.SCALE_WADE)
	assert_float(StillmereWater.speed_scale(1.6)).is_equal(StillmereWater.SCALE_DEEP)


func test_sprint_is_blocked_only_when_wading() -> void:
	assert_bool(StillmereWater.blocks_sprint(0.2)).is_false()
	assert_bool(StillmereWater.blocks_sprint(0.6)).is_true()
