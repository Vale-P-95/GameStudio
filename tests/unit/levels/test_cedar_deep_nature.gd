extends GdUnitTestSuite
## The forest of Cedar Deep: trunks with their own room, things that lie on the ground, meshes of
## the forest floor and the painted ground that every land can use.

const DRESSING := "res://src/levels/cedar_deep/data/cedar_deep_dressing.json"
const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"


func _slope(x: float, _z: float) -> float:
	return x * 0.2


func _scatter(rules: Array, clearings: Dictionary = {}) -> LandDressing:
	var layout := StillmereLayout.new()
	layout.data = {"terrain": {"size_m": 200.0}, "paths": {}, "pois": []}
	if not clearings.is_empty():
		layout.data["pois"] = [{"id": "P", "x": 0.0, "z": 0.0, "r": 100.0}]
	var dressing: LandDressing = auto_free(LandDressing.new())
	dressing.build({"seed": 3, "rules": rules, "clearings": clearings}, layout, 200.0, _slope)
	return dressing


func _cells(dressing: LandDressing, id: String) -> Array:
	return dressing.get_children().filter(
		func(node: Node) -> bool: return node.get_meta("rule_id", "") == id
	)


func _spots(dressing: LandDressing, id: String) -> Array[Transform3D]:
	var spots: Array[Transform3D] = []
	for cell: MultiMeshInstance3D in _cells(dressing, id):
		for at: Transform3D in cell.get_meta("spots"):
			spots.append(cell.transform * at)
	return spots


func _rule(changes: Dictionary) -> Dictionary:
	var rule := {
		"id": "wood",
		"count": 80,
		"colors": ["#FFFFFF"],
		"bush": {"model": "tree_cedar_stump_a", "atlas": "cedar", "lod_ends": [20, 60, 200]},
	}
	rule.merge(changes, true)
	return rule


func test_trunks_keep_their_room() -> void:
	var spots := _spots(_scatter([_rule({"room": 4.0})]), "wood")
	assert_int(spots.size()).is_greater(40)
	for i in spots.size():
		for j in i:
			var gap := spots[i].origin - spots[j].origin
			assert_float(Vector2(gap.x, gap.z).length()).is_greater_equal(7.99)


func test_a_clearing_can_be_smaller_than_its_point_of_interest() -> void:
	var usual := _spots(_scatter([_rule({})], {"other": 1.0}), "wood")
	var tight := _spots(_scatter([_rule({})], {"P": 20.0}), "wood")
	var nearest := func(spots: Array[Transform3D]) -> float:
		var best := INF
		for spot in spots:
			best = minf(best, Vector2(spot.origin.x, spot.origin.z).length())
		return best
	assert_float(nearest.call(usual)).is_greater(56.0)
	assert_float(nearest.call(tight)).is_between(18.0, 50.0)


func test_a_log_lies_along_the_slope_and_stops_the_player() -> void:
	var bush := {
		"model": "tree_cedar_log_a",
		"atlas": "cedar",
		"lod_ends": [20, 60, 200],
		"lying": 13.0,
		"trunk": 0.85
	}
	var dressing := _scatter([_rule({"bush": bush, "count": 12})])
	for spot in _spots(dressing, "wood"):
		for side: float in [-6.5, 6.5]:
			var end := spot * Vector3(side, 0.0, 0.0)
			assert_float(end.y).is_equal_approx(_slope(end.x, end.z), 0.05)
	var body := dressing.find_children("*_trunks", "StaticBody3D", true, false)[0] as Node
	assert_object((body.get_child(0) as CollisionShape3D).shape).is_instanceof(BoxShape3D)


func test_roots_start_on_the_ground_around_the_tree() -> void:
	var bush := {
		"model": "tree_cedar_stump_great",
		"atlas": "cedar",
		"lod_ends": [20, 60, 200],
		"roots":
		{
			"model": ["tree_cedar_root_a"],
			"atlas": "cedar",
			"each": 3,
			"from": 2.0,
			"length": 9.0,
			"scale": [1.0, 1.0],
			"lod_ends": [20, 60],
			"visible_to": 90
		},
	}
	var dressing := _scatter([_rule({"bush": bush, "count": 1})])
	var tree := _spots(dressing, "wood")[0].origin
	var roots := dressing.find_children("*_roots_*", "MultiMeshInstance3D", true, false)
	assert_int(roots.size()).is_equal(1)
	var row := roots[0] as MultiMeshInstance3D
	assert_int(row.multimesh.instance_count).is_equal(3)
	for at: Transform3D in row.get_meta("spots"):
		var foot := (row.transform * at).origin
		assert_float(Vector2(foot.x - tree.x, foot.z - tree.z).length()).is_equal_approx(2.0, 0.2)
		assert_float(foot.y).is_equal_approx(_slope(foot.x, foot.z), 0.05)


func test_a_trunk_sits_on_the_lowest_side_of_its_foot() -> void:
	for at in _spots(_scatter([_rule({"seat": 3.0, "sink": 0.5, "count": 12})]), "wood"):
		assert_float(at.origin.y).is_equal_approx(_slope(at.origin.x - 3.0, 0.0) - 0.5, 0.05)


func test_a_model_lies_on_its_middle() -> void:
	var bush := {
		"model": "tree_cedar_root_a",
		"atlas": "cedar",
		"lod_ends": [12, 34, 95],
		"lying": 8.0,
		"middle": 4.0,
		"sink": 0.2
	}
	for at in _spots(_scatter([_rule({"bush": bush, "count": 12})]), "wood"):
		for along: float in [1.0, 4.0, 7.0]:
			var point := at * Vector3(along, 0.0, 0.0)
			assert_float(point.y).is_equal_approx(_slope(point.x, 0.0) - 0.2, 0.05)


func test_moss_follows_the_slope() -> void:
	var rule := {
		"id": "mat",
		"count": 20,
		"colors": ["#FFFFFF"],
		"shape": "moss",
		"hug": true,
		"grass": {"colours": {}},
	}
	var dressing := _scatter([rule])
	assert_that(dressing._along_the_ground(10.0, 10.0).x).is_equal_approx(
		Vector3(1.0, 0.2, 0.0), Vector3.ONE * 0.01
	)
	assert_int(dressing.placed("mat")).is_greater(0)


func test_every_model_of_the_forest_is_complete() -> void:
	for rule: Dictionary in LandDressing.load_rules(DRESSING)["rules"]:
		if not rule.has("bush"):
			continue
		var bush: Dictionary = rule["bush"]
		var models: Array = bush["model"] if bush["model"] is Array else [bush["model"]]
		if bush.has("roots"):
			models = models + bush["roots"]["model"]
		for model: String in models:
			var mesh := TreeLibrary.mesh(model, String(bush["atlas"]), [20.0, 60.0])
			assert_object(mesh).override_failure_message(model).is_not_null()
			assert_int(TreeLibrary.triangles(model, 1)).is_less(TreeLibrary.triangles(model, 0))
			for i in mesh.get_surface_count():
				assert_object(mesh.surface_get_material(i)).is_instanceof(ShaderMaterial)


func test_the_forest_floor_has_its_meshes() -> void:
	var kinds: Array = GrassMeshes.FERNS.keys() + GrassMeshes.MOSS.keys()
	for kind: String in kinds + GrassMeshes.MUSHROOMS.keys():
		var mesh := GrassMeshes.patch(kind)
		assert_int(mesh.get_surface_count()).is_equal(1)
		assert_int(mesh.get_faces().size() / 3).is_between(20, 2400)
	for kind: String in ["needles", "cones"]:
		assert_float(LitterMeshes.patch(kind).get_aabb().size.y).is_less(0.15)


func test_the_wind_keeps_the_paint_of_the_modelled_trees() -> void:
	var dressing := _scatter([_rule({"id": "cedars"})])
	WindVegetation.apply(dressing)
	for cell: MultiMeshInstance3D in _cells(dressing, "cedars"):
		assert_object(cell.material_override).is_null()


func test_a_land_paints_only_the_paths_it_names() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var ground := LandGround.new()
	ground.painted_paths = {"road": [1.0, 1.0]}
	assert_bool(ground.paints("road")).is_false()
	var terrain: Terrain3D = auto_free(Terrain3D.new())
	ground.setup(terrain, layout, {"rules": []}, _slope)
	assert_bool(ground.is_painted()).is_false()
	assert_bool(ground.paints("road")).is_false()


func test_the_grass_leaves_the_bare_spots_free() -> void:
	var ground := LandGround.new()
	assert_float(ground.bareness(10.0, 20.0)).is_equal(0.0)
	ground.bare_spots.append(Vector3(10.0, 20.0, 1.0))
	assert_float(ground.bareness(10.0, 20.5)).is_equal(1.0)
	assert_float(ground.bareness(10.85, 20.0)).is_between(0.1, 0.9)
	assert_float(ground.bareness(11.1, 20.0)).is_equal(0.0)
