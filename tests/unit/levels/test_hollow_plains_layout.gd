extends GdUnitTestSuite

const DATA := "res://src/levels/hollow_plains/data/"
const LAYOUT := DATA + "hollow_plains_layout.json"
const LIGHT := DATA + "hollow_plains_light_presets.json"
const OBJECTS := DATA + "hollow_plains_objects.json"
const DRESSING := DATA + "hollow_plains_dressing.json"
## Longest walk without a point of interest: 30 s at 4.5 m/s, rounded down (level design 2.1).
const MAX_POI_DISTANCE := 120.0
## The approved land is 1.5 km wide.
const LAND_SIZE := 1536.0
## Clear distance from the axis of a road to the centre of a building (m).
const ROAD_FREE := 4.0
## A square is enclosed when this many degrees out of 360 end on a facade this near (m).
const SQUARE_REACH := 28.0
const ENCLOSED_DEGREES := 200


func test_layout_is_consistent() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()
	assert_float(layout.terrain_size()).is_equal(LAND_SIZE)
	assert_bool(layout.has_water()).is_false()


func test_a_point_of_interest_is_never_far_from_the_critical_path() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	assert_float(float(layout.data["max_distance_to_poi_m"])).is_less_equal(MAX_POI_DISTANCE)


func test_every_object_kind_is_in_the_catalogue() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	assert_array(ObjectPlacer.missing_kinds(layout.data["objects"], kinds)).is_empty()


func test_every_blockout_shape_builds_near_its_catalogue_size() -> void:
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	for kind: String in kinds:
		var info: Dictionary = kinds[kind]
		if info["shape"] == "":
			assert_str(info.get("model", info.get("kit", ""))).is_not_empty()
			continue
		var size: Array = info["size"]
		var wanted := Vector3(float(size[0]), float(size[1]), float(size[2]))
		var mesh := HollowPlainsShapes.build(info["shape"], wanted)
		assert_object(mesh).override_failure_message("no shape for %s" % kind).is_not_null()
		var top := mesh.get_aabb().end.y
		(
			assert_float(top)
			. override_failure_message("%s is %.1f m tall, not %.1f" % [kind, top, wanted.y])
			. is_between(0.0, wanted.y * 1.35 + 0.5)
		)


func test_objects_stay_inside_the_land() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var half := layout.terrain_size() * 0.5
	for item: Dictionary in layout.data["objects"]:
		assert_bool(absf(float(item["x"])) < half and absf(float(item["z"])) < half).is_true()


func test_buildings_leave_the_roads_free() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	for item: Dictionary in layout.data["objects"]:
		# The bridge house stands over the road: its arch is the entrance of the square.
		if (
			not kinds[item["k"]].get("building", false)
			or item["k"] in ["house_bridge", "gatehouse"]
		):
			continue
		var at := Vector2(float(item["x"]), float(item["z"]))
		for key: String in layout.paths():
			if layout.paths()[key]["kind"] != "road":
				continue
			var points: Array = layout.paths()[key]["pts"]
			for i in points.size() - 1:
				var a := Vector2(float(points[i][0]), float(points[i][1]))
				var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
				var away := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b))
				(
					assert_float(away)
					. override_failure_message("%s is %.1f m from %s" % [item["k"], away, key])
					. is_greater(ROAD_FREE)
				)


## The squares are closed by facades: standing in the middle, most directions meet a building.
func test_the_squares_are_enclosed() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	for center: Vector2 in [Vector2(-300, 80), Vector2(-60, 300)]:
		var closed := {}
		for item: Dictionary in layout.data["objects"]:
			var info: Dictionary = kinds[item["k"]]
			var way := Vector2(float(item["x"]), float(item["z"])) - center
			if not info.get("building", false) or way.length() > SQUARE_REACH:
				continue
			var half := rad_to_deg(atan(float(info["size"][0]) * 0.5 / maxf(way.length(), 5.0)))
			for degree in range(-int(half), int(half) + 1):
				closed[posmod(roundi(rad_to_deg(way.angle())) + degree, 360)] = true
		assert_int(closed.size()).is_greater(ENCLOSED_DEGREES)


func test_every_scene_has_a_preset() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var lighting := StillmereLighting.load_file(LIGHT)
	for entry: Dictionary in layout.pois():
		for scene_id: String in entry["dialogue"]:
			assert_str(lighting.preset_for_scene(scene_id)).is_not_empty()


func test_placer_counts_every_object() -> void:
	var placer: ObjectPlacer = auto_free(ObjectPlacer.new())
	var kinds := {
		"pot":
		{
			"shape": "pot",
			"size": [0.4, 0.4, 0.4],
			"collide": "none",
			"visible_to": 90,
			"shadow": false
		},
		"house":
		{"shape": "pen", "size": [7, 4.5, 5], "collide": "mesh", "visible_to": 900, "shadow": true}
	}
	var objects := [
		{"k": "pot", "x": 1, "z": 1, "yaw": 0, "zone": "t"},
		{"k": "pot", "x": 500, "z": 1, "yaw": 0, "zone": "t"},
		{"k": "house", "x": 10, "z": 1, "yaw": 90, "zone": "t"}
	]
	placer.build(objects, kinds, func(_x: float, _z: float) -> float: return 2.0)
	assert_int(placer.placed("pot")).is_equal(2)
	assert_int(placer.placed("house")).is_equal(1)
	assert_int(placer.find_children("*", "StaticBody3D", true, false).size()).is_equal(1)


func test_dressing_with_a_short_range_is_split_in_cells() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var rule := {"id": "t", "shape": "tuft", "count": 80, "colors": ["#ffffff"], "visible_to": 90}
	var dressing: LandDressing = auto_free(LandDressing.new())
	dressing.build(
		{"seed": 5, "rules": [rule]},
		layout,
		LAND_SIZE,
		func(_x: float, _z: float) -> float: return 3.0
	)
	assert_int(dressing.placed("t")).is_equal(80)
	assert_int(dressing.get_child_count()).is_greater(1)


func test_grass_ring_keeps_its_cell_count_while_it_follows() -> void:
	var ring: GrassRing = auto_free(GrassRing.new())
	ring.setup(
		LandDressing.load_rules(DRESSING)["grass_ring"],
		func(_x: float, _z: float) -> float: return 0.0,
		func(_x: float, _z: float) -> bool: return true
	)
	ring.follow(Vector3.ZERO)
	var before := ring.cell_count()
	ring.follow(Vector3(35.0, 0.0, -80.0))
	assert_int(ring.cell_count()).is_equal(before)
	assert_int(ring.get_child_count()).is_equal(before)
