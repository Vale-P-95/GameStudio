extends GdUnitTestSuite
## Scrivenhold, the capital: layout, catalogue, light and dressing files agree with each other.

const DATA := "res://src/levels/scrivenhold/data/"
## Height of the Chancellery square over the gate (m).
const SQUARE := 12.8
const MIN_STREAKS := 30


func _layout() -> StillmereLayout:
	return StillmereLayout.load_file(DATA + "scrivenhold_layout.json")


func test_layout_is_consistent() -> void:
	var layout := _layout()
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()


func test_every_object_is_in_a_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(ScrivenholdWorld.OBJECTS_PATH), true)
	assert_array(ObjectPlacer.missing_kinds(_layout().data["objects"], kinds)).is_empty()


func test_every_kit_piece_exists() -> void:
	var kinds := ObjectPlacer.load_kinds(ScrivenholdWorld.OBJECTS_PATH)
	for kind: String in kinds:
		var piece := String(kinds[kind].get("kit", ""))
		if piece.begins_with("hold_"):
			var path := "res://assets/art/3d/environments/scrivenhold/%s/%s.glb" % [piece, piece]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_wet_pieces_are_in_the_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(ScrivenholdWorld.OBJECTS_PATH)
	assert_array(kinds.keys()).contains(ScrivenholdWorld.WET_PIECES)


func test_rest_cycles_through_every_preset() -> void:
	var lighting := StillmereLighting.load_file(DATA + "scrivenhold_light_presets.json")
	var current := "hold_dusk"
	for i in lighting.presets.size():
		current = lighting.next_preset(current)
	assert_str(current).is_equal("hold_dusk")


func test_the_avenue_climbs_to_the_square() -> void:
	var heights: Dictionary[String, float] = {}
	for poi: Dictionary in _layout().pois():
		heights[String(poi["id"])] = float(poi["y"])
	assert_float(heights["K03"]).is_equal_approx(0.0, 0.6)
	assert_float(heights["K08"]).is_between(heights["K03"], heights["K09"])
	assert_float(heights["K09"]).is_equal_approx(SQUARE, 0.4)
	assert_float(heights["K10"]).is_equal_approx(SQUARE, 0.4)


func test_occluders_stay_inside_the_walls_of_the_houses() -> void:
	var data := _layout().data
	var kinds := ObjectPlacer.load_kinds(ScrivenholdWorld.OBJECTS_PATH)
	var houses := {}
	for item: Dictionary in data["objects"]:
		if str(item["k"]).begins_with("hold_") and kinds.has(item["k"]):
			var size: Array = kinds[item["k"]]["size"]
			var scale := float(item.get("s", 1.0))
			var spot := Vector2(item["x"], item["z"])
			var whole := Vector3(size[0], size[1], size[2]) * scale
			houses[spot] = whole.max(houses.get(spot, Vector3.ZERO))
	var occluders: Array = data["occluders"]
	assert_array(occluders).is_not_empty()
	for spec: Array in occluders:
		var house: Vector3 = houses[Vector2(spec[0][0], spec[0][2])]
		for axis in 3:
			assert_float(spec[1][axis]).is_between(1.0, house[axis])


func test_a_land_can_ask_for_lamps_seen_from_afar() -> void:
	var host: Node3D = auto_free(Node3D.new())
	var flat := func(_x: float, _z: float) -> float: return 0.0
	var data := {"lamps": [[0, 0, 3, "#FFB050", 5.5, 13.0]], "lamp_fade": 130}
	var lamp := VillageLights.build(host, data, flat).get_child(0) as OmniLight3D
	assert_float(lamp.distance_fade_begin).is_equal(130.0)


func test_every_lamp_of_the_avenue_has_its_reflection() -> void:
	var streaks: Array = _layout().data["streaks"]
	assert_int(streaks.size()).is_greater_equal(MIN_STREAKS)
	for spec: Array in streaks:
		# The lamp stands on the stretch of ground its reflection may cover.
		assert_float(spec[2]).is_between(spec[4], spec[5])


func test_reflections_belong_to_the_night() -> void:
	assert_float(WetStreet.streak_share(0.0)).is_equal_approx(1.0, 0.01)
	assert_float(WetStreet.streak_share(12.0)).is_less(0.05)
