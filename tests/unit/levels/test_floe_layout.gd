extends GdUnitTestSuite
## The coast of the Floe: layout, catalogue, light and dressing files agree with each other.

const DATA := "res://src/levels/floe/data/"


func _layout() -> StillmereLayout:
	return StillmereLayout.load_file(DATA + "floe_layout.json")


func test_layout_is_consistent() -> void:
	var layout := _layout()
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()
	assert_bool(layout.has_water()).is_true()


func test_every_object_is_in_a_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(FloeWorld.OBJECTS_PATH), true)
	assert_array(ObjectPlacer.missing_kinds(_layout().data["objects"], kinds)).is_empty()


func test_every_kit_piece_exists() -> void:
	var kinds := ObjectPlacer.load_kinds(FloeWorld.OBJECTS_PATH)
	for kind: String in kinds:
		var info: Dictionary = kinds[kind]
		if info.has("kit"):
			var piece := String(info["kit"])
			var path := "%s%s/%s.glb" % [FloeWorld.ASSET_DIR, piece, piece]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_every_path_is_painted() -> void:
	var paths := _layout().paths()
	for key: String in paths:
		assert_bool(FloeWorld.PAINTED_PATHS.has(String(paths[key]["kind"]))).is_true()


func test_rest_cycles_through_every_preset() -> void:
	var lighting := StillmereLighting.load_file(DATA + "floe_light_presets.json")
	var current := "floe_dusk"
	for i in lighting.presets.size():
		current = lighting.next_preset(current)
	assert_str(current).is_equal("floe_dusk")


func test_dressing_lines_exist() -> void:
	var rules := LandDressing.load_rules(DATA + "floe_dressing.json")
	var lines: Dictionary = _layout().data["lines"]
	for rule: Dictionary in rules["rules"]:
		assert_bool(rule.has("bush") or rule.has("grass") or rule.has("stone")).is_true()
		if rule.has("near"):
			# "paths" is ScatterSource's name for the layout's roads and trails.
			var line: String = rule["near"]["line"]
			assert_bool(line == "paths" or lines.has(line)).is_true()


func test_every_place_is_on_the_ice() -> void:
	var layout := _layout()
	for poi: Dictionary in layout.pois():
		assert_float(float(poi["y"])).is_greater(layout.water_level() + 0.8)


func test_every_track_has_a_known_print() -> void:
	for track: Dictionary in _layout().data["tracks"]:
		assert_bool(SnowTracks.KINDS.has(String(track["kind"]))).is_true()


func test_tracks_lie_on_the_ground() -> void:
	var tracks: SnowTracks = auto_free(SnowTracks.new())
	var flat := func(_x: float, _z: float) -> float: return 3.0
	tracks.setup([{"kind": "boots", "pts": [[0, 0], [0, 10]]}], flat)
	var prints := (tracks.get_child(0) as MultiMeshInstance3D).multimesh
	assert_int(prints.instance_count).is_equal(
		floori(10.0 / float(SnowTracks.KINDS["boots"]["step"]))
	)
	assert_float(tracks.get_child(0).position.y).is_equal_approx(3.0 + SnowTracks.LIFT, 0.001)


func test_the_aurora_shows_from_sunset_to_dawn() -> void:
	assert_float(Aurora.strength_at(12.0)).is_equal(0.0)
	assert_float(Aurora.strength_at(17.6)).is_between(0.5, 0.95)
	assert_float(Aurora.strength_at(23.0)).is_equal(1.0)
	assert_float(Aurora.strength_at(2.0)).is_equal(1.0)


func test_a_frozen_pond_fills_the_low_ground_and_not_the_ridge() -> void:
	var places := [Vector2(9.0, 0.0), Vector2(11.4, 0.0), Vector2(11.5, 1.0), Vector2(15.1, 2.0)]
	var level := FloeWorld.pond_level(places, 10.9)
	assert_float(level).is_equal_approx(11.4, 0.001)
	assert_float(FloeWorld.pond_ice(11.5 - level)).is_equal(1.0)
	assert_float(FloeWorld.pond_ice(15.1 - level)).is_equal(0.0)
	assert_float(FloeWorld.pond_ice(9.0 - level)).is_equal(0.0)
	assert_float(FloeWorld.pond_share(places, level)).is_equal_approx(0.5, 0.001)
