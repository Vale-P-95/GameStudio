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
	var all := RealWren.TRAVERSAL.values() + RealWren.GESTURES + RealWren.BLENDS.keys()
	for id: StringName in all + [RealWren.LOW_STEP]:
		assert_bool(RealWren.clip_data(id).has("dura")).is_true()


func test_sword_leaves_and_enters_the_sheath_once() -> void:
	for move: StringName in [RealWren.DRAW, RealWren.SHEATHE]:
		var data := RealWren.clip_data(move)
		var frames: Array = data["fodero"]
		assert_int(frames.size()).is_equal(roundi(float(data["dura"]) * 60.0) + 1)
		var changes := 0
		for at in range(1, frames.size()):
			var before := RealWren.is_sheathed_at(move, data, (at - 1) / 60.0)
			changes += int(before != RealWren.is_sheathed_at(move, data, at / 60.0))
		assert_int(changes).is_equal(1)
	(
		assert_bool(RealWren.is_sheathed_at(RealWren.DRAW, RealWren.clip_data(RealWren.DRAW), 0.0))
		. is_true()
	)


func test_a_draw_on_guard_bares_the_blade_as_fast_as_the_other() -> void:
	var calm := RealWren.clip_data(RealWren.DRAW)
	var guard := RealWren.clip_data(RealWren.DRAW_ON_GUARD)
	assert_array(guard["dentro"]).is_equal(calm["dentro"])
	assert_float(guard["colpo"]).is_equal(calm["colpo"])
	# A blow asked with the sword in its sheath waits this long, and no longer.
	assert_float(calm["colpo"]).is_less_equal(0.667)


func test_the_sheath_hangs_where_it_was_before_and_after_a_move() -> void:
	for move: StringName in [RealWren.DRAW, RealWren.SHEATHE]:
		var frames: Array = RealWren.clip_data(move)["fodero"]
		for i in 7:
			assert_float(frames[0][i]).is_equal_approx(frames[-1][i], 0.002)


func test_low_things_are_picked_bending_and_high_ones_standing() -> void:
	assert_str(String(RealWren.pick_clip(0.05, false))).is_equal("Raccogli")
	assert_str(String(RealWren.pick_clip(0.9, false))).is_equal("Prendi")
	assert_str(String(RealWren.pick_clip(0.05, true))).is_equal("Raccogli_Spada")


func test_the_left_hand_picks_while_the_right_holds_the_sword() -> void:
	for low: float in [0.0, 1.0]:
		assert_str(RealWren.clip_data(RealWren.pick_clip(low, false))["mano"]).is_equal("R")
		assert_str(RealWren.clip_data(RealWren.pick_clip(low, true))["mano"]).is_equal("L")


func test_the_hand_is_on_the_thing_only_around_the_moment_it_closes() -> void:
	assert_float(RealWren.pick_lead(0.0, 1.0)).is_equal(0.0)
	assert_float(RealWren.pick_lead(1.0, 1.0)).is_equal(1.0)
	assert_float(RealWren.pick_lead(1.6, 1.0)).is_equal(0.0)


func test_low_pace_is_the_one_of_the_low_step() -> void:
	var out := RealWren.fit_stats(PlayerStats.new())
	var seconds := float(RealWren.clip_data(RealWren.LOW_STEP)["dura"])
	assert_float(out.crouch_speed * seconds).is_equal_approx(RealWren.LOW_STRIDE, 0.001)
	assert_float(out.crouch_height).is_less(1.5)


func test_getting_up_halfway_down_starts_from_the_same_height() -> void:
	assert_float(RealWren.low_turn(-1.0, 0.6)).is_equal(0.0)
	assert_float(RealWren.low_turn(0.2, 0.6)).is_equal_approx(0.4, 0.001)


func test_a_point_in_the_ground_is_lifted_just_out_of_it() -> void:
	var arm := Vector3(0.2, -0.6, 0.3)
	var lifted := RealHands.lift(arm, -0.4) * arm
	assert_float(lifted.y).is_equal_approx(-0.4, 0.001)
	assert_float(lifted.length()).is_equal_approx(arm.length(), 0.001)
	assert_float(Vector2(lifted.x, lifted.z).angle()).is_equal_approx(
		Vector2(arm.x, arm.z).angle(), 0.001
	)
	assert_vector(RealHands.lift(arm, -0.7) * arm).is_equal_approx(arm, Vector3.ONE * 0.001)


func test_the_grip_lets_go_of_an_open_hand() -> void:
	var fist := Quaternion(Vector3.RIGHT, 1.5)
	assert_float(SwordGrip.closeness(fist, fist)).is_equal_approx(1.0, 0.001)
	assert_float(SwordGrip.closeness(Quaternion(Vector3.RIGHT, 0.4), fist)).is_equal(0.0)


func test_both_hands_close_every_finger_on_the_hilt() -> void:
	var data := SwordGrip.DATA.data as Dictionary
	for hand: String in ["destra", "sinistra"]:
		assert_int((data[hand]["dita"] as Dictionary).size()).is_equal(15)


func test_she_does_not_fix_a_jacket_she_no_longer_wears() -> void:
	assert_array(RealWren.GESTURES).not_contains([&"Giacca"])
