extends GdUnitTestSuite
## HearthFire: the strength that flames, light and shadows share.


func test_strength_stays_in_range_and_moves() -> void:
	var lowest := INF
	var highest := -INF
	for i in 2000:
		var level := HearthFire.level_at(i * 0.05, 3)
		lowest = minf(lowest, level)
		highest = maxf(highest, level)
	assert_float(lowest).is_greater_equal(0.72)
	assert_float(highest).is_less_equal(1.22)
	assert_float(highest - lowest).is_greater(0.15)


func test_same_seed_and_time_give_the_same_fire() -> void:
	assert_float(HearthFire.level_at(12.5, 4)).is_equal(HearthFire.level_at(12.5, 4))
	assert_vector(HearthFire.sway_at(12.5, 4)).is_equal(HearthFire.sway_at(12.5, 4))
	assert_float(HearthFire.level_at(12.5, 4)).is_not_equal(HearthFire.level_at(12.5, 5))


func test_the_light_moves_only_a_little() -> void:
	for i in 500:
		assert_float(HearthFire.sway_at(i * 0.1, 2).length()).is_less(0.08)


func test_layers_can_be_turned_off() -> void:
	var fire: HearthFire = auto_free(HearthFire.new())
	fire.with_haze = false
	fire.with_smoke = false
	fire.with_sparks = false
	add_child(fire)
	assert_int(fire.get_child_count()).is_equal(3)
	assert_float(fire.level).is_between(0.72, 1.22)
