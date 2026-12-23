extends GdUnitTestSuite
## Small rules of the sasabonsam that need no scene (design/mechanics/incontro-sasabonsam.md).


func test_his_head_never_turns_past_his_neck() -> void:
	var limit := deg_to_rad(SasabonsamGaze.REACH)
	var behind := SasabonsamGaze.turn_between(Vector3.BACK, Vector3(1.0, 0.0, -0.5), limit)
	assert_float(behind.length()).is_equal_approx(limit, 0.001)
	var near := SasabonsamGaze.turn_between(Vector3.BACK, Vector3(0.1, 0.0, 1.0), limit)
	assert_float(near.length()).is_equal_approx(atan(0.1), 0.001)


func test_a_fall_starts_from_the_height_he_hangs_at() -> void:
	# Seated he falls from the start of the clip.
	assert_float(Sasabonsam.fall_second(Sasabonsam.FALL_TOP)).is_equal(0.0)
	# Hanging 4.905 m lower he is already one second into the fall.
	var hanging := Sasabonsam.fall_second(Sasabonsam.FALL_TOP - 4.905)
	assert_float(hanging).is_equal_approx(Sasabonsam.FALL_SLIP + 1.0, 0.001)
	assert_float(hanging).is_less(Sasabonsam.IMPACT[Sasabonsam.FALL])
