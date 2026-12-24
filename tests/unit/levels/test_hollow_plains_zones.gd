extends GdUnitTestSuite

const DATA := "res://src/levels/hollow_plains/data/"
## Clear distance from the axis of a road to the centre of a building (m).
const ROAD_FREE := 4.0


func test_every_zone_object_has_a_kind_and_stays_on_the_land() -> void:
	var zones := HollowPlainsZones.load_all()
	var base := ObjectPlacer.load_kinds(DATA + "hollow_plains_objects.json")
	var kinds := HollowPlainsZones.kinds_with(base, zones)
	for file: String in zones:
		var items: Array = zones[file].get("objects", [])
		assert_array(ObjectPlacer.missing_kinds(items, kinds)).is_empty()
		for item: Dictionary in items:
			assert_float(absf(float(item["x"]))).is_less(768.0)
			assert_float(absf(float(item["z"]))).is_less(768.0)


func test_zone_models_exist() -> void:
	for zone: Dictionary in HollowPlainsZones.load_all().values():
		var kinds: Dictionary = zone.get("kinds", {})
		for kind: String in kinds:
			var model := String(kinds[kind].get("model", ""))
			if model != "":
				assert_bool(ResourceLoader.exists(model)).override_failure_message(model).is_true()


func test_merge_appends_lists_and_keeps_the_rest() -> void:
	var data := {"objects": [1], "schema": 1}
	HollowPlainsZones.merge(data, {"a.json": {"objects": [2], "carve": [3], "kinds": {}}})
	assert_array(data["objects"]).contains_exactly([1, 2])
	assert_array(data["carve"]).contains_exactly([3])
	assert_bool(data.has("kinds")).is_false()


func test_carve_digs_inside_the_polygon_only() -> void:
	var heights := Image.create_empty(32, 32, false, Image.FORMAT_RF)
	heights.fill(Color(10.0, 0.0, 0.0))
	var square := [[-4, -4], [4, -4], [4, 4], [-4, 4]]
	HollowPlainsZones.carve(heights, [{"poly": square, "depth": 3.0}])
	assert_float(heights.get_pixel(16, 16).r).is_equal_approx(7.0, 0.001)
	assert_float(heights.get_pixel(26, 16).r).is_equal_approx(10.0, 0.001)


func test_zone_buildings_leave_the_roads_free() -> void:
	var zones := HollowPlainsZones.load_all()
	var base := ObjectPlacer.load_kinds(DATA + "hollow_plains_objects.json")
	var kinds := HollowPlainsZones.kinds_with(base, zones)
	var layout := StillmereLayout.load_file(DATA + "hollow_plains_layout.json")
	var roads: Array = layout.paths().values().filter(
		func(path: Dictionary) -> bool: return path["kind"] == "road"
	)
	for zone: Dictionary in zones.values():
		for item: Dictionary in zone.get("objects", []):
			if not kinds[item["k"]].get("building", false):
				continue
			var at := Vector2(float(item["x"]), float(item["z"]))
			for road: Dictionary in roads:
				(
					assert_float(_distance(at, road["pts"]))
					. override_failure_message("%s at %s stands on a road" % [item["k"], at])
					. is_greater_equal(ROAD_FREE)
				)


func _distance(at: Vector2, points: Array) -> float:
	var near := INF
	for i in points.size() - 1:
		var a := Vector2(float(points[i][0]), float(points[i][1]))
		var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
		near = minf(near, at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b)))
	return near
