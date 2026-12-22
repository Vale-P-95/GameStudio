extends GdUnitTestSuite

const DATA := "res://src/levels/hollow_plains/data/"
const LAYOUT := DATA + "hollow_plains_layout.json"
const DRESSING := DATA + "hollow_plains_dressing.json"
const LAND_SIZE := 1536.0


func _zones() -> LandZones:
	return LandZones.load_from(
		DATA + "hollow_plains_tint.png", DATA + "hollow_plains_zones.png", LAND_SIZE
	)


func _flat(_x: float, _z: float) -> float:
	return 20.0


func test_each_zone_is_where_the_map_puts_it() -> void:
	var zones := _zones()
	assert_object(zones).is_not_null()
	# The ruined tower hill is heath, the bed of the stream is meadow, the open arena is neither.
	assert_float(zones.weight_at("heath", -430.0, -380.0)).is_greater(0.6)
	assert_float(zones.weight_at("meadow", 210.0, 150.0)).is_greater(0.6)
	assert_float(zones.weight_at("meadow", 520.0, -300.0)).is_less(0.1)
	assert_float(zones.weight_at("no such zone", 0.0, 0.0)).is_equal(0.0)


func test_ground_image_has_one_pixel_per_metre() -> void:
	var image := _zones().ground_image()
	assert_vector(image.get_size()).is_equal(Vector2i(int(LAND_SIZE), int(LAND_SIZE)))
	assert_float(image.get_pixel(700, 700).a).is_equal_approx(0.5, 0.01)


func test_near_source_stays_in_its_band() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	var rule := {"near": {"line": "stream", "from": 5.0, "to": 12.0}}
	var source := ScatterSource.new(rule, layout, LAND_SIZE * 0.5, rng)
	var points: Array = layout.data["stream"]["pts"]
	for n in 100:
		var at := source.next()
		var away := INF
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			away = minf(away, at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b)))
		assert_float(away).is_less_equal(12.01)


func test_a_zone_rule_grows_only_in_its_zone() -> void:
	var rule := {
		"id": "h",
		"shape": "shrub",
		"zone": "heath",
		"count": 60,
		"colors": ["#ffffff"],
		"cell": 4000
	}
	var dressing: LandDressing = auto_free(LandDressing.new())
	var zones := _zones()
	var layout := StillmereLayout.load_file(LAYOUT)
	dressing.build({"seed": 5, "rules": [rule]}, layout, LAND_SIZE, _flat, zones)
	assert_int(dressing.placed("h")).is_equal(60)
	for node: MultiMeshInstance3D in dressing.get_children():
		for i in node.multimesh.instance_count:
			var at := node.position + node.multimesh.get_instance_transform(i).origin
			assert_float(zones.weight_at("heath", at.x, at.z)).is_greater(0.0)


func test_trees_leave_the_arenas_open() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var trees := 0
	for item: Dictionary in layout.data["objects"]:
		if not String(item["k"]).begins_with("tree_"):
			continue
		trees += 1
		var at := Vector2(float(item["x"]), float(item["z"]))
		for id: String in layout.data["arenas"]:
			var arena := layout.arena(id)
			var center := Vector2(float(arena["center"][0]), float(arena["center"][1]))
			assert_float(at.distance_to(center)).is_greater(float(arena["r"]))
	assert_int(trees).is_greater(200)


func test_horizon_starts_under_the_border_and_carries_mesas() -> void:
	var ring: HorizonRing = auto_free(HorizonRing.new())
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["horizon"]
	ring.setup(spec, LAND_SIZE * 0.5, _flat)
	var box := ring.mesh.get_aabb()
	var mesas := ring.get_node("Mesas").get_children()
	assert_int(mesas.size()).is_equal(spec["mesas"].size())
	for mesa: MeshInstance3D in mesas:
		assert_float(mesa.position.y + mesa.get_aabb().end.y).is_greater(80.0)
	assert_float(box.size.x).is_greater(LAND_SIZE * 2.0)
	var first: Vector3 = ring.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX][0]
	assert_float(first.y).is_less(20.0)
