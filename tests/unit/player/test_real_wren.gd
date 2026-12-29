extends GdUnitTestSuite
## The realistic Wren (D-071, D-076): the pure choices behind the clips it shows.


func test_air_second_goes_from_take_off_to_landing() -> void:
	var data := {"stacco": 0.4, "arrivo": 1.2}
	assert_float(RealWren.air_second(data, 5.0, 5.0)).is_equal_approx(0.4, 0.001)
	assert_float(RealWren.air_second(data, 0.0, 5.0)).is_equal_approx(0.8, 0.001)
	assert_float(RealWren.air_second(data, -20.0, 5.0)).is_equal_approx(1.2, 0.001)


func test_run_share_is_nothing_at_a_walk_and_all_at_a_run() -> void:
	assert_float(RealWren.run_share(1.4)).is_equal(0.0)
	assert_float(RealWren.run_share(6.0)).is_equal(1.0)


func test_mute_silences_only_the_moves_that_do_not_exist() -> void:
	var input := PlayerInput.new()
	input.block_held = true
	input.bow_pressed = true
	input.switch_weapon_pressed = true
	input.attack_light_pressed = true
	input.jump_pressed = true
	RealWren.mute(input)
	assert_bool(input.block_held or input.bow_pressed or input.switch_weapon_pressed).is_false()
	assert_bool(input.attack_light_pressed and input.jump_pressed).is_true()


func test_fit_stats_leaves_one_sword_with_one_light_and_one_heavy_blow() -> void:
	var before := PlayerStats.new()
	var out := RealWren.fit_stats(before)
	assert_int(out.melee_weapons.size()).is_equal(1)
	assert_float(out.slide_time).is_equal(0.0)
	assert_float(before.still_dodge).is_equal(-1.0)


func test_every_clip_the_code_asks_for_has_its_data() -> void:
	for id: StringName in RealWren.TRAVERSAL.values() + RealWren.GESTURES + RealWren.BLENDS.keys():
		assert_bool(RealWren.clip_data(id).has("dura")).is_true()
