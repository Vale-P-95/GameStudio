extends GdUnitTestSuite
## The rain on the new harbour: what is under a roof stays dry, the eaves drip outside the walls,
## and the stone wets and dries in its own time.

## Middle of the fish loggia and of the quay before it (x, z), and height of their floor (m).
const LOGGIA := Vector3(16.0, 3.5, -13.5)
const QUAY := Vector3(16.0, 3.5, -6.0)

var _rain: HarbourRain


func before_test() -> void:
	_rain = auto_free(HarbourRain.new())
	add_child(_rain)


func test_the_loggia_is_covered_and_the_quay_is_not() -> void:
	assert_float(_rain.highest_over(LOGGIA)).is_greater(LOGGIA.y + 2.0)
	assert_float(_rain.highest_over(QUAY)).is_equal_approx(QUAY.y, 0.3)


func test_no_drop_can_fall_anywhere_under_the_ceiling_of_the_loggia() -> void:
	for x in range(11, 23):
		for z in range(-18, -10):
			var at := Vector3(x + 0.5, LOGGIA.y + 1.0, z - 0.5)
			assert_float(_rain.highest_over(at)).is_greater(LOGGIA.y + 2.0)


func test_nothing_stands_over_what_is_off_the_map() -> void:
	assert_float(_rain.highest_over(Vector3(500.0, 0.0, 0.0))).is_less(-40.0)


func test_drops_fall_from_the_eaves_onto_something_below() -> void:
	var many := _rain.eaves.multimesh
	assert_int(many.instance_count).is_greater(500)
	var bytes := FileAccess.get_file_as_bytes(_rain.roofs_path)
	var points := bytes.slice(HarbourRain.CELLS * HarbourRain.CELLS * 2).to_float32_array()
	assert_int(points.size() % 4).is_equal(0)
	for n in range(0, points.size(), 4):
		assert_float(points[n + 1] - points[n + 3]).is_greater(1.0)


func test_a_dry_harbour_draws_nothing() -> void:
	assert_bool(_rain.coat.visible).is_false()
	assert_bool(_rain.eaves.visible).is_false()
	_rain.set_soak(1.0)
	assert_bool(_rain.coat.visible).is_true()


func test_stone_wets_faster_than_it_dries() -> void:
	assert_float(HarbourRain.soaked(0.0, 1.0, 45.0, 45.0, 240.0)).is_equal_approx(1.0, 0.001)
	assert_float(HarbourRain.soaked(0.0, 0.5, 45.0, 45.0, 240.0)).is_equal_approx(0.5, 0.001)
	assert_float(HarbourRain.soaked(1.0, 0.0, 120.0, 45.0, 240.0)).is_equal_approx(0.5, 0.001)
	assert_float(HarbourRain.soaked(0.1, 0.0, 900.0, 45.0, 240.0)).is_equal(0.0)


func test_rain_that_does_not_fall_draws_no_curtains_and_no_splashes() -> void:
	assert_bool(_rain.curtains.visible).is_false()
	assert_bool(_rain.splashes.visible).is_false()
	assert_int(_rain.splashes.multimesh.instance_count).is_equal(HarbourRain.SPLASHES)


func test_a_roof_that_turns_keeps_dry_what_is_under_it_and_gives_back_the_rest() -> void:
	var at := Vector3(7.75, 4.9, -3.4)
	var half := Vector2(1.4, 2.15)
	var before := _rain.heights.get_data()
	var end := at + Vector3(0.0, 0.0, 1.8)
	var open := _rain.highest_over(end)
	_rain.move_roof(self, Transform3D(Basis.IDENTITY, at), half, Vector2(4.95, 6.3))
	assert_float(_rain.highest_over(end)).is_greater(at.y + 4.9)
	_rain.move_roof(self, Transform3D(Basis(Vector3.UP, PI / 2), at), half, Vector2(4.95, 6.3))
	assert_float(_rain.highest_over(end)).is_equal(open)
	assert_float(_rain.highest_over(at + Vector3(1.8, 0.0, 0.0))).is_greater(at.y + 4.9)
	_rain.move_roof(self, Transform3D(Basis.IDENTITY, at), Vector2.ZERO, Vector2.ZERO)
	assert_bool(_rain.heights.get_data() == before).is_true()
