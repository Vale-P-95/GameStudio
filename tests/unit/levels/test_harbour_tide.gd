extends GdUnitTestSuite
## The heights of the tide come from one file, in order, and the ford of the town follows them.

const TOWN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"


func test_levels_add_up_moon_and_sun() -> void:
	var levels := HarbourTide.levels_of({"today": -0.3, "middle": -0.5, "moon": 1.0, "sun": 0.25})
	assert_float(levels["alta viva"]).is_equal_approx(0.75, 0.001)
	assert_float(levels["bassa media"]).is_equal_approx(-1.5, 0.001)
	assert_float(levels["oggi"]).is_equal_approx(-0.3, 0.001)


func test_the_ford_follows_the_low_water() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TOWN))
	var low := INF
	for corner: Array in plan["guado"]:
		low = minf(low, corner[1])
	# Written again with cittadina.py after every change of the tide.
	assert_float(low - HarbourTide.levels["bassa media"]).is_between(-0.05, 0.3)
