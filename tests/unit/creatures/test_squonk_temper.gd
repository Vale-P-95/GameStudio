extends GdUnitTestSuite
## The nerves of the squonk (D-038): it is seen from more than 12 m, dissolves within 6 m or
## when someone runs at it, and calms down only for whoever keeps still.

const TEMPER := "res://src/resources/creatures/squonk_temper.tres"
const WALK := 2.0
const RUN := 6.0

var _temper: SquonkTemper


func before_test() -> void:
	_temper = load(TEMPER)


func test_distances_are_those_of_the_decision() -> void:
	assert_float(_temper.notice_distance).is_equal(12.0)
	assert_float(_temper.melt_distance).is_equal(6.0)


func test_it_dissolves_when_too_near_even_if_you_keep_still() -> void:
	assert_bool(_temper.dissolves(5.9, 0.0)).is_true()
	assert_bool(_temper.dissolves(6.1, 0.0)).is_false()


func test_it_dissolves_when_you_run_at_it_but_not_from_afar() -> void:
	assert_bool(_temper.dissolves(11.0, RUN)).is_true()
	assert_bool(_temper.dissolves(12.5, RUN)).is_false()
	assert_bool(_temper.dissolves(11.0, WALK)).is_false()


func test_walking_near_frightens_it_and_more_the_nearer_you_are() -> void:
	var far := _temper.fright_rate(11.5, WALK, false, false)
	var near := _temper.fright_rate(6.5, WALK, false, false)
	assert_float(far).is_greater(0.0)
	assert_float(near).is_greater(far)


func test_keeping_still_calms_it_and_bowing_calms_it_more() -> void:
	var still := _temper.fright_rate(8.0, 0.0, false, false)
	assert_float(still).is_less(0.0)
	assert_float(_temper.fright_rate(8.0, 0.0, true, true)).is_less(still)


func test_a_stare_weighs_on_it() -> void:
	var glance := _temper.fright_rate(8.0, 0.0, false, false)
	assert_float(_temper.fright_rate(8.0, 0.0, true, false)).is_greater(glance)


func test_it_comes_out_only_at_dusk() -> void:
	assert_bool(_temper.is_dusk(19.0)).is_true()
	assert_bool(_temper.is_dusk(12.0)).is_false()
	assert_bool(_temper.is_dusk(23.0)).is_false()


func test_it_has_several_places_to_weep_inside_the_glen() -> void:
	assert_int(_temper.spots.size()).is_greater_equal(3)
	for spot in _temper.spots:
		assert_float(spot.length()).is_less(14.0)
