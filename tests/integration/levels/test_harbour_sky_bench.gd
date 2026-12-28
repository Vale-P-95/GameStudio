extends GdUnitTestSuite
## The measure of sky and weather of the new harbour goes through to its end with the real Wren and
## her weapons, and leaves the harbour as it found it: on the PC it must run at the first try.

const BENCH := preload("res://tools/godot/harbour_sky/harbour_sky_bench.gd")
const FOLDER := "user://harbour_sky_bench_test"


func test_every_weather_is_measured_with_wren() -> void:
	var bench: BENCH = auto_free(BENCH.new())
	bench.trial = true
	add_child(bench)
	var results: Dictionary = await bench.run(FOLDER)
	var cases := 1
	for weather: String in BENCH.WEATHERS:
		cases += 1 + (BENCH.WEATHERS[weather][2] as Array).size()
	assert_array(results["views"].keys()).contains_exactly(BENCH.PLACES.keys())
	for view: String in results["views"]:
		var found: Dictionary = results["views"][view]
		assert_int(found.size()).is_equal(cases)
		for case: String in found:
			assert_dict(found[case]).contains_keys(["gpu_ms", "video_mb"])
	assert_bool(FileAccess.file_exists(FOLDER.path_join("harbour_sky_bench.json"))).is_true()

	var port := bench.get_child(0) as NarrowsPorto
	var wren := port.player
	assert_bool(wren.is_visible_in_tree()).is_true()
	assert_array(wren.weapon_pivot.find_children("*", "MeshInstance3D", true, false)).is_not_empty()
	assert_int(port.environment.background_mode).is_equal(Environment.BG_SKY)
	assert_bool((port.get_node("CloudShadows") as Node3D).visible).is_true()
