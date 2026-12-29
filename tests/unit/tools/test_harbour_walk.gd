extends GdUnitTestSuite
## The arithmetic of the walking bench: where the frames are taken and what is said of their times.

const BENCH := preload("res://tools/godot/harbour_walk.gd")


func test_a_route_is_walked_at_even_steps_and_climbs() -> void:
	var places := BENCH.places_along({"punti": [[2, 3.0, 0], [2, 3.0, -10]], "arrivo": 9.0}, 5.0)
	assert_array(places).has_size(3)
	assert_vector(places[1]).is_equal_approx(Vector4(2, 6.0, -5, 0.0), Vector4.ONE * 0.001)


func test_the_steps_go_on_past_a_turn_without_a_jump() -> void:
	var route := {"punti": [[0, 0.0, 0], [0, 0.0, -3], [3, 0.0, -3]], "arrivo": 0.0}
	var places := BENCH.places_along(route, 2.0)
	assert_array(places).has_size(4)
	assert_vector(places[2]).is_equal_approx(Vector4(1, 0, -3, -PI / 2.0), Vector4.ONE * 0.001)


func test_jerks_are_counted_apart_from_the_average() -> void:
	var times: Array[float] = []
	for i in 99:
		times.append(10.0)
	times.append(50.0)
	var told := BENCH.stats(times)
	assert_float(told["medio_ms"]).is_equal_approx(10.4, 0.001)
	assert_float(told["p99_ms"]).is_equal(10.0)
	assert_float(told["massimo_ms"]).is_equal(50.0)
	assert_int(told["scatti"]).is_equal(1)
	assert_int(told["oltre_33_3"]).is_equal(1)


func test_the_page_and_the_figures_are_written() -> void:
	var bench: Node = auto_free(BENCH.new())
	var folder := create_temp_dir("cammino")
	var times: Array[float] = [10.0, 12.0]
	var row := {"luce": NarrowsPorto.LIGHTS.keys()[0], "percorso": "scala", "passaggio": "primo"}
	row.merge(BENCH.stats(times))
	bench.set("_folder", folder)
	bench.get("_walks").append(row)
	bench.call("_write_walks")
	assert_str(FileAccess.get_file_as_string(folder.path_join("cammino.md"))).contains("| scala |")
	assert_str(FileAccess.get_file_as_string(folder.path_join("cammino.json"))).contains("p99_ms")
