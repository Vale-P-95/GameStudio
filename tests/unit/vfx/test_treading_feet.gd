## When a foot stands on soft ground and when it leaves, and how much sand it throws.
extends GdUnitTestSuite

const RUN := 6.0


func test_a_foot_low_and_still_stands() -> void:
	assert_bool(TreadingFeet.stands(Vector2(0.01, 0.0), 0.1, 1.4, false)).is_true()


func test_a_foot_that_swings_low_does_not_stand() -> void:
	assert_bool(TreadingFeet.stands(Vector2(0.01, 0.0), RUN * 1.5, RUN, false)).is_false()


func test_a_foot_on_its_toes_has_not_left_yet() -> void:
	assert_bool(TreadingFeet.stands(Vector2(0.14, 0.01), 0.2, RUN, true)).is_true()
	assert_bool(TreadingFeet.stands(Vector2(0.2, 0.1), 0.2, RUN, true)).is_false()


func test_dry_sand_flies_more_than_damp_sand_and_running_more_than_walking() -> void:
	assert_int(SandSpray.count_of(1.0, 0.0)).is_equal(SandSpray.MOST)
	assert_int(SandSpray.count_of(1.0, 1.0)).is_less(SandSpray.MOST / 5)
	assert_int(SandSpray.count_of(0.25, 0.0)).is_less(SandSpray.count_of(1.0, 0.0))
