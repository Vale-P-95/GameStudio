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
	ring.setup(rules["grass_rings"][0], rules["patches"], _flat, allowed)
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
	var rings: Array = LandDressing.load_rules(DRESSING)["grass_rings"]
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
	assert_float(tree.mesh.get_aabb().size.y).is_between(6.0, 10.0)


func test_the_road_map_measures_the_distance_from_the_road() -> void:
	var road := [[[-20.0, 0.0], [20.0, 0.0]], 2.2]
	var image := RoadMap.build([road], 64.0)
	assert_float(image.get_pixel(32, 32).r * RoadMap.REACH).is_equal_approx(0.5, 0.05)
	assert_float(image.get_pixel(32, 36).r * RoadMap.REACH).is_equal_approx(4.5, 0.05)
	assert_float(image.get_pixel(32, 32).g * RoadMap.REACH).is_equal_approx(2.2, 0.05)
	assert_float(image.get_pixel(32, 60).r).is_equal(1.0)


func test_a_land_without_patches_keeps_its_colours() -> void:
	assert_float(GroundPatches.values({})["patch_strength"]).is_equal(0.0)
