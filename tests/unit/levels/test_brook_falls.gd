extends GdUnitTestSuite


func test_a_steep_stretch_is_one_leap_and_a_gentle_one_is_none() -> void:
	var levels := PackedFloat32Array([10.0, 10.0, 9.2, 8.4, 8.4, 7.6, 6.8, 6.7, 6.6])
	var leaps := BrookFalls.leaps(levels, 0.8)
	assert_array(leaps).contains_exactly([Vector2i(1, 6)])


func test_a_brook_down_a_cliff_hangs_a_sheet_with_spray() -> void:
	var brook: Brook = auto_free(Brook.new())
	var cliff := func(x: float, _z: float) -> float: return 5.0 - clampf(x - 4.0, 0.0, 5.0)
	brook.setup([[0.0, 0.0], [6.0, 0.0], [12.0, 0.0]], 0.95, cliff)
	assert_object(brook.get_node_or_null("Fall0")).is_not_null()
	assert_object(brook.get_node_or_null("Foot0")).is_not_null()


func test_a_brook_on_the_flat_does_not_leap() -> void:
	var brook: Brook = auto_free(Brook.new())
	var flat := func(_x: float, _z: float) -> float: return 0.0
	brook.setup([[0.0, 0.0], [6.0, 2.0], [12.0, 0.0]], 0.95, flat)
	assert_int(brook.get_child_count()).is_equal(0)
