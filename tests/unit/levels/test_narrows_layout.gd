extends GdUnitTestSuite
## The Narrows: layout, catalogue, light and dressing files agree with each other.

const DATA := "res://src/levels/narrows/data/"
const KIT := "res://assets/art/3d/environments/narrows/"
## Heights of the quay, of the first terrace and of the tide-keeper's shelf (m).
const QUAY := 12.6
const FIRST_TERRACE := 15.85
const SHELF := 38.4
## The sandbar stays at most this far above the sea (m).
const BAR_FREEBOARD := 1.0
## Terrace of the winch (late_narrows_argano.py): paving above its origin, half its depth, and how
## far the foot and the hook of the winch stand from its middle (m).
const YARD_PAVING := 1.35
const YARD_HALF_DEPTH := 3.9
const WINCH_FOOT := 1.72
const WINCH_REACH := 2.25


func _layout() -> StillmereLayout:
	return StillmereLayout.load_file(DATA + "narrows_layout.json")


func _poi_heights() -> Dictionary[String, float]:
	var heights: Dictionary[String, float] = {}
	for poi: Dictionary in _layout().pois():
		heights[String(poi["id"])] = float(poi["y"])
	return heights


func test_layout_is_consistent() -> void:
	var layout := _layout()
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()


func test_every_object_is_in_a_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(NarrowsWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(NarrowsWorld.FARSHORE_PATH), true)
	assert_array(ObjectPlacer.missing_kinds(_layout().data["objects"], kinds)).is_empty()


func test_every_kit_piece_exists() -> void:
	var kinds := ObjectPlacer.load_kinds(NarrowsWorld.OBJECTS_PATH)
	for kind: String in kinds:
		var piece := String(kinds[kind].get("kit", ""))
		if piece.begins_with("coast_"):
			var path := KIT + "%s/%s.glb" % [piece, piece]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_every_sculpted_wall_exists() -> void:
	for place: String in NarrowsWorld.ROCK_TILES:
		for i: int in NarrowsWorld.ROCK_TILES[place]:
			var path := NarrowsWorld.ROCK_DIR + "walls_%s_%d.glb" % [place, i]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_rest_cycles_through_every_preset() -> void:
	var lighting := StillmereLighting.load_file(DATA + "narrows_light_presets.json")
	var current := "narrows_noon"
	for i in lighting.presets.size():
		current = lighting.next_preset(current)
	assert_str(current).is_equal("narrows_noon")


func test_the_harbour_climbs_from_the_quay_to_the_shelf() -> void:
	var heights := _poi_heights()
	assert_float(heights["N02"]).is_equal_approx(QUAY, 0.4)
	assert_float(heights["N03"]).is_equal_approx(FIRST_TERRACE, 0.4)
	assert_float(heights["N09"]).is_equal_approx(SHELF, 0.6)


func test_the_sandbar_is_dry_at_low_tide() -> void:
	var sea := _layout().water_level()
	assert_float(_poi_heights()["N06"]).is_between(sea, sea + BAR_FREEBOARD)


func test_the_two_shores_keep_their_colours() -> void:
	# Pink houses on the lee shore (east), sea-green ones on the windward shore (west).
	for item: Dictionary in _layout().data["objects"]:
		var kind := String(item["k"])
		if kind.begins_with("coast_house_pink"):
			assert_float(float(item["x"])).is_greater(0.0)
		elif kind.begins_with("coast_house_teal"):
			assert_float(float(item["x"])).is_less(0.0)


func test_the_critical_path_reaches_the_floe_road() -> void:
	assert_int(_layout().critical_legs().size()).is_equal(3)


func test_the_stilt_houses_stand_in_the_water_and_the_pans_on_dry_ground() -> void:
	var layout := _layout()
	var sea := layout.water_level()
	var kinds := ObjectPlacer.load_kinds(NarrowsWorld.FARSHORE_PATH)
	var seen: Dictionary[String, int] = {}
	for item: Dictionary in layout.data["objects"]:
		var kind := String(item["k"])
		if not kinds.has(kind):
			continue
		seen[kind] = seen.get(kind, 0) + 1
		if kind.begins_with("coast_stilt"):
			assert_float(float(item["y"])).is_equal_approx(sea, 0.01)
		elif kind == "coast_far_landing":
			assert_float(float(item["y"])).is_equal_approx(sea, 0.01)
		elif kind.begins_with("coast_salt_pans"):
			assert_float(float(item["y"])).is_between(sea + 0.2, sea + 0.6)
	for kind: String in kinds:
		assert_int(seen.get(kind, 0)).override_failure_message(kind).is_greater(0)
		assert_bool(ResourceLoader.exists(KIT + "%s/%s.glb" % [kind, kind])).is_true()


func test_the_winch_stands_on_its_terrace_and_hangs_its_hook_over_the_beach() -> void:
	var placed: Dictionary[String, Dictionary] = {}
	for item: Dictionary in _layout().data["objects"]:
		placed[String(item["k"])] = item
	var yard := placed["coast_winch_terrace"]
	var winch := placed["coast_yard_winch"]
	assert_float(float(winch["y"])).is_equal_approx(float(yard["y"]) + YARD_PAVING, 0.03)
	var edge := float(yard["x"]) - YARD_HALF_DEPTH
	assert_float(float(winch["x"]) - WINCH_FOOT).is_greater_equal(edge)
	assert_float(float(winch["x"]) - WINCH_REACH).is_less(edge - 0.3)
