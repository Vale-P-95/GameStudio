extends GdUnitTestSuite

## The granary yard west of the empty village: its ladders, its rest point and its rotten board.

const DATA := "res://src/levels/hollow_plains/data/"
const LAYOUT := DATA + "hollow_plains_layout.json"
const ZONE := "granary_yard"


func _grown_layout() -> StillmereLayout:
	var layout := StillmereLayout.load_file(LAYOUT)
	HollowPlainsZones.merge(layout.data, HollowPlainsZones.load_all())
	return layout


func test_every_piece_of_the_yard_is_in_a_catalogue() -> void:
	var catalogue := ObjectPlacer.load_kinds(DATA + "hollow_plains_objects.json")
	var kinds := HollowPlainsZones.kinds_with(catalogue, HollowPlainsZones.load_all())
	var objects: Array = _grown_layout().data["objects"]
	assert_array(ObjectPlacer.missing_kinds(objects, kinds)).is_empty()


func test_the_yard_holds_its_pieces() -> void:
	var layout := _grown_layout()
	var found := {}
	for item: Dictionary in layout.data["objects"]:
		if item["zone"] == ZONE:
			found[item["k"]] = int(found.get(item["k"], 0)) + 1
	for kind: String in [
		"granary_round_a",
		"granary_round_b",
		"granary_walk",
		"windmill_thatch",
		"oven_shelter",
		"loft_ruin",
		"granary_hatch",
		"threshing_floor"
	]:
		assert_bool(found.has(kind)).override_failure_message("no %s in the yard" % kind).is_true()


func test_the_high_floors_have_a_ladder() -> void:
	for piece: String in ["granary_round_a", "granary_round_b", "windmill_thatch", "loft_ruin"]:
		assert_bool(KitExtras.data()[piece].has("ladders")).is_true()


func test_the_oven_is_a_rest_point() -> void:
	var layout := _grown_layout()
	var rests := layout.pois().filter(func(poi: Dictionary) -> bool: return poi["id"] == "HP02c")
	assert_int(rests.size()).is_equal(1)
	assert_str(rests[0]["kind"]).is_equal("rest")


func test_a_rotten_board_gives_way_and_comes_back() -> void:
	var host: Node3D = auto_free(Node3D.new())
	add_child(host)
	var boards := RottenBoard.build(host, [{"x": 0, "y": 3, "z": 0, "yaw": 0}], 2)
	var board := boards[0]
	board.give_way()
	assert_bool(board.broken).is_true()
	board.restore()
	assert_bool(board.broken).is_false()
