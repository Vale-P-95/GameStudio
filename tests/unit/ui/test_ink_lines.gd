extends GdUnitTestSuite
## Ink lines of the HUD (variant 6 of hud-vita-proposte-2026-12-21.png):
## pure geometry helpers and clamping of the public API.


func test_ratio_of_clamps_and_guards_zero_maximum() -> void:
	assert_float(InkLines.ratio_of(50.0, 100.0)).is_equal(0.5)
	assert_float(InkLines.ratio_of(150.0, 100.0)).is_equal(1.0)
	assert_float(InkLines.ratio_of(-5.0, 100.0)).is_equal(0.0)
	assert_float(InkLines.ratio_of(10.0, 0.0)).is_equal(0.0)


func test_one_nick_per_segment_without_the_ends() -> void:
	var nicks := InkLines.segment_ratios(100.0, 50.0)
	assert_int(nicks.size()).is_equal(1)
	assert_float(nicks[0]).is_equal_approx(0.5, 0.0001)
	# A Warden adds a segment: three segments, two nicks.
	assert_int(InkLines.segment_ratios(150.0, 50.0).size()).is_equal(2)
	assert_int(InkLines.segment_ratios(100.0, 0.0).size()).is_equal(0)
	assert_int(InkLines.segment_ratios(0.0, 50.0).size()).is_equal(0)


func test_torn_edge_is_deterministic_and_keeps_its_ends() -> void:
	var from := Vector2(10, 0)
	var to := Vector2(10, 20)
	var a := InkLines.torn_edge(7, from, to, 3.0, 6)
	var b := InkLines.torn_edge(7, from, to, 3.0, 6)
	assert_int(a.size()).is_equal(7)
	assert_array(Array(a)).is_equal(Array(b))
	assert_vector(a[0]).is_equal(from)
	assert_vector(a[6]).is_equal(to)
	for point in a:
		assert_float(absf(point.x - 10.0)).is_less_equal(3.0)
	var other := InkLines.torn_edge(8, from, to, 3.0, 6)
	assert_array(Array(other)).is_not_equal(Array(a))


func test_brush_tapers_at_both_ends() -> void:
	assert_float(InkLines.taper_profile(0.5, 0.1)).is_equal(1.0)
	assert_float(InkLines.taper_profile(0.0, 0.1)).is_less(0.2)
	assert_float(InkLines.taper_profile(1.0, 0.1)).is_less(0.2)


func test_partial_stroke_stops_where_the_ink_ends() -> void:
	var outline := InkLines.stroke_outline(Vector2.ZERO, 200.0, 5.0, 20.0, 0.0, 0.5)
	var max_x := -INF
	for point in outline:
		max_x = maxf(max_x, point.x)
	assert_float(max_x).is_equal_approx(100.0, 0.001)


func test_drop_points_up_and_fits_its_height() -> void:
	var drop := InkLines.drop_outline(Vector2.ZERO, 20.0)
	assert_vector(drop[0]).is_equal(Vector2(0, -10))
	for point in drop:
		assert_float(point.y).is_less_equal(10.001)


func test_api_clamps_values() -> void:
	var lines := auto_free(InkLines.new()) as InkLines
	lines.set_flow(2.0)
	lines.set_stamina(-1.0)
	lines.set_ink(130.0, 100.0)
	assert_float(lines.flow_ratio()).is_equal(1.0)
	assert_float(lines.stamina_ratio()).is_equal(0.0)
	assert_float(lines.ink_ratio()).is_equal(1.0)
	lines.set_ink(10.0, 0.0)
	assert_float(lines.ink_ratio()).is_equal(0.0)


func test_damage_flashes_and_healing_does_not() -> void:
	var lines := auto_free(InkLines.new()) as InkLines
	lines.set_ink(100.0, 100.0)
	lines.snap()
	lines.set_ink(60.0, 100.0)
	assert_bool(lines.is_flashing()).is_true()
	lines.snap()
	lines.set_ink(80.0, 100.0)
	assert_bool(lines.is_flashing()).is_false()
	lines.animate = false
	lines.set_ink(20.0, 100.0)
	assert_bool(lines.is_flashing()).is_false()
