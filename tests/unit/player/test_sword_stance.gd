extends GdUnitTestSuite
## Standing with the sword in hand (D-156): the pure choices behind stances and steps.


func test_every_change_of_stance_has_its_step() -> void:
	for pair: Array in [
		[SwordStance.AT_REST, SwordStance.AT_EASE],
		[SwordStance.AT_EASE, SwordStance.ON_GUARD],
	]:
		for way: Array in [pair, [pair[1], pair[0]]]:
			var step := SwordStance.step_between(way[0], way[1])
			assert_float(SwordStance.lasts(step)).is_greater(0.3)
	(
		assert_str(String(SwordStance.step_between(SwordStance.AT_REST, SwordStance.ON_GUARD)))
		. is_empty()
	)


func test_the_left_foot_stays_in_the_same_place_in_both_stances() -> void:
	var ease := SwordStance.places(SwordStance.AT_EASE)
	var guard := SwordStance.places(SwordStance.ON_GUARD)
	assert_vector(guard[0].origin).is_equal_approx(ease[0].origin, Vector3.ONE * 0.002)
	assert_float(guard[1].origin.distance_to(ease[1].origin)).is_greater(0.15)


func test_a_step_taken_back_goes_on_from_the_same_part() -> void:
	assert_float(SwordStance.step_back(0.0, 1.3, 0.55)).is_equal_approx(0.55, 0.001)
	assert_float(SwordStance.step_back(0.65, 1.3, 0.55)).is_equal_approx(0.275, 0.001)


func test_a_longer_step_is_slower_and_higher_and_ends_on_the_ground() -> void:
	assert_float(StanceSteps.step_time(0.5)).is_greater(StanceSteps.step_time(0.1))
	assert_float(StanceSteps.step_lift(0.5, 0.5)).is_greater(StanceSteps.step_lift(0.1, 0.5))
	assert_float(StanceSteps.step_lift(0.5, 1.0)).is_equal_approx(0.0, 0.0001)
	assert_float(StanceSteps.step_lift(0.01, 0.5)).is_equal(0.0)


func test_a_step_flows_into_its_own_stance_only() -> void:
	assert_bool(SwordStance.follows(&"Allerta_Calma", &"Calma")).is_true()
	assert_bool(SwordStance.follows(&"Allerta_Calma", &"Allerta")).is_false()
	assert_bool(SwordStance.follows(&"Colpo_Leggero", &"Allerta")).is_false()
	assert_bool(SwordStance.follows(&"Allerta_Calma", &"")).is_false()
