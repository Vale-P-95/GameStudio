extends GdUnitTestSuite
## The arithmetic of the cost bench of the harbour: where it looks from, which points it keeps and
## how it puts the rounds together.

const CardRest := preload("res://tools/godot/card_rest.gd")
const BENCH := preload("res://tools/godot/harbour_cost.gd")


func test_a_route_is_seen_both_ways_and_climbs_with_its_stairs() -> void:
	var route := {"scala": {"punti": [[2, 3.0, 0], [2, 3.0, -10]], "arrivo": 9.0}}
	var stops := BENCH.stops_along(route, 5.0)
	assert_array(stops).has_size(4)
	assert_vector(stops[0]).is_equal_approx(Vector4(2, 4.5, -2.5, 0.0), Vector4.ONE * 0.001)
	assert_float(stops[1].w).is_equal_approx(PI, 0.001)
	assert_vector(stops[2]).is_equal_approx(Vector4(2, 7.5, -7.5, 0.0), Vector4.ONE * 0.001)


func test_the_dearest_points_are_not_the_same_one_twice() -> void:
	var seen: Array[Dictionary] = [
		{"at": Vector4(0, 0, 0, 0), "ms": 9.0},
		{"at": Vector4(20, 0, 0, 0), "ms": 12.0},
		{"at": Vector4(21, 0, 0, 1), "ms": 11.0},
		{"at": Vector4(40, 0, 0, 0), "ms": 3.0},
	]
	var kept := BENCH.dearest(seen, 2, 9.0)
	assert_array(kept).contains_exactly([Vector4(20, 0, 0, 0), Vector4(0, 0, 0, 0)])


func test_the_table_puts_the_rounds_together_and_the_dearest_voice_first() -> void:
	var rows: Array[Dictionary] = [
		_row(BENCH.WHOLE, 14.0, 20.0),
		_row("acqua", 13.0, 16.0),
		_row("riflessi", 10.0, 15.0),
		_row(BENCH.WHOLE, 16.0, 18.0),
	]
	var lines := BENCH.table(rows).split("\n")
	assert_str(lines[2]).starts_with("| tutto acceso | 15.00 | – | 15.00 | 20.00 |")
	assert_str(lines[3]).starts_with("| senza riflessi | 10.00 | 5.00 |")
	assert_str(lines[4]).starts_with("| senza acqua | 13.00 | 2.00 |")


func test_only_the_trials_of_scale_may_draw_fewer_pixels() -> void:
	# The engine keeps the scale in 32 bits: 0.67 does not come back the same.
	var kept := PackedFloat32Array([0.67])[0]
	assert_bool(BENCH.is_true_size(BENCH.REBUILT, kept)).is_true()
	assert_bool(BENCH.is_true_size(BENCH.WHOLE, 1.0)).is_true()
	assert_bool(BENCH.is_true_size(BENCH.WHOLE, 0.85)).is_false()


func _row(title: String, ms: float, worst: float) -> Dictionary:
	return {
		"voce": title,
		"gpu_ms": ms,
		"medio_ms": ms,
		"peggiore_ms": worst,
		"triangoli": 1.0e6,
		"gradi": 70.0,
		"mhz": 1800.0,
		"memoria_mb": 2000.0,
		"risoluzione": "2560 × 1440",
	}


func test_a_second_size_looks_from_the_places_of_the_first() -> void:
	var path := "user://test_harbour_cost_punti.json"
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify({"punti": [[1.0, 2.0, 3.0, 0.5]]}))
	file.close()
	var told := PackedStringArray(["cartella", "1920x1080", "punti=" + path])
	assert_array(BENCH._spots_of(told)).is_equal([Vector4(1.0, 2.0, 3.0, 0.5)])
	DirAccess.remove_absolute(path)
	assert_array(BENCH._spots_of(told)).is_empty()
	assert_array(BENCH._spots_of(PackedStringArray(["cartella"]))).is_empty()


func test_the_card_is_read_with_decimals_and_nothing_else() -> void:
	assert_dict(CardRest.parse("30.50, 1785\r\n")).is_equal({"gradi": 30.5, "mhz": 1785.0})
	assert_dict(CardRest.parse("N/A")).is_empty()
