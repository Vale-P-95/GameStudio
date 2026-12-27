extends GdUnitTestSuite
## What stood in Stillmere without stopping Wren: the keep of Wyrmcrest and the hand-placed alders.


func test_the_towers_and_walls_of_the_keep_are_solid() -> void:
	var keep := (
		auto_free(WyrmcrestKeep.create(func(_x: float, _z: float) -> float: return 50.0)) as Node3D
	)
	for stop: CollisionShape3D in keep.get_node("Solid").get_children():
		assert_int((stop.shape as ConcavePolygonShape3D).get_faces().size()).is_greater(300)
	assert_float(keep.position.y + WyrmcrestKeep.GATE_SILL).is_equal_approx(50.0, 0.001)


func test_the_levels_of_the_keep_follow_one_another_from_one_point() -> void:
	var keep := (
		auto_free(WyrmcrestKeep.create(func(_x: float, _z: float) -> float: return 0.0)) as Node3D
	)
	var near := keep.get_node("Level0") as MeshInstance3D
	for level: int in [1, 2]:
		var far := keep.get_node("Level%d" % level) as MeshInstance3D
		assert_float(far.visibility_range_begin).is_equal(near.visibility_range_end)
		assert_that(far.custom_aabb).is_equal(near.custom_aabb)
		near = far
	assert_float(near.visibility_range_end).is_equal(0.0)


func test_an_alder_marked_solid_has_a_stem() -> void:
	var entry := {"piece": "stillmere_alder_a", "x": 0.0, "y": 0.0, "z": 0.0, "yaw": 0.0, "sy": 1.0}
	entry["solid"] = true
	var tree := auto_free(StillmereLevels._build_alder(entry)) as Node3D
	assert_object(tree.get_node_or_null("Trunk")).is_not_null()
	entry["solid"] = false
	var bush := auto_free(StillmereLevels._build_alder(entry)) as Node3D
	assert_object(bush.get_node_or_null("Trunk")).is_null()
