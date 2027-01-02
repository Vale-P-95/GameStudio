extends GdUnitTestSuite
## The left hand on the sheath: when it is held there, and how far out it goes not to be in it.


func test_the_hand_is_held_near_its_place_and_free_far_from_it() -> void:
	assert_float(SheathHand.nearness(0.0)).is_equal(1.0)
	assert_float(SheathHand.nearness(SheathHand.ON)).is_equal(1.0)
	assert_float(SheathHand.nearness(0.05)).is_between(0.1, 0.9)
	assert_float(SheathHand.nearness(SheathHand.OFF)).is_equal(0.0)


func test_a_finger_in_the_leather_goes_out_to_its_face() -> void:
	var out := SheathHand.depth(Vector3(0.0, 0.2, 0.0))
	assert_float(out).is_equal_approx(SheathHand.SKIN, 0.0001)
	assert_float(SheathHand.depth(Vector3(0.0, 0.2, SheathHand.SKIN + 0.001))).is_equal(0.0)


func test_a_finger_beside_the_sheath_or_above_its_mouth_is_left_alone() -> void:
	var beside := SheathHand.HALF_WIDTH + SheathHand.FADE
	assert_float(SheathHand.depth(Vector3(beside, 0.2, 0.0))).is_equal_approx(0.0, 0.0001)
	assert_float(SheathHand.depth(Vector3(0.0, -SheathHand.FADE, 0.0))).is_equal_approx(0.0, 0.0001)
