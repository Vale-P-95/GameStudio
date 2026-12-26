extends GdUnitTestSuite

const DATA := "res://src/levels/hollow_plains/data/"
const DRESSING := DATA + "hollow_plains_dressing.json"
const OBJECTS := DATA + "hollow_plains_objects.json"


func _flat(_x: float, _z: float) -> float:
	return 0.0


func _everywhere(_x: float, _z: float) -> float:
	return 1.0


func _nowhere(_x: float, _z: float) -> float:
	return 0.0


func _ring(allowed: Callable) -> GrassRing:
	var rules := LandDressing.load_rules(DRESSING)
	var ring: GrassRing = auto_free(GrassRing.new())
	ring.setup(rules["grass_rings"][1], rules["patches"], _flat, allowed)
	ring.follow(Vector3.ZERO)
	return ring


func test_a_ring_fills_its_cells_a_few_at_a_time() -> void:
	var ring := _ring(_everywhere)
	assert_int(ring.cell_count()).is_equal(0)
	ring.finish()
	assert_int(ring.cell_count()).is_greater(20)
	assert_int(ring.patch_count()).is_greater(1000)


func test_a_ring_keeps_its_cost_while_it_follows() -> void:
	var ring := _ring(_everywhere)
	ring.finish()
	var before := ring.cell_count()
	var holders := ring.get_child_count()
	ring.follow(Vector3(35.0, 0.0, -80.0))
	ring.finish()
	assert_int(ring.cell_count()).is_equal(before)
	assert_int(ring.get_child_count()).is_equal(holders)


func test_no_grass_grows_where_it_is_not_allowed() -> void:
	var ring := _ring(_nowhere)
	ring.finish()
	assert_int(ring.patch_count()).is_equal(0)


func test_every_kind_of_grass_and_flower_has_a_mesh() -> void:
	for kind: String in GrassMeshes.KINDS.keys() + GrassMeshes.FLOWERS.keys():
		var mesh := GrassMeshes.patch(kind)
		assert_int(mesh.get_surface_count()).is_equal(1)
		assert_float(mesh.get_aabb().size.y).is_greater(0.15)


func test_the_rings_overlap_so_the_meadow_has_no_gap() -> void:
	var rings: Array = LandDressing.load_rules(DRESSING)["grass_rings"].filter(
		func(spec: Dictionary) -> bool: return not spec.get("litter", false)
	)
	for i in rings.size() - 1:
		assert_float(rings[i + 1]["fade_in"][0]).is_less(rings[i]["fade_out"][0])
	for spec: Dictionary in rings:
		# The blades are gone before the square of cells ends.
		assert_float(spec["fade_out"][1]).is_less_equal(spec["cell"] * (spec["reach"] + 0.7))


func test_the_trees_of_the_catalogue_have_every_level_of_detail() -> void:
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	for kind: String in ["tree_green", "tree_gold"]:
		var spec: Dictionary = kinds[kind]["tree"]
		for model: String in spec["model"]:
			assert_int(TreeLibrary.triangles(model, 1)).is_less(TreeLibrary.triangles(model, 0) / 2)
			assert_int(TreeLibrary.triangles(model, 2)).is_less(TreeLibrary.triangles(model, 1))
			assert_int(TreeLibrary.mesh(model, spec["atlas"]).get_surface_count()).is_equal(2)


func test_a_tree_is_one_node_at_the_scale_of_its_kind() -> void:
	var spec := {"model": ["tree_oak_a"], "atlas": "oak", "scale": 2.0, "visible_to": 900.0}
	var tree: MeshInstance3D = auto_free(TreeLibrary.build(spec, Transform3D.IDENTITY))
	assert_float(tree.scale.x).is_equal_approx(2.0, 0.001)
	assert_float(tree.visibility_range_end).is_equal(900.0)
	# The few leaves left from afar are larger: they stick out by some centimetres.
	assert_float(tree.mesh.get_aabb().size.y).is_between(6.0, 10.3)


func test_the_road_map_measures_the_distance_from_the_road() -> void:
	var road := [[[-20.0, 0.0], [20.0, 0.0]], 2.2]
	var image := RoadMap.build([road], 64.0)
	assert_float(image.get_pixel(32, 32).r * RoadMap.REACH).is_equal_approx(0.5, 0.05)
	assert_float(image.get_pixel(32, 36).r * RoadMap.REACH).is_equal_approx(4.5, 0.05)
	assert_float(image.get_pixel(32, 32).g * RoadMap.REACH).is_equal_approx(2.2, 0.05)
	assert_float(image.get_pixel(32, 60).r).is_equal(1.0)


func test_a_land_without_patches_keeps_its_colours() -> void:
	assert_float(GroundPatches.values({})["patch_strength"]).is_equal(0.0)


## A bank 12 m tall that climbs eastwards between x = 0 and x = 8.
func _bank(x: float, _z: float) -> float:
	return clampf(x, 0.0, 8.0) * 1.5


func _cliffs(objects: Array) -> CliffDressing:
	var layout := StillmereLayout.new()
	layout.data = {"paths": {}, "objects": objects}
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["cliffs"]
	var cliffs: CliffDressing = auto_free(CliffDressing.new())
	cliffs.build(spec, {}, layout, 80.0, _bank)
	return cliffs


func _placed(cliffs: CliffDressing, models: Array) -> int:
	return models.reduce(func(sum: int, model: String) -> int: return sum + cliffs.placed(model), 0)


func test_rock_grows_on_the_bank_and_debris_at_its_foot() -> void:
	var cliffs := _cliffs([])
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["cliffs"]
	assert_array(spec["faces"]).contains(
		["hp_strata_a", "hp_strata_b", "hp_strata_c", "hp_strata_d"]
	)
	assert_array(spec["scree"]).contains_exactly_in_any_order(["hp_scree_a", "hp_scree_b"])
	assert_int(_placed(cliffs, spec["faces"])).is_greater(3)
	assert_int(_placed(cliffs, spec["scree"])).is_greater(3)
	for node in cliffs.get_children():
		if not node is MultiMeshInstance3D:
			continue
		var group := node as MultiMeshInstance3D
		for i in group.multimesh.instance_count:
			var x := (group.position + group.multimesh.get_instance_transform(i).origin).x
			var foot := String(group.name).begins_with("hp_scree")
			assert_float(x).is_between(-8.0 if foot else -3.0, 4.0 if foot else 11.0)


func test_rock_leaves_the_objects_free() -> void:
	var before := _cliffs([]).placed()
	var shrine := {"k": "shrine", "x": 4.0, "z": 0.0}
	assert_int(_cliffs([shrine]).placed()).is_less(before)


func test_rock_models_have_every_level() -> void:
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["cliffs"]
	for model: String in spec["faces"] + spec["scree"]:
		assert_object(CliffDressing.mesh_of(model)).is_not_null()


func test_a_field_has_ridges_and_dives_at_the_border() -> void:
	var field: FieldRows = auto_free(FieldRows.new())
	field.build(Vector2(20, 20), Transform3D.IDENTITY, _flat)
	var low := INF
	var high := -INF
	for i in 40:
		var height := field.ridge_at(0.0, i * 0.05).x
		low = minf(low, height)
		high = maxf(high, height)
	assert_float(low).is_greater(0.0)
	assert_float(high - low).is_greater(0.12)
	assert_float(field.ridge_at(10.0, 0.0).x).is_less(0.0)


func test_litter_meshes_stay_small() -> void:
	for kind in LitterMeshes.KINDS:
		var box := LitterMeshes.patch(kind).get_aabb()
		assert_float(box.size.y).is_less(0.6)
		assert_float(box.size.x).is_between(0.2, 2.2)


func test_grass_next_to_a_wall_is_not_stretched() -> void:
	var ring: GrassRing = auto_free(GrassRing.new())
	ring._height_source = func(x: float, _z: float) -> float: return 3.0 if x > 0.3 else 0.0
	var patch := ring._lay(0.0, 0.0, 0.0, 1.0, Vector3.ZERO)
	assert_float(patch.basis.x.y).is_equal_approx(GrassRing.MAX_SLOPE, 0.001)


func test_a_log_across_the_border_of_the_land_keeps_a_finite_place() -> void:
	var dressing: LandDressing = auto_free(LandDressing.new())
	dressing._height_source = func(x: float, _z: float) -> float: return NAN if x > 0.0 else 1.0
	var laid := dressing._laid(Vector3(0.0, 1.0, 0.0), Basis.IDENTITY, 4.0)
	assert_bool(laid.is_finite()).is_true()
	assert_float(absf(laid.basis.determinant())).is_equal_approx(1.0, 0.001)


func test_the_thin_level_of_a_tree_keeps_its_crown_with_fewer_triangles() -> void:
	var source := LandDressing.mesh_from_scene(TreeLibrary.DIR + "tree_cedar_column_a_LOD2.glb")
	var thin := ThinMesh.of(source)
	assert_int(thin.get_surface_count()).is_equal(source.get_surface_count())
	var share := float(thin.get_faces().size()) / source.get_faces().size()
	assert_float(share).is_less(0.6)
	assert_float(thin.get_aabb().size.y).is_equal_approx(
		source.get_aabb().size.y, source.get_aabb().size.y * 0.15
	)


func test_the_simple_moss_lies_where_the_full_one_does() -> void:
	var full := GrassMeshes.patch("mid_moss")
	var simple := GrassMeshes.patch("far_moss")
	assert_int(simple.get_faces().size() * 3).is_less(full.get_faces().size())
	assert_vector(simple.get_aabb().get_center()).is_equal_approx(
		full.get_aabb().get_center(), Vector3.ONE * 0.03
	)


func test_scattered_patches_thin_out_with_distance_and_in_their_shadow() -> void:
	for kind: String in ["lavender", "fern", "tall"]:
		var whole := GrassMeshes.patch_for_scatter(kind)
		var shade := GrassMeshes.patch_for_scatter(kind, 1)
		assert_int(shade.get_faces().size()).is_less(whole.get_faces().size() * 6 / 10)
		assert_float(shade.get_aabb().size.y).is_greater(whole.get_aabb().size.y * 0.75)


func test_a_ring_keeps_every_cell_with_standing_blades_in_range() -> void:
	var ring: GrassRing = auto_free(GrassRing.new())
	var spec := {
		"cell": 9,
		"reach": 1,
		"per_cell": 4,
		"scale": [1.0, 1.0],
		"kinds": ["mid_dry"],
		"fade_in": [12, 17],
		"fade_out": [40, 52]
	}
	var flat := func(_x: float, _z: float) -> float: return 0.0
	var grown := func(_x: float, _z: float) -> float: return 1.0
	ring.setup(spec, {}, flat, grown)
	add_child(ring)
	ring.follow(Vector3.ZERO)
	ring.finish()
	var part := ring.find_children("*", "MultiMeshInstance3D", true, false)[0]
	assert_float(part.visibility_range_end).is_greater_equal(52.0 + 6.0 + 9.0 * 0.71)
	assert_float(part.visibility_range_begin).is_less_equal(12.0 - 2.5 - 9.0 * 0.71 + 0.01)
