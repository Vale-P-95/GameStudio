extends GdUnitTestSuite

const LAYOUT_PATH := "res://src/levels/stillmere/data/stillmere_layout.json"


func test_layout_loads_and_is_consistent() -> void:
	var layout := StillmereLayout.load_file(LAYOUT_PATH)
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()


func test_missing_file_returns_null() -> void:
	assert_object(StillmereLayout.load_file("res://does/not/exist.json")).is_null()


func test_slice_has_all_creature_arenas_and_three_inkwells() -> void:
	var layout := StillmereLayout.load_file(LAYOUT_PATH)
	assert_array(layout.slice_pois("creature")).has_size(3)
	assert_array(layout.slice_pois("inkwell")).has_size(3)
	assert_array(layout.inkwells()).has_size(3)


func test_critical_path_has_eight_legs() -> void:
	var layout := StillmereLayout.load_file(LAYOUT_PATH)
	assert_array(layout.critical_legs()).has_size(8)
	assert_float(layout.critical_length()).is_greater(3000.0)


func test_poi_lookup_returns_position_with_height() -> void:
	var layout := StillmereLayout.load_file(LAYOUT_PATH)
	var landing := layout.poi_position("S04a")
	assert_float(landing.x).is_equal(-195.0)
	assert_float(landing.z).is_equal(72.0)
	assert_bool(layout.poi("nope").is_empty()).is_true()


func test_inkwells_are_matched_to_creatures() -> void:
	var layout := StillmereLayout.load_file(LAYOUT_PATH)
	var creatures: Array = []
	for ink: Dictionary in layout.inkwells():
		creatures.append(ink["creature"])
	assert_array(creatures).contains_exactly_in_any_order(["hodag", "kappa", "tarantasio"])
